"""Structural parsing of andynwof recaps, plus the per-puzzle completeness gate.

Deterministic only — no LLM. This layer produces the scaffolding (rounds, board
states, the penalty-box ledger) that a later extraction pass fills in with ordered
letter calls, and the gate that decides whether such a parse is trustworthy.

The gate is the whole point: a puzzle is kept only if the letters we believe were
called reproduce, exactly, the board state the recap printed. See math/TODO.md.
"""

import html
import re
import unicodedata

# --- round labels, in the order we try them -------------------------------------
ROUND_PATTERNS = [
    ("toss_up",   r"Fortune Frenzy"),
    ("toss_up",   r"(?:Triple )?Toss[- ]?Up(?:\s*#?\d)?(?:\s*\$[\d,K]+)?"),
    ("toss_up",   r"\$[\d,K]+ Toss[- ]?Up"),
    ("bonus",     r"(?:\$[\d,K]+ )?Bonus Round"),
    ("speed_up",  r"Speed[- ]?Up(?: Round)?"),
    ("wheel",     r"Mystery Round"),
    ("wheel",     r"(?:PP/)?Express Round"),
    ("wheel",     r"Prize Puzzle(?: Round)?"),
    ("wheel",     r"Round \d+"),
]
_ROUND_RE = re.compile(
    r"^\s*(" + "|".join(p for _, p in ROUND_PATTERNS) + r")\s*(?::\s*(.+?))?\s*$",
    re.M,
)


def round_type(label):
    for kind, pat in ROUND_PATTERNS:
        if re.match(pat + r"\b", label, re.I):
            return kind
    return "unknown"


# --- html -> text ----------------------------------------------------------------
def plain_text(content):
    """Flatten post HTML to text, keeping line breaks and dropping tables."""
    t = re.sub(r"<table.*?</table>", "\n", content, flags=re.S)
    t = re.sub(r"<script.*?</script>", "", t, flags=re.S)
    t = re.sub(r"<br\s*/?>", "\n", t)
    t = re.sub(r"</(?:p|div|h\d|li)>", "\n\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    t = unicodedata.normalize("NFKC", t)
    t = t.replace("’", "'").replace("‘", "'")
    t = re.sub(r"[ \t\xa0]+", " ", t)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


def tables(content):
    """Every <table> as a list-of-rows-of-cell-strings."""
    out = []
    for tbl in re.findall(r"<table.*?</table>", content, re.S):
        grid = []
        for row in re.findall(r"<tr.*?</tr>", tbl, re.S):
            cells = [
                html.unescape(re.sub(r"<[^>]+>", "", c)).replace("\xa0", " ").strip()
                for c in re.findall(r"<t[dh].*?</t[dh]>", row, re.S)
            ]
            if cells:
                grid.append(cells)
        if grid:
            out.append(grid)
    return out


# --- board states ----------------------------------------------------------------
# Text form: "F A N T A S T I C" / "_ _ E A S E" with " / " between words.
_BOARD_LINE = re.compile(r"^[A-Z0-9_'&@$#%.,!?:;–—/()\- ]+$")


def looks_like_board_line(line):
    s = line.strip()
    if len(s) < 3 or not _BOARD_LINE.match(s):
        return False
    toks = s.split()
    if not toks or len(toks) < 2:
        return False
    # board lines are spaced out one glyph at a time
    return sum(len(t) == 1 for t in toks) / len(toks) >= 0.8


def board_from_text(lines):
    """Join spaced-out board lines into canonical 'WORD WORD' form."""
    words, cur = [], []
    for line in lines:
        for tok in line.strip().split():
            if tok == "/":
                if cur:
                    words.append("".join(cur))
                    cur = []
            else:
                cur.append(tok)
        if cur:
            words.append("".join(cur))
            cur = []
    return " ".join(w for w in words if w)


def board_from_grid(grid):
    """A board rendered as a one-glyph-per-cell HTML table."""
    words, cur = [], []
    for row in grid:
        for cell in row:
            c = cell.strip()
            if not c:
                if cur:
                    words.append("".join(cur))
                    cur = []
            else:
                cur.append(c)
        if cur:
            words.append("".join(cur))
            cur = []
    return " ".join(words)


def is_board_grid(grid):
    cells = [c for row in grid for c in row]
    return bool(cells) and all(len(c.strip()) <= 1 for c in cells) and any(
        c.strip() for c in cells
    )


def find_board_blocks(text):
    """Consecutive board-ish lines, collapsed into one canonical board each."""
    blocks, cur = [], []
    for line in text.split("\n"):
        if looks_like_board_line(line):
            cur.append(line)
        else:
            if cur:
                blocks.append(board_from_text(cur))
                cur = []
    if cur:
        blocks.append(board_from_text(cur))
    return [b for b in blocks if "_" in b or len(b.replace(" ", "")) >= 6]


# --- penalty box -----------------------------------------------------------------
_ENTRY = re.compile(r"([A-Z])\s*\(([^)]+)\)")


def parse_penalty_box(grid):
    """{round_label: {'duds': [(letter, player)], 'lats': [...], ...}} or None."""
    if not grid or "PENALTY BOX" not in (grid[0][0] or "").upper():
        return None
    headers = [h.strip().lower() for h in grid[0][1:]]
    out = {}
    for row in grid[1:]:
        if not row or not row[0].strip():
            continue
        label, rec = row[0].strip(), {}
        for h, cell in zip(headers, row[1:]):
            cell = (cell or "").strip()
            if h.startswith("dud"):
                rec["duds"] = _ENTRY.findall(cell)
            else:
                rec[h] = [x.strip() for x in cell.split(",") if x.strip()]
        out[label] = rec
    return out


# --- the gate --------------------------------------------------------------------
def reveal(answer, called):
    """Board as it should read after `called` letters, given the full answer."""
    called = {c.upper() for c in called}
    out = []
    for ch in answer.upper():
        if ch.isalpha():
            out.append(ch if ch in called else "_")
        else:
            out.append(ch)
    return "".join(out)


def _canon(board):
    """Collapse whitespace/punctuation differences so two boards are comparable."""
    b = unicodedata.normalize("NFKC", board.upper())
    b = b.replace("’", "'").replace("‘", "'")
    b = b.replace("–", "-").replace("—", "-")
    b = re.sub(r"[^A-Z0-9_'&$#%.,!?:;/()\- ]", " ", b)
    return re.sub(r"\s+", " ", b).strip()


def gate(answer, called, observed_board):
    """Does `called` applied to `answer` reproduce the board the recap printed?

    Returns (ok, diagnostics). A False means the parse is not trustworthy and the
    puzzle should be dropped — never patched up.
    """
    expected = _canon(reveal(answer, called))
    observed = _canon(observed_board)
    diag = {"expected": expected, "observed": observed}

    if expected == observed:
        return True, diag

    # Same letters in the same places, differing only in spacing/punctuation?
    e = re.sub(r"[^A-Z_]", "", expected)
    o = re.sub(r"[^A-Z_]", "", observed)
    diag["letters_only_match"] = e == o
    if e == o:
        return True, diag

    if len(e) == len(o):
        diag["mismatch_positions"] = [i for i, (a, b) in enumerate(zip(e, o)) if a != b]
        # A letter revealed on the board that we never recorded as called
        diag["missed_calls"] = sorted(
            {o[i] for i in diag["mismatch_positions"] if o[i] != "_"}
        )
        # A letter we think was called that the board does not show revealed
        diag["phantom_calls"] = sorted(
            {e[i] for i in diag["mismatch_positions"] if e[i] != "_"}
        )
    else:
        diag["length_mismatch"] = (len(e), len(o))
    return False, diag


def split_rounds(text):
    """Slice a recap into rounds: [{label, type, category, body}].

    `body` is the prose for that round — the raw material a later extraction pass
    reads to recover the ordered letter calls.
    """
    marks = list(_ROUND_RE.finditer(text))
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        label = m.group(1).strip()
        out.append({
            "label": label,
            "type": round_type(label),
            "category": (m.group(2) or "").strip() or None,
            "body": text[m.end():end].strip(),
        })
    return out


# --- episode air date ------------------------------------------------------------
# The post date is when Andy WROTE the recap, which for a Retro Recap can be decades
# after the episode aired. The air date is in the title. Getting these two confused
# silently mislabels the era of every retro recap, and breaks any join to another
# source, so the air date is parsed explicitly and never inferred from the post date.
_MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"], 1)}

_TITLE_DATE = re.compile(
    r"(" + "|".join(_MONTHS) + r")\s+(\d{1,2}),?\s+(\d{4})", re.I)


def episode_date(title):
    """'WoF Retro Recap: June 20, 1995' -> '1995-06-20'. None if absent."""
    m = _TITLE_DATE.search(title or "")
    if not m:
        return None
    mon = _MONTHS[m.group(1).lower()]
    day, year = int(m.group(2)), int(m.group(3))
    if not (1 <= day <= 31 and 1980 <= year <= 2100):
        return None
    return f"{year:04d}-{mon:02d}-{day:02d}"
