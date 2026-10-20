#!/usr/bin/env python3
# Validate an LLM extraction of letter-call sequences. Three independent gates.
#
# G1 HITS -- board reconstruction.
#     The letters the extraction marks as hits, intersected with the answer, must
#     exactly equal the letters standing revealed on the final board. Catches an
#     invented call, a dropped call, and a hit/miss mislabel.
#
# G2 TURN ACCOUNTING -- the structural gate, and the one that catches MISSING MISSES.
#     On Wheel of Fortune a contestant keeps calling until something ends their turn:
#     a miss, BANKRUPT, LOSE A TURN, or a solve attempt. So control passing from one
#     player to the next is itself evidence. Every run except the last must END on a
#     terminating outcome. An omitted miss leaves a transition unexplained and fails
#     here. Crucially this works on EVERY episode, not just the 31% carrying a
#     penalty box, which is what makes miss-completeness checkable corpus-wide.
#
# G3 PENALTY BOX -- independent miss ledger, where the recap carries one.
#     The set of miss letters must match the recap's own dud table, compared at
#     EPISODE level because the table's "Round N" rows do not map reliably onto
#     parsed rounds (measured: 803 rows fit no round, 2,208 fit several).
#
# G7 MONEY -- the recap's own arithmetic as an independent check.
#     G1-G6 check letters, boards and turn structure and say nothing about money. Two
#     money-convention errors reached the spec anyway, each caught only because an
#     agent reconciled a round by hand: the count-first form `three $5K C's` read as a
#     total when it is PER LETTER (4,180 calls corpus-wide), and a FREE PLAY vowel
#     charged the $250 it never cost. The agent transcribes the figure the recap
#     states; the arithmetic happens here. Rounds carrying a wedge whose cash the
#     recap never writes are n/a, not failures.
#
# A round passes only if every applicable gate passes. Failures are reported per gate
# and per agent, so a systematically confused agent is visible as a pattern.
#
# Usage:
#     python3 math/validate_extraction.py --tasks <dir> --results <dir>

import argparse
import collections
import json
import pathlib
import re
import sys
import unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import recap_parse as rp  # noqa: E402

# A repeat forfeits the turn in the real game, so it genuinely ENDS a run.
TERMINAL = {"miss", "bankrupt", "lose_a_turn", "wrong_solve", "solve", "repeat",
            "timeout"}
OUTCOMES = TERMINAL | {"hit", "repeat", "buy_vowel_hit", "gap"}
ORDERINGS = {"exact", "gapped", "uncertain"}
INFERRED_KINDS = {"player", "outcome", "letter", "count", "order"}
HIT_LIKE = {"hit", "buy_vowel_hit"}


def first_name(n):
    """Compare players by first name; recaps vary between forms."""
    # Accents FOLD rather than vanish: stripping non-ASCII turned `André` into `andr`.
    n = unicodedata.normalize("NFKD", (n or "").strip().lower())
    n = "".join(ch for ch in n if not unicodedata.combining(ch))
    # `B & B` and `B&B` are one team label; split on spaces they were `b` and `bb`.
    n = re.sub(r"\s*&\s*", "&", n)
    # A penalty-box cell can carry a qualifier or an article before the name: `both by
    # doreen`, `all by jerry`, `the girls`, `the hesses`. Only `both` was handled, so
    # `all by Jerry` was a player called `all` and every `the <team>` one called `the` --
    # 14 census1 G4 failures. Drop those words, then take the first that remains.
    # A TWO-PERSON TEAM HAS SEVERAL LABELS FOR ONE PAIR: the penalty box writes
    # `Christina/Maria` or `Maria/Christina` where a reader writes `C&M` or `M&C`
    # (S26 team weeks; 9 of census1 n14's 28 G4 failures). So a two-part label keeps
    # its parts, in SORTED order, joined by `&`: either order of one pair is then one
    # name, and `resolve_name` matches full names to initials. NOT reduced to initials
    # here -- that merged DIFFERENT teams, ep19728's `Casey & Jordan` and `Chris & Jamie`.
    n = n.replace("/", "&")
    words = [w for w in n.split() if w]
    while len(words) > 1 and words[0] in ("both", "all", "each", "by", "the"):
        words = words[1:]
    if not words:
        return ""
    parts = [re.sub(r"[^a-z]", "", p) for p in words[0].split("&")]
    if len(parts) == 2 and all(parts):
        return "&".join(sorted(parts))
    return re.sub(r"[^a-z]", "", words[0])


# Letters that spell the SAME sound, so swapping one for the other is a spelling of one
# name rather than a different name: Mark/Marc, Isabel/Izabel, Steven/Stephen's v/f.
_SAME_SOUND = [frozenset("ck"), frozenset("iy"), frozenset("sz"), frozenset("fv")]
MIN_NAME_LEN = 4


def _same_sound(a, b):
    return any({a, b} <= cls for cls in _SAME_SOUND)


def _spelling_variant(a, b):
    """True when a and b are two spellings of ONE name.

    A LENGTH threshold is not enough, and assuming it was let a real bug through. The
    first version of this allowed any single substitution at 4+ characters, validated
    against the 395 episodes extracted so far, where no two opponents collided. Over
    the whole 6,284-episode corpus they do: ep 158874 fields **Marc** Rosenthal and
    **Mary** Daigre as opponents in the same game, and a bare edit-distance rule merges
    them -- which in an ATTRIBUTION gate means crediting one player's miss to another.
    That is the exact error G4 exists to catch, so the rule has to be tighter than
    "close enough".

    Two constructions qualify, both of which change the spelling without changing the
    name:
      * a DOUBLED letter added or dropped -- Hillary/Hilary, Robbie/Robie
      * a substitution between letters that spell the SAME SOUND -- Mark/Marc (c/k)
    Mary/Marc fails both, because c and y are not the same sound.
    """
    if a == b or min(len(a), len(b)) < MIN_NAME_LEN:
        return False
    if len(a) == len(b):
        diff = [(x, y) for x, y in zip(a, b) if x != y]
        return len(diff) == 1 and _same_sound(*diff[0])
    if abs(len(a) - len(b)) != 1:
        return False
    short, long_ = (a, b) if len(a) < len(b) else (b, a)
    for i in range(len(long_)):
        if long_[:i] + long_[i + 1:] != short:
            continue
        # the dropped character must DOUBLE one of its neighbours
        c = long_[i]
        if (i > 0 and long_[i - 1] == c) or (i + 1 < len(long_) and long_[i + 1] == c):
            return True
    return False


def resolve_name(name, candidates):
    """Match a name from an ORACLE (the penalty box, the standings) to an extracted
    caller, tolerating the spelling drift that is not a game fact.

    Two sources of it, both real here: the recapper writes 'Hillary' in his summary box
    and 'Hilary' in the prose, and ep 156949 switches between 'Mark' and 'Marc' from one
    ROUND to the next in the prose itself, so even transcribing faithfully yields two
    spellings for one player.

    Exact match always wins. A variant is accepted only when EXACTLY ONE candidate
    qualifies, so an ambiguous name is returned unchanged and the gate still fails.
    """
    if not name or name in candidates:
        return name
    close = [c for c in candidates if c and _spelling_variant(name, c)]
    if len(close) == 1:
        return close[0]
    # A TEAM'S FULL NAMES against its INITIALS: `christina&maria` is `c&m`. Accepted only
    # when exactly one candidate matches, so two teams sharing initials stay unresolved.
    if "&" in name:
        def _initials(x):
            return "&".join(sorted(p[0] for p in x.split("&") if p))
        teams = [c for c in candidates if c and "&" in c and c != name
                 and _initials(c) == _initials(name)]
        if len(teams) == 1 and (all(len(p) == 1 for p in teams[0].split("&"))
                                or all(len(p) == 1 for p in name.split("&"))):
            return teams[0]
    # A SHORT FORM: the box writes `Matt` for the reader's `Matthew` (census1 ep1237).
    # Accepted only when exactly ONE candidate extends it (or is extended by it), at 3+
    # letters, so `Chris` beside a Christina and a Christian stays unresolved.
    if len(name) >= 3 and "&" not in name:
        short = [c for c in candidates if c and len(c) >= 3 and c != name and "&" not in c
                 and (c.startswith(name) or name.startswith(c))]
        if len(short) == 1:
            return short[0]
    return name


STAGE_COLOURS = ("red", "yellow", "blue")   # stage order; control passes in this order


def colour_key(n):
    """`red`/`yellow`/`blue` for a box name that names a team by its colour, else None.
    Takes a `first_name` key, so `yellow girls` and `red boys` arrive as `yellow`/`red`."""
    m = re.fullmatch(r"(red|yellow|blue)s?", n or "")
    return m.group(1) if m else None


def team_colour_alias(result, callers):
    """({colour: caller}, error-or-None) from a reader's `team_colours`.

    Some team weeks' penalty boxes name teams by COLOUR (`yellows`, `red boys`) while the
    standings, and so the readers, use names. Nothing in the structure records which team
    stood where, so the reader records it (`team_colours`) from what the recap says,
    including what the turn order implies: control passes red -> yellow -> blue.

    CHECKED before use, against a fact the reader read SEPARATELY: the contestants are
    introduced starting with the first toss-up's winner and then in that same cyclic order
    (the user's rule, 2026-10-09). So when the reader also gives `intro_order`, the colours
    must be a rotation of it. A map that is not a bijection onto the callers, or not a
    rotation of the intro order, is an error and is NOT used.
    """
    tc = result.get("team_colours")
    if not isinstance(tc, dict) or not tc:
        return {}, None
    m = {}
    for col, team in tc.items():
        col = (col or "").strip().lower()
        if col not in STAGE_COLOURS or not team:
            return {}, "G4 team_colours has a key that is not red/yellow/blue: %r" % (tc,)
        m[col] = resolve_name(first_name(team), callers)
    if len(set(m.values())) != len(m):
        return {}, "G4 team_colours gives two colours one team: %r" % (tc,)
    intro = [resolve_name(first_name(t), callers) for t in result.get("intro_order") or []]
    if len(intro) == 3 and len(m) == 3 and set(intro) == set(m.values()):
        by_team = {t: c for c, t in m.items()}
        cols = [by_team[t] for t in intro]
        i = STAGE_COLOURS.index(cols[0])
        if cols != [STAGE_COLOURS[(i + k) % 3] for k in range(3)]:
            return {}, ("G4 team_colours %r is not a rotation of intro_order %r -- teams are "
                        "introduced from the toss-up winner going red, yellow, blue"
                        % (tc, result.get("intro_order")))
    return m, None


def letters(s):
    return set(re.findall(r"[A-Z]", (s or "").upper()))


def runs(calls):
    # Group consecutive calls by player into turn runs.
    out = []
    for c in calls:
        p = c.get("player")
        if out and out[-1][0] == p:
            out[-1][1].append(c)
        else:
            out.append((p, [c]))
    return out


def board_len(b):
    return len(re.sub(r"[^A-Z0-9_]", "", (b or "").upper()))


def pick_board(answer, boards):
    """The board that belongs to THIS answer: same letter count, most revealed."""
    if not answer or not boards:
        return None
    want = len(re.sub(r"[^A-Z0-9]", "", answer.upper()))
    cands = [b for b in boards if board_len(b) == want]
    if not cands:
        return None
    return min(cands, key=lambda b: b.count("_"))


def board_inconsistent(answer, board):
    """Why the PRINTED BOARD cannot be believed, or None if it can.

    A board is a rendering of the answer, so it is checkable on its own terms,
    independently of anything an agent claimed. Two ways a recap's board is
    self-contradicting:

      * the cell count does not match the answer's letter count -- the recapper
        added or dropped a cell;
      * a letter stands revealed at one occurrence and blank at another. The real
        game reveals EVERY occurrence of a called letter at once, so this cannot
        happen on the physical board.

    This matters because G1's failure message otherwise reads as "the extraction
    dropped a call" when the truth is "the source's board is wrong", and those two
    want opposite responses: one is an agent defect to fix, the other is a source
    defect to record and route around. Measured on the first clean trial: the one
    remaining G1 failure was SUN-DRENCHED BEACHES printed as `D R _ E N C H _ D`,
    nine cells for an eight-letter word, with E lit there and blank in both of
    BEACHES' E's.
    """
    if not answer or not board:
        return None
    cells = re.findall(r"[A-Z0-9_]", (board or "").upper())
    want = re.findall(r"[A-Z0-9]", (answer or "").upper())
    if len(cells) != len(want):
        return ("board has %d cells for a %d-letter answer"
                % (len(cells), len(want)))
    seen = {}
    for cell, real in zip(cells, want):
        if cell != "_" and cell != real:
            return "board shows %r where the answer has %r" % (cell, real)
        seen.setdefault(real, set()).add(cell != "_")
    split = sorted(k for k, v in seen.items() if len(v) > 1)
    if split:
        return ("%s revealed at one occurrence and blank at another"
                % ", ".join(split))
    return None


def rotation_ok(calls):
    """Control passes CLOCKWISE, so the run-owner sequence must be a fixed cycle.

    This is the only check that touches attribution on EVERY call rather than just
    the misses the penalty box happens to tabulate. A call assigned to the wrong
    player either merges two runs or breaks the cycle, and both show up here.

    Returns True/False, or None when the round is too short to constrain anything.
    """
    # A MIXED round changes rotation regime halfway: in the wheel phase a player keeps
    # calling until something ends the turn, and in the speed-up phase control passes
    # after EVERY call. One cycle cannot describe both.
    #
    # Rather than give the round up -- which cost 13 rounds of coverage in one batch --
    # check EACH PHASE as its own sequence and require both. A phase too short to
    # constrain anything is skipped, exactly as a short round is. This keeps the gate's
    # reach on the rounds where attribution is hardest to read.
    def _phase_of(c):
        return (c.get("phase") or "").strip().lower().replace("-", "_")

    phases = {_phase_of(c) for c in calls}
    if "wheel" in phases and ("speed_up" in phases or "su" in phases):
        verdicts = []
        for want in ("wheel", ("speed_up", "su")):
            sub = [c for c in calls
                   if _phase_of(c) == want or _phase_of(c) in (want if isinstance(want, tuple) else ())]
            verdicts.append(rotation_ok(sub))
        if False in verdicts:
            return False
        return True if any(v is True for v in verdicts) else None
    seq = []
    for c in calls:
        if c.get("outcome") == "gap":
            continue
        # A call with NO player is a letter the BOARD proves was called while the prose
        # names no caller, kept deliberately with `inferred: ["player","order"]`. Its
        # position is a guess, so counting it as a run-owner SPLITS the surrounding run
        # and breaks the cycle for a round that is otherwise perfectly consistent --
        # ep 72590 has one sitting inside a single player's run. Skipping it is the same
        # treatment `gap` already gets, and for the same reason.
        if not c.get("player"):
            continue
        p = first_name(c.get("player"))
        if not seq or seq[-1] != p:
            seq.append(p)
    players = list(dict.fromkeys(seq))
    if len(players) < 3 or len(seq) < 4:
        return None
    nxt = {}
    for a_, b_ in zip(seq, seq[1:]):
        if a_ in nxt and nxt[a_] != b_:
            return False
        nxt[a_] = b_
    return True


def torn_continuation(prev_task, rnd, prev_extracted=None):
    """Is `rnd` the Speed-Up half of a puzzle that STARTED in the previous round?

    `prev_extracted`, the reader's record of the previous round, when the caller has it: a
    round SOMEONE SOLVED is a puzzle of its own, never the first half of the next. Without
    this a wheel round was a fragment merely for having no known answer, and 50 census1
    rounds that were solved were pooled into the Speed-Up after them -- ep37279's John got
    his unsolved Round 4 calls, $21,200, added to a $3,000 Speed-Up (2026-10-20).

    When the final spin is called mid-round, ONE puzzle is played first on the wheel
    and then under Speed-Up rules. The recap prints the Speed-Up's board already
    showing everything the wheel fragment revealed -- so checking that board against
    only the Speed-Up's own calls reports every one of the fragment's hits as a
    dropped call. Measured on the complication batch: 9 of the 10 G1 failures were
    this, and in all 9 the "unexplained" letters were EXACTLY the fragment's hit set,
    not merely a superset. The two halves are one puzzle and must be pooled.
    """
    if not prev_task or rnd.get("type") != "speed_up":
        return False
    if prev_task.get("type") != "wheel":
        return False
    if prev_extracted and any(c.get("outcome") == "solve" for c in prev_extracted.get("calls") or []):
        return False
    # A fragment is a wheel round that has no answer of its own -- either the export
    # handed it the continuation's answer explicitly, or it has none at all.
    return bool(prev_task.get("carried_answer")) or not prev_task.get("known_answers")


def _norm_label(s):
    """A label reduced to what two readers can be expected to agree on.

    The recap heading and the agent's transcription of it differ in ways that carry no
    meaning -- case, runs of whitespace, curly quotes, a trailing `#6`, a parenthetical
    aside, trailing punctuation. Matching on the raw string makes each of those a DISCARDED
    round, which is the pipeline throwing away extraction it already paid for.
    """
    s = str(s or "")
    s = s.replace("\u201c", '"').replace("\u201d", '"').replace("\u2019", "'")
    # CUT AT THE FIRST COLON. `split_rounds` parses `Round 1: FUN & GAMES` into a label and a
    # separate `category`, so the task's label is the bare `Round 1` -- but an extractor
    # reading the page copies the heading VERBATIM, category and all, exactly as the spec
    # tells it to. Without this, 78 of one shard's 90 rounds failed to match and would have
    # been minted as `round_source: recovered`: a measurement artifact that would have read
    # as the whole-episode mode discovering 78 new rounds, and would have mislabelled 78
    # perfectly ordinary rounds as not independently checked.
    s = s.split(":", 1)[0]
    s = re.sub(r"\s*\([^)]*\)?", " ", s)      # parenthetical aside
    s = re.sub(r"#\s*[\d?]+", " ", s)          # `#6`, `#??`
    # THIS FUNCTION MUST STRIP EXACTLY WHAT `_ROUND_RE` ACCEPTS AS DECORATION, or every
    # decoration the splitter learned to tolerate becomes a false RECOVERED round here. Two
    # forms, both seen in a real comparison before this was added:
    #
    #   `Triple Toss-Up Round`                        vs the task's `Triple Toss-Up`
    #   `PP/Express Round/Themed Category of the Week` vs the task's `PP/Express Round`
    #
    # Both pairs are ONE round -- same eight calls in the second case -- and both read as a
    # simultaneous find and drop, which is the most misleading shape a comparison can produce.
    #
    # The slash is stripped ONLY where it FOLLOWS the round word. A leading `Mystery/Crossword
    # Round` is a genuine two-format round and stripping its slash would collapse it onto
    # `Mystery/Big Money Round`, inventing a collision between two distinct rounds.
    s = re.sub(r"(Round)\s*/\s*[^/]*$", r"\1", s, flags=re.I)
    # `\s*$` and not `$`: removing a `#3` leaves a TRAILING SPACE, so a bare `Round$` anchor
    # misses, and `MILLION DOLLAR BONUS ROUND #3` then failed to match `Million Dollar Bonus
    # Round` -- the exact pair this whole normaliser exists to join.
    s = re.sub(r"\s+Round\s*$", "", s, flags=re.I)
    s = re.sub(r"[^A-Za-z0-9$]+", " ", s)      # punctuation to space
    return " ".join(s.lower().split())


def recovered_round(er):
    """A task-round stand-in for a round the SLICER never produced.

    Built from the agent's OWN output, so every gate it then passes is self-consistent
    rather than independently checked -- which is exactly why the round carries
    `round_source: "recovered"` downstream and never silently joins the structural rounds.
    The alternative, which this replaces, was to DROP the round and every call in it.
    """
    return {
        "label": er.get("label"),
        "type": er.get("type") or rp.round_type(er.get("label") or ""),
        "known_answer": er.get("prose_answer") or er.get("answer"),
        "board_states": er.get("board_states") or [],
        "crossword_words": er.get("crossword_words"),
        "prose": er.get("prose") or "",
        "_recovered": True,
    }


# A note's SIGNATURE: the note with every episode-specific token removed, so two reports
# of the same underlying cause collapse to one row. MOVED HERE VERBATIM from
# reports/gate_coverage.py, which now imports it -- a report may depend on this module,
# not the reverse, and a second copy is how the crossword detector came to exist in three
# versions that disagreed.
_STRIP = (
    (re.compile(r"\$[\d,]+"), "$N"),
    (re.compile(r"\b\d+\b"), "N"),
    (re.compile(r"'[^']*'"), "'X'"),
    (re.compile(r'"[^"]*"'), "'X'"),
    (re.compile(r"\[[^\]]*\]"), "[X]"),
    (re.compile(r"\b[A-Z][a-z]+(?: & [A-Z][a-z]+)?:"), "WHO:"),
)


def note_signature(note):
    s = note
    for rx, rep in _STRIP:
        s = rx.sub(rep, s)
    return re.sub(r"\s+", " ", s).strip()[:150]


# An n/a note names the blocked PLAYER with no trailing colon -- `G7 n/a: Thomas has 2
# figures ...` -- which `_STRIP`'s `WHO:` pattern does not reach, so one reason would
# otherwise split into a bucket per contestant. Scoped to this caller on purpose:
# `note_signature` stays byte-identical for gate_coverage's FAIL clustering.
# A player is named two ways in an n/a note and BOTH have to go, or one reason splits
# into a bucket per contestant.
#
#   LEADING   `G7 n/a: Thomas has 2 figures ...`
#   POSSESSIVE `... subtracting the prize worth $7,759 from Steve's stated $18,359 ...`
#
# A TEAM is written with single INITIALS here -- `D & C`, `L & A`, `S & D` (see the
# roster note in recap_parse) -- so `[A-Z][a-z]+` alone misses it, which is what the
# test caught. The leading form requires a following verb so that a reason legitimately
# starting with a capitalised word is not mistaken for a name.
_NA_VERB = r"(?=\s+(?:has|have|is|are|was|were|carries|carry|solved|banked)\b)"
_NA_WHO = re.compile(r"(n/a: )[A-Z][a-z]*(?:\s*&\s*[A-Z][a-z]*)*" + _NA_VERB)
_NA_POSS = re.compile(r"\b[A-Z][a-z]+'s\b")


def na_signature(note):
    """Why a gate could not examine a round, normalised so the reasons can be counted.

    WHY THIS EXISTS: every gate counted its n/a total (`G7_na` was 1,411 of 2,466 rounds)
    and NOTHING recorded the REASON, so "we cannot check 57% of rounds" could not be split
    into "the recap prints no total" (a source limit, nothing to do) and "a wedge value we
    have not settled" (ours, and fixable). Answering that for one run took a throwaway
    script; it is now a number every run produces.
    """
    s = _NA_POSS.sub("WHO's", _NA_WHO.sub(r"\1WHO", note))
    # A TEAM takes a plural verb for the SAME reason, so `WHO have` would be a second
    # bucket for one cause. Canonicalise it.
    s = s.replace("WHO have ", "WHO has ")
    return note_signature(s)


def classify_note(note):
    """"FAIL" | "na" | "note" -- which of the three a gate note actually is.

    `failures` held all three and was then TRUNCATED TO 80 ROWS, so the worklist was
    mostly not failures: of 80 stored rows for a 300-episode run, 50 were n/a and 33 were
    informational. Separating them is what makes the list workable at census scale.
    """
    if " n/a" in note:
        return "na"
    if " note:" in note or " note " in note:
        return "note"
    return "FAIL"


def mark_express_runs(er):
    """Flag the consonant hits of an Express RUN so `_call_money` can price them.

    The spec (EXTRACTION_SPEC, "AN EXPRESS-RUN CALL INVOLVED NO SPIN") has readers put
    `EXPRESS` on the LANDING call only and mark the rest of the run `spun: false`, so wedge
    statistics do not count spins that never happened. But `_call_money` prices one call at
    a time and only knew wedges, so every run call after the landing came back UNPRICED and
    voided its player's money. MEASURED 2026-10-07 over census1: 1,146 such calls, every one
    `spun: false` directly after the SAME player's EXPRESS landing -- the single largest
    "a wedge value we have not settled" cause in `check.py money-gaps`, and entirely ours.

    A run is: an EXPRESS-wedge call, then consecutive `spun: false` calls by the same player.
    Anything else -- a spin, another player, a wedge -- ends it. The flag is a private key
    (`_express_run`), never a written `wedge`, so the spin statistics stay honest.
    Idempotent: safe when a round is walked more than once.
    """
    aboard = None
    calls = er.get("calls") or []
    for i, c in enumerate(calls):
        w = (c.get("wedge") or "").strip()
        if w:
            aboard = c.get("player") if normalize_wedge(w) == "EXPRESS" else None
            continue
        if aboard is None or c.get("spun") is not False or c.get("player") != aboard:
            aboard = None
            continue
        vowel = str(c.get("letter") or "").upper() in "AEIOU"
        if c.get("outcome") in HIT_LIKE and not vowel:
            c["_express_run"] = True
        # THE VOWEL THAT CRASHES THE EXPRESS IS NOT CHARGED against the money it destroys.
        # The recap's "lost $X" is the bank BEFORE that vowel: priced both ways over census1
        # (2026-10-07), 12 vowel-crash rounds close only with it free and 2 only with it
        # charged. The bankrupt zeroes the player either way, so this moves no end balance.
        nxt = calls[i + 1] if i + 1 < len(calls) else {}
        if (c.get("outcome") == "miss" and vowel and nxt.get("outcome") == "bankrupt"
                and nxt.get("player") in (None, aboard)):
            c["_express_crash"] = True


def _round_numbers(task):
    """{task round label: its round number in the episode} for wheel and speed-up rounds.

    A label that STATES a number (`Round 4`) wins; otherwise the round's position among the
    episode's wheel/speed-up rounds. Measured over census1's tasks (2026-10-07): the position
    agrees with the stated number on 17,491 of 17,575 labelled rounds (99.5%); the 84 that
    disagree are early recaps that skip a round, which is why the stated number wins.
    Needed for Top Dollar, whose value depends on the round.
    """
    out, k = {}, 0
    for x in task["rounds"]:
        if x.get("type") not in ("wheel", "speed_up"):
            continue
        k += 1
        m = re.search(r"\bround (\d)\b", x["label"], re.I)
        out[x["label"]] = int(m.group(1)) if m else k
    return out


def top_dollar(round_no, season):
    """Top Dollar per letter, or None. PUBLISHED (wheeloffortunehistory.fandom.com, Season
    18 timeline): from S18, $2,500 in Round 1, $3,500 in Rounds 2-3 and $5,000 from Round
    4 on -- "the current wheel" still has it. RULES.md had solved the same figures from 15
    rounds' own totals before this was wired. Before S18 the values differ and are not
    looked up, so those stay unpriced."""
    if not round_no or not season or season < 18:
        return None
    return 2500 if round_no == 1 else 3500 if round_no <= 3 else 5000


_ROUND_PROSE = {}   # {structure path: {episode id: {round label: body}}}
_STRUCTURE_DEFAULT = (pathlib.Path(__file__).resolve().parent / "data" / "local"
                      / "andynwof" / "structure.ndjson")


def round_prose(eid, label, structure=None):
    """The splitter's body for one round, from structure.ndjson, or None.

    A WHOLE-EPISODE task carries no per-round `prose` (all 49,032 census1 task rounds are
    empty), so every prose-keyed rule -- the house minimum, the Jackpot pot, a `cash &` fold,
    a Mystery Wedge flip -- read "" there. The validator's main loop backfilled it from the
    structure, but `walk_rounds`' other callers (`build_calls`, `check.py money-gaps`,
    `wedge-residuals`) did not, so the same round was priced two ways. Found 2026-10-07.
    Now the backfill lives HERE, in the one walk every caller shares.
    """
    path = str(structure or _STRUCTURE_DEFAULT)
    if path not in _ROUND_PROSE:
        m = {}
        try:
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    d = json.loads(line)
                    per = m.setdefault(str(d["id"]), {})
                    for r in d.get("rounds") or []:
                        if r.get("body"):
                            per.setdefault(r["label"], r["body"])
        except OSError:
            pass
        _ROUND_PROSE[path] = m
    return _ROUND_PROSE[path].get(str(eid), {}).get(label)


_WEEK_WORTHS = None    # {episode id: frozenset of specific worths from same-week siblings}
_WEEK_NAMED = None     # {episode id: [(round worth, item words)] from same-week siblings}


def same_week_worths(eid, items=()):
    """Prize worths readers recorded in OTHER episodes aired the same Mon-Fri week.

    WHY: a week's prize (a trip, a car) often has its worth printed in one recap and folded
    into another recap's figure without being printed there -- ep64's $7,901 closes with the
    $6,051 trip printed only in ep67. Measured over census1 (2026-10-07): of 183 failing
    figures whose player holds a prize with no worth, 23 have a gap equal to a SPECIFIC
    same-week worth (not a multiple of $1,000), against 1 of 183 control figures with no
    prize. ROUND worths ($5,000, $6,000) matched the control 3 times, so they are excluded.

    Only figures a READER recorded are used, so the number is still the LLM's; this joins
    them across episodes. Built once per process from every extraction run on disk, so
    every caller of `walk_rounds` sees the same index.
    """
    global _WEEK_WORTHS, _WEEK_NAMED
    if _WEEK_WORTHS is None:
        import datetime
        base = pathlib.Path(__file__).resolve().parent / "data" / "local" / "extraction"
        dates, figs = {}, collections.defaultdict(set)
        named = collections.defaultdict(set)
        for res in base.glob("*/results/*_task_*.json"):
            m = re.search(r"_task_(\d+)\.json$", res.name)
            if not m:
                continue
            ep = m.group(1)
            if ep not in dates:
                try:
                    d = json.load(open(res.parent.parent / "tasks" / f"task_{ep}.json")).get("air_date")
                    t = datetime.date.fromisoformat(d)
                    dates[ep] = (t - datetime.timedelta(days=t.weekday())).isoformat()
                except (OSError, ValueError, TypeError):
                    dates[ep] = None
            try:
                r = json.load(open(res))
            except (OSError, ValueError):
                continue
            for rd in r.get("rounds", []):
                for pz in rd.get("prizes") or []:
                    f = _num(pz.get("figure")) if isinstance(pz, dict) else None
                    if not f or pz.get("figure_source") in ("same_week", "derived"):
                        continue
                    if f % 1000:
                        figs[ep].add(int(f))
                    else:
                        named[ep].add((int(f), _item_tokens(pz.get("item"))))
        by_week = collections.defaultdict(set)
        for ep, wk in dates.items():
            if wk:
                by_week[wk].add(ep)
        _WEEK_WORTHS = {ep: frozenset(f for sib in by_week[wk] if sib != ep for f in figs[sib])
                        for ep, wk in dates.items() if wk}
        _WEEK_NAMED = {ep: [x for sib in by_week[wk] if sib != ep for x in named[sib]]
                       for ep, wk in dates.items() if wk}
    out = set(_WEEK_WORTHS.get(str(eid), frozenset()))
    # A ROUND worth ($4,000) is admitted only for the SAME PRIZE, matched by its item
    # words -- by amount alone it matched unrelated rounds 3 times in the control.
    for f, toks in _WEEK_NAMED.get(str(eid), ()):
        for it in items:
            mine = _item_tokens(it)
            small, big = sorted((mine, toks), key=len)
            if len(small) >= 3 and small <= big:
                out.add(f)
    return frozenset(out)


# Words that name a prize's identity. Amounts and filler are dropped and `GC`/`GT` are
# spelled out, so `$4K travel GC` and `LastMinuteTravel.com travel gift certificate` share
# {travel, gift, certificate}. Two DIFFERENT trips from one sponsor share only the sponsor,
# and two gift tags share only {gift, tag} -- under the 3-word floor the join requires.
_ITEM_STOP = {"the", "and", "with", "for", "from", "worth", "plus", "com", "a", "an", "of",
              "to", "in", "at", "on"}


def _item_tokens(item):
    s = (item or "").lower()
    s = re.sub(r"\bgc\b", "gift certificate", s)
    s = re.sub(r"\bgt\b", "gift tag", s)
    s = re.sub(r"\$[\d,.]+k?\b", " ", s)
    return frozenset(w for w in re.findall(r"[a-z]+", s) if len(w) >= 3 and w not in _ITEM_STOP)


# `xN multiplier` is the same notation (census1 n1205, n1216: x7 and x10 close only as the
# bank multiplied); the S43 DraftKings MULTIPLIER is a named WEDGE and is skipped below.
_BANK_X = re.compile(r"\bx\s?(\d+)\s*(?:up|multiplier)\b"
                     r"|\b(double|triple|quadruple|quintuple)s?\s+up\b", re.I)
_BANK_X_WORD = {"double": 2, "triple": 3, "quadruple": 4, "quintuple": 5}


def mark_bank_multipliers(er, season=None, prose=None):
    """Price an `xN up` call: the player's round money is MULTIPLIED by N.

    Recaps write `three Y's to x4 up` / `two R's to double up` with no figure: the letters
    took the player's money so far to N times itself (a reader's note: "`x4 up` reads as
    quadrupling their $700"). Tested on census1 (2026-10-07) against the alternatives:
    5 rounds close only as bank x N, 0 only at $500 a letter, 3 either way; the
    letter-count reading cannot be priced at all.

    The reader's `bank_multiplier` field is preferred; for rounds read before it existed,
    the same reading is taken from the reader's own note. The value is (N - 1) x the
    player's money since their last bankrupt, accepted only when it splits into a
    plausible per-letter wheel value; otherwise the call stays unpriced.
    """
    calls = er.get("calls") or []
    rate = _num(er.get("speed_up_rate"))
    for i, c in enumerate(calls):
        if (c.get("value") is not None or c.get("value_derived") or (c.get("wedge") or "").strip()
                or c.get("outcome") != "hit"):
            continue
        n = _num(c.get("bank_multiplier"))
        if not n:
            m = _BANK_X.search(c.get("note") or "")
            if not m:
                continue
            n = int(m.group(1)) if m.group(1) else _BANK_X_WORD[m.group(2).lower()]
        prior = 0
        for p in calls[:i]:
            if str(p.get("player")) != str(c.get("player")):
                continue
            if p.get("outcome") == "bankrupt":
                prior = 0
                continue
            amt, ok = _call_money(p, rate, season, prose)
            if not ok:
                prior = None
                break
            prior += amt
        cnt = c.get("count") if isinstance(c.get("count"), int) and c.get("count") > 0 else 1
        v = (n - 1) * prior if prior else None
        if v and v % cnt == 0 and 100 <= v // cnt <= 5000 and (v // cnt) % 50 == 0:
            c["_bank_x_value"] = int(v)


def _fits_board(answer, boards):
    """True when `answer` agrees with every revealed cell of the most-revealed printed board.

    Letters and digits only; punctuation and spacing are transcription style. A board of a
    different length (a second puzzle, a crossword) is not evidence either way, so False.
    """
    if not answer or not boards:
        return False
    norm = lambda x: re.sub(r"[^A-Z0-9_]", "", str(x).upper())
    a = norm(answer)
    cands = [norm(b) for b in boards if len(norm(b)) == len(a)]
    if not cands:
        return False
    b = max(cands, key=lambda x: sum(ch != "_" for ch in x))
    return all(bc == "_" or bc == ac for ac, bc in zip(a, b))


def walk_rounds(task, result, structure=None):
    """Yield (task_round, extracted_round, carried_hits) in the task's own order.

    ONE place decides what a torn round's seam carries, because two callers need it
    -- the validator and build_calls -- and a second copy is how they drift apart.

    A ROUND THE TASK FILE HAS NO SLOT FOR IS NEVER DROPPED HERE. It is matched on a
    normalised label if possible, and otherwise handed back as a RECOVERED round, because
    the slicer deciding a round does not exist is not evidence that it does not exist --
    it absorbed 262 real rounds into their neighbours before 2026-10-01.
    """
    by_label = {x["label"]: x for x in task["rounds"]}
    by_norm = {}
    for x in task["rounds"]:
        by_norm.setdefault(_norm_label(x["label"]), x)
    order = [x["label"] for x in task["rounds"]]
    round_no = _round_numbers(task)
    prev_label, prev_hits, prev_er = None, frozenset(), None
    for er in result.get("rounds", []):
        rnd = by_label.get(er.get("label"))
        if not rnd:
            rnd = by_norm.get(_norm_label(er.get("label")))
        if not rnd:
            mark_express_runs(er)
            # NOT a discard. The agent read prose the slicer handed it and found a round in
            # there; that is a finding about the SLICER, and the calls are real either way.
            yield recovered_round(er), er, frozenset()
            continue
        prev_task = None
        if prev_label in order and er.get("label") in order:
            if order.index(er["label"]) == order.index(prev_label) + 1:
                prev_task = by_label.get(prev_label)
        carried = prev_hits if torn_continuation(prev_task, rnd, prev_er) else frozenset()
        # A READER WHO LEFT OUT `type` (20 census1 games, S12 and S22, 2026-10-20): every
        # wheel round of theirs was then no kind of round at all, so nothing banked and
        # their players came out short. The task names the type; only ever FILLS it.
        if not er.get("type") and rnd.get("type"):
            er["type"] = rnd["type"]
            er["type_from_task"] = True
        # Only ever FILLS a missing value, so a task that carries `prose` is unchanged.
        if not (rnd.get("prose") or "").strip():
            _p = round_prose(task.get("episode_id"), rnd.get("label"), structure)
            if _p:
                rnd["prose"] = _p
        # ONE ANSWER FOR EVERY GATE: a reader's answer that differs from answers.csv and
        # fits the printed board replaces it here, so G1, G6 and every report agree. The
        # csv value is kept as `csv_known_answer`. See `_fits_board` and the note in G1.
        _pa = (er.get("prose_answer") or "").strip()
        _ka = (rnd.get("known_answer") or "").strip()
        if (_pa and _ka and _pa.upper().rstrip(".!?") != _ka.upper().rstrip(".!?")
                and "csv_known_answer" not in rnd and _fits_board(_pa, rnd.get("board_states"))):
            rnd["csv_known_answer"] = _ka
            rnd["known_answer"] = _pa
        mark_express_runs(er)
        if (task.get("air_date") or "9999") < "2005-10-03":
            for c in er.get("calls") or []:
                if c.get("flip") == "won":
                    c["_flip_before_cash"] = True
        # CELEBRITY WHEEL (`corpus: celebrity`) prices by its own rules, confirmed by the
        # recaps and by every wave-1 reader (celebrity1/BRIEF.md): a letter on a Million
        # Dollar Wedge landing pays $0 unless the reader transcribed a value (a SECOND wedge
        # while holding one pays $1,000 a letter, and the reader records that), and the
        # solver's printed figure carries the round's solve bonus (see `_g7`).
        er["_celebrity"] = task.get("corpus") == "celebrity"
        if er["_celebrity"]:
            for c in er.get("calls") or []:
                if ((c.get("wedge") or "").strip().upper() in ("MDW", "MILLION DOLLAR WEDGE")
                        and c.get("value") is None and c.get("outcome") == "hit"):
                    c["_celeb_mdw_zero"] = True
        er["_week_worths"] = same_week_worths(
            task.get("episode_id"),
            [pz.get("item") for pz in er.get("prizes") or []
             if isinstance(pz, dict) and not _num(pz.get("figure"))])
        mark_bank_multipliers(er, _num(task.get("season")), rnd.get("prose"))
        for c in er.get("calls") or []:
            if rnd["label"] in round_no:
                c["_round_no"] = round_no[rnd["label"]]
        yield rnd, er, carried
        prev_label, prev_er = er.get("label"), er
        prev_hits = frozenset(
            str(c["letter"]).upper() for c in (er.get("calls") or [])
            if c.get("outcome") in HIT_LIKE and c.get("letter"))


def validate_round(rnd, extracted, carried_hits=frozenset()):
    notes = []
    calls = extracted.get("calls") or []

    for c in calls:
        if c.get("outcome") not in OUTCOMES:
            notes.append("bad outcome " + repr(c.get("outcome")))
        inf = c.get("inferred")
        if inf is not None:
            if not isinstance(inf, list):
                notes.append("inferred must be a LIST, got " + repr(inf))
            elif any(x not in INFERRED_KINDS for x in inf):
                notes.append("unknown inferred kind " + repr(inf))
        L = c.get("letter")
        if L is not None and not re.fullmatch(r"[A-Z]", str(L)):
            notes.append("bad letter " + repr(L))
        # A HIT WITH `count: 0` ASSERTS THE LETTER IS NOT IN THE PUZZLE, and readers wrote it to
        # mean "unknown" in gridless crossword rounds (10 calls, 3 rounds in census1,
        # 2026-10-04), where the prose names a letter but not its cells. The money path prices
        # it as one occurrence, so the damage is to anything SUMMING counts. Reported, never
        # rewritten: the value is the reader's, and the spec's unknown is `null`.
        if c.get("outcome") in ("hit", "buy_vowel_hit") and c.get("count") == 0:
            notes.append("hit with count 0 (unknown is null) on %s" % L)

    g1 = None
    # G1 COMPARES THE BOARD AGAINST `calls`, SO IT CANNOT RUN ON A BONUS OR TOSS-UP ROUND —
    # THOSE ROUNDS HAVE NO `calls` BY DESIGN (added 2026-10-01).
    #
    # The spec puts a bonus round's letters in `picks` and a toss-up's in `buzzes`, with
    # `calls: []`. G1 therefore sees a fully-revealed board and no call to explain any of it,
    # and reports every letter as a DROPPED CALL. Measured on the s34run extraction: **343 of
    # 346 G1 failures were this artifact** — 253 bonus rounds and 90 toss-ups — against 3
    # genuine wheel failures. The run looked catastrophic while the data was fine.
    #
    # The bonus case is the clearest proof that `calls` is simply the wrong source: the first
    # such failure reports the board revealing `E L N R T`, which is RSTLNE — the letters the
    # bonus round GIVES AWAY before the contestant picks anything.
    #
    # This is a gate that was correct until the spec started asking for these round types, and
    # then silently became a false-failure generator for them. Reported n/a rather than
    # rewritten to read `picks`: checking a bonus board properly means modelling the free
    # RSTLNE plus the picks plus the wild-card extra consonant, which is its own gate and its
    # own decision. n/a converts 343 false failures into an honest gap.
    if (rnd.get("type") in ("bonus", "toss_up")) and not calls:
        return None, _g2(rnd, calls, notes, extracted), notes
    # A CROSSWORD is a GRID of interlocking words, not a single answer string, so
    # `known_answers` has nowhere to put it and 266 of the 673 crossword rounds print
    # no grid either -- leaving them with neither an answer nor a board, and so
    # ungateable. `crossword_words` is the round's word SET, which the agent records
    # when the prose names it. It supports MEMBERSHIP only: the words share cells, so
    # a letter's occurrence count across the set is NOT its count on the board, and
    # equality against a board does not hold either.
    # ONLY when there is no grid. A printed grid is the stronger evidence -- it pins
    # every revealed cell, where a word set can only test membership -- so letting the
    # word set win would DOWNGRADE every crossword round that has a board. Two agents
    # recorded `crossword_words` on rounds that also had a grid (reasonably: the grid
    # showed the unnamed words in full), and under the first version of this check
    # those rounds quietly lost their coverage check.
    # The task round can carry a word set too, supplied from the Compendium under
    # `--compendium`. The AGENT's set wins when it recorded one -- it read the round's own
    # prose -- and the supplied set is the fallback for the 314 gridless crosswords where
    # the prose names no words at all and nothing could gate the round before.
    words = extracted.get("crossword_words") or rnd.get("crossword_words")
    if (words and not (rnd.get("known_answer") or rnd.get("carried_answer"))
            and not (rnd.get("board_states") or [])):
        A = set()
        for w in words:
            A |= letters(w)
        claimed = {str(c["letter"]).upper() for c in calls
                   if c.get("outcome") in HIT_LIKE and c.get("letter")}
        missed = {str(c["letter"]).upper() for c in calls
                  if c.get("outcome") == "miss" and c.get("letter")}
        stray_hit, stray_miss = claimed - A, missed & A
        g1 = not stray_hit and not stray_miss
        if stray_hit:
            notes.append("G1 (crossword word set) hit(s) %s in no word of %s"
                         % (sorted(stray_hit), words))
        if stray_miss:
            notes.append("G1 (crossword word set) miss(es) %s DO occur in %s"
                         % (sorted(stray_miss), words))
        return g1, _g2(rnd, calls, notes, extracted), notes

    # `prose_answer` is the agent's LAST resort and the validator's too: a round whose
    # known_answer is null but whose recap states the puzzle in the prose. Recording it
    # is what lets G1 run against an answer instead of falling back to the strictly
    # weaker board-only comparison, which cannot tell a dropped call from a board the
    # recapper mistyped.
    answer = (rnd.get("known_answer") or rnd.get("carried_answer")
              or extracted.get("prose_answer"))
    # WHEN BOTH SOURCES NAME AN ANSWER AND THEY DIFFER, SAY SO. `known_answer` wins the
    # `or` above, so a WRONG value in `answers.csv` silently overrides the reader's
    # correction and then fails a CORRECT extraction -- the failure looks like an
    # extraction defect and is not one. Measured 2026-10-03: 6 of 48,081 answers are a
    # solve the prose marks as WRONG, every one produced by `prose_matched_board`, which
    # cannot tell a wrong solve from the real one when both fit the board. ep39665's page
    # says it outright: "Jean is incorrect w/ MUSEUMS AND BALLPARKS; even though this
    # answer fits" -- the real answer is MUSEUMS AND GALLERIES, same cell count.
    #
    # This changes NO verdict. It only converts a mysterious G1/G6 failure into a
    # diagnosed one, and a disagreement between two sources convicts neither.
    if rnd.get("csv_known_answer"):
        notes.append("ANSWER CONFLICT resolved: answers.csv says %r, the reader read %r, and "
                     "the reader's fits the printed board, so it is used"
                     % (rnd.get("csv_known_answer"), rnd.get("known_answer")))
    # A `carried_answer` gets the same treatment: the splitter carries one forward from the
    # previous record, and in ep45186 it carried DERMATOLOGIST into a Jackpot Round whose own
    # puzzle the reader read as TUNA & ICE CREAM SANDWICH (census1 n2215, 2026-10-14).
    _theirs = (rnd.get("known_answer") or rnd.get("carried_answer") or "").strip().upper()
    _reader = (extracted.get("prose_answer") or "").strip().upper()
    if _theirs and _reader and _theirs.rstrip(".!?") != _reader.rstrip(".!?"):
        # THE PRINTED BOARD DECIDES between the two, not a preference for either source:
        # the reader's answer is used only when it fits the most-revealed printed board and
        # the csv's does not. 26 census1 rounds conflict (2026-10-07), and many are plain
        # csv typos the recap itself made -- `PUNCH ON THE DRAW` for QUICK, `BOTHERED BE`,
        # `RESTARANT`, a ledger fragment `C&I:S(DUD)`, a truncation.
        #
        # THE READER'S ANSWER IS THE DATA; the csv is a pattern matcher's guess over the
        # same prose (THE NUMBERS ARE THE LLM'S, CLAUDE.md). So the reader's wins whenever
        # the printed board -- the independent check -- admits it. Requiring that the csv's
        # NOT fit resolved none of them: the differing cell is usually still blank (`BOTHERED
        # _E` fits BE and ME alike), so the board cannot choose and the source must.
        if _fits_board(_reader, rnd.get("board_states")):
            answer = extracted.get("prose_answer")
            notes.append("ANSWER CONFLICT resolved: answers.csv says %r, the reader read %r, "
                         "and the reader's fits the printed board, so it is used"
                         % (rnd.get("known_answer"), extracted.get("prose_answer")))
        else:
            notes.append("ANSWER CONFLICT: answers.csv says %r, the reader read %r. The csv "
                         "value is the one used above, so if it is the wrong solve every "
                         "letter gate below is failing a correct extraction."
                         % (rnd.get("known_answer"), extracted.get("prose_answer")))
    boards = rnd.get("board_states") or []
    # A `second_puzzle` (an unheaded PUZZLER played inside this round -- see
    # EXTRACTION_SPEC.md) has ITS OWN board, printed among this round's boards. Those
    # cells belong to a DIFFERENT answer, so leaving them in makes the round answerable
    # for letters it never called.
    #
    # CAUGHT BY A SHARD BEFORE IT COULD BITE, and it is a bug the `second_puzzle` field
    # itself introduced: with an answer, `pick_board` already filters by letter count and
    # the puzzler's board loses. But the NO-ANSWER crossword branch below takes the
    # most-revealed board of ALL of them, so a puzzler board that happens to be more
    # revealed would be compared against the round's calls -- one shard's example lights
    # an I and a W that its round legitimately never called. Measured at the time of
    # writing: 2 rounds carry a `second_puzzle` and BOTH have an answer, so this was
    # latent rather than live -- but ~10 more episodes are known to hold one, and a
    # crossword round IS the no-answer case.
    sp = (extracted.get("second_puzzle") or {}) if extracted else {}
    sp_board = (sp.get("board") or "").strip()
    if sp_board:
        kept = [b for b in boards if (b or "").strip() != sp_board]
        if len(kept) != len(boards):
            notes.append("G1 note: excluded the second_puzzle's own board from this "
                         "round's board set (it belongs to a different answer)")
            boards = kept
    # A round can hold SEVERAL puzzles, so boards[-1] is not necessarily the board for
    # THIS answer -- it may be a later puzzle entirely, or a gag re-display. Pick the
    # board whose letter count matches the answer, most-revealed first; if none
    # matches, there is nothing to check against and G1 does not apply. Comparing
    # against a mismatched board produced false failures that looked like extraction
    # errors.
    board = pick_board(answer, boards)
    if not answer and boards:
        # NO ANSWER STRING, but a board. This is the Crossword case: the puzzle is a
        # GRID of interlocking words, so there is no single answer to check
        # membership against -- which is why those rounds were being abandoned.
        # They do not need one. Every letter revealed on the final board is exactly a
        # letter that was called and hit, since a wheel round reveals nothing for
        # free. So compare the claimed hits DIRECTLY to the board.
        # NOT boards[-1]. A round's last board is not always a reveal state: episode
        # 50522's Speed-Up ends with `____-L__E_ D_________S`, the RED LETTER display
        # for a bonus, which HIDES cells the real final board shows. Taking the
        # most-revealed board instead is the same rule pick_board already uses when
        # an answer is available, and a display that hides cells can never win it.
        # (A monotonicity test was tried as a general detector and abandoned: it flags
        # 444 puzzles, mostly Triple Toss-Ups and Fortune Frenzies whose SEVERAL
        # DIFFERENT puzzles share a letter count, so it does not separate the classes.)
        revealed = letters(min(boards, key=lambda b: b.count("_")))
        claimed = {str(c["letter"]).upper() for c in calls
                   if c.get("outcome") in HIT_LIKE and c.get("letter")} | carried_hits
        missed = {str(c["letter"]).upper() for c in calls
                  if c.get("outcome") == "miss" and c.get("letter")}
        # The two directions mean different things here too, exactly as in the answer
        # branch: a letter REVEALED that no call explains is a dropped call, while a
        # hit the board does not show is usually a call made AFTER the snapshot the
        # recap printed. Treating the second as a failure convicted a correct round.
        unexplained = revealed - claimed
        after_snapshot = claimed - revealed
        g1 = not unexplained and not (missed & revealed)
        if unexplained or (missed & revealed):
            notes.append("G1 (no answer, board-only) board reveals %s that no call "
                         "explains%s" % (sorted(unexplained),
                                         "; misses on board: %s" % sorted(missed & revealed)
                                         if (missed & revealed) else ""))
        elif after_snapshot:
            notes.append("G1 note: hits %s not on the board snapshot (likely called "
                         "after it)" % sorted(after_snapshot))
            notes.append("G1 note: no answer to check against -- board-only is the "
                         "WEAKEST form of this gate. If the recap states the puzzle "
                         "in prose, the extraction should carry it as `prose_answer`.")
        return g1, _g2(rnd, calls, notes, extracted), notes
    if not boards:
        notes.append("G1 n/a: the recap prints no board for this round, so there is "
                     "nothing to reproduce")
    if answer and boards and board is None:
        # Every printed board has a different cell count from the answer -- a cell the
        # recapper added or dropped, or a board from another puzzle. G1 has nothing to
        # compare against, and used to skip SILENTLY: 8 census1 n18 money rounds read as
        # "no reason" in round-coverage (2026-10-12).
        notes.append("G1 n/a: no printed board has the answer's %d cells (boards have %s), "
                     "so the board is mistyped or belongs to another puzzle"
                     % (board_len(answer), sorted({board_len(b) for b in boards})))
    if answer and board is not None:
        A = letters(answer)
        revealed = letters(board)
        claimed = {str(c["letter"]).upper() for c in calls
                   if c.get("outcome") in HIT_LIKE and c.get("letter")} | carried_hits
        if any(c.get("outcome") == "gap" for c in calls):
            # A gap hides calls, so the board legitimately shows letters we do not
            # have. Require only that what we DO have is a subset, not an equality.
            g1 = (claimed & A) <= revealed
            if not g1:
                notes.append("G1 (gapped) hits %s not within revealed %s"
                             % (sorted(claimed & A), sorted(revealed)))
            return g1, _g2(rnd, calls, notes, extracted), notes
        # The two directions mean DIFFERENT things and must not be conflated:
        #   revealed - claimed  => a letter got revealed that NO call explains.
        #                          That is a dropped call. A real defect.
        #   claimed - revealed  => we have a hit the board does not show. Usually
        #                          legitimate: the recap's board is a SNAPSHOT and a
        #                          final call can come after it, which is exactly what
        #                          happened in the one speed-up flagged this way.
        missing = revealed - (claimed & A)
        extra = (claimed & A) - revealed
        g1 = not missing
        if missing:
            # Before charging this to the extraction, ask whether the BOARD is
            # believable at all. A board that contradicts itself cannot convict
            # anyone, and the two defects want opposite responses: a dropped call is
            # fixed by re-reading the prose, a mistyped board is fixed nowhere and
            # must simply not be counted against the round.
            why = board_inconsistent(answer, board)
            if why:
                g1 = None
                notes.append("G1 n/a SOURCE BOARD INCONSISTENT (%s); "
                             "unexplained %s is not evidence of a dropped call"
                             % (why, sorted(missing)))
            else:
                notes.append("G1 DROPPED CALL: board reveals %s that no call explains"
                             % sorted(missing))
        elif extra:
            notes.append("G1 note: hits %s not on the board snapshot (likely called "
                         "after it)" % sorted(extra))

    # G6: a hit's `count` is the letter's true occurrence count in the answer, which
    # is DETERMINISTIC. A mismatch therefore does not mean a miscount -- it means the
    # ANSWER attached to this round is probably wrong. Measured at 99% agreement.
    #
    # FOUR CAUSES NOW, not the one this comment used to claim. It said "every single
    # disagreement traced to one round carrying a duplicate-label answer", and census1
    # found three more upstream shapes on 2026-10-03:
    #   * a DUPLICATE-LABEL answer (GOOD MORNING AMERICA on a FILL IN THE BLANK puzzle);
    #   * a WRONG SOLVE recorded as the answer -- `prose_matched_board` cannot tell one
    #     from the real answer when both fit the board. 6 of 48,081 (ep39665's
    #     `MUSEUMS AND BALLPARKS` against the real `MUSEUMS AND GALLERIES`);
    #   * a TRUNCATED answer (`BATHTUB, GIN` for `BATHTUB, GIN & FLAPPERS`);
    #   * a genuine RECAPPER MISCOUNT, where the answer is confirmed by the board AND the
    #     money and the prose's count word is simply wrong. Two shards found four.
    # The first three are OURS and the fourth is the source's, so a G6 failure is a
    # worklist item rather than a verdict on the extraction. The `ANSWER CONFLICT` note
    # above distinguishes the middle two when a reader supplied a different answer.
    #
    # A `repeat` is NOT count-checked -- the loop below skips every outcome outside
    # HIT_LIKE -- which is deliberate: a repeat of a DUD is a real event (three found in
    # ten episodes) and its letter is legitimately absent from the answer.
    if answer:
        A_up = answer.upper()
        for c in calls:
            if c.get("outcome") not in HIT_LIKE:
                continue
            L, n = c.get("letter"), c.get("count")
            if not L or not isinstance(n, int) or n <= 0:
                continue
            true_n = A_up.count(str(L).upper())
            if n != true_n:
                notes.append("G6 %s recorded x%d but the answer holds %d"
                             % (L, n, true_n))

    g5 = rotation_ok(calls)
    if g5 is False:
        notes.append("G5 player rotation is not a consistent cycle")
    return g1, _g2(rnd, calls, notes, extracted), notes


# Money a call is worth, by `value_form`. The forms mean different things and this is
# the ONLY place the difference is applied inside the validator.
def _num(v):
    """A figure as an int, or None if it is not one.

    Agents overwhelmingly write `value` as a number, but not always -- a stray "$1,600"
    crashed the whole validator on the first batch it met. Coercing here keeps one
    malformed call from taking down a run that costs hours.
    """
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, (int, float)):
        return int(v)
    try:
        return int(round(float(str(v).replace("$", "").replace(",", "").strip())))
    except (TypeError, ValueError):
        return None


# WEDGE NAME NORMALISATION -- one function, because the recaps name the SAME wedge many
# ways and an exact-match table silently misses most of them.
#
# The spec tells agents to record `wedge` VERBATIM and uppercased, which is right for
# fidelity and fatal for joining: 4,368 of the 5,382 gift-tag mentions are SPONSOR-NAMED
# (`Maui Jim gift tag`, `Seventh Generation gift tag`, `bnbfinder`), so a table keyed on the
# literal "GIFT TAG" matched at most a fifth of them and the settled $1,000 value was
# quietly not being applied to the majority. An extraction agent caught this.
#
# Lifted from `audit_wedge_cash.wedge_of`, which already did exactly this bucketing for the
# derivation side, so the two cannot drift apart -- that script now delegates here.
def normalize_wedge(wedge):
    """A canonical wedge key, or None when the string names no wedge we know."""
    w = (wedge or "").strip().upper()
    if not w:
        return None
    if "MDW" in w or "MILLION" in w:
        return "MDW"
    if w in ("WC", "WILD CARD") or "WILD" in w:
        return "WC"
    if w in ("TD", "TOP DOLLAR") or "TOP DOLLAR" in w:
        return "TOP DOLLAR"
    if "EXPRESS" in w:
        return "EXPRESS"
    if "JACKPOT" in w:
        return "JACKPOT"
    # THE `$10K` TOKEN IS THREE DIFFERENT THINGS and only one is a priceable wedge. Separating
    # them dissolves the apparent era violations six shards filed:
    #
    #   `$10K` bare          the CLASSIC WEDGE, 1994-2008 (S11-S26), $10,000 FLAT for the call
    #                        regardless of count. Two independent closes: S16 "two L's for $10K
    #                        wedge" pays $10,000 for the CALL, and S23 "a $10K H pair" closes to
    #                        the dollar on $10,000 flat at count 2.
    #   `$10K <PLACE>`       a THEMED-WEEK PRIZE PLATE -- `$10K TEXAS`, `$10K PENSACOLA`,
    #                        `$10K SLOTS` -- worth $10,000 PLUS the space it sits on, which
    #                        varies by position. Refused, as Free Spin is.
    #   `$10K <letter> pair` NOT A WEDGE but RULE 1's count-word TOTAL form. A shard found the
    #                        discriminator in the recapper's own notation: a real landing is
    #                        written `on $10K` or `$10K's right side`, a figure as `$10K T
    #                        pairing`. That is what explains the S28 sighting, nine seasons
    #                        after the wedge was retired.
    if w in ("$10K", "10K", "$10,000", "$10K WEDGE", "10K WEDGE"):
        return "10K"
    if w.startswith("$10K") or w.startswith("10K"):
        return "10K PLATE"

    # THE RECAPPER HAS FIVE NAMES FOR THIS ONE WEDGE: `gift tag`, `GT`, `gift card`, `GC`,
    # and bare `gift`. Only the first three forms were matched, so a tag written `GC` or
    # `Margaritaville gift card` fell through to the PRIZE fallback and priced at $500 a
    # letter instead of $1,000 + $500n -- understating it by exactly $1,000, and doing so in
    # the very rounds whose arithmetic tests the value. Found by an extraction shard on
    # ep101101, whose round closes only with the tag priced: $800 + $1,500 + $1,000 SL bonus
    # + $1,000 tag = the stated $4,300.
    #
    # `GIFT CARD` is required rather than any `CARD`, because `GAS CARD` is an ordinary prize
    # and a shopping SPREE is a certificate of varying worth -- neither is this wedge.
    if ("GIFT TAG" in w or "GIFT CARD" in w or w in ("GT", "GC")
            or w.endswith(" TAG") or w.endswith(" GT") or w == "TAG"):
        return "GIFT TAG"
    if "MYSTERY" in w or w == "MW":
        return "MYSTERY"
    if "FREE PLAY" in w or w == "FP":
        return "FREE PLAY"
    if w in ("FS", "FREE SPIN") or "FREE SPIN" in w:
        return "FREE SPIN"
    if "SURPRISE" in w:
        return "SURPRISE"
    if "DOUBLE PLAY" in w or w == "DP":
        return "DOUBLE PLAY"
    if "MULTIPLIER" in w:
        return "MULTIPLIER"
    # Three cash wedges that fell through to "prize" and were priced at $500 a letter.
    # Each priced both ways over census1 (2026-10-07, `check.py wedge-residuals`):
    # EC / EXPEDITION CRUISE close only at $1,000 in 13 rounds and only at $500 in 0 (the
    # published rule: National Geographic Expeditions wedges on purple $500 spaces, "calling
    # a consonant earns $1,000 per consonant", S41); DJ only at $1,000 in 4, only at $500
    # in 0; HOME only at $0 in 6, only at $500 in 0. EXACT names only: a bare substring
    # would catch prize names that merely contain the word.
    if w in ("EC", "EXPEDITION CRUISE", "EXPEDITION CRUISE WEDGE", "CRUISE (EC)"):
        return "EXPEDITION CRUISE"
    if w == "DJ":
        return "DJ"
    if w == "HOME":
        return "HOME"
    return None            # a prize name, a locator, or a wedge we do not price


# ---------------------------------------------------------------------------
# WEDGE CASH JOIN -- supplying from the RULES what the recap does not write.
#
# A wedge letter carries `value: null` because the contestant was not spinning, so there
# is no figure to transcribe (RULE 2). That is correct extraction, but nothing downstream
# then supplied the value, and `round_money` voids the WHOLE round on one unpriceable
# call -- so a single Free Spin letter threw away the money for every player in the round.
# Measured over 642 trial rounds: 337 priced (52.5%), 179 blocked by exactly this.
#
# EVERY value here is SOURCED from RULES.md, never derived in this file, and only the
# SETTLED subset is listed. The wedges deliberately LEFT OUT stay unpriceable, so their
# rounds remain honestly n/a rather than silently wrong:
#   * FREE PLAY -- the published $500 CONFLICTS with our own rounds, one of which closes
#     only at $0. 14 rounds. Excluded until settled.
#   * EXPRESS -- $1,000/consonant is lookup-only with a single corroborating case. 9 rounds.
#   * WC landing, 1/2 CAR, MDW-as-cash -- thin (2 to 7 cells, mostly S43 notation only).
#   * SURPRISE -- 14 rounds, never investigated.
#   * DOUBLE PLAY -- PRICED since 2026-10-14 (landing $0, a spent token doubles the spin); was:
#     preceding spin value is not in scope here. S13 only in any case.
#
# `since` is the first season the evidence covers, and it MATTERS: the Mystery Wedge paid
# $500 at S20, so applying $1,000 corpus-wide would invent money in the early seasons.
# A wedge whose value is a mechanical consequence rather than a measurement (a TOKEN pays
# nothing) needs no era gate.
_WEDGE_CASH = {
    # token, not cash -- pays nothing in any era. 34 rounds, the single biggest blocker.
    "FREE SPIN":     (0,    "flat",       None),
    # DOUBLE PLAY is a TOKEN too: a letter called on the landing pays $0 and the token is
    # spent later to double a spin (`token_used`, priced in `_call_money`). census1 n24
    # readers closed it exactly in 5 S13 rounds against printed figures (2026-10-14).
    "DOUBLE PLAY":   (0,    "flat",       None),
    # face value, taken when the contestant DECLINES the flip. A flip that WON states
    # $10,000 outright (so the call carries a value and never reaches here) and a flip
    # that LOST is `outcome: bankrupt` (already 0). So an unpriced MW hit is a decline.
    # $500 PER LETTER BEFORE S22, $1,000 FROM S22 -- and the boundary is STATED IN THE CORPUS,
    # by the recapper, in the S22 premiere: ep62665, aired 2004-09-06, "a second gift tag was
    # added on the pink $300 next to the red $900 and the Mystery Wedges INCREASED FROM $500 TO
    # $1,000". One sentence settles the value on both sides and the season it changed.
    #
    # This resolves three separate things that were each recorded as open. The gate was 23, off
    # by one season. `before` was ABSENT, so a pre-boundary Mystery letter returned
    # (None, False) and blocked its whole round. And RULES.md's "$500 at S20 stays UNEXPLAINED"
    # was never an anomaly at all -- it is simply the pre-S22 value, which nothing had looked
    # for because the row treated the modern figure as the only one.
    "MYSTERY":       (1000, "per_letter", 22, 500),
    # $500 PER LETTER FROM S24, AND $0 BEFORE IT -- published, and the corpus agrees on every
    # observation. The wedge arrived 16 Sep 1996 (S14) with a different rule: a contestant who
    # landed on it and called a letter "received NOTHING for the called letter, not even if
    # they solved and won the Jackpot". The $500-a-consonant rule starts at **S24**.
    #
    # Two things were wrong here. The boundary said 23, off by one season; and `before` was
    # ABSENT, so every pre-boundary Jackpot letter returned (None, False) and BLOCKED its whole
    # round instead of pricing at the $0 the rule gives. Three extraction shards independently
    # measured exactly $0 at S15, S16 and S22, each with a round closing to the dollar, and
    # filed it as a contradiction of this row -- they were reading a row whose era gate hid
    # behind a single number.
    #
    # The wedge is DEFUNCT after S30 (replaced by Express in S31; last win 10 Jun 2013), so a
    # round tagged JACKPOT at S31+ is an extraction error rather than a payment.
    "JACKPOT":       (500,  "per_letter", 24, 0),
    # The LANDING pays $500 per letter (spending the card later pays the space you are
    # then standing on, which is a different thing and is priced from the call's own
    # value). Was thin at 7 S43-notation cells; `math/check.py wedge-cash` now derives exactly
    # $500 independently at S33, S36 and S42, so three seasons of arithmetic agree with
    # the notation. 23 rounds -- the largest single remaining blocker.
    # EXPRESS: $1,000 per consonant for the whole run, the LANDING call included. Published
    # rule, three agents' arithmetic, and CONFIRMED BY THE USER (2026-09-27) -- it was held
    # out only because our own rounds corroborated it once. A CURRENT mechanic appearing in
    # 100% of S41-S43 episodes, so this is the most valuable row in the table.
    # NB a MISS while aboard the Express is a BANKRUPT, not a lost turn -- see below.
    "EXPRESS":       (1000, "per_letter", None),
    # $500/letter on the LANDING from S33, and $0 BEFORE it -- the early Wild Card is a
    # different mechanic, a token collected rather than a cash space. `reports/wedge_cash`
    # derives exactly $0 at S25, S28 (twice) and S29, four observations with no exception,
    # against $500 at S33 onward. The fourth element is that earlier-era value.
    # THE BOUNDARY IS S30, NOT S33 -- published. The Wild Card "moved to the green $500 next to
    # top dollar in Season 30, at which point it ALSO began offering $500 per consonant"; before
    # that it sat on the green $700 and then the pink $900 and paid nothing per letter.
    #
    # The old 33 was set where our SAMPLE's $500 observations began rather than where the rule
    # changed, which is the error this table is most prone to: the comment below even says
    # "against $500 at S33 onward", describing the data and not the mechanic. Two shards then
    # found $500 a letter at S30 and S32 and filed it against this row, while four other
    # observations of $0 at S25-S29 stayed consistent either way.
    "WC":            (500,  "per_letter", 30, 0),
    # GIFT TAG: $1,000 of tag worth + `count` x a $500 space, FROM S30. Joined 2026-10-02.
    #
    # THE MECHANIC IS PUBLISHED AND IT SETTLES BOTH THE VALUE AND THE ERA. The tag is always
    # worth $1,000 -- unlike the prize wedge, whose value fluctuates -- and **it began awarding
    # $500 PER LETTER in September 2012**, which is the start of S30. So the shape was never a
    # guess; it is the plate-on-a-space grammar, with a boundary we had not looked for.
    #
    # The corpus agrees on every discriminating observation at S30+: count 2 gives $2,000
    # twelve times and count 3 gives $2,500 ten times, which is $1,000 + $500n exactly.
    #
    # PRE-S30 IS DELIBERATELY NOT PRICED, and that is the published rule rather than a gap in
    # our evidence: before 2012 there is no per-letter cash at all, and the $1,000 is a
    # CERTIFICATE. Whether a certificate folds into the round's stated figure is the separate,
    # still-open prize-folding question, and the pre-S30 residuals split exactly as that
    # predicts -- $0 three times and $1,000 three times. Pricing them would be answering the
    # folding question by assertion, so `since=30` with no earlier value leaves them n/a.
    #
    # The 18-of-51 that the shape does not explain were read before joining, as TODO.md
    # required. They are not counter-examples to the value: the three $3,500-over-three cases
    # and the $7,000 and $5,000 residuals are rounds with a SECOND unpriced call -- a trip or
    # prize wedge alongside the tag -- so the residual is two payments pooled, which is the
    # contamination this table's own guards are for. None of them is a count-2 or count-3
    # round at S30+ that contradicts $1,000 + $500n.
    "GIFT TAG":       ((1000, 500), "plate", 30),
    # The note that USED to sit here, kept because its reasoning is the reason the value took
    # so long: GIFT TAG was DELIBERATELY ABSENT. It was joined as flat $1,000 on two S19/S23 rounds,
    # both single-occurrence -- which cannot tell flat from per-letter at all. Five agents
    # then filed contradictions, and adjudicating them leaves the value unsettled:
    #   * four independent MULTI-occurrence cases give exactly $1,000/letter
    #     ($2,000 over 2, $2,000 over 2, $3,000 over 3, $3,000 over 3)
    #   * one gives $833/letter, which is not a wheel space, so that gap is contaminated
    #   * one filed as "$3,000 over a single letter" has TWO unpriced calls in the round
    #     (a trip wedge AND the tag), so it does not discriminate -- checking it is what
    #     stopped me flipping the conclusion the wrong way
    # A/B over every round containing a tag: flat passes 52%, per-letter 57%, and BOTH fail
    # about 45%. Neither reading explains most rounds, so joining either is asserting a value
    # the evidence does not support. Those rounds now stay n/a -- coverage lost, correctness
    # kept, which is the trade this table exists to make.
    #
    # THAT A/B TESTED TWO MODELS AND THE ANSWER IS A THIRD (measured 2026-10-01). "Flat or
    # per-letter" was never the question; "what does the tag pay" was, and the plate-on-a-space
    # shape RULES.md already documents for the 1/2-car plate and the named `$10K` -- a fixed
    # WORTH plus the space beneath it, times the count -- was never scored. Over all runs:
    #
    #     WORTH $1,000 + count x $500   explains 33 of 51      <- eleven at EACH of counts 1,2,3
    #     PER LETTER $1,000             explains 17 of 51
    #     FLAT $2,500                   explains 13 of 51
    #
    # That is why "both fail about 45%": both of the models tested were wrong. `check.py
    # wedge-cash` now scores all three and prints the verdict in its default output.
    #
    # STILL DELIBERATELY ABSENT, and that is a decision rather than an oversight. Joining it
    # needs a value SHAPE this table cannot express -- every row here is (amount, mode, season)
    # and there is no `worth + count x space` mode -- and it would change gate behaviour on
    # every tag round in the corpus, roughly 5,382 mentions. The 18 of 51 it still does not
    # explain also need reading first: three observations of $3,500 over three letters fit a
    # $2,000 tag worth rather than $1,000, so the WORTH may itself vary, and fitting a second
    # free parameter from 51 residuals is how an overfit becomes a rule.
    # The MILLION DOLLAR WEDGE awards the million-dollar TOKEN, not cash, so it pays
    # nothing per letter -- a mechanical consequence, not just a measurement, and
    # `math/check.py wedge-cash` derives exactly $0 at S30, S34 and S35. (Listed as safe in the
    # first pass and then left out of this table by oversight; 10 rounds.)
    "MDW":           (0,    "flat",       None),
    # SURPRISE awards a PRIZE revealed at the solve, not per-letter cash -- "IDed HOCKEY
    # STAR WAYNE GRETZKY for $2,150, the pool table, and the SURPRISE of a luxury trip
    # worth $6,338". So $0 per letter. It is an S10-S15 mechanic: 721 of its 770 mentions
    # fall in those six seasons and nearly every later one is the WORD in a puzzle answer
    # ("SURPRISE MARRIAGE PROPOSAL"), so a modern round tagged SURPRISE is an extraction
    # error rather than a wedge. NB the prize's WORTH may still fold into the round figure,
    # which is the open prize-folding question and not settled here.
    "SURPRISE":      (0,    "flat",       None),
    # $10,000 FLAT for the call, not per letter -- see the three readings in
    # `normalize_wedge`.
    "10K":           (10000, "flat",      None),
    "EXPEDITION CRUISE": (1000, "per_letter", None),
    "DJ":            (1000, "per_letter", None),
    "HOME":          (0,    "flat",       None),
}


# THE MYSTERY WEDGE FLIP. The face value applies only when the contestant DECLINES it.
# A FLIP pays $10,000 or BANKRUPT instead, and `math/check.py wedge-cash` derives exactly
# $10,000 for an S40 round -- so 1 of its 6 derived cases is a flip, and pricing every MW
# landing at the $1,000 face would be wrong about one in six.
#
# The recap says which, in the round's own words: `goes for it`, `flips`, `FLIPS` (893
# mentions) against `DECLINES`, `WISELY DECLINES` (317). The flip's OUTCOME is written too
# (`flips...$$$` won, `FLIPS...bad news` busted), but attributing a $10,000 win to the
# right call is more than should be inferred here -- so a round whose prose FLIPS simply
# refuses the face value and stays n/a. That costs coverage on flip rounds and never
# invents money, which is the right way round.
# "RISKS $N" IS THE RECAPPER'S COMMONEST WAY OF SAYING A MYSTERY WEDGE WAS FLIPPED, and this
# pattern used to miss it entirely (added 2026-10-01). Measured over the 2,889 rounds mentioning
# an MW: the detector fired on 845 and was SILENT on 611 more that use `risk(s|ed|ing)` — so it
# missed about 42% of the flips it exists to find.
#
# The construction states the outcome after an ellipsis, which is why it reads as a flip and not
# a hedge: `one M on MW near $650 and risks $3,400...ZERO` (busted), `...and risks $750...$$$`
# (won), `...and risks $3,150...sorry` (busted).
#
# THE CONSEQUENCE OF MISSING IT WAS A WRONG NUMBER, NOT A GAP. `mw_flip_possible` is consulted
# only to REFUSE pricing, so a missed flip meant the $1,000 face was applied to a call that paid
# nothing, and G7 then failed a round that reconciles to the dollar — four of seven MW landings
# in one shard, each off by exactly $1,000. Over-firing merely refuses to price, which is the
# safe direction, and that is why a ledger line like `BANKRUPT TRASH (excl. MW risk)` catching
# here costs nothing.
_MW_FLIP = re.compile(r"goes? for it|went for it|\bflips?\b|gambl|\brisk(?:s|ed|ing)?\b", re.I)
# A DECLINE in the same round means two MW landings, so the round-level flip signal cannot
# be attributed to a particular call and the face/flip choice is refused.
_MW_DECLINE = re.compile(r"\bdeclines?\b|\bdeclined\b", re.I)


def mw_flip_possible(prose):
    """True if this round's prose says a Mystery Wedge was FLIPPED rather than taken."""
    return bool(_MW_FLIP.search(prose or ""))


def wedge_cash(wedge, count, season=None, prose=None, letter=None, flip=None):
    """(amount, True) if the rules price this wedge letter, else (None, False)."""
    key = normalize_wedge(wedge)
    # FREE PLAY is priced by LETTER KIND, which is why it looked unresolvable. This file
    # recorded it as "UNSETTLED, LEANING $0 -- do not apply $500" on a split that was really
    # a VOWEL/CONSONANT split, not an era one: deriving it where Free Play is the only unknown
    # gives $500/letter on a five-occurrence CONSONANT call (S27) and exactly $0 on three
    # multi-occurrence VOWEL calls (S28, S33 twice). All four discriminate. That is also the
    # published rule -- vowels free, consonants $500 apiece -- and an agent filed exactly this
    # split after four agents had filed the contradiction.
    if key == "FREE PLAY":
        if not letter:
            return None, False
        return (0 if str(letter).upper() in "AEIOU" else 500) * (
            count if isinstance(count, int) and count > 0 else 1), True
    if key is None and (wedge or "").strip():
        # A PRIZE WEDGE -- a named trip, car, certificate or spree. `normalize_wedge`
        # returns None for these deliberately, so they were unpriceable.
        #
        # Settled 2026-09-28: $0 per letter before ~S29 (eleven discriminating
        # observations, S13-S26, all $0) and $500 per letter from S29, proved
        # count-varyingly WITHIN two seasons -- S29 gives $1,000 at count 2 and $2,000 at
        # count 4, S36 gives $1,000 at count 2 and $1,500 at count 3, which no flat
        # payment can do.
        #
        # NB this prices only the per-letter CASH. The prize's own WORTH is a separate
        # quantity that may or may not be folded into the round's stated figure, and that
        # question is NOT settled -- so a prize round can still fail to reconcile for
        # reasons this does not touch.
        if season is None:
            return None, False
        # TWO RULES, NOT ONE (re-measured 2026-10-07 over every census1 round, S27-S31).
        # The S29 boundary above was measured with the 1/2 CAR / 1/2 KIA plates mixed in,
        # because they normalise to "prize" too. Separated: trips, sprees and other prizes
        # close only at $0 in 46 S27-S29 rounds and only at $500 in 0, then only at $500 in
        # 38 S30 rounds -- the PUBLISHED S30 change. The plates, which arrived in S29, close
        # only at $500 in 40 S29 rounds against 3 at $0. So: plates $500 from S29, every
        # other prize $500 from S30.
        plate = bool(re.search(r"1/2|\u00bd|HALF", (wedge or "").upper()))
        start = 29 if plate else 30
        return (500 if season >= start else 0) * (
            count if isinstance(count, int) and count > 0 else 1), True
    # A NAMED $10K PLATE ($10K PRIZE, $10K TEXAS, $10K SLOTS) is a $10,000 plate on a
    # $500 space. Priced both ways over census1 (2026-10-07): 7 rounds close only at
    # $10,000 + $500 a letter and 0 only at a flat $10,000, all S34-S36 -- the seasons it
    # is wired for. Elsewhere the space beneath it is not measured, so it stays unpriced.
    if key == "10K PLATE":
        if season is not None and 34 <= season <= 36:
            n = count if isinstance(count, int) and count > 0 else 1
            return 10000 + 500 * n, True
        return None, False
    if key not in _WEDGE_CASH:
        return None, False
    if key == "MYSTERY" and flip:
        # THE FLIP IS NOW ATTRIBUTABLE, WHICH IS THE ONE THING THE REFUSAL BELOW WAS WAITING
        # FOR. Its comment ends "Using this rule needs the flip outcome per CALL, which is a
        # spec change asking agents to emit it" -- and that spec change has since happened:
        # `flip` is on the call and carries won / lost / declined.
        #
        # The ep468 protection is PRESERVED EXACTLY, because this branch fires only when the
        # CALL says so. That round trips the prose regex, carries no `flip`, and closes with
        # the wedge paying $0 -- so it still falls through to the refusal below and still
        # goes n/a rather than having $10,000 invented in it.
        if flip == "won":
            # $10,000 FLAT from S23 (RULES.md, by count-varying derivation). BEFORE S23 a won
            # flip paid a PRIZE, not cash, and the worth belongs in the round's `prizes` --
            # so there is no per-letter cash to return and the round must not be credited.
            if season is None:
                return None, False
            return (10000, True) if season >= 23 else (0, True)
        if flip == "lost":
            # The flip busted. The lettered hit stands (the board proves it) but earns
            # nothing, and the separate `bankrupt` entry carries the loss.
            return 0, True
        # `declined` kept the FACE, so it wants the ordinary era value below -- but it must
        # SKIP the prose-based refusal on the way, which otherwise catches it again and
        # returns unpriceable. (A test caught exactly that: the first version used a bare
        # `pass` and a declined flip came back (None, False).)
    if key == "MYSTERY" and not flip and mw_flip_possible(prose):
        # STILL REFUSED, and this was TESTED rather than assumed.
        #
        # The flip's VALUE is settled: $10,000 FLAT, by count-varying derivation (the same
        # $10,000 residual at count 1 twice and at count 2, which no per-letter rate
        # explains). So it is tempting to price it here, and that was tried on 2026-09-28.
        #
        # **It invented $10,000 in ep 468.** That round has exactly one MW call -- a single
        # S, outcome `hit`, value null -- its prose trips the flip regex, and it closes to
        # the dollar with the wedge paying **$0**: not the $1,000 face, not a $10,000 flip.
        # G7 went from n/a to failing by exactly $10,000, which is the signature of pricing
        # a flip that never paid.
        #
        # The lesson is that a SETTLED VALUE is not the same as an ATTRIBUTABLE one. Round
        # -level prose cannot say which call the flip belongs to, nor whether it won; a
        # busted flip recorded as `hit` rather than `bankrupt` is indistinguishable here.
        # Using this rule needs the flip outcome per CALL, which is a spec change asking
        # agents to emit it -- not a pricing change in this function.
        return None, False
    # FREE SPIN IS TWO DIFFERENT THINGS AND THE TABLE CAN ONLY SAY ONE, so the later era is
    # REFUSED rather than priced wrongly (2026-10-02).
    #
    # The ORIGINAL token (1974-2009) was its own wedge and the landing paid NOTHING for the
    # letter: confirmed at S11, S14, S15 twice, S18 and S24 -- six observations, each a round
    # closing to the dollar. The $0 row is right there and stays.
    #
    # From about S25 it is a PLATE ON A CASH SPACE, so a landing pays that space per letter AND
    # hands over the token. Two shards found it stated outright -- `F for FS + $300` at S25 and
    # `picks up that Free SPIN + $300 w/ the R` at S26 -- and RULES.md records the S42 BetMGM
    # revival sitting "on $500 three spaces left". The SPACE therefore VARIES by era and by
    # position, and two observations ($300, $500) with a seventeen-season gap cannot build a
    # table. Pricing it at $0 understates every such landing by the space beneath it.
    #
    # So the honest answer is to refuse. It costs almost nothing: of the 21 S25+ Free Spin calls
    # in the extracted data, EIGHTEEN carry a stated figure and are priced from the prose,
    # never reaching here -- which is itself evidence for the plate reading, since there is a
    # figure for the recapper to state. Only THREE calls lose their round's money check, against
    # 115 pre-S25 calls that keep being priced correctly at $0.
    # The classic wedge is DEFUNCT after S26, so a bare `$10K` outside 1994-2008 is far more
    # likely a mis-tagged count-word total than a $10,000 payment -- and paying it would be the
    # largest single per-call error available. Refuse rather than guess.
    if key == "10K" and season is not None and season > 26:
        return None, False
    # The themed-week plate's SPACE varies by position, and two observations cannot build a
    # table. Same reasoning as Free Spin from S25.
    # THE PRE-S30 GIFT TAG IS A FLAT $1,000 CERTIFICATE, folded into the round's figure.
    # Joined 2026-10-02, and it needed its own branch because the modern row is a `plate`
    # (worth + count x space) while this era has NO per-letter component at all, exactly as
    # published: the $500-a-letter rule began in September 2012.
    #
    # MEASURED over every pre-S30 gift-tag round in the extracted corpus with a reconcilable
    # figure, 74 of them, by the residual the tag must supply:
    #
    #     count=1  $1,000 x27     count=2  $1,000 x9     count=3  $1,000 x4
    #     count=4  $1,000 x1      count=5  $1,000 x1
    #
    # $1,000 at EVERY count from one to five and never once scaling with it -- 42 observations
    # against 9 at $0 and ~13 unexplained. Four shards reported the same thing independently,
    # one of them 6-0 within its own shard.
    #
    # The 82% is the FOLDING question, not the value: the $0 cases are rounds where the
    # certificate stayed outside the recapper's figure. Wiring $1,000 therefore makes those 9
    # rounds FAIL G7 visibly rather than pass falsely, which is the right direction for an
    # error -- and it unblocks 42 rounds that were previously n/a, since every pre-S30 tag
    # round is currently unpriceable and loses its whole money check.
    if key == "GIFT TAG" and season is not None and season < 30:
        return 1000, True

    if key == "FREE SPIN" and season is not None and season >= 25:
        return None, False
    entry = _WEDGE_CASH[key]
    amount, mode, since = entry[0], entry[1], entry[2]
    before = entry[3] if len(entry) > 3 else None
    if since is not None and (season is None or season < since):
        # An EARLIER-ERA value, where one is established. Without this a wedge whose
        # modern value is known is unpriceable in every prior season, even when the older
        # era is separately settled -- which left 12 Wild Card rounds at S27-S32 blocked
        # while this file's own per-season derivation showed $0 at S25, S28 twice and S29.
        if before is None or season is None:
            return None, False
        amount = before
    n = count if isinstance(count, int) and count > 0 else 1
    if mode == "per_letter":
        return amount * n, True
    # PLATE: a fixed WORTH plus the space it sits on, times the letter count. `amount` is
    # the pair `(worth, space)`. This is the third shape a wedge can take and the table had
    # no way to say it, which is why the gift tag sat unpriced for days after its value was
    # settled -- see the GIFT TAG row. The 1/2-car plate and the named `$10K` are the same
    # shape and can use this mode when their numbers are firm enough to join.
    if mode == "plate":
        worth, space = amount
        return worth + space * n, True
    return amount, True


def gaps_worked_out(er):
    """True when every skipped stretch in a gapped round carries its WORKED-OUT money.

    A reader may put the money a skipped stretch earned on its gap marker (`player` +
    `value_derived` + `derivation`) when a printed figure forces it, and mark the letters
    the board shows inside that stretch `in_gap: true`. The round then prices -- as
    `derived`, never `exact`, because the value was solved from the figure it is checked
    against. A gap with no worked-out money keeps the round n/a, as before.
    """
    gaps = [c for c in er.get("calls") or [] if c.get("outcome") == "gap"]
    if not gaps:
        return False             # gapped with no marker: nothing says where the money went
    return all(c.get("player") and _num(c.get("value_derived")) is not None for c in gaps)


_GIFT_TAG_ITEM = re.compile(r"gift\s*tag|\bGT\b|luggage", re.I)


def rule_priced_prize(pz, season=None):
    """A worked-out prize worth that the RULE already fixes: a gift tag before S30 is a flat
    $1,000 (RULES.md). Readers worked these out under the 2026-10-11 brief; a value the rule
    sets exactly is rule-priced, not worked out, so it must not demote the round."""
    return (isinstance(pz, dict) and _num(pz.get("figure")) == 1000
            and _GIFT_TAG_ITEM.search(pz.get("item") or "")
            and (season is None or season < 30))


def has_derived(er, season=None):
    """Does any of this round's money rest on a WORKED-OUT value rather than a printed one?
    A derived call value, a gap's worked-out money, or a prize worth worked out from the
    round's figures -- each makes the round add up by construction. A worked-out worth the
    rule already sets exactly (`rule_priced_prize`) does not count."""
    if any(c.get("value_derived") for c in er.get("calls") or []):
        return True
    _cb = er.get("category_bonus")
    # A CELEBRITY solve bonus the recap did not print is taken from the confirmed table
    # ($5K / $10K / $20K by round, celebrity1/BRIEF.md) -- a value the RULE sets, like
    # `rule_priced_prize`, not one solved from the round's own total. 105 of 336 were
    # labelled derived for exactly that reason, which made 18% of celebrity rounds read
    # "worked out" while they were in fact rule-priced.
    _rule_bonus = (isinstance(_cb, dict) and _cb.get("kind") == "celebrity_solve_bonus")
    if isinstance(_cb, dict) and any(isinstance(a, dict) and a.get("amount_source") == "derived"
                                     and not (_rule_bonus and _num(a.get("amount"))
                                              in (5000, 10000, 20000))
                                     for a in _cb.get("attempts") or []):
        return True
    _sp = er.get("second_puzzle")
    if isinstance(_sp, dict) and _sp.get("amount_source") == "derived":
        return True
    return any(isinstance(p, dict) and p.get("figure_source") == "derived"
               and not rule_priced_prize(p, season)
               for p in er.get("prizes") or [])


def _call_money(c, rate=None, season=None, prose=None):
    """(amount, computable). `computable` is False when the prose leaves it unknown.

    `rate` is the round's Speed-Up per-consonant figure, applied ONLY to a call that
    carries no value of its own -- vowels are free there, and a merged round's wheel
    half keeps its own wheel values.
    """
    out = c.get("outcome")
    # A DERIVED value prices the call, but only once `_g7` has RECOMPUTED it -- see the
    # check there. It is kept separate from `value` so that nothing can mistake a solved
    # term for a transcribed figure, which is the whole point of RULE 2.
    # `sl_bonus` means "the Same Letter bonus is NOT inside this call's figure" (spec), so
    # it is added on EVERY pricing path. It used to be read only on the stated-value path,
    # so a bonus on a derived, wedge-priced, Top Dollar or Express-run call was dropped and
    # the round failed by exactly $1,000 -- reported by three census1 shards in batch n7
    # (2026-10-07). A reader who folded the bonus into the figure writes `sl_bonus: 0`.
    _slb = _num(c.get("sl_bonus")) or 0
    if c.get("value_derived") and _num(c.get("value_derived")) is not None:
        return _num(c["value_derived"]) + _slb, True
    # A letter the BOARD shows inside a skipped stretch whose money the reader has worked
    # out onto the gap marker: its money is inside that gap's `value_derived`, so pricing
    # it again would count it twice. (Spec "WORKED-OUT VALUES", 2026-10-11.)
    if c.get("in_gap"):
        return 0, True
    # `solve` belongs here: solving banks the money the LETTER CALLS already earned and
    # adds nothing itself. Leaving it out made every round unreconcilable, since every
    # round has one and a solve carries no value -- G7 reported n/a on all 139 rounds
    # of the first batch that exercised it.
    if out in ("bankrupt", "lose_a_turn", "timeout", "gap", "wrong_solve", "solve"):
        return 0, True                       # these bank nothing on their own
    wedge = (c.get("wedge") or "").strip().upper()
    # THE SPEED-UP TEST HAS TO COME BEFORE THE VOWEL BRANCHES, and it did not.
    #
    # RULE 4 says a Speed-Up vowel is FREE, and this function's own docstring said so three
    # lines up -- but both vowel branches below charged -$250 unless the wedge was FREE PLAY,
    # with no notion of the phase at all. So every vowel in a speed-up was billed, hit or
    # miss, and the round failed G7 by exactly $250 per vowel. Found by an extraction shard on
    # ep97712: a solve stated at $4,800 is three scoring consonants at the $1,600 final-spin
    # rate, the player's A is a dud, and the validator computed $4,550.
    #
    # The condition is the SAME one the consonant branch already uses further down, which is
    # the tell that this was an oversight rather than a decision: a rate exists for the round
    # and this call is not explicitly in a wheel phase.
    phase = (c.get("phase") or "").strip().lower().replace("-", "_")
    in_speed_up = bool(rate) and phase != "wheel"
    free_vowel = in_speed_up or "FREE PLAY" in wedge
    if out == "buy_vowel_hit":
        return (0 if free_vowel else -250), True
    # A REPEAT COSTS NOTHING ON A CONSONANT AND $250 ON A VOWEL, because buying a vowel is a
    # PURCHASE and you paid for it whether or not it was already up there. Three shards found
    # this independently with exact closes, and it measures cleanly over the whole extracted
    # corpus: of the player figures in a round where that player repeated a letter, NINE close
    # only with the vowel repeat charged and ZERO close only at $0, with 19 consonant-repeat
    # cases agreeing either way as a control.
    #
    # `count` is 0 on a repeat by spec, which is right -- a repeat reveals nothing -- and is
    # why this has to be a FLAT charge rather than a per-letter one. The free-vowel conditions
    # apply exactly as they do to a purchase: a Speed-Up or FREE PLAY vowel costs nothing.
    if out == "repeat":
        L = str(c.get("letter") or "").upper()
        # `L in "AEIOU"` is True for an EMPTY letter, so a null-letter repeat or miss was
        # charged as a vowel (census1 shard n1311, 2026-10-09). A null letter is UNKNOWN: it
        # is priced as a consonant here, and G7 tries the vowel charge as an alternative.
        if len(L) == 1 and L in "AEIOU" and not c.get("value"):
            return (0 if free_vowel else -250), True
        return 0, True
    if out == "miss" and c.get("_express_crash"):
        return 0, True                       # see `mark_express_runs`
    if out == "miss":
        L = str(c.get("letter") or "").upper()
        if len(L) == 1 and L in "AEIOU" and not c.get("value"):
            return (0 if free_vowel else -250), True
        return 0, True                       # a consonant miss costs nothing
    if out is None or out not in OUTCOMES:
        # A malformed call must not price silently. Every branch above handles a KNOWN
        # outcome; falling through with an unrecognised one returned (0, True), so a call
        # the agent mis-labelled quietly contributed nothing and the round still reported
        # as reconciled. Refuse instead -- the round goes n/a and the defect is visible.
        return 0, False
    if out not in HIT_LIKE:
        return 0, True
    v, n = _num(c.get("value")), _num(c.get("count"))
    # The rate applies ONLY to the speed-up phase. In a MIXED round -- one holding a wheel
    # phase and a speed-up phase under one heading -- an unpriced WHEEL call would
    # otherwise be paid at the speed-up rate, which is money the player never earned and
    # made G7 fail rounds that reconcile perfectly by hand. A call marked `phase: "wheel"`
    # is therefore treated as unpriced; absent `phase` the old behaviour stands, which
    # keeps every pure speed-up byte-identical.
    rate_here = None if phase == "wheel" else rate
    if v is None and rate_here and str(c.get("letter") or "").upper() not in "AEIOU":
        return rate_here * (n if isinstance(n, int) and n > 0 else 1), True
    if v is None and rate_here:
        return 0, True                       # a Speed-Up vowel is free
    if v is None and c.get("_bank_x_value"):
        return c["_bank_x_value"] + _slb, True          # see `mark_bank_multipliers`
    if v is None and c.get("_express_run"):
        # An Express RUN consonant: $1,000 per occurrence (RULES.md, EXPRESS [SPEC]). See
        # `mark_express_runs` for why the wedge is not on the call itself.
        return 1000 * (n if isinstance(n, int) and n > 0 else 1) + _slb, True
    if v is None and c.get("_celeb_mdw_zero"):
        return 0 + _slb, True
    if v is None:
        # A hit with no figure earned SOMETHING the recap did not write -- a prize,
        # gift tag, Jackpot, Wild Card or Top Dollar. Where RULES.md SETTLES the wedge's
        # value we now supply it, because withholding it voided the whole round's money
        # (see `_WEDGE_CASH`). Where the value is unsettled or thin we still refuse:
        # counting it as zero would silently understate the total and turn an honest n/a
        # into a false failure, which is the worse error.
        if normalize_wedge(wedge) == "TOP DOLLAR":
            td = top_dollar(c.get("_round_no"), season)
            if td is not None:
                return td * (n if isinstance(n, int) and n > 0 else 1) + _slb, True
        # THE S43 DRAFTKINGS MULTIPLIER WEDGE: $1,000 per consonant x the factor on its
        # other side, "up to 5X" (published, Nov 2025 tournament week). Four census1 calls in
        # two episodes close exactly on it (eps 167853, 167847: 4X x3, 3X x1, 4X x4, 2X x2).
        # The factor is in the reader's note (`(4X)`); none readable, or outside 2-5 -- the
        # separate 10X wild wedge -- and the call stays unpriced. Before this it fell through
        # as a PRIZE and was priced at $500 a letter.
        if normalize_wedge(wedge) == "MULTIPLIER":
            fm = re.search(r"\b([2-5])\s*X\b", (c.get("note") or "") + " " + (wedge or ""), re.I)
            if fm and season is not None and season >= 43:
                return 1000 * int(fm.group(1)) * (n if isinstance(n, int) and n > 0 else 1) + _slb, True
            return 0, False
        # A won flip paid a PRIZE until 2005-10-03, part-way into S23 -- not at the S23
        # premiere: `check.py mw-flip` finds cars through 2005-09-26 and cash from October
        # (2026-10-11). `walk_rounds` marks the S23 calls that aired before the switch.
        amt, ok = wedge_cash(wedge, n, 22 if c.get("_flip_before_cash") else season, prose,
                             c.get("letter"), flip=c.get("flip"))
        if ok:
            # A spent DOUBLE PLAY doubles a wedge spin too (ep59341: the $10K doubled to
            # $20,000, closing to the dollar).
            if (c.get("token_used") or "").strip().upper() in ("DOUBLE PLAY", "DP"):
                amt *= 2
            return amt + _slb, True
        return 0, False
    # THE SAME LETTER BONUS IS MONEY THE CALL EARNED BEYOND ITS LETTERS, and only the
    # AGENT can say whether the transcribed figure already contains it -- there are three
    # notations and `value_form` sees two (RULES.md, SAME LETTER). So read `sl_bonus`
    # rather than deriving it: same architecture as the Jackpot pot and a folded category
    # bonus, for the same reason.
    #
    # It is added AFTER the per-letter multiplication below, never multiplied by the count:
    # the bonus is flat, and 41 measured pre-S32 rounds need NO bonus at all, so a money
    # path that applied it per letter or applied it early would overstate both eras.
    bonus = _num(c.get("sl_bonus")) or 0
    # A SPENT DOUBLE PLAY doubles the spin. The spec has readers transcribe the stated
    # spin (`$300 x 2` -> 300), so the call earns twice it; a recap that printed the
    # already-doubled figure is caught by G7's undoubled fallback (`_dp_half`).
    _dp = 2 if (c.get("token_used") or "").strip().upper() in ("DOUBLE PLAY", "DP") else 1
    if c.get("value_form") == "trailing":
        return _dp * v * (n if isinstance(n, int) and n > 0 else 1) + bonus, True
    if c.get("value_form") == "running_total":
        # A speed-up parenthetical is the player's RUNNING TOTAL, not this call's earnings
        # (`Olga: Two N's ($3K)` then `Olga: Two T's ($6K)` -- the second contains the
        # first). Summing them double-counts: $1,650 then $3,300 gives $4,950 for $3,300
        # earned. The call's own value is not recoverable from one row, so the round is
        # refused rather than inflated. Rare -- 2 calls across the five trials.
        return 0, False
    return _dp * v + bonus, True             # leading / earned are the call's TOTAL


# The HOUSE MINIMUM: a solver whose calls earned less than the round floor is topped up
# to it, so the money legitimately does NOT add up from the calls alone. The recapper
# names it outright -- "HAD A MUG OF IRISH COFFEE for the $500 house minimum", "solve for
# the $2K minimum" -- in 1,044 rounds, every era S10 to S44.
#
# Keyed on the PROSE, deliberately, not on a per-era figure. The measured figures do form
# eras ($200 S10-S13, $500 S14-S22, $2,000 from S23) but $1,000 and $1,500 co-occur
# through the modern seasons in a way this corpus does not resolve, and a gate that
# asserted one of them would be inventing the number it is meant to check.
#
# Two things it must NOT match:
#   * "Consonants were worth the $1,300 minimum" -- that is the SPEED-UP RATE floor, a
#     different quantity entirely, and it IS already priced through `speed_up_rate`.
#   * "unnecessary house minimum" (127 rounds) -- the solver already beat the floor, so
#     nothing was topped up and the calls must still reconcile.
_HOUSE_MIN = re.compile(r"(?:\$[\d,]+K?\s*)?house\s+minimum"
                        r"|for\s+(?:the\s+)?\$[\d,]+K?\s*minimum"
                        # `the team minimum` -- no dollar figure and no "house", so neither
                        # branch above saw it. Settled 2026-09-29: it is the per-contestant
                        # floor, and a recap names the mechanic outright ("N&A then decide
                        # to take the team minimum"). Three of five cases discriminate.
                        r"|team\s+minimum"
                        # `bumped to the $2K minimum`, `w/ the $2K minimum they just won`,
                        # `lifted to the $1K minimum` -- a named floor amount after to/with,
                        # which census1 n15 readers found missed (2026-10-11).
                        # Only a real floor amount: `w/ the $1,500 minimum` (S34, eps 31098,
                        # 31141, 31358) is a speed-up figure, not the house floor.
                        r"|(?:to|with|w/)\s+(?:the\s+|a\s+)?"
                        r"\$(?:200|500|1,?000|1K|2,?000|2K)\s*minimum"
                        # `all she got is the $500 minimum` (census1 n2109, ep98525): a
                        # real floor amount after got/gets/is, which no branch above saw.
                        r"|(?:got|gets|get|is|was)\s+(?:the\s+|a\s+)?"
                        r"\$(?:200|500|1,?000|1K|2,?000|2K)\s*minimum", re.I)
# A TEAM week doubles the floor, because it is per CONTESTANT. Every team week observed in
# the corpus is TWO people (couples, best friends), so 2 is the multiplier -- stated here as
# an assumption rather than buried, since a three-person team would break it silently.
_TEAM_MIN = re.compile(r"team\s+minimum", re.I)
_TEAM_SIZE = 2
_MIN_IS_RATE = re.compile(r"consonants?\s+(?:were|was|are|is)\s+worth", re.I)
_MIN_UNNEEDED = re.compile(r"unnecessary", re.I)


# THE FLOOR BY ERA, sourced from RULES.md's own table -- $200 S10-S13 (corpus, 21 named
# mentions), $500 S14-S22 (74 mentions), $1,000 from S23 (published rule, confirmed by the
# corpus's own transition at exactly S23).
_FLOOR_ERAS = ((13, 200), (22, 500), (99, 1000))
_FLOOR_STATED = re.compile(r"\$([\d,]+)K?\s*(?:house\s+)?minimum", re.I)


def house_floor(season, prose=None, team=False):
    """The floor this round's solve is lifted to, preferring a figure the recap STATES.

    A stated figure wins over the era table because the era table cannot see a TEAM week,
    where the floor is per CONTESTANT and a two-person team is therefore paid $2,000. The
    recapper writes it out in those rounds -- `The guys solve WHOLE GRAIN BREAD for the $2K
    minimum` -- so transcription beats the lookup exactly where the lookup is wrong.

    `team` IS NOW THE PRIMARY TEAM SIGNAL AND THE PROSE IS THE FALLBACK (2026-10-01). It
    comes from `recap_parse.is_team_episode`, which reads the episode's CONTESTANT NAMES out
    of the standings -- a structural property decided once per episode. The prose check
    below used to be the only signal, and measured over the corpus it finds 3 team weeks
    where the names find 663. One shard reported a $2,000 team floor applied with no wording
    at all, which no phrase pattern can ever see, so hundreds of episodes had their floor
    short by $1,000 whenever the recapper chose different words.
    """
    if prose:
        # Skip the SPEED-UP RATE floor: "Consonants were worth the $1,300 minimum" names a
        # minimum that is not the house floor, and a speed-up round's prose carries both
        # (census1 n2009, ep64696: the $1,300 rate was taken as the floor of a $500 solve).
        m = next((m for m in _FLOOR_STATED.finditer(prose)
                  if not _MIN_IS_RATE.search(prose[max(0, m.start() - 40):m.start()])),
                 None)
        if m:
            raw = m.group(1).replace(",", "")
            if raw.isdigit():
                v = int(raw)
                # `$2K minimum` is written `2` with the K consumed by the pattern.
                return v * 1000 if v < 100 else v
    if season is None:
        return None
    base = 1000
    for last, amount in _FLOOR_ERAS:
        if season <= last:
            base = amount
            break
    # `the team minimum` states no figure, so the era table has to supply it -- times the
    # team size, since the floor is per contestant. Three of the five settled cases print
    # no figure at all, which is exactly why this branch is needed.
    # THE TEAM MULTIPLIER APPLIES FROM S23 ONLY, which is where the era base becomes $1,000.
    # It used to apply in every era, and two shards caught that independently: a two-person
    # team at S14 was paid exactly "the $500 minimum" and another at S16 the same, each with
    # standings rising by exactly the ERA floor rather than twice it, while a second S16 team
    # round paid $650 and was never lifted to $1,000 at all.
    #
    # The corpus settles the boundary on its own terms. Counting every floor figure the
    # recapper STATES: `$2,000` appears 165 times and NEVER before S23, and `$500` appears 132
    # times and never after S22. A clean break, landing exactly on the era boundary already in
    # `_FLOOR_ERAS` -- so the doubling arrived with the $1,000 base rather than being a
    # separate rule, and the modern $2,000 team floor is that base times two.
    #
    # RESIDUAL, and it is small: six stated `$1,000` floors sit at S20 and S22, which could be
    # a doubled $500 team floor in the old era or an early use of the modern figure. They are
    # unaffected here, because a STATED figure is returned above and never reaches this branch.
    if (team or (prose and _TEAM_MIN.search(prose))) and season >= 23:
        return base * _TEAM_SIZE
    return base


def house_minimum_applied(prose):
    """Did the recap say THIS round's solve was lifted to the house minimum?"""
    for m in re.finditer(r"[^.;]{0,70}minimum[^.;]{0,20}", prose or "", re.I):
        seg = m.group(0)
        # `unnecessary house minimum` USED to be skipped here, on the reading that the
        # phrase meant the solver had already beaten the floor so nothing was topped up.
        # That reading is refuted: all FIVE decidable cases (eps 149705, 166921, 128866,
        # 148189, 150180 -- five agents, five episodes) have calls BELOW the floor and
        # standings rising by exactly the floor, so the floor WAS applied. Skipping the
        # segment made G7 expect those rounds to reconcile from their calls, which they
        # cannot. `_MIN_UNNEEDED` is kept only to document the retired exception.
        if _MIN_IS_RATE.search(seg):
            continue
        if _HOUSE_MIN.search(seg):
            return re.sub(r"\s+", " ", seg).strip()
    return None


# THE JACKPOT POT. Winning the Jackpot pays the accumulated pot ON TOP of the letter
# values, and the pot's running total is NOT derivable from the recaps -- so a won-jackpot
# round is short by the pot and nothing else. Two rounds in the trials failed G7 by exactly
# -$8,200 and -$6,100, and both recaps state the figure outright: "solved ... for $9,350
# (including an $8,200 pot)", "a PR of $8,850 (including a $6,100 pot)".
#
# So this is TRANSCRIPTION, not computation: the round's own prose names the number, and
# subtracting it is completing the accounting rather than modelling the pot's growth. 45
# rounds use this exact construction. Other pot phrasings (330 rounds) are NOT parsed here
# -- a Jackpot round whose pot we cannot read stays n/a, which is the honest answer.
_POT = re.compile(r"including\s+an?\s+\$([\d,]+K?)\s*pot", re.I)
# THE POT IS STATED SEPARATELY ABOUT THREE TIMES IN FOUR, and until 2026-10-02 every one of
# those rounds went n/a. Counted corpus-wide: `and a $7,750 pot` / `plus an $8,500 pot` appears
# 112 times against 36 for `(including an $8,200 pot)`. Only the second form means the pot is
# INSIDE the stated figure and has to be subtracted before the calls can be checked; the first
# means the figure is the round money and the pot sits beside it, so nothing is subtracted and
# the round is perfectly checkable. `_POT_VAGUE` was catching the separate form and sending
# all 112 to n/a with a note saying the figure was unreadable -- it was readable, just not
# inside the total. Two shards reported the same thing from the other side: they kept the pot
# out so that G7 would reconcile, and said the money was then uncaptured.
_POT_SEPARATE = re.compile(r"(?:and|plus)\s+(?:an?\s+)?\$[\d,]+K?\s*pot", re.I)
_POT_VAGUE = re.compile(r"\$[\d,]+K?\s*(?:pot\b|[Jj]ackpot\b)|\bpot\b", re.I)


def jackpot_pot(prose):
    """What to SUBTRACT from a won Jackpot round's stated total.

    A figure when the pot is stated as INSIDE the total (`including an $8,200 pot`).
    **0** when a pot is stated but OUTSIDE it (`and a $7,750 pot`) -- readable, nothing to
    subtract, round checkable. `False` when a pot is mentioned unreadably, which is the only
    case that should cost the round its money check. `None` when there is no pot at all.
    """
    m = _POT.search(prose or "")
    if m:
        return _num(m.group(1).replace("K", "000") if m.group(1).upper().endswith("K")
                    else m.group(1))
    # 0, not False: the pot exists and is READABLE but sits OUTSIDE the stated figure, so
    # nothing is subtracted and the round stays checkable.
    if _POT_SEPARATE.search(prose or ""):
        return 0
    return False if _POT_VAGUE.search(prose or "") else None


def _g7(rnd, extracted, notes, continues_fragment=False, season=None, residuals=None,
        team=False):
    """Do the transcribed values add up to the total the RECAP ITSELF states?

    `residuals`, when a list is passed, receives one record per stated figure describing
    what happened to it -- the player, what the recap stated, what the calls priced to,
    and the verdict. It is PURELY an observer: nothing in this function reads it back, so
    the gate's behaviour is identical whether or not it is supplied. It exists because the
    reconciliation identity is the most useful thing this file computes, and a caller that
    wants the residuals was otherwise obliged to reimplement the whole guard set -- the
    house-minimum lift, the blocked players, the fragment continuation, the jackpot pot --
    which was tried, dropped four of them, and disagreed with this gate on 18 of 88 rounds
    it certifies. One observer parameter is cheaper than a second implementation that
    drifts.

    G1-G6 check letters, boards and turn structure. NOTHING checked the money -- and
    two money-convention errors reached the spec anyway, each found only because an
    agent reconciled a round by hand: the count-first form `three $5K C's` was being
    read as a total when it is per letter (4,180 calls corpus-wide), and a FREE PLAY
    vowel was being charged $250 it never cost. Both are invisible to every other gate.

    The agent TRANSCRIBES what the recap states (RULE 2); the arithmetic is done here,
    so the check is deterministic and nothing is computed at extraction time.

    It applies only where the round is fully priced. A prize wedge, Jackpot, Wild Card
    or Top Dollar pays a figure the recap does not write, so such a round is reported
    n/a rather than failed -- agents flagged several of exactly that shape.
    """
    # A DERIVED value is RECOMPUTED here, never trusted. An agent may record
    # `value_derived` on the single unpriced call of a round whose total is stated (spec
    # RULE 2b) -- Top Dollar is the clearest case, since it is the round's top cash space
    # and varies by ROUND POSITION, so no table can hold it and only a per-round
    # derivation can. The round then reconciles BY CONSTRUCTION, which is why it is
    # reported `derived` rather than `exact`: solving for a missing term is not the same
    # as checking an independent figure, and conflating them would inflate `exact` with
    # rounds nothing verified.
    for pz in extracted.get("prizes") or []:
        if (isinstance(pz, dict) and pz.get("figure_source") == "derived"
                and not (pz.get("derivation") or "").strip()):
            notes.append("G7 FAIL: prize %r carries a worked-out figure %s with no "
                         "derivation; the spec requires the arithmetic"
                         % (pz.get("name"), pz.get("figure")))
            return False
    derived_calls = [c for c in (extracted.get("calls") or []) if c.get("value_derived")]
    if derived_calls:
        for c in derived_calls:
            if not (c.get("derivation") or "").strip():
                notes.append("G7 FAIL: %s carries value_derived %s with no derivation; "
                             "the spec requires the arithmetic" %
                             (c.get("letter"), c.get("value_derived")))
                return False
        # The one-unknown rule is PER PLAYER, because each player's stated figure is its
        # own equation. A first version rejected any round with two derived calls, which
        # would have failed ep 72078 -- two contestants, each with one unpriced call and
        # each with their own stated total. Caught by the first agent to use the field.
        #
        # Two derived calls for the SAME player are still a violation UNLESS they are the
        # same wedge: three Top Dollar letters across two calls give `3 x TD = residual`,
        # which is one unknown and solves. That shape recurs, because TD is a space a
        # contestant can land on twice in one run.
        _by_player = collections.defaultdict(list)
        for c in derived_calls:
            _by_player[str(c.get("player") or "")].append(c)
        for who, cs in _by_player.items():
            if len(cs) > 1 and len({normalize_wedge(c.get("wedge")) or
                                    (c.get("wedge") or "").upper() for c in cs}) > 1:
                notes.append("G7 FAIL: %s has %d derived calls on DIFFERENT wedges, which "
                             "is %d unknowns against one equation" % (who, len(cs), len(cs)))
                return False
    _NEGATIVE_FOLD = set()      # players whose fold was refused (see below)
    stated = extracted.get("stated_totals")
    if not stated:
        # THE DOMINANT n/a AND IT USED TO BE SILENT. 1,282 of 2,466 rounds in one
        # 300-episode run reach here -- the recap simply prints no figure to reconcile
        # against -- and with no note the biggest single reason the money cannot be
        # checked was invisible in every run, inferable only from the ABSENCE of a note.
        # It is a SOURCE limit, not something we can fix, and saying so is the point:
        # it is what separates the ceiling from the backlog.
        notes.append("G7 n/a: the recap prints no total for this round, so there is "
                     "nothing to reconcile the calls against")
        return None
    # A CONTINUATION's stated total spans BOTH halves of a torn puzzle.
    #
    # `continues_fragment` was accepted by this function and never read -- a dead
    # parameter, and G1 had been using the same signal to pool hits across the seam all
    # along. So the money was compared against only the Speed-Up half's calls while the
    # recap's figure covered the wheel fragment too, and the shortfall was reported as a
    # defect. TWO agents found it independently and both said the same thing: ep 152589's
    # $4,650 is $3,400 of speed-up consonants PLUS $1,250 earned in the fragment.
    #
    # Reported n/a rather than pooled. Pooling is the better answer -- it would keep the
    # round's money instead of discarding it -- but it needs the fragment's CALLS here,
    # and `walk_rounds` currently carries only its hit SET across the seam. Until that is
    # extended, n/a converts a false failure into an honest gap, which is the right
    # direction; a wrong reconciliation is worse than a missing one.
    if continues_fragment:
        notes.append("G7 n/a: this round continues a wheel fragment, so the recap's "
                     "stated total covers BOTH halves while only this half's calls are "
                     "available here")
        return None
    # A won Jackpot's stated total MAY include the pot, which the letters did not earn.
    #
    # THE AGENT ALREADY DECIDED THIS AND THE DECISION IS RECORDED -- read it, do not
    # re-derive it from the prose. A `kind: "jackpot_pot"` entry in `stated_totals` means
    # the recap stated the pot SEPARATELY from the solve figure, so the solve figure is
    # letter money alone and there is nothing to subtract.
    #
    # WHY THIS REPLACED A PROSE PATTERN, which is the more important half. `jackpot_pot`
    # below reads the wording, and the wordings do not end: three shards turned up
    # `and a $N pot`, `plus an $N pot`, `including an $N pot`, `for an $N pot` (where the
    # pot IS the whole figure) and `to take away an $11,050 pot for a total of $14,200`.
    # Worse, the corpus has 119 instances of a `for a $N pot` phrasing of which several are
    # NEGATIVE -- `he can't do it for a $6,600 pot`, `They're unable to solve for an $8,550
    # pot` -- describing a pot that was FORFEITED. No pattern separates those from a win,
    # and every shard that met one settled it by ARITHMETIC, which is the thing the agent
    # can do and a regex cannot. Adding a sixth wording row would have been the next patch
    # on a treadmill with no end.
    # A CATEGORY BONUS FOLDED INTO THE ROUND FIGURE IS NOT LETTER MONEY EITHER.
    #
    # `category_bonus.folded_into_round_figure` is the agent's statement that the round's
    # own stated figure ALREADY CONTAINS the bonus -- `that's another $4,750 for her` where
    # $1,750 is calls and $3,000 is the bonus. Nothing read that field, so the figure was
    # compared against the calls alone and failed by exactly the bonus. That failure is
    # worse than a bare n/a: the residual is a round number, so `identity.py` classifies it
    # as "wheel-payment shaped" and the round reads as a DROPPED CALL -- precisely the
    # misattribution that report's own docstring warns about.
    #
    # Measured: 1 folded round in the corpus so far, already n/a for being gapped, so this
    # is LATENT rather than live -- but it is 1 of 46 category bonuses, and the full run
    # carries thousands of them.
    #
    # Subtracting it is also what CHECKS the amount, which is the better answer to a
    # shard's request for an `amount_derived` field: with the bonus named, the round either
    # closes or it does not, so a wrong bonus FAILS instead of excusing the round. An
    # inferred amount with nothing to contradict it is what the standings-delta prohibition
    # exists to prevent.
    bonus_by_player = collections.defaultdict(int)
    _cb = extracted.get("category_bonus")
    if isinstance(_cb, dict) and _cb.get("folded_into_round_figure") is True:
        for att in _cb.get("attempts") or []:
            # `paid` is the current field; `won` is what results written before the
            # 2026-10-03 split used. Read BOTH, or every existing run silently loses its
            # bonuses the moment the vocabulary changed.
            took = att.get("paid")
            if took is None:
                took = att.get("won")
            amt = _num(att.get("amount"))
            if took and amt and att.get("player"):
                bonus_by_player[str(att["player"])] += amt
    pot = 0
    agent_pot = [e for e in stated if e.get("kind") == "jackpot_pot"]
    has_jackpot_call = any((c.get("wedge") or "").strip().upper() == "JACKPOT"
                           for c in extracted.get("calls") or [])
    if agent_pot:
        pass          # stated separately: the solve figure carries no pot. pot stays 0.
    elif has_jackpot_call:
        got = jackpot_pot(rnd.get("prose"))
        if got is False:
            notes.append("G7 n/a: this Jackpot round mentions a pot whose figure the "
                         "recap does not state in a readable form, so the stated total "
                         "carries money the calls cannot account for")
            return None
        pot = got or 0
    # THE FLOOR IS NOT A REASON TO SKIP THE ROUND -- it is part of the arithmetic.
    #
    # This used to return n/a, on the reasoning that "the stated total is a FLOOR and not
    # the sum of the calls". True, and it threw away ~27 rounds whose money we know
    # EXACTLY: a lifted solve is `max(what the calls earned, the floor)`, so the round is
    # perfectly checkable once the floor is in the equation. Reporting it unknown because
    # the naive sum fails is a technicality, not a limit of the source.
    #
    # The floor comes from RULES.md's era table, or from the figure the recap states when
    # it states one -- which matters because a TEAM week's floor is per CONTESTANT, so a
    # two-person team is paid $2,000 and no era table can see that.
    # THE LIFT IS EVIDENCE-DEPENDENT, AND `floor_topup` IS THE FIELD THAT SUPPLIES IT
    # (added 2026-10-01). `house_minimum_applied` needs the literal word "minimum", and the
    # recapper's commonest alternative is a bare top-up -- `she wins a $400 bonus`,
    # `a $300 remainder`, `$100 bonus`. EIGHT shards of the 2026-10-01 run reported it
    # independently, every one summing to exactly $1,000 against sub-floor calls.
    #
    # WHY A FIELD AND NOT A WIDER PATTERN, which is the whole point. Arithmetic alone cannot
    # settle this: calls of $600 against a stated $1,000 is EITHER a floor lift OR a missing
    # $400 call, and the two are indistinguishable without the prose saying which. So the
    # prose check is not gratuitous -- it is the discriminator, and dropping it would excuse
    # every short round as "lifted" and hide real dropped calls. But reading that evidence
    # with a pattern is what fails: `_FLOOR_STATED` returns what it CAPTURES as the floor, so
    # merely adding `bonus` to it would make ep70289's floor $50 and ep63427's $400.
    #
    # So the agent records the TOP-UP as a number and the arithmetic checks it:
    # `priced calls + floor_topup == the floor` has to hold, or the field is refused and the
    # round falls through to its ordinary reconciliation. A wrong top-up therefore FAILS
    # rather than excusing a round, which is the property a captured figure cannot have.
    hm = house_minimum_applied(rnd.get("prose"))
    floor = house_floor(season, rnd.get("prose"), team=team) if hm else None
    _topup = _num(extracted.get("floor_topup"))
    if floor is None and _topup is not None:
        floor = house_floor(season, None, team=team)
        if floor is not None:
            hm = "floor_topup: %s stated as the top-up" % _topup
    if hm and floor is None:
        notes.append("G7 n/a: the solve was lifted to the house minimum (%r) but the "
                     "season is unknown, so the floor cannot be established" % hm[:70])
        return None
    if (((extracted.get("ordering") or "exact") == "gapped"
            or any(c.get("outcome") == "gap" for c in extracted.get("calls") or []))
            and not gaps_worked_out(extracted)):
        notes.append("G7 n/a: a gapped round is missing calls by definition, so the "
                     "money cannot be expected to add up")
        return None
    # The round rate prices only the calls that carry NO value of their own. A round
    # whose final spin comes mid-way is played first at WHEEL values and then at the
    # rate, so pricing every call at the rate discards the wheel half -- which is what
    # most of the first batch's G7 failures turned out to be, not money problems.
    rate = _num(extracted.get("speed_up_rate"))
    # PRICEABILITY IS PER PLAYER, because the comparison below is per player.
    #
    # This was a single round-wide flag, so ONE contestant's unpriceable wedge voided
    # every other contestant's money in the round -- including players whose figures
    # reconcile exactly. It showed up the moment derivations arrived: six rounds where an
    # agent had correctly derived one player's missing value came back `not_checked`
    # because a DIFFERENT player held an unpriced wedge.
    #
    # A player whose own calls are all priced is still checkable, so only the blocked
    # players are skipped. The round is n/a only when NOBODY is checkable.
    by_player = collections.defaultdict(int)
    blocked = set()
    for c in extracted.get("calls") or []:
        amt, ok = _call_money(c, rate, season, rnd.get("prose"))
        who = str(c["player"]) if c.get("player") else None
        if not ok:
            # An unpriced call with no named player could belong to anyone, so it blocks
            # the whole round -- attributing it to nobody would silently under-count
            # somebody's money.
            if who is None:
                notes.append("G7 n/a: an unpriced call names no player, so it cannot be "
                             "attributed and the whole round is unreconcilable")
                return None
            blocked.add(who)
        elif who:
            by_player[who] += amt
    if blocked:
        notes.append("G7 note: %s carr%s a wedge whose cash value the recap never states, "
                     "so only that player is skipped"
                     % (", ".join(sorted(blocked)), "ies" if len(blocked) == 1 else "y"))
    # SEVERAL figures can describe ONE player's round, and they PARTITION the money
    # rather than each describing all of it: a player loses part to a Bankrupt and then
    # solves for the rest, so `lost 800` + `solve 5100` = the 5900 their calls total.
    # Comparing the calls against each figure separately guaranteed a failure whichever
    # was right, which is what two of this batch's G7 failures were.
    #
    # Summing is only valid across DISTINCT kinds. Two figures of the SAME kind are
    # usually one pot quoted twice -- an agent reported `$2,700 then $3,400` for the same
    # player, where a summing validator gets $6,100 and the truth is $3,400 -- so that
    # case is n/a instead.
    # ONLY this pair partitions. `lost` is money gone and `solve` is money kept, so they
    # are disjoint and sum to the player's calls. Every other combination does NOT: a
    # `round` figure is the round TOTAL and therefore CONTAINS the solve -- an agent
    # reported `$4,900` as `$1,900 solve + $3,000 bonus`, so summing it with the solve
    # double-counts -- and two figures of one kind are usually one pot quoted twice.
    PARTITION = frozenset(("lost", "solve"))
    groups = collections.defaultdict(list)
    for entry in stated:
        who, amount = entry.get("player"), entry.get("amount")
        if who is None or not isinstance(amount, (int, float)):
            continue
        # `at_risk` was admitted here on 2026-09-29 and REVERTED after measurement. The
        # argument for it was good -- an at_risk figure is money that existed and was
        # forfeited when somebody else solved, so unlike a mid-round `checkpoint` it
        # describes the WHOLE round and ought to equal the calls. It does not: admitting
        # it moved rounds out of `exact` and into `unreconciled` in EVERY run (final5 57.4
        # to 56.6, rand1 64.6 to 63.8, rand2 60.2 to 59.4, pre34 48.6 to 47.7, xword 69.5
        # to 68.3) with `not_checked` unchanged, so the figures genuinely do not reconcile.
        # The comment below was right and the reasoning that looked better was wrong.
        if entry.get("kind") == "jackpot_pot":
            # POT MONEY, NOT LETTER MONEY. The pot is paid for WINNING the Jackpot, not
            # for any call, so comparing it against the calls is a category error -- and
            # leaving it in `groups` was worse than wrong, it was LOSSY: the player then
            # held two kinds (`solve` + `jackpot_pot`), failed the PARTITION test below,
            # and the whole round went n/a. MEASURED before the fix: 15 of 15 rounds
            # carrying one returned n/a for exactly that reason, every one of which the
            # extracting shard reported as closing to the dollar.
            #
            # The pot is still CHECKED, just not here -- `pot` above uses this entry's
            # existence to decide whether the solve figure contains it.
            continue
        if entry.get("kind") in ("at_risk", "checkpoint"):
            # Both are PARTIAL and neither can be checked against the whole round.
            # `at_risk` is money forfeited when somebody else solved; `checkpoint` is a
            # mid-round running total (`Current Bank: $2,300`) covering only the calls so
            # far. The recap does not say where in the sequence the figure was quoted, so
            # comparing either against the player's full call list fails a CORRECT
            # extraction. `checkpoint` exists because two agents independently hit a case
            # where `at_risk`'s own definition contradicted itself -- a mid-round bank for
            # a player who then solved and KEPT it -- and both warned this would happen.
            continue
        groups[str(who)].append(entry)
    # Nobody left to check once the blocked players are removed: that is n/a, not a pass.
    # Without this a round where EVERY figure belongs to a blocked player would return
    # True having compared nothing, which is the worst possible answer -- a silent pass.
    if groups and all(str(w) in blocked for w in groups):
        notes.append("G7 n/a: every player with a stated figure carries an unpriced "
                     "wedge, so nothing in this round can be reconciled")
        return None
    ok = True
    for who, entries in groups.items():
        kinds = [e.get("kind") for e in entries]
        if len(entries) > 1 and set(kinds) != PARTITION:
            notes.append("G7 n/a: %s has %d figures (%s) that do not partition the "
                         "round's money -- only lost+solve does, so they cannot be summed"
                         % (who, len(kinds), kinds))
            return None
        amount = sum(e["amount"] for e in entries)
        # The pot is paid to the SOLVER on top of the letters, so it is removed from the
        # figure the calls are compared against rather than added to the calls.
        if pot and any(e.get("kind") == "solve" for e in entries):
            amount -= pot
        # Same shape as the pot: a bonus the figure already contains is not letter money,
        # so remove it from the figure rather than crediting it to the calls.
        if bonus_by_player.get(who):
            amount -= bonus_by_player[who]
        # THE FOLD IS MARKED BY THE WORDING, and the wording is what to test.
        #
        # An unconditional subtraction was tried and made money WORSE (see below). An
        # agent reading ten episodes end to end found the discriminator: `$N cash & X`
        # FOLDS the prize into the figure, while `$N and a trip` and `$N ... worth $M`
        # do NOT. 17,040 rounds use the `cash &` construction.
        #
        # NB standings fold FROM S22, not always -- `RULES.md` measures 103 FOLDED / 0
        # SEPARATE for S22-S44 but 15 / 26 for S10-S15, mixed within seasons. An earlier
        # version of this comment said "always", which is wrong for the early corpus and
        # would mislead anything built on it. `python3 math/check.py prize-folding` prints
        # the per-season table.
        #
        # THE AGENT'S `prizes` LIST IS THE BETTER WITNESS, SO TRY IT FIRST.
        #
        # The prose pattern below has a documented misfire its own comment names: "the
        # single `worth $N` in the round is subtracted from whichever figure carries the
        # `cash &` construction -- which is wrong whenever the prize was somebody else's,
        # or nobody's", and it concludes that "attributing a worth to its owner needs the
        # prose read, not a round-level pattern". The agent IS the prose read, and
        # `prizes` now carries `figure`, `player` and `state` (EXTRACTION_SPEC.md), so the
        # owner is stated rather than guessed.
        #
        # ONLY a prize this player actually BANKED can be inside their figure, which is
        # what `state: "won"` means. A `missed`, `forfeited`, `bankrupted` or `offered`
        # prize is nobody's money -- and crediting one is the error the `state` ruling
        # exists to prevent.
        #
        # The `cash &` wording test still gates it, because WHETHER the worth sits inside
        # the figure is the still-era-split prize-folding question and `prizes` does not
        # answer that. This changes WHOSE worth and HOW MUCH, not whether to fold.
        _agent_worth = 0
        for _pz in (extracted.get("prizes") or []):
            if not isinstance(_pz, dict) or _pz.get("state") != "won":
                continue
            if str(_pz.get("player") or "") != str(who):
                continue
            _f = _num(_pz.get("figure"))
            if _f:
                _agent_worth += _f
        # So subtract only when THIS player's figure is written that way.
        _worths = ["{:,}".format(_agent_worth)] if _agent_worth else \
            re.findall(r"worth \$([\d,]+)(?![\d,]*\s*cash\b)", rnd.get("prose") or "")
        # `worth $N cash & GT` is the ROUND FIGURE described, not a prize's worth: read as
        # one, it was subtracted from the player's own $N and the calls were checked
        # against $0 (census1 shard n805, ep12952, 2026-10-07). A worth followed by
        # `cash` is therefore not a prize worth.
        if len(_worths) == 1:
            _amt_txt = "{:,}".format(int(amount)) if float(amount).is_integer() else None
            if _amt_txt and re.search(r"\$%s[^.\n]{0,12}cash\s*&" % re.escape(_amt_txt),
                                      rnd.get("prose") or "", re.I):
                _w = int(_worths[0].replace(",", ""))
                # THE WORTH MUST BELONG TO THIS PLAYER, and round-level prose does not say
                # so. The single `worth $N` in the round is subtracted from whichever
                # figure carries the `cash &` construction -- which is wrong whenever the
                # prize was somebody else's, or nobody's.
                #
                # MEASURED over the seven trials: 42 figures are altered this way and FOUR
                # are driven NEGATIVE, which is impossible and therefore proof the
                # subtraction misfired. ep72078 subtracts the HAWAII trip that Tee called
                # and then bankrupted away from CHRIS's $2,350, giving -$5,250. ep139536
                # subtracts a "FEATURED ARUBA TRIP ... worth $4,700" belonging to no
                # player at all from Laurie's $3,350.
                #
                # A negative is the only misfire this can detect for certain, so it is the
                # only one refused here: the round becomes n/a for this player rather than
                # being reconciled against a figure that cannot exist. The 38 that stay
                # positive are NOT thereby correct -- they are merely undetectable this
                # way, and attributing a worth to its owner needs the prose read, not a
                # round-level pattern.
                # A CASH TOTAL IS ALWAYS A MULTIPLE OF $50, so a fold that leaves one
                # that is not subtracted the wrong quantity. Every ordinary space is a
                # multiple of $50, a bought vowel costs $250, the house floor is $1,000 and
                # every documented wedge worth is round -- so no sequence of legal payments
                # reaches $6,086 or $7,494.
                #
                # This catches four misfires the negative test could not: ep41573 ($6,386
                # less a "worth $300"), ep175 ($17,875 less $8,065), ep38458 ($22,445 less
                # $9,370) and ep40026 ($13,964 less $6,470). Against that, the eight folds
                # it leaves alone all produce round figures -- $24,308 less $5,508 is
                # $18,800, $9,884 less $8,134 is $1,750 -- which is the signature of the
                # fold working: an odd stated figure carries a prize worth, and removing
                # the right worth returns a payable cash total.
                if (amount - _w) % 50 != 0:
                    notes.append("G7 n/a: subtracting the prize worth $%d from %s's stated "
                                 "$%d leaves $%d, which is not a multiple of $50 and so "
                                 "cannot be a cash total; the worth is not theirs"
                                 % (_w, who, amount, amount - _w))
                    _NEGATIVE_FOLD.add(str(who))
                elif amount - _w < 0:
                    notes.append("G7 n/a: subtracting the prize worth $%d from %s's stated "
                                 "$%d gives a negative, so the worth is not theirs and the "
                                 "figure cannot be reconciled here" % (_w, who, amount))
                    _NEGATIVE_FOLD.add(str(who))
                else:
                    amount -= _w
        # NO UNCONDITIONAL PRIZE-WORTH SUBTRACTION, and this was MEASURED rather than assumed.
        #
        # `math/check.py prize-folding` finds every decided case FOLDED and none SEPARATE
        # across S22-S44, 100+ transitions. **That is about STANDINGS figures.** It does
        # NOT license subtracting a worth from a ROUND figure, and the two behave
        # differently:
        #
        #   * STANDINGS (`Liz: $27,819 cash & trip`)  -- fold the worth in, from S22.
        #   * ROUND (`solves for $4,650`)             -- generally do NOT.
        #
        # Subtracting the single stated worth from the round figure, attributed via the
        # prize-wedge caller, was implemented and measured on 2026-09-28: rand2 money exact
        # fell 59.4% to 58.6% and pre34 46.8% to 45.0% -- three rounds lost, none gained.
        # Every round the numeral regex caught was one whose figure does not fold.
        #
        # The case that DOES fold makes the point: ep 31970 reads "the PR solve for $11,650
        # (the trip's worth seven grand)", calls totalling exactly $4,650 -- and its worth
        # is in WORDS, so no `worth \$N` pattern reaches it. Only 15 rounds corpus-wide use
        # a word form against 12,222 numerals, so that is an edge case and not the rule.
        #
        # Conclusion: the fold splits by FIGURE KIND **and**, for standings, by era; a
        # round figure that
        # folds says so in its own prose (an explicit parenthetical). Until that marking is
        # parsed, leaving round figures alone is the accurate choice.
        def _rec(verdict, got_val):
            if residuals is not None:
                residuals.append({
                    "player": str(who), "kind": (entries[0].get("kind") if entries else None),
                    "stated": amount, "priced": got_val, "verdict": verdict,
                    "blocked_wedges": sorted(
                        {(c.get("wedge") or "?").upper()
                         for c in (extracted.get("calls") or [])
                         if c.get("player") and str(c["player"]) == str(who)
                         and not _call_money(c, rate, season, rnd.get("prose"))[1]}),
                })
        if str(who) in _NEGATIVE_FOLD:
            _rec("prize worth is not this player's -- not comparable",
                 by_player.get(str(who)))
            continue
        if str(who) in blocked:
            # A WEDGE THE PLAYER LOST PAID NOTHING, and the stated figure's KIND says so.
            #
            # `wedge_cash` refuses the Mystery Wedge because round-level prose cannot say
            # whose flip it was or whether it won -- and that refusal is right, because
            # pricing a flip that never paid invented $10,000 in ep468. But the figure's
            # own `kind` carries the missing fact: a `lost` figure IS the player
            # bankrupting, so their MW or Jackpot never paid out.
            #
            # Solved from the rounds' own totals: every `lost` MW implies exactly $0
            # (n=3) and every `lost` JACKPOT implies exactly $0 (n=2). Pricing them at
            # zero ASSERTS nothing -- if the true value were non-zero the figure would
            # simply fail to close, so a round that closes at $0 is evidence rather than
            # an assumption. Small n, and deliberately limited to these two wedges: the
            # gift tag behaves differently (its plate counts from the moment it is landed
            # on, and branded prize tags are not the modern $1,000 tag at all).
            _rescuable = {"MDW", "JACKPOT"}
            _mine = [c for c in (extracted.get("calls") or [])
                     if c.get("player") and str(c["player"]) == str(who)]
            _unpriced = [c for c in _mine
                         if not _call_money(c, rate, season, rnd.get("prose"))[1]]
            if (all(e.get("kind") == "lost" for e in entries) and _unpriced
                    and all(normalize_wedge(c.get("wedge")) in _rescuable
                            for c in _unpriced)):
                got = sum(_call_money(c, rate, season, rnd.get("prose"))[0]
                          for c in _mine
                          if _call_money(c, rate, season, rnd.get("prose"))[1])
                if got == amount:
                    notes.append("G7 note: %s's %s paid $0 because they LOST it, and the "
                                 "figure closes at zero" %
                                 (who, "/".join(sorted({normalize_wedge(c.get("wedge"))
                                                        for c in _unpriced}))))
                    _rec("closes", got)
                    continue
            _rec("blocked -- a wedge we cannot price", by_player.get(str(who)))
            continue
        got = by_player.get(str(who))
        if got is None:
            _rec("no priced calls for this player", None)
            continue
        # A LIFTED SOLVE reconciles against max(calls, floor), not against the calls.
        # A `floor_topup` is only honoured when it RECONCILES: calls + top-up must equal
        # the floor. That makes the field self-checking -- a mistaken figure fails the round
        # instead of excusing it.
        #
        # THE TOP-UP IS THE SOLVER'S, AND IT TOPS UP WHAT THEY HELD AT THE SOLVE: their
        # calls since their last bankrupt, not every call in the round. Checking it against
        # every player with a figure refused it whenever a NON-solver came first, and
        # checking it against the whole sum refused it whenever the solver had bankrupted
        # and come back -- both reported by census1 shard n703 (2026-10-07).
        _post = 0
        for _c in extracted.get("calls") or []:
            if not _c.get("player") or str(_c["player"]) != str(who):
                continue
            if _c.get("outcome") == "bankrupt":
                _post = 0
                continue
            _post += _call_money(_c, rate, season, rnd.get("prose"))[0]
        _solver = any(e.get("kind") == "solve" for e in entries)
        if (_solver and _topup is not None and floor is not None and got is not None
                and _post + _topup != floor):
            notes.append("G7 %s: floor_topup %s does not reconcile -- calls $%d plus the "
                         "top-up is not the $%d floor, so the field is refused"
                         % (who, _topup, _post, floor))
            _topup = None
            floor = house_floor(season, rnd.get("prose"), team=team) if hm and not str(hm).startswith("floor_topup") else None
        if (floor is not None and got != amount and _solver
                and (amount == max(got, floor)
                     or (set(e.get("kind") for e in entries) == {"solve"}
                         and amount == max(_post, floor)))):
            notes.append("G7 note: solve lifted to the $%d house minimum (calls earned "
                         "$%d), and the stated $%d matches" % (floor, got, amount))
            _rec("house minimum explains it", got)
            continue
        # AN UNNAMED FLOOR: the recap does not say "minimum" (`the Y for $250, to double to
        # $500`, ep48048), but the solver's figure is EXACTLY the era floor and the calls
        # earned less. G8 already accepts this shape; G7 now does too, on the exact floor
        # only, so any other shortfall still fails (census1 n23, 2026-10-14).
        _era = house_floor(season, None, team=team) if floor is None else None
        if (_era is not None and _solver and got != amount and amount == _era
                and min(got, _post) < _era):
            notes.append("G7 note: the stated $%d is exactly the era's house floor and the "
                         "calls earned $%d, so the solve was lifted though the recap does "
                         "not say so" % (amount, got))
            _rec("house minimum explains it", got)
            continue
        if got != amount and not continues_fragment:
            # A BANKRUPT SPLITS A PLAYER'S ROUND, and the figures describe the pieces.
            #
            # `got` sums ALL of the player's calls, but a `lost` figure is only the money
            # the bankrupt destroyed and a `solve` only what was earned after it. So a
            # player who bankrupts and plays on can never close against the whole sum:
            # ep31612 Dan lost $2,750 on the Express, which his calls up to the crash
            # match exactly, then earned $1,450 more -- and failed by exactly $1,450.
            # Found reading the 24 unreconciled Express rounds (2026-10-07), 10 of which
            # are this shape; it is not Express-specific.
            #
            # A RESCUE ONLY: it runs after the whole-round comparison fails and can turn a
            # failure into a close, never the reverse. A `lost` figure must equal some
            # stretch ending at one of THIS player's bankrupts (with several, the recap
            # rarely says which it quotes); a `solve` must equal the stretch after the
            # last one. Stretches with no figure stay unchecked.
            _segs, _cur = [], 0
            for c in extracted.get("calls") or []:
                if not c.get("player") or str(c["player"]) != str(who):
                    continue
                if c.get("outcome") == "bankrupt":
                    _segs.append(_cur)
                    _cur = 0
                    continue
                _cur += _call_money(c, rate, season, rnd.get("prose"))[0]
            if _segs:
                _lost = [e["amount"] for e in entries if e.get("kind") == "lost"]
                _solve = amount - sum(_lost)
                # A `lost` figure may also carry the worth of a prize the bankrupt took
                # (`lost $4,050 cash & scooter` = an $850 stretch + the $3,200 scooter,
                # census1 n2004 ep59057). The prize fold below is tried on the WHOLE
                # round, so a player who bankrupts AND plays on never reached it. Only a
                # prize the reader recorded as `bankrupted` by this player, exact match.
                _bk = [int(_num(p.get("figure"))) for p in (extracted.get("prizes") or [])
                       if isinstance(p, dict) and str(p.get("player") or "") == str(who)
                       and p.get("state") == "bankrupted" and _num(p.get("figure"))][:4]
                _bk_sums = {0} | {sum(f for i, f in enumerate(_bk) if m >> i & 1)
                                  for m in range(1, 1 << len(_bk))}
                _ok = (all(any(x - g in _segs for g in _bk_sums) for x in _lost)
                       and (not any(e.get("kind") == "solve" for e in entries)
                            or _solve == _cur
                            or (floor is not None and _solve == max(_cur, floor))))
                if _ok:
                    notes.append("G7 note: %s's figures close once the round is split at "
                                 "their bankrupt(s): stretches %s, then %d"
                                 % (who, _segs, _cur))
                    _rec("closes, split at a bankrupt", got)
                    continue
            # A FIGURE MAY CARRY THE PLAYER'S PRIZE WORTH, and the reader's `prizes` says which.
            #
            # Most round figures are cash only: 1,673 census1 figures whose player WON a
            # prize with a stated figure close without it. But 280 fail by EXACTLY the
            # worth of a prize the reader recorded for that player -- 177 won (against
            # solve figures), 101 bankrupted away (against `lost` figures: RULES.md's
            # "`lost $7,300 cash & SS` = $300 + a $7,000 certificate"). And 277 of those
            # 280 worths are PRINTED in the recap text, so the match is not circular: the
            # reader transcribed the worth, it did not back it out of the gap. Measured
            # 2026-10-07. The fold is the recapper's notation, varying round to round, which
            # is why this is a second reading tried on failure and never applied blind.
            #
            # A won prize can sit in a solve or round figure; a bankrupted one only in a
            # `lost` figure. Exact equality only.
            _won = sum(_num(p.get("figure")) or 0 for p in (extracted.get("prizes") or [])
                       if isinstance(p, dict) and str(p.get("player") or "") == str(who)
                       and p.get("state") == "won")
            _gone = sum(_num(p.get("figure")) or 0 for p in (extracted.get("prizes") or [])
                        if isinstance(p, dict) and str(p.get("player") or "") == str(who)
                        and p.get("state") == "bankrupted")
            _kinds = {e.get("kind") for e in entries}
            _folds = set()

            # EVERY COMBINATION, not only the total: a recap can fold one prize and leave
            # another out -- ep732's $27,850 holds a $15K car but not the same player's $6,499
            # trip (census1 shard n1007, 2026-10-07). Capped at 4 prizes (15 sums).
            def _subsets(state):
                figs = [int(_num(p.get("figure"))) for p in (extracted.get("prizes") or [])
                        if isinstance(p, dict) and str(p.get("player") or "") == str(who)
                        and p.get("state") == state and _num(p.get("figure"))][:4]
                out = set()
                for mask in range(1, 1 << len(figs)):
                    out.add(sum(f for i, f in enumerate(figs) if mask >> i & 1))
                return out
            _won_sums = _subsets("won") if _kinds & {"solve", "round", None} else set()
            _gone_sums = _subsets("bankrupted") if "lost" in _kinds else set()
            _folds |= _won_sums | _gone_sums
            # CELEBRITY SOLVE BONUS: the solver's printed figure normally INCLUDES it (all three
            # wave-1 shards; 46 of 48 first failures were exactly $5K/$10K/$20K). Tried as an
            # exact reading, because a few recaps print it apart (`$3K + $5K`). The reader's
            # amount wins; otherwise by round -- R1 $5,000, R2 $10,000, anything later $20,000.
            if extracted.get("_celebrity") and "solve" in _kinds:
                _cb = extracted.get("category_bonus")
                _cba = _num(_cb.get("amount")) if isinstance(_cb, dict) else None
                if not _cba:
                    _lab = re.sub(r"\s*#\d+$", "", rnd.get("label") or extracted.get("label") or "")
                    _cba = (5000 if re.fullmatch(r"(?i)round 1", _lab)
                            else 10000 if re.fullmatch(r"(?i)round 2", _lab) else 20000)
                _folds |= {_cba} | {f + _cba for f in list(_folds)}
            _folds |= {a + b for a in _won_sums for b in _gone_sums}
            # A SHOPPING SPREE'S WORTH IS PUBLISHED BY SEASON, and recaps fold it without
            # printing it: $6,000 in S33-S34 (wheeloffortunehistory season timelines, "a
            # $6,000 ... shopping spree") and $7,000 in S38 ("the Prize was a $7,000 shopping
            # spree"). census1 agrees exactly: 18 failing figures short by $6,000 in S33-S36,
            # 8 short by $7,000 in S37-S40. Tried only when the reader recorded no worth for
            # the spree, and only as an exact match, like every fold here. (2026-10-07)
            if not _won and not _gone and season:
                _spree = any(str(c.get("player") or "") == str(who)
                             and re.search(r"\bSS\b|SPREE", (c.get("wedge") or "").upper())
                             for c in extracted.get("calls") or [])
                _sw = 6000 if 33 <= season <= 36 else 7000 if 37 <= season <= 40 else None
                if _spree and _sw:
                    _folds.add(_sw)
            # TWO NOTATIONS RECAPPERS WRITE BOTH WAYS, tried the same way (on failure, exact
            # match only). A gift tag's $1,000 is sometimes LEFT OUT of a cash figure
            # (`$5,650 & Barnie's lost`) though the tag is priced into the calls; and the
            # Express crash vowel, priced free (12 rounds to 2), is sometimes charged. Each
            # reading is the minority one, so it never replaces the rule -- it only stops a
            # correctly extracted round from failing on the recapper's choice. (2026-10-07)
            _mine_calls = [c for c in extracted.get("calls") or []
                           if str(c.get("player") or "") == str(who)]
            _tags = sum(1 for c in _mine_calls if normalize_wedge(c.get("wedge")) == "GIFT TAG"
                        and c.get("outcome") in HIT_LIKE)
            if _tags:
                _folds.add(-1000 * _tags)
            if any(c.get("_express_crash") for c in _mine_calls):
                _folds.add(-250)
            # A miss whose letter is unknown may have been a bought vowel (see `_call_money`).
            _nullmiss = sum(1 for c in _mine_calls if c.get("outcome") in ("miss", "repeat")
                            and not str(c.get("letter") or "").strip() and not c.get("value"))
            if _nullmiss:
                _folds |= {-250 * k for k in range(1, _nullmiss + 1)}
            # THE S29 SEARS SECRET SANTA CERTIFICATE is a $5,000 gift card that readers record
            # as an ordinary GIFT TAG (priced at the pre-S30 flat $1,000), naming Sears only in
            # the note. Tested 2026-10-07: 4 rounds close only with it at $5,000, 1 only at
            # $1,000 -- so it is a fallback reading (+$4,000 per such call), not a reprice.
            _sears = sum(1 for c in _mine_calls if season == 29
                         and normalize_wedge(c.get("wedge")) == "GIFT TAG"
                         and c.get("outcome") in HIT_LIKE
                         and re.search(r"SEARS|SECRET SANTA", c.get("note") or "", re.I))
            if _sears:
                _folds.add(4000 * _sears)
            # A SAME-WEEK WORTH, for a player holding a prize with no worth recorded -- see
            # `same_week_worths`. Specific worths only; exact match only.
            _pz_mine = [pz for pz in (extracted.get("prizes") or []) if isinstance(pz, dict)
                        and str(pz.get("player") or "") == str(who)]
            if _pz_mine and not any(_num(pz.get("figure")) for pz in _pz_mine):
                _folds |= set(extracted.get("_week_worths") or ())
            # THE DOUBLE PLAY NOTATION VARIES: the recapper sometimes prints the spin and
            # sometimes the already-doubled figure, and the reader transcribes what is printed.
            # So the undoubled reading is a fallback, exact match only.
            _dp_half = sum(_call_money(c, rate, season, rnd.get("prose"))[0] // 2
                           for c in _mine_calls
                           if (c.get("token_used") or "").strip().upper() in ("DOUBLE PLAY", "DP")
                           and c.get("outcome") in HIT_LIKE)
            if _dp_half:
                _folds |= {-_dp_half} | {f - _dp_half for f in list(_folds)}
            # THE BARE $10K LISTED APART FROM THE CASH: `for $1,750, the $10K, and the
            # SURPRISE` (ep88088) -- the figure is the cash alone, the wedge named beside it.
            # Exact match only, like every reading here.
            _tenk = sum(_call_money(c, rate, season, rnd.get("prose"))[0] for c in _mine_calls
                        if normalize_wedge(c.get("wedge")) in ("$10K", "10K")
                        and c.get("outcome") in HIT_LIKE)
            if _tenk:
                _folds |= {-_tenk} | {f - _tenk for f in list(_folds)}
            # A PAID PUZZLER sits inside a round figure the same way a prize worth does:
            # `a $5,450 round for him` = $2,450 of calls + the $3,000 Puzzler (census1 n2109,
            # ep45135). Only the amount the reader recorded as paid, to the reader's player.
            _sp = extracted.get("second_puzzle")
            if (isinstance(_sp, dict) and _num(_sp.get("amount"))
                    and str(_sp.get("player") or "") == str(who)
                    and _sp.get("won", True) is not False):
                _spa = int(_num(_sp.get("amount")))
                _folds |= {_spa} | {f + _spa for f in list(_folds)}
            _hit = next((w for w in sorted(_folds) if got + w == amount), None)
            if _hit is not None:
                notes.append("G7 note: %s's figure differs from the calls by $%d, which a "
                             "notation the recap uses explains (a prize worth folded in, a gift "
                             "tag left out, or a charged crash vowel); calls $%d + $%d = $%d"
                             % (who, _hit, got, _hit, amount))
                _rec("closes, prize worth folded into the figure", got)
                continue
        if got != amount:
            # A SPEED-UP CONTINUING A FRAGMENT states a figure covering BOTH rounds. The
            # final spin was called mid-puzzle, so the wheel half sits in the previous
            # record and its money is inside this total -- `$4,300 = $2,700 earned in the
            # Round 4 fragment + one B at $1,600`. Three agents reported this shape
            # independently. Comparing one round's calls against a two-round figure is a
            # guaranteed false failure, so it is n/a: the check cannot be run, rather than
            # run and failed.
            if continues_fragment:
                notes.append("G7 n/a: this round continues a wheel fragment, so the "
                             "stated %d covers BOTH records while only this one's calls "
                             "(%d) are summed here" % (amount, got))
                _rec("continues a fragment -- not comparable", got)
                return None
            ok = False
            notes.append("G7 %s: calls total %d but the recap states %d (off by %d)"
                         % (who, got, amount, got - amount))
            _rec("DOES NOT CLOSE", got)
        else:
            _rec("closes", got)
    return ok


def round_money(extracted, season=None, prose=None):
    """{player: money earned this round}, or None if the round is not priced.

    Shares `_call_money` with G7 so the two gates cannot drift apart.
    """
    rate = _num(extracted.get("speed_up_rate"))
    out = collections.defaultdict(int)
    for c in extracted.get("calls") or []:
        amt, ok = _call_money(c, rate, season, prose)
        if not ok:
            return None
        if c.get("player"):
            # A BANKRUPT ZEROES THE PLAYER'S ROUND MONEY, so what they bank at the solve is
            # only what they earned after their last one. Summing straight through made G8
            # expect a bankrupt-then-solve player to bank money the wheel took (census1
            # shard n918, ep340, 2026-10-07). G8 is this function's only caller.
            if c.get("outcome") == "bankrupt":
                out[first_name(str(c["player"]))] = 0
                continue
            out[first_name(str(c["player"]))] += amt
    return out


def solver_of(extracted):
    for c in extracted.get("calls") or []:
        if c.get("outcome") == "solve" and c.get("player"):
            return first_name(str(c["player"]))
    return None


# What a call says about a TOKEN. `wedge` is what the spin landed on; `token_used` is
# one being spent, which equally proves the player had it.
_TOKEN_WEDGE = {"WC": "WC", "WILD CARD": "WC", "MDW": "MDW",
                "MILLION DOLLAR WEDGE": "MDW", "FS": "FS", "FREE SPIN": "FS",
                "DP": "DP", "DOUBLE PLAY": "DP"}


# The Free Spin TOKEN was retired around 2009. After that "FS" in a recap overwhelmingly
# means the FINAL SPIN of a Speed-Up: measured, 66% of S27-S44 mentions are the final
# spin against 1% the token, where in S10-S26 it is 27% against 25%. Reading a modern
# final spin as a token would mint one nobody ever held.
FS_TOKEN_LAST_SEASON = 26


def tokens_from_calls(extracted, season=None):
    """{player: {tokens they demonstrably obtained or spent this round}}."""
    out = collections.defaultdict(set)
    try:
        s = int(season)
    except (TypeError, ValueError):
        s = None
    fs_is_a_token = s is None or s <= FS_TOKEN_LAST_SEASON
    for c in extracted.get("calls") or []:
        who = c.get("player")
        if not who:
            continue
        w = _TOKEN_WEDGE.get((c.get("wedge") or "").strip().upper())
        # Landing on a token wedge only COLLECTS it on a correct letter.
        if w == "FS" and not fs_is_a_token:
            w = None
        if w and c.get("outcome") in HIT_LIKE:
            out[first_name(str(who))].add(w)
        # A token being SPENT is unambiguous whatever the era -- you cannot spend a
        # final spin -- so `token_used` needs no era guard.
        t = _TOKEN_WEDGE.get((c.get("token_used") or "").strip().upper())
        if t:
            out[first_name(str(who))].add(t)
    return out


# A wheel round whose prose hands the puzzle to Speed-Up mode. 225 rounds do this
# across S10-S38: the puzzle ran out of time and was finished under the same heading,
# so one round holds calls priced two different ways. The spec requires the calls after
# the transition to carry `"phase": "speed_up"`, because nothing else in the schema can
# distinguish them -- they usually have no value at all.
# The explicit HAND-OFF wording: this round's puzzle passed into speed-up mode partway
# through, so the round holds a WHEEL phase and a SPEED-UP phase under one heading.
# Reliable in either round type.
_SU_HANDOFF = re.compile(
    r"board for (?:the )?S-?U(?: mode)?|S-?U mode|S-?U time|shifted into S-?U|"
    r"(?:remaining|leftover|last) consonants? (?:were|was|are|is) worth",
    re.I)
# The RATE statement, which EVERY ordinary speed-up makes too -- 2,456 of them. Inside a
# round already typed `speed_up` it says nothing about a transition, so treating it as
# one would fail nearly every speed-up in the corpus. It only implies a transition in a
# round typed `wheel`, which has no business stating a per-consonant rate at all.
_SU_RATE = re.compile(r"[Cc]onsonants (?:were|are) worth", re.I)
# ...unless it is the recap EXPLAINING the Free Play wedge, whose rules carry the same
# words: "he/she may call any letter (including vowels; consonants are worth $500 each)"
# (ep1220, S27 -- the wedge's debut season). That is a wedge rule, not a speed-up rate,
# and it failed G10 on a Jackpot Round with no speed-up in it. (census1 n1402, 2026-10-09)
_FREE_PLAY_NEAR = re.compile(r"free\s*play", re.I)


def _su_rate(prose):
    """The first `_SU_RATE` match that is not part of a Free Play explanation, or None."""
    for m in _SU_RATE.finditer(prose):
        if not _FREE_PLAY_NEAR.search(prose[max(0, m.start() - 300):m.start()]):
            return m
    return None


class _StructuralSentinel:
    """Stands in for a regex match when the trigger came from the CALLS, not the prose."""

    @staticmethod
    def group(_n=0):
        return "a valued call in a speed_up round"


_StructuralTwoPhase = _StructuralSentinel


def _g10(rnd, extracted, notes, continues_fragment=False):
    """In a round holding BOTH phases, does every call say which phase it is in?

    A two-phase round exists under BOTH round types, and the type gets it wrong for one
    half either way:
      * typed `wheel` (247 rounds) -- an unmarked speed-up call is priced as a spin,
        INVENTING a wheel space that never came up
      * typed `speed_up` (79 rounds) -- an unmarked WHEEL call is treated as spinless,
        LOSING a real spin the prose states outright ("$300 T", "landed on $10K")
    The second case was found by an extraction agent after `phase` shipped, and it is
    why this asks for an explicit phase on EVERY call rather than only the speed-up
    ones: "unmarked" cannot be allowed to mean two different things in two kinds of
    round.

    Fires only where the SOURCE proves a transition happened, so it can never fail a
    round for lacking a phase it did not need.
    """
    rtype = rnd.get("type") or ""
    if rtype not in ("wheel", "speed_up"):
        return None
    # A SPEED-UP THAT CONTINUES A WHEEL FRAGMENT holds no wheel phase of its own: the
    # puzzle's wheel half was recorded, as the spec says, under the previous heading. Its
    # prose still narrates the handoff, which made G10 demand wheel calls here (census1
    # n1517, ep154211, 2026-10-10).
    # Exempt only when the reader put NO wheel-phase call here: 7 continuing Speed-Ups do
    # carry wheel calls of their own and pass, and they keep being checked.
    if (continues_fragment and rtype == "speed_up"
            and not any((c.get("phase") or "").strip().lower() == "wheel"
                        for c in extracted.get("calls") or [])):
        notes.append("G10 n/a: this Speed-Up continues a wheel fragment recorded under the "
                     "previous heading, so its wheel phase lives there")
        return None
    prose = rnd.get("prose") or ""
    mark = _SU_HANDOFF.search(prose) or (_su_rate(prose) if rtype == "wheel" else None)
    calls = extracted.get("calls") or []
    # A STRUCTURAL trigger, independent of how the recapper phrased anything. In a PURE
    # speed-up the rate is stated once for the round and every call carries `value: null`
    # (RULE 2), so a call WITH a value in a speed_up-typed round means a wheel phase ran.
    #
    # This exists because phrase-matching cannot be the net. The prose detector has now
    # missed a two-phase round four separate times, each a phrasing it did not cover, and
    # enumerating the ways the recapper announces the transition gives 236 DISTINCT forms,
    # most of them one-offs -- and many not transitions at all ("Pat says he won't miss the
    # speed-up music"). That is a long tail with no structure, so a fifth regex would buy
    # nothing. The agent's own transcription is the more reliable witness.
    #
    # Measured over 94 extracted speed-up rounds: it flags 7, all in the batch predating
    # the `phase` field, and one of them is the round two agents independently confirmed
    # is two-phase. Zero false positives where agents mark phases properly.
    if not mark and rtype == "speed_up" and any(c.get("value") is not None for c in calls):
        mark = _StructuralTwoPhase
    if not mark:
        return None
    if not calls:
        return None
    phases = {(c.get("phase") or "").strip().lower().replace("-", "_") for c in calls}
    # Ask ONLY for the mark that carries information. An absent `phase` already means
    # "whatever this round's type says", so the mark is needed exactly on the half the
    # type gets WRONG -- and requiring it on the other half too would fail a correct
    # extraction for not restating the default. (That is the mistake G3 used to make,
    # testing conformity to a convention instead of testing for lost information.)
    need, why = (("speed_up",
                  "its speed-up calls will be priced as wheel spins, inventing a space")
                 if rtype == "wheel" else
                 ("wheel",
                  "its wheel-phase calls will be treated as spinless, losing a real spin"))
    if need in phases or (need == "speed_up" and "su" in phases):
        return True
    notes.append("G10 this round holds a wheel phase and a speed-up phase (%r) but no "
                 "call is marked phase=%s, so %s -- see the `phase` rule in "
                 "EXTRACTION_SPEC.md" % (mark.group(0)[:40], need, why))
    return False


# A construction that LOOKS like a priced letter call and is not one. The recapper
# closes a round with the solver's total and then names the letters nobody ever called:
#
#     "he scored $5,950 (two P's and two Y's left behind, though) -- PR"
#     "SHELF LIFE OF THE PARTY for $4,350 (three F's left behind, though)"
#
# That matches the `$N (count X's)` shape the spec rules is a per-letter value, so an
# agent applying the rule literally emits a P call worth $5,950 -- a letter that was
# never called, at a figure that is the whole ROUND. 42 rounds corpus-wide carry one.
#
# It is the only place in the prose where a figure, a count and a letter sit together
# and mean nothing of the kind, so it gets a gate rather than a spec paragraph alone:
# the letters named here are provably UNCALLED, which makes this the rare fabrication
# check with a hard source witness instead of an arithmetic one.
_LEFT_BEHIND = re.compile(
    r"\$([\d,]+)\s*\(([^)]{0,120}?(?:left behind|left on the board|never called|"
    r"left up|unrevealed)[^)]{0,40})\)", re.I)
_LB_LETTER = re.compile(r"(?:\d+|one|two|three|four|five|six)\s+([A-Z])'?s")


# ---------------------------------------------------------------------------
# G12: is `value_form` RIGHT? Nothing checked it, and it is the one field whose error
# multiplies the money by the letter count.
#
# `_call_money` reads `value_form` in exactly one place and branches TOTAL vs PER LETTER, so
# a wrong form makes the round's money wrong by a factor of `count` -- and no gate noticed
# for the whole project. The `$N (count X's)` convention was read backwards for weeks and
# was caught only when an agent reconciled a round by hand.
#
# THE TEST, which is the user's principle rather than best-fit: a reading is admissible only
# if it implies a REAL wheel space for that season. `$1,100` over two T's must be $550/letter
# because no $1,100 space exists; `$900` over two T's must be $900/letter because no $450
# space exists. Where exactly ONE reading is admissible the form is DETERMINED and an agent
# contradicting it is wrong. Where both are admissible the test is silent -- it never guesses.
#
# MEASURED over the 1,233 stated multi-letter hits in the five trials: 69% uniquely
# determined, 31% ambiguous, 1% outside the documented table. Where it decides it agrees with
# the agents 98.5% (832/845), and every one of the 13 disagreements is ep97672 -- the episode
# that drove the `$N (count X's)` correction, extracted under the OLD spec. So the test
# independently reproduces a ruling it was never told, which is the strongest evidence
# available that it is sound.
_FORM_TOTAL = frozenset(("leading", "earned"))
_FORM_PER = frozenset(("trailing", "per_letter"))


def _form_implied(value, count, spaces):
    """"total", "per_letter", or None when the space set cannot decide."""
    if not spaces or not isinstance(count, int) or count < 2:
        return None
    as_total = (value % count == 0) and (value // count) in spaces
    as_per = value in spaces
    if as_total == as_per:            # both or neither -- no verdict
        return None
    return "total" if as_total else "per_letter"


def _g12(rnd, extracted, notes, season=None):
    """Does each call's `value_form` match the only reading the wheel admits?"""
    if season is None:
        return None
    try:
        import build_wheel_spaces as _bws
    except Exception:
        return None
    _label, spaces = _bws.documented_for(season)
    spaces = frozenset(spaces or ())
    if not spaces:
        return None
    # A MYSTERY ROUND carries the Mystery Wedge, whose face is $1,000 a LETTER from S22
    # (RULES.md) -- a real space for this round even where the cash table has no $1,000.
    # Readers often leave such a hit untagged (`two $1K N's`, census1 n26 ep271), and
    # without this the gate called a correct per-letter reading wrong by a factor of 2.
    if season >= 22 and "mystery" in (rnd.get("label") or extracted.get("label") or "").lower():
        spaces = spaces | {1000}
    # A round priced by a speed-up RATE is not priced off the wheel, so the space set says
    # nothing about its figures.
    if _num(extracted.get("speed_up_rate")):
        return None
    checked = bad = 0
    for c in extracted.get("calls") or []:
        if c.get("outcome") != "hit" or (c.get("wedge") or "").strip():
            continue
        form = (c.get("value_form") or "").strip().lower()
        if form not in (_FORM_TOTAL | _FORM_PER):
            continue                   # running_total or unset makes no claim to check
        v, n = _num(c.get("value")), c.get("count")
        if v is None:
            continue
        implied = _form_implied(v, n, spaces)
        said = "per_letter" if form in _FORM_PER else "total"
        # A SAME LETTER figure may carry the $1,000 bonus inside (`sl_bonus: 0` from S32,
        # spec): `SL Bonus of three B's for $2,500` is 3 x $500 + $1K, and the gate convicted
        # that correct total (census1 n27, ep167443 and nine more). But readers ALSO write
        # `sl_bonus: 0` on the round's OTHER calls, meaning "no bonus here" -- `two T's for
        # $1,600` is two $800s (ep89). `0` cannot tell the two apart, so the form passes if
        # EITHER reading makes it a real space.
        if ("sl_bonus" in c and (_num(c.get("sl_bonus")) or 0) == 0 and season >= 32
                and form in _FORM_TOTAL and v > 1000):
            if _form_implied(v - 1000, n, spaces) == said:
                implied = said
        if implied is None:
            continue
        checked += 1
        if said != implied:
            bad += 1
            notes.append(
                "G12 %s x%s = $%s is tagged %s (%s) but only %s gives a real S%s wheel "
                "space -- the money is wrong by a factor of %s"
                % (c.get("letter"), n, f"{v:,}", form, said, implied, season, n))
    if not checked:
        return None
    return bad == 0


def _g11(rnd, extracted, notes):
    """Did the agent turn a "letters left behind" aside into real calls?"""
    prose = rnd.get("prose") or ""
    banned = {}
    for m in _LEFT_BEHIND.finditer(prose):
        fig = _num(m.group(1))
        for lm in _LB_LETTER.finditer(m.group(2)):
            banned.setdefault(lm.group(1).upper(), set()).add(fig)
    if not banned:
        return None
    bad = []
    for c in extracted.get("calls") or []:
        L = (c.get("letter") or "").strip().upper()
        if L not in banned:
            continue
        # The letter is stated UNCALLED, so any call of it is wrong. Flag the
        # value-matching case explicitly -- that one is unambiguously this construction
        # being read as a call, rather than a letter the prose mentions twice.
        v = _num(c.get("value"))
        bad.append("%s%s" % (L, " at $%s (the ROUND total)" % f"{v:,}"
                             if v is not None and v in banned[L] else ""))
    if not bad:
        return True
    notes.append("G11 the prose says %s were LEFT BEHIND -- never called -- but the "
                 "extraction calls %s. That aside is a round total plus the letters "
                 "nobody reached, not a priced call; see the `left behind` rule in "
                 "EXTRACTION_SPEC.md"
                 % ("/".join(sorted(banned)), ", ".join(bad)))
    return False


# Standings group labels that stand for several players, never one ("Ladies: $0 each").
_GROUP_LABEL = re.compile(r"(?:the\s+)?(?:ladies|men|guys|gals|girls|boys|women|others|"
                          r"opposition|everyone|everybody|rest|all|both)", re.I)


def _g9(stand, acquired, notes, abandoned=False, discarded=False,
        season_num=None):
    """Does every token the standings say a player HOLDS trace back to a call?

    The mirror of G1. G1 asks what explains a letter revealed on the board; this asks
    what explains a token sitting on a player's ledge. A holding nobody acquired means
    a call was dropped -- the acquisition itself -- which no other gate would notice,
    because the letter and the money can both be perfectly consistent without it.

    Only the direction that is SOUND is checked. The standings naming a token is
    positive evidence and must be explained. The standings NOT naming one is not
    evidence of anything: the recaps mention a holding when it is dramatic and omit it
    otherwise, which is why the corpus measurement of token retention had to hedge.
    """
    if not stand:
        return None
    unexplained = []
    checked = 0
    for entry in stand:
        want = set(entry.get("holdings") or [])
        # The FS era guard has to apply to BOTH sides. `tokens_from_calls` already
        # refuses to mint a Free Spin token from a modern `FS`, which after ~S26 means
        # the FINAL SPIN -- but the STANDINGS side did not, so a modern line listing FS
        # would demand an acquisition that cannot exist. Only 2 such entries corpus-wide
        # against 682 in the token era, so this is symmetry rather than a live bug.
        if season_num is not None and season_num > FS_TOKEN_LAST_SEASON:
            want.discard("FS")
        if not want:
            continue
        checked += 1
        # The standings and the prose can spell the same player differently, and an
        # agent transcribes the prose -- ep 156949's standings say "Mark" where the
        # extraction says "Marc", which read as a dropped Wild Card acquisition.
        who = resolve_name(first_name(entry["player"]), set(acquired))
        missing = want - acquired.get(who, set())
        # A GROUP LABEL is not a player: `Ladies: $0 each (Donna had FS)` (ep69167) puts
        # Donna's Free Spin on "Ladies". When the name is no player of the episode and some
        # player did acquire the token, the holding is explained.
        if (missing and who not in acquired
                and _GROUP_LABEL.fullmatch((entry["player"] or "").strip())):
            _all = set().union(*acquired.values()) if acquired else set()
            missing -= _all
        if missing:
            unexplained.append((entry["player"], sorted(missing)))
    if not checked:
        return None
    for who, toks in unexplained:
        # Three distinct mechanisms lose an acquisition, and naming which one turns a
        # baffling failure into an actionable one. All three were invisible before
        # this gate: the letters, the board and the money can all be perfectly
        # consistent while the game state quietly diverges.
        if discarded or abandoned:
            # A round whose calls we never have CANNOT supply a provenance chain, so
            # this is unknowable rather than wrong -- exactly the G3abs principle: an
            # agent that correctly declines an unreadable round (a crossword with a
            # partial word set, per the spec) must not score worse than one that
            # guesses at it. Report it as n/a, and say which mechanism removed the
            # calls so the DISCARDED case still gets chased upstream to the splitter.
            notes.append("G9 n/a: %s holds %s and the acquisition round's calls are "
                         "unavailable (%s), so provenance is unknowable here"
                         % (who, ", ".join(toks),
                            "a round was DISCARDED -- the splitter probably merged two "
                            "rounds, which is worth fixing upstream" if discarded
                            else "an earlier round was correctly ABANDONED"))
            return None
        notes.append("G9 the standings say %s holds %s, but no call in this episode "
                     "explains how -- the acquisition call appears to have been dropped"
                     % (who, ", ".join(toks)))
    return not unexplained


def puzzler_value(season):
    """The Puzzler's payout by era (RULES.md, "THE PUZZLER'S OWN FIGURE"): $2,000 at its S15
    debut (stated on the page), $3,000 S16-S17 (pinned by standings). Toss-ups replaced it
    at S18. None outside those seasons."""
    if season == 15:
        return 2000
    if season in (16, 17):
        return 3000
    return None


def category_bonus_value(season, air_date):
    """The category bonus by era (RULES.md, "THE CATEGORY BONUS IS A REAL MECHANIC WITH AN ERA
    SERIES", from `check.py category-bonus-era`): S13 $500 through 1995-12-08 and $1,000 from
    1995-12-13; $2,000 from S14 through 1999-09-29; $3,000 from 1999-10-06 through S28. None in
    S10-S12, where $500 and $1,000 interleave with no boundary, and after S28."""
    if season is None or not air_date:
        return None
    if season == 13:
        return 500 if air_date <= "1995-12-08" else 1000 if air_date >= "1995-12-13" else None
    if 14 <= season <= 28:
        return 2000 if air_date <= "1999-09-29" else 3000 if air_date >= "1999-10-06" else None
    return None


def unpriced_bonuses(extracted, season=None, air_date=None):
    """{first_name: how many PAID category bonuses or won Puzzlers in this round have no
    amount, no stake and no era value}. `banked_extras` banks those as nothing, which is a
    silent understatement unless the caller marks the money unknown."""
    out = collections.Counter()
    _cb = extracted.get("category_bonus")
    if isinstance(_cb, dict):
        for att in _cb.get("attempts") or []:
            took = att.get("paid") if att.get("paid") is not None else att.get("won")
            if (took and att.get("player") and not _num(att.get("amount"))
                    and not _num(_cb.get("stake")) and category_bonus_value(season, air_date) is None):
                out[first_name(str(att["player"]))] += 1
    _sp = extracted.get("second_puzzle")
    if (isinstance(_sp, dict) and _sp.get("player") and _sp.get("won") is True
            and not _num(_sp.get("amount")) and not _num(_sp.get("stake"))
            and puzzler_value(season) is None):
        out[first_name(str(_sp["player"]))] += 1
    return out


def banked_extras(extracted, season=None, air_date=None):
    """{first_name: money banked from this round ON TOP of the calls}, for the amounts the
    reader recorded: a paid category bonus, a paid Puzzler, a stated Jackpot pot.

    Shared by G8 and `games.py`, so the standings check and the game summary bank the
    same money. A pot the reader did not record but the prose states is
    `unstated_jackpot_pot`, which needs the solver.
    """
    # A PAID CATEGORY BONUS IS BANKED TOO. The standings carry it, so a player who took
    # one banks more than the calls; G8 failed exactly that way on ep63075's $3K bonus
    # (census1 n1801, 2026-10-11). Only an amount the reader recorded counts.
    cbonus = collections.defaultdict(int)
    _cb = extracted.get("category_bonus")
    if isinstance(_cb, dict):
        for att in _cb.get("attempts") or []:
            took = att.get("paid") if att.get("paid") is not None else att.get("won")
            amt = _num(att.get("amount"))
            # A PAID bonus with no amount recorded pays its stake or, given the era, the
            # era's value (2026-10-15: dozens of S14-S28 games short by exactly that). G8
            # passes no season, so its behaviour is unchanged.
            if took and not amt and season is not None:
                amt = _num(_cb.get("stake")) or category_bonus_value(season, air_date)
            if took and amt and att.get("player"):
                cbonus[first_name(str(att["player"]))] += int(amt)
    # A PAID PUZZLER and a WON JACKPOT POT are banked the same way, and G8 failed on both
    # (census1 n2109 ep45135-style Puzzlers; n2109 ep112003 and n2117 ep111365 pots,
    # 2026-10-14). Only amounts the reader recorded.
    # A WON Puzzler with no amount recorded pays its stake, or, given a `season`, the era's
    # value (33 census1 rounds, S16-S17, 2026-10-15; G8 passes no season and is unchanged).
    _sp = extracted.get("second_puzzle")
    if isinstance(_sp, dict) and _sp.get("player") and _sp.get("won", True) is not False:
        amt = _num(_sp.get("amount"))
        if not amt and _sp.get("won") is True and season is not None:
            amt = _num(_sp.get("stake")) or puzzler_value(season)
        if amt:
            cbonus[first_name(str(_sp["player"]))] += int(amt)
    for e in extracted.get("stated_totals") or []:
        if e.get("kind") == "jackpot_pot" and e.get("player") and _num(e.get("amount")):
            cbonus[first_name(str(e["player"]))] += int(_num(e.get("amount")))
    return cbonus


def unstated_jackpot_pot(extracted, rnd):
    """The Jackpot pot the SOLVER banks when the round landed on the Jackpot and the reader
    recorded no `jackpot_pot` entry, read from the prose; 0 when there is none."""
    # A WON POT STATED INSIDE THE SOLVE FIGURE (`a total of $8,200 (including a $7,950
    # pot)`) is banked too. G7 subtracts it via `jackpot_pot`; G8 never added it, so the
    # solver banked $7,950 more than expected (ep46211, census1 n2308, 2026-10-14). Only
    # when the reader recorded no `jackpot_pot` entry, which `banked_extras` already adds.
    if (any((c.get("wedge") or "").strip().upper() == "JACKPOT"
            for c in extracted.get("calls") or [])
            and not any(e.get("kind") == "jackpot_pot"
                        for e in extracted.get("stated_totals") or [])):
        return int(jackpot_pot((rnd or {}).get("prose")) or 0)
    return 0


def _g8(prev_stand, stand, extracted, notes, rnd=None, season=None, final=False):
    """Does the state the recap reports MATCH the actions that led to it?

    G1-G7 all check things WITHIN a round. Nothing checked that the game's running
    state follows from the calls -- and that is exactly where two rules about what is
    at stake sat wrong for days without any gate noticing.

    The recaps close most rounds with a standings line, which is the state after that
    round: what each player has BANKED. It is parsed deterministically and never shown
    to the extraction agent, so -- like the penalty box -- it is an oracle the agent
    cannot satisfy by agreeing with itself.

    The invariant, straight from RULES.md: solving is the ONLY way banked cash grows.
    So between two adjacent rounds the solver's total must rise by exactly that round's
    money and everyone else's must not move at all.

    Compared as DELTAS, not absolutes, because the standings also carry toss-up money
    that this pipeline never extracts. Rounds with a toss-up between them are skipped.
    """
    # Same floor as G7: a solve lifted to the house minimum banks MORE than the calls
    # earned, by design, so the delta cannot be expected to equal the round's money.
    # A floor lift used to make G8 n/a outright. It predates the solver fallback below,
    # which accepts a delta equal to the floor, so it threw away checks that pass: four
    # census1 rounds the n15 house-minimum wording fix reached had passed G8 before it
    # (2026-10-11). The floor the recap names now feeds that fallback instead.
    hm = house_minimum_applied((rnd or {}).get("prose"))
    if not prev_stand or not stand:
        return None
    calls = extracted.get("calls") or []
    # A GAPPED round is missing calls by definition, and a call with NO PLAYER is money
    # that cannot be attributed to anyone, so `round_money` drops it. Either way the
    # deltas this gate compares are computed from an incomplete round and would convict a
    # correct extraction. G7 already refuses both; G8 shares `_call_money` with it and
    # must refuse them for the same reason.
    #
    # Neither case has bitten yet -- all 7 null-player rounds measured are gapped and
    # none of their calls carries a value -- but the guard is here because this exact
    # assumption has now broken three separate gates as data-preserving rules were added,
    # and finding it a fourth time by accident is not a plan.
    if ((extracted.get("ordering") or "exact") == "gapped"
            or any(c.get("outcome") == "gap" for c in calls)):
        notes.append("G8 n/a: a gapped round is missing calls, so the state it should "
                     "produce cannot be computed")
        return None
    if any(not c.get("player") for c in calls):
        notes.append("G8 n/a: this round has a call whose caller the prose never names, "
                     "so its money cannot be attributed to a player")
        return None
    money = round_money(extracted, season, (rnd or {}).get("prose"))
    if money is None:
        notes.append("G8 n/a: the round is not fully priced, so the state it should "
                     "produce is unknown")
        return None
    cbonus = banked_extras(extracted)
    before ={first_name(x["player"]): x["cash"] for x in prev_stand}
    after = {first_name(x["player"]): x["cash"] for x in stand}
    # A TWO-WORD FIRST NAME: the reader writes `Mary Ann` / `Jimmie Beth`, keyed `mary`,
    # while the standings print `Ann` / `Beth`. Re-key to the second word when that is
    # the standings' name and the first word is not (census1, 2026-10-12: eps 135744,
    # 17558, 139375, 39497 failed G8 on this alone).
    _rekey = {}
    for c in extracted.get("calls") or []:
        raw = str(c.get("player") or "").strip()
        words = raw.split()
        if len(words) == 2 and "&" not in raw:
            f, l = first_name(words[0]), first_name(words[1])
            if l in after and f not in after:
                _rekey[f] = l
    if _rekey:
        money = {_rekey.get(k, k): v for k, v in money.items()}
    # A standings entry naming a PRIZE cannot be compared as cash. The recaps keep
    # prizes separate in most lines but fold a prize's VALUE into the figure in others
    # -- one player "banked" $6,534 having called no letters at all, that being the
    # worth of a Maui package. RULES.md records the inconsistency; here it means n/a.
    priced = {first_name(x["player"]) for x in stand if x.get("prize")}
    priced |= {first_name(x["player"]) for x in prev_stand if x.get("prize")}
    who_solved = solver_of(extracted)
    who_solved = _rekey.get(who_solved, who_solved)
    _pot = unstated_jackpot_pot(extracted, rnd)
    if who_solved and _pot:
        cbonus[who_solved] += _pot
    ok = True
    checked = 0
    for who, now in after.items():
        if who not in before or who in priced:
            continue
        checked += 1
        delta = now - before[who]
        want = (money.get(who, 0) if who == who_solved else 0) + cbonus.get(who, 0)
        if delta != want and who == who_solved:
            # THE SOLVER CAN BANK MORE THAN THE CALLS, in two documented ways, and G7 already
            # accepts both: a prize won on the solve is folded into the standings cash (from
            # S22, RULES.md), and a short solve is lifted to the house minimum. Tried only
            # after the plain comparison fails, exact match only -- census1 batch n10 failed
            # G8 mostly on Prize Puzzle trips (`banked +7,250, the calls say +1,250`).
            figs = [int(_num(pz.get("figure"))) for pz in (extracted.get("prizes") or [])
                    if isinstance(pz, dict) and pz.get("state") == "won"
                    and first_name(str(pz.get("player") or "")) == who and _num(pz.get("figure"))][:4]
            alts = {sum(f for i, f in enumerate(figs) if m >> i & 1) for m in range(1, 1 << len(figs))}
            if extracted.get("prizes") and not figs and any(
                    isinstance(pz, dict) and pz.get("state") == "won"
                    and first_name(str(pz.get("player") or "")) == who
                    for pz in extracted.get("prizes")):
                alts |= set(extracted.get("_week_worths") or ())
            # The floor the recap NAMES wins over the era table, as in G7 (`house_floor`).
            fl = house_floor(season, (rnd or {}).get("prose") if hm else None)
            # A TEAM floor is twice the single floor, and a team solving for $1,200-$1,900
            # is lifted to it too -- so each floor is tested against its own threshold
            # (census1 eps 35127, 33954 failed when only `want < fl` was allowed).
            # The floor lifts the solve MONEY only; a paid category bonus sits on top of it
            # (ep107384: the $200 S13 floor plus a $1,000 bonus banked $1,200).
            _m, _cb = money.get(who, 0), cbonus.get(who, 0)
            if delta in {want + a for a in alts} or (fl and any(
                    _m < f and delta == f + _cb for f in (fl, 2 * fl))):
                continue
        # THE GAME'S LAST STANDINGS INCLUDE THE END-OF-GAME HOUSE MINIMUM: a contestant who
        # finishes below the floor is credited the floor (ep1554's Teddy, $0 to $1,000 after
        # Round 4 without solving). Measured: this was the largest share of the failures when
        # G8 began comparing across toss-ups (2026-10-11). Last money round only, exact only.
        if final and delta != want and who != who_solved:
            _fl = house_floor(season, None)
            if _fl and before[who] < 2 * _fl and now in (_fl, 2 * _fl) and now > before[who]:
                continue
        if delta != want:
            ok = False
            notes.append("G8 %s banked %+d but the calls say %+d" % (who, delta, want))
    if not checked:
        notes.append("G8 n/a: every player in these standings carries a prize, whose "
                     "value the recaps sometimes fold into the cash figure")
        return None
    return ok


_TU_STAKE = re.compile(r"\$\s?(\d[\d,]*)\s*(K)?", re.I)


_TU_NUMBERED = re.compile(r"^\s*toss-?\s?up\s*#\s*[12]\b", re.I)
_TU_TIEBREAK = re.compile(r"tie-?\s?break", re.I)


def unstaked_tossup_value(label, season):
    """The published value of a toss-up whose label names no stake, or None.

    From the Wheel of Fortune History Wiki's Toss-Ups page (the user, 2026-10-15):
    - Season 18, the first season of toss-ups: two of them, `Toss-Up #1` before the
      interviews and `#2` before Round 4, "Both were valued at $1,000."
    - A TIEBREAKER toss-up "had no additional cash value" the first two times (2003-03-13,
      S20; 2006-03-02, S23), and was worth $1,000 the third (2016-05-25, S33).
    """
    if season is None:
        return None
    if _TU_TIEBREAK.search(label or ""):
        return 0 if season < 33 else 1000
    if season == 18 and _TU_NUMBERED.search(label or ""):
        return 1000
    return None


def tossup_money(er, season=None):
    """{winner: stake} for one toss-up the reader extracted, or None if it cannot be priced.

    The stake comes from the label (`$1K Tossup`, `$2,000 Toss-Up`), or, given a `season`,
    from `unstaked_tossup_value` when the label names none; the winner from the reader's
    single `correct_buzz`. Anything else -- no stake, no winner, two winners (a Triple
    Toss-Up), an unclear round -- is None, and the caller gives up."""
    if not er or er.get("unclear"):
        return None
    m = _TU_STAKE.search(er.get("label") or "")
    if m:
        stake = int(m.group(1).replace(",", "")) * (1000 if m.group(2) else 1)
    else:
        stake = unstaked_tossup_value(er.get("label"), season)
        if stake is None:
            return None
    # On team weeks a reader records a toss-up won by a team the page does not split as
    # `player: null, team: <label>` (census1 n1907, 2026-10-12), so read the team too.
    wins = [b.get("player") or b.get("team") for b in er.get("buzzes") or []
            if b.get("outcome") == "correct_buzz" and (b.get("player") or b.get("team"))]
    if len(wins) > 1:
        return None
    return {first_name(wins[0]): stake} if wins else {}


TRIPLE_PER_PUZZLE = 2000      # every Triple Toss-Up puzzle, every era (RULES.md)
TRIPLE_SWEEP_BONUS_FROM = 39  # the $4,000 sweep bonus, first awarded 2021-09-13
TRIPLE_SWEEP_BONUS = 4000
FRENZY_PER_PUZZLE = 1000      # Fortune Frenzy, S44 on (RULES.md, "Toss-ups")


def multi_tossup_money(er, season):
    """{winner: money} for a Triple Toss-Up or a Fortune Frenzy, or None if it cannot be priced.

    Both hold several puzzles, each with its own buzzes, in the reader's `puzzles` list.
    - Triple Toss-Up: $2,000 a puzzle; a player who takes all three gets a $4,000 bonus
      from S39 ($10,000 in all), and no bonus before ($6,000). A list that is not three
      puzzles is not priced, since a missing puzzle could hide a sweep.
    - Fortune Frenzy: $1,000 a puzzle, S44 on.
    A puzzle with two correct buzzes, an unclear round, or no season (no era rule applies)
    is None. A puzzle nobody solved pays nobody."""
    if not er or er.get("unclear") or season is None:
        return None
    label = er.get("label") or ""
    frenzy = "FRENZY" in label.upper()
    if not frenzy and "TRIPLE" not in label.upper():
        return None
    puzzles = er.get("puzzles")
    if not puzzles or (not frenzy and len(puzzles) != 3) or (frenzy and season < 44):
        return None
    per = FRENZY_PER_PUZZLE if frenzy else TRIPLE_PER_PUZZLE
    won = collections.Counter()
    solvers = []
    for pz in puzzles:
        # A TEAM WEEK prices by the TEAM when the reader gives one: its partners' names differ
        # ("Matt", "Matt", "Wally" for the Chamberses), and keying by them both split one team's
        # money and hid a sweep from the bonus below (2026-10-19, ep170353, ep148456)
        wins = [b.get("team") or b.get("player") for b in pz.get("buzzes") or []
                if b.get("outcome") == "correct_buzz" and (b.get("player") or b.get("team"))]
        if len(wins) > 1:
            return None
        if wins:
            won[first_name(wins[0])] += per
            solvers.append(first_name(wins[0]))
    if (not frenzy and season >= TRIPLE_SWEEP_BONUS_FROM and len(solvers) == 3
            and len(set(solvers)) == 1):
        won[solvers[0]] += TRIPLE_SWEEP_BONUS
    return dict(won)


def bridge_tossups(order, types, i, ep_stand, result):
    """The candidate standings BEFORE money round `order[i]`, carried across the toss-ups.

    G8 compares a money round's standings with the previous round's, and used to give up
    whenever a toss-up sat between -- 1,396 unchecked census1 money rounds had standings
    after them and a toss-up before (2026-10-11). Readers record each toss-up's winner, and
    the stake is in its label, so the earlier standings plus the toss-up money IS the state
    before this round. With no money round earlier, every player starts at $0. Returns None
    whenever any step is unknown, which leaves G8 n/a exactly as before."""
    by_label = {_norm_label(x.get("label")): x for x in result.get("rounds") or []}
    stakes = []
    j = i - 1
    while j >= 0 and types.get(order[j]) == "toss_up":
        m = tossup_money(by_label.get(_norm_label(order[j])))
        if m is None:
            return None
        if m:
            stakes.append(m)
        j -= 1
    if j >= 0 and types.get(order[j]) not in ("wheel", "speed_up"):
        return None
    if j >= 0:
        base = ep_stand.get(order[j])
        if not base:
            return None
        base = [dict(x) for x in base]
    else:
        base = [{"player": x["player"], "cash": 0} for x in ep_stand.get(order[i]) or []]
        if not base:
            return None
    names = {first_name(x["player"]) for x in base}
    if any(w not in names for m in stakes for w in m):
        return None          # a winner the standings do not name: cannot place the money
    # THE RECAPPER'S STANDINGS DO NOT RELIABLY INCLUDE A TOSS-UP WHEN IT HAPPENS: ep1526's
    # Duttons win the $3K toss-up before Round 4, yet the standings after Round 4 still show
    # their $2,000 and the $3,000 appears a line later. Assuming it was included failed 136
    # rounds, mostly by exactly one stake. So each toss-up's money may be in or not yet in
    # the standings: one candidate per combination (at most 8), each an EXACT comparison.
    out = []
    for mask in range(1 << len(stakes)):
        add = collections.Counter()
        for k, m in enumerate(stakes):
            if mask >> k & 1:
                add.update(m)
        out.append([dict(x, cash=(x.get("cash") or 0) + add.get(first_name(x["player"]), 0))
                    for x in base])
    return out


def _g2(rnd, calls, notes, extracted=None):
    if rnd.get("type") != "wheel" or not calls:
        return None
    # A round whose FINAL SPIN is called mid-way plays its tail under Speed-Up
    # rotation, where control passes after EVERY call, hits included. Applying the
    # wheel rule ("you keep calling until something ends your turn") to that tail
    # convicts a correct extraction: the last wheel run legitimately ends on a HIT,
    # because the bell cut it short rather than the contestant losing the turn.
    # `speed_up_rate` on the round is the agent's marker that the transition happened.
    if (extracted or {}).get("speed_up_rate") is not None:
        notes.append("G2 n/a: this round converts to a Speed-Up mid-way, so its tail "
                     "rotates after every call and the wheel rule does not apply")
        return None
    # A call with NO player is a letter the BOARD proves was called while the prose
    # names no caller -- kept deliberately, with `inferred: ["player","order"]`, rather
    # than dropped (see the revealed-letter rule in EXTRACTION_SPEC.md). Its position in
    # the sequence is a guess, so it inserts a phantom turn boundary: the run before it
    # appears to end on a hit, and the null call itself appears to be a player who takes
    # one call and stops. Turn accounting therefore cannot be evaluated here, and
    # FAILING it would punish the extraction for keeping the letter -- the same mistake
    # as scoring an honest abstention, which G3abs exists to avoid.
    if any(not c.get("player") for c in calls):
        notes.append("G2 n/a: this round carries a call whose caller the prose never "
                     "names, so the turn sequence is admittedly incomplete")
        return None
    ok = True
    rs = runs(calls)
    for idx, (player, group) in enumerate(rs[:-1]):
        last = group[-1]
        # Free Play (S27-S38) and a Free Spin token (to S26) waive the penalty, so the
        # run legitimately continues past a miss. See math/RULES.md.
        if last.get("penalty_waived") or last.get("outcome") == "gap":
            continue
        # A run that ends where a GAP begins is cut off by missing calls, not broken.
        nxt = rs[idx + 1][1][0] if idx + 1 < len(rs) else None
        if nxt is not None and nxt.get("outcome") == "gap":
            continue
        if last.get("outcome") not in TERMINAL:
            ok = False
            notes.append("G2 %s turn ends on %r but control passed"
                         % (player, last.get("outcome")))
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--results", required=True)
    ap.add_argument("--structure",
                    default=str(pathlib.Path(__file__).resolve().parent /
                                "data" / "local" / "andynwof" / "structure.ndjson"))
    ap.add_argument("--compendium", action="store_true",
                    help="supply an answer from the Compendium fill for any task round "
                         "that lacks one, and report how many rounds it changed. OFF by "
                         "default and deliberately so: the fill lives in a gitignored "
                         "file, so a machine without it would otherwise report different "
                         "gate results for the same run, silently.")
    args = ap.parse_args()

    tasks = {}
    for p in pathlib.Path(args.tasks).glob("task_*.json"):
        t = json.loads(p.read_text(encoding="utf-8"))
        tasks[t["episode_id"]] = t

    # THE COMPENDIUM FILL, opt-in. Task files are sha-checked by `snapshot_run`, so an
    # answer cannot be retro-fitted into them without stranding every saved result; it is
    # injected here at validation time instead. The point is the rounds that have NO
    # answer and NO board -- 314 of the 326 gridless crosswords -- which are ungateable
    # today and which this makes checkable for the first time.
    supplied = collections.Counter()
    if args.compendium:
        fill = (pathlib.Path(__file__).resolve().parent / "data" / "local" /
                "compendium" / "answers_filled.csv")
        if not fill.exists():
            sys.exit("--compendium given but %s is missing; run "
                     "fill_answers_from_compendium.py first" % fill)
        import csv as _csv
        by_key = {}
        with fill.open(encoding="utf-8") as fh:
            for r in _csv.DictReader(fh):
                if r.get("source") == "compendium":
                    by_key[(r["episode_id"], r["round_label"], r["puzzle_idx"])] = r["answer"]
        for eid, t in tasks.items():
            rounds = t.get("rounds") or []
            for i, rnd in enumerate(rounds):
                if rnd.get("known_answer") or rnd.get("known_answers"):
                    continue
                # NEVER inject into a wheel FRAGMENT. When the final spin lands mid-round
                # the puzzle is played half on the wheel and half under Speed-Up rules,
                # and the fragment has no answer OF ITS OWN -- its answer is the
                # continuation's, which the agent extracts against `carried_answer`. The
                # Compendium lists that position's puzzle separately, so injecting it
                # hands the fragment a DIFFERENT puzzle's answer.
                #
                # Caught by the re-gate rather than by inspection: ep 111757's Round 4 is
                # such a fragment, and the fill gave it `FRACTIONS`, which turned a round
                # that had passed G6 into two failures (H and P "not in the answer").
                # Exactly the direction this pass was meant to surface -- it just found a
                # defect in the fill instead of in the extraction.
                nxt = rounds[i + 1] if i + 1 < len(rounds) else None
                if nxt is not None and torn_continuation(rnd, nxt):
                    supplied["skipped: wheel fragment"] += 1
                    continue
                got = by_key.get((str(eid), rnd.get("label") or "", "0"))
                if not got:
                    continue
                # A CROSSWORD has no single answer string -- it is a word SET, and the
                # Compendium stores it as space-separated words. Putting that in
                # `known_answer` is a category error: G1 would be comparing a GRID against
                # a concatenated string, which it rightly refuses, so all seven injected
                # crossword rounds in `rand2` went n/a instead of becoming gateable. It
                # goes in `crossword_words`, which is the field built for exactly this and
                # which tests MEMBERSHIP.
                if "crossword" in rp.round_format(rnd.get("label"),
                                                  rnd.get("category")).split("|"):
                    rnd["crossword_words"] = got.split()
                    supplied["crossword word set"] += 1
                else:
                    rnd["known_answer"] = got
                    supplied[rnd.get("type") or "?"] += 1

    pb, pb_pairs, pb_raw = {}, {}, {}
    stands, round_order = {}, {}
    # A WHOLE-EPISODE run's task rounds carry NO `prose`, and every prose-dependent rule
    # in G7 was therefore silently inert there -- the Jackpot pot, the house floor, the
    # prize fold, and the prose argument to `wedge_cash`. MEASURED: 4 of 36 runs
    # (`era1`, `fix1`, `spec1`, `we1` -- 2,377 rounds) have no round-level prose at all,
    # and those four are exactly the whole-episode runs, which is the mode the FULL RUN
    # uses. ep46597's Jackpot Round failed G7 by exactly its $10,350 pot for this reason.
    #
    # The round's OWN body is the right source and it is already in hand here. NOT the
    # task's `episode_text`: `house_minimum_applied` searching a whole episode would fire
    # the floor for EVERY round in it, which is a far worse error than the one being
    # fixed.
    prose_by_round = {}
    # TEAM-NESS MUST COME FROM THE STRUCTURE, NOT THE TASK FILE, and this was wrong in
    # exactly the way the missing `prose` was.
    #
    # `is_team_episode` reads the STANDINGS roster, and a task round carries no standings --
    # so `is_team_episode(task["rounds"])` saw an empty roster and returned False for EVERY
    # episode, in every run. The $2,000 team floor from S23 was therefore never applied.
    # MEASURED: 663 episodes are team episodes by structure (10.4% of the corpus, 4,975
    # rounds), and 1,448 team-episode task files sit in the runs already validated.
    #
    # Found while validating the rule-coverage ledger's discrimination test against a known
    # positive: ep39356's gift-tag round would not close, and the reason was its solve being
    # lifted to the TEAM floor of $2,000 rather than $1,000. Its contestants are literally
    # named `S&W`, `J&C` and `Laminacks`.
    #
    # NB a NARROWER check than the prose one would not have caught this: the validator does
    # not read a missing KEY here, it calls a HELPER with an object lacking the key the
    # helper needs. A key-by-key audit of `rnd.get(...)` reports nothing.
    team_by_episode = {}
    for line in pathlib.Path(args.structure).open(encoding="utf-8"):
        d = json.loads(line)
        if d["penalty_box"]:
            pb[d["id"]] = {l for rec in d["penalty_box"].values()
                           for l, _ in rec.get("duds", [])}
            # The penalty box stores (letter, PLAYER). Keeping the player lets G4
            # verify WHO missed what, which plain letter-set comparison throws away
            # and which is exactly what per-player strategy analysis rests on.
            pb_pairs[d["id"]] = {(l.upper(), first_name(pl))
                                 for rec in d["penalty_box"].values()
                                 for l, pl in rec.get("duds", [])}
            # the raw names too, so a game whose contestants collide on a first-name key can
            # be re-keyed with the same aliases as the reader's result (`games.alias_plan`)
            pb_raw[d["id"]] = [(l.upper(), pl) for rec in d["penalty_box"].values()
                               for l, pl in rec.get("duds", [])]
        # The standings line is the game's STATE after each round. Parsed here, from
        # the structure, so the extraction agent never sees it -- an oracle it cannot
        # satisfy by agreeing with itself, exactly like the penalty box above.
        stands[d["id"]] = {}
        order = []
        team_by_episode[str(d["id"])] = rp.is_team_episode(d["rounds"])
        prose_by_round[str(d["id"])] = {}
        for r in d["rounds"]:
            order.append((r["label"], r["type"]))
            if r.get("body"):
                prose_by_round[str(d["id"])].setdefault(r["label"], r["body"])
            st = rp.parse_standings(r["body"] or "")
            if st:
                stands[d["id"]][r["label"]] = st
        round_order[d["id"]] = order

    res = [p for p in pathlib.Path(args.results).glob("*.json")
           if not p.name.startswith("_")]
    counts = collections.Counter()
    per_agent = collections.defaultdict(collections.Counter)
    failures = []
    round_rows = []              # one status row per round -> _round_status.ndjson
    na_rows = []                 # rounds a gate could not examine, plus commentary
    na_reasons = collections.Counter()   # WHY, normalised -- the diagnostic nothing kept
    # Shared across result files so an episode extracted by TWO agents (see `--overlap`)
    # contributes its rounds to the representation count exactly once.
    counted_rounds = {}
    not_extracted_seen = set()
    # Rounds covered by a DETERMINISTIC pipeline rather than by the LLM pass. Without this,
    # every toss-up read as "not extracted" even after extract_tossups.py covered 81% of
    # them -- the validator only ever sees agent output, so its message was wrong about
    # rounds that ARE in the dataset, just in a different file.
    #
    # EVERY deterministic pipeline is listed here, not just the toss-up one. The bonus
    # pipeline (`extract_bonus_rounds.py`, 6,154 rounds) shipped and was never added, so
    # its rounds kept reporting as "no pipeline yet, the spec says skip" -- a message that
    # was true when written and silently became false, understating representation by the
    # whole bonus column. A LIST is the fix rather than a second copy of the loader: the
    # next pipeline is one line here instead of another block to forget.
    deterministic = set()
    _shared = pathlib.Path(__file__).resolve().parent / "data" / "shared"
    _sources = [_shared / "tossups_andynwof.csv",
                _shared / "bonus_rounds_andynwof.csv"]
    import csv as _csv
    for _src in _sources:
        if not _src.exists():
            continue
        with _src.open(encoding="utf-8") as _fh:
            for _r in _csv.DictReader(_fh):
                deterministic.add((int(_r["episode_id"]), _r["round_label"]))

    for p in res:
        try:
            r = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            counts["unparseable_output"] += 1
            failures.append({"file": p.name, "error": "invalid JSON: %s" % e})
            continue
        eid = r.get("episode_id")
        agent = r.get("agent") or p.stem.split("_")[0]
        task = tasks.get(eid)
        if not task:
            counts["unknown_episode"] += 1
            continue
        # TWO CONTESTANTS ON ONE FIRST-NAME KEY (`A & J`/`J & A`): `first_name` would pool
        # their money and their misses, so the game is re-keyed with the SAME aliases the
        # summary uses (`games.alias_plan`) -- the reader's names, the penalty box's and the
        # standings' alike, so every gate compares like with like (2026-10-20, 8 games)
        import games as _games
        _plan = _games.alias_plan(r)
        if _plan:
            _to = _plan[0]
            r = _games._rename(r, _to)
            if eid in pb_raw:
                pb_pairs[eid] = {(l, first_name(_to(pl))) for l, pl in pb_raw[eid]}
            if eid in stands:
                stands[eid] = _games._rename(stands[eid], _to)
            counts["roster_aliased"] += 1
        # DISTINCT episodes, not result FILES -- with --overlap two files describe one
        # episode, and this read 34 for a 30-episode trial.
        if eid not in counted_rounds:
            counts["episodes"] += 1

        all_misses = set()
        all_miss_pairs = set()
        ep_tokens = collections.defaultdict(set)
        ep_abandoned = any(x.get("unclear") for x in r.get("rounds", []))
        _labels = {x["label"] for x in task["rounds"]}
        ep_discarded = any(x.get("label") not in _labels for x in r.get("rounds", []))
        seen_labels = set()
        # DEDUPE ACROSS AGENTS. With `--overlap`, two agents deliberately extract the same
        # episode, and counting its rounds once per RESULT FILE inflated the denominator --
        # 277 task rounds where the trial has 253. Representation is a property of the
        # EPISODE set, not of how many readings we took, so an (episode, round) pair is
        # counted once however many agents returned it.
        counted = counted_rounds.setdefault(eid, set())
        # TEAM-NESS IS AN EPISODE PROPERTY, so it is derived ONCE here rather than per
        # round: it reads every round's standings, so computing it inside the loop would be
        # quadratic in the episode's round count for an answer that cannot change.
        # From the STRUCTURE (see team_by_episode above). The task-round form it replaced
        # was unconditionally False.
        _team_ep = team_by_episode.get(str(eid))
        if _team_ep is None:
            _team_ep = rp.is_team_episode(task.get("rounds"))
        # `walk_rounds` supplies each round's body where the task carries none (a
        # whole-episode run) -- see `round_prose`.
        for rnd, er, carried in walk_rounds(task, r, structure=args.structure):
            if rnd:
                seen_labels.add(rnd.get("label"))
            if rnd.get("_recovered"):
                # NO LONGER A DISCARD, and the previous behaviour here was the pipeline
                # throwing away extraction it had already paid for. The agent read prose the
                # slicer handed it, found a round the slicer had absorbed into a neighbour,
                # and reported it correctly -- and this branch dropped every call in it.
                #
                # It is still a FAILURE row, because a round only the agent can see is a
                # defect in the SPLITTER and has to be findable in a 6,377-episode run. What
                # changes is that the calls now survive, carrying `round_source: recovered`
                # so nothing can mistake a self-consistent round for an independently
                # checked one.
                #
                # The old note told the reader to add a pattern to ROUND_PATTERNS, rebuild
                # and re-export. That advice was the treadmill: each novel heading bought one
                # more pattern and the next one still lost its round silently. 262 rounds were
                # recovered on 2026-10-01 by fixing header SHAPES instead, and `split_rounds`
                # now reports `suspect_headers` so an unrecognised one is never silent again.
                counts["slicer_missed_round"] += 1
                failures.append({
                    "file": p.name, "episode": eid, "round": er.get("label"),
                    "notes": ["SLICER MISSED THIS ROUND: the task file has no round labelled "
                              "%r, and its %d calls are KEPT as round_source=recovered. The "
                              "splitter absorbed it into a neighbour -- check "
                              "`suspect_headers` on this episode's rounds, and see "
                              "math/check.py round-headers."
                              % (er.get("label"), len(er.get("calls") or []))]})
            if (eid, er.get("label")) not in counted:
                counted.add((eid, er.get("label")))
                counts["rounds"] += 1
            counts["ord_" + str(er.get("ordering") or "unset")] += 1
            for c in (er.get("calls") or []):
                inf = c.get("inferred")
                if inf:
                    for kind in (inf if isinstance(inf, list) else [inf]):
                        counts["inferred_" + str(kind)] += 1
                if c.get("outcome") == "gap":
                    counts["gap_markers"] += 1
            g1, g2, notes = validate_round(rnd, er, carried)
            if carried:
                notes.append("G1 note: pooled %d hit(s) from the wheel fragment this "
                             "Speed-Up continues" % len(carried))
            # A CROSSWORD is a GRID of interlocking words that SHARE cells, so a
            # letter's board-cell count is not its count across the word set -- GUM
            # and MAIL share one M. Comparing a recorded count against a concatenated
            # word set therefore fails on correct extractions; three rounds failed
            # exactly this way. The board, which G1 already uses, is the right check.
            ans_g6 = rnd.get("known_answer") or rnd.get("carried_answer")
            # G6 counts against the SAME answer G1 resolved: the reader's, when it differs from
            # the splitter's and fits the printed board (see the ANSWER CONFLICT rule in
            # `validate_round`). Before, G6 kept the splitter's answer and failed 4 correct
            # counts in ep45186 that G1 had already accepted.
            _pa = (er.get("prose_answer") or "").strip()
            if (ans_g6 and _pa and _pa.upper().rstrip(".!?") != ans_g6.strip().upper().rstrip(".!?")
                    and _fits_board(_pa.upper(), rnd.get("board_states"))):
                ans_g6 = _pa
            # Was `"crossword" in label`, which is LABEL-ONLY and so missed 17 rounds
            # that are crosswords by CATEGORY (plus one `Crossowrd` typo) -- G6 was being
            # applied to them when it cannot be. One shared detector now, in recap_parse,
            # reading label AND category; `math/check.py crossword` is its regression test.
            if "crossword" in rp.round_format(rnd.get("label"),
                                              rnd.get("category")).split("|"):
                ans_g6 = None
                counts["G6_na_crossword"] += 1
            if ans_g6:
                up = ans_g6.upper()
                for c in (er.get("calls") or []):
                    if c.get("outcome") not in HIT_LIKE:
                        continue
                    L, cnt = c.get("letter"), c.get("count")
                    if not L or not isinstance(cnt, int) or cnt <= 0:
                        continue
                    if cnt == up.count(str(L).upper()):
                        counts["G6_pass"] += 1
                    else:
                        counts["G6_FAIL"] += 1
            # G8 compares the STATE the recap reports against the actions recorded.
            # Deltas only, and only between ADJACENT wheel rounds -- a toss-up between
            # them carries money this pipeline never extracts.
            ep_stand = stands.get(eid, {})
            order = [lbl for lbl, _ in round_order.get(eid, [])]
            types = dict(round_order.get(eid, []))
            prev_stand = None
            _bridged = None
            # NORMALISE BEFORE LOOKING UP, because the spec TELLS the extractor to copy the
            # heading VERBATIM, category and all -- and `order`/`stands` are keyed on the
            # SPLITTER's shorter labels. Comparing raw strings therefore punished a shard for
            # obeying the spec, and silently: the round simply found no standings, so G8 and
            # G9 went n/a with no failure row. `_norm_label` exists for exactly this and was
            # applied in `walk_rounds` but not here.
            #
            # MEASURED: 130 of 8,804 extracted rounds match only after normalisation, and
            # they are concentrated in the shards that followed the verbatim instruction --
            # one shard measured G8 0/0 and G9 0/0 across its 25 rounds with verbatim labels,
            # against G8 1/1 and G9 4/4 with the labels truncated at the first colon, nothing
            # else moving.
            _norm_order = {_norm_label(l): l for l in order}
            _lbl_raw = er.get("label")
            lbl = _norm_order.get(_norm_label(_lbl_raw), _lbl_raw) if _lbl_raw else _lbl_raw
            if lbl in order:
                i = order.index(lbl)
                if i > 0 and types.get(order[i - 1]) in ("wheel", "speed_up"):
                    prev_stand = ep_stand.get(order[i - 1])
                elif i > 0 and types.get(order[i - 1]) == "toss_up":
                    _bridged = bridge_tossups(order, types, i, ep_stand, r)
            # Token provenance accumulates ACROSS the episode: a Wild Card shown in
            # the standings may have been collected two rounds earlier.
            for who_, toks_ in tokens_from_calls(er, task.get("season")).items():
                ep_tokens[who_] |= toks_
            # An ABANDONED round loses its calls, and with them any token collected
            # in it -- which then goes unexplained for every LATER round. That is a
            # real cost of abandoning a round and nothing else surfaces it.
            g9 = _g9(ep_stand.get(lbl), ep_tokens, notes, ep_abandoned, ep_discarded,
                     season_num=_num(task.get("season")))
            if g9 is None:
                counts["G9_na"] += 1
            elif g9:
                counts["G9_pass"] += 1
                per_agent[agent]["G9_pass"] += 1
            else:
                counts["G9_FAIL"] += 1
                per_agent[agent]["G9_FAIL"] += 1
            g12 = _g12(rnd, er, notes, season=_num(task.get("season")))
            if g12 is None:
                counts["G12_na"] += 1
            elif g12:
                counts["G12_pass"] += 1
                per_agent[agent]["G12_pass"] += 1
            else:
                counts["G12_FAIL"] += 1
                per_agent[agent]["G12_FAIL"] += 1
            g11 = _g11(rnd, er, notes)
            if g11 is None:
                counts["G11_na"] += 1
            elif g11:
                counts["G11_pass"] += 1
                per_agent[agent]["G11_pass"] += 1
            else:
                counts["G11_FAIL"] += 1
                per_agent[agent]["G11_FAIL"] += 1
            _final = bool(lbl in order and not any(
                types.get(x) in ("wheel", "speed_up") for x in order[order.index(lbl) + 1:]))
            if _bridged:
                # Bridged across toss-ups: a pass under ANY candidate passes; a failure
                # reports the CLOSEST candidate's notes (fewest disagreements) -- the first
                # one blamed a toss-up winner whose money the standings did include.
                g8, _bn = None, []
                for _cand in _bridged:
                    _n = []
                    _v = _g8(_cand, ep_stand.get(lbl), er, _n, rnd,
                             season=_num(task.get("season")), final=_final)
                    if _v:
                        g8, _bn = True, _n
                        break
                    if _v is False and (g8 is not False or len(_n) < len(_bn)):
                        g8, _bn = False, _n
                    elif g8 is None and _v is None and not _bn:
                        _bn = _n
                notes.extend(_bn)
                if g8 is not None:
                    notes.append("G8 note: compared across toss-ups, each toss-up's money "
                                 "allowed in or not yet in the standings")
            else:
                g8 = _g8(prev_stand, ep_stand.get(lbl), er, notes, rnd,
                         season=_num(task.get("season")), final=_final)
            if g8 is None:
                counts["G8_na"] += 1
            elif g8:
                counts["G8_pass"] += 1
                per_agent[agent]["G8_pass"] += 1
            else:
                counts["G8_FAIL"] += 1
                per_agent[agent]["G8_FAIL"] += 1
            # Team-ness is a property of the EPISODE, so it is derived once from the
            # task's standings rather than re-sniffed from each round's prose.
            g7 = _g7(rnd, er, notes, continues_fragment=bool(carried),
                     season=_num(task.get("season")),
                     team=_team_ep)
            if g7 is None:
                counts["G7_na"] += 1
            elif g7:
                counts["G7_pass"] += 1
                per_agent[agent]["G7_pass"] += 1
            else:
                counts["G7_FAIL"] += 1
                per_agent[agent]["G7_FAIL"] += 1
            g5 = rotation_ok(er.get("calls") or [])
            if g5 is None:
                counts["G5_na"] += 1
            elif g5:
                counts["G5_pass"] += 1
                per_agent[agent]["G5_pass"] += 1
            else:
                counts["G5_FAIL"] += 1
                per_agent[agent]["G5_FAIL"] += 1
            all_misses |= {str(c["letter"]).upper()
                           for c in (er.get("calls") or [])
                           if c.get("outcome") == "miss" and c.get("letter")}
            all_miss_pairs |= {(str(c["letter"]).upper(), first_name(c.get("player")))
                               for c in (er.get("calls") or [])
                               if c.get("outcome") == "miss" and c.get("letter")}
            g10 = _g10(rnd, er, notes, continues_fragment=bool(carried)
                       or bool(rnd.get("carried_answer")))
            for gate, ok in (("G1", g1), ("G2", g2), ("G10", g10)):
                if ok is None:
                    counts[gate + "_na"] += 1
                elif ok:
                    counts[gate + "_pass"] += 1
                    per_agent[agent][gate + "_pass"] += 1
                else:
                    counts[gate + "_FAIL"] += 1
                    per_agent[agent][gate + "_FAIL"] += 1
            # ONE ROW PER ROUND, so a coverage figure can be taken over ANY population
            # (money rounds only, an era, a round type) without re-deriving the gates. The
            # pooled counters above cannot answer "of all money rounds, how many..." --
            # which is exactly the question the 96%-of-44% headline hid (2026-10-10).
            def _first(gate, kind):
                for n in notes:
                    if n.startswith(gate) and classify_note(n) == kind:
                        return na_signature(n) if kind == "na" else n[:160]
                return None
            _rate = _num(er.get("speed_up_rate"))
            _prose = rnd.get("prose") or ""
            _season = _num(task.get("season"))
            _g6p = _g6f = 0
            if ans_g6:
                for c in (er.get("calls") or []):
                    L, cnt = c.get("letter"), c.get("count")
                    if (c.get("outcome") in HIT_LIKE and L and isinstance(cnt, int)
                            and cnt > 0):
                        if cnt == ans_g6.upper().count(str(L).upper()):
                            _g6p += 1
                        else:
                            _g6f += 1
            round_rows.append({
                "file": p.name, "episode": eid, "label": er.get("label"),
                "type": rnd.get("type"), "season": _season,
                "ordering": er.get("ordering"),
                "recovered": bool(rnd.get("_recovered")),
                "g1": g1, "g1_na": _first("G1", "na"),
                "g6_pass": _g6p, "g6_fail": _g6f, "has_answer": bool(ans_g6),
                "g7": g7, "g7_na": _first("G7", "na"), "g7_fail": _first("G7", "FAIL"),
                "g8": g8, "g8_na": _first("G8", "na"),
                "standings_here": bool(ep_stand.get(lbl)),
                "standings_before": bool(prev_stand),
                "stated_totals": len(er.get("stated_totals") or []),
                "unpriced_calls": sum(1 for c in (er.get("calls") or [])
                                      if c.get("outcome") in HIT_LIKE
                                      and not _call_money(c, _rate, _season, _prose)[1]),
                "derived_calls": (1 if has_derived({"calls": [], "prizes": [],
                                                    "category_bonus": er.get("category_bonus")})
                                  else 0) + sum(1 for c in (er.get("calls") or [])
                                     if c.get("value_derived") not in (None, "", False))
                                 + sum(1 for pz in (er.get("prizes") or [])
                                       if isinstance(pz, dict)
                                       and pz.get("figure_source") == "derived"
                                       and not rule_priced_prize(pz, _season)),
                "gap_markers": sum(1 for c in (er.get("calls") or [])
                                   if c.get("outcome") == "gap"),
                "null_player_hits": sum(1 for c in (er.get("calls") or [])
                                        if c.get("outcome") in HIT_LIKE
                                        and not c.get("player")),
            })
            # THREE KINDS OF NOTE, AND THEY ARE NOT ONE WORKLIST. A FAIL is a defect to
            # fix; an n/a is a round a gate could not examine, and the REASON is the most
            # useful diagnostic the pipeline produces; a `note` is commentary. All three
            # used to land in `failures`, which was then cut to 80 rows -- so for a
            # 300-episode run the stored worklist was 50 n/a rows, 33 notes and whatever
            # real failures fit in the remainder.
            if notes:
                kinds = collections.Counter(classify_note(n) for n in notes)
                for n in notes:
                    if classify_note(n) == "na":
                        na_reasons[na_signature(n)] += 1
                if kinds["FAIL"]:
                    failures.append({
                        "file": p.name, "episode": eid, "round": er.get("label"),
                        "notes": [n for n in notes if classify_note(n) == "FAIL"][:4]})
                if kinds["na"] or kinds["note"]:
                    na_rows.append({
                        "file": p.name, "episode": eid, "round": er.get("label"),
                        "notes": [n for n in notes if classify_note(n) != "FAIL"][:4]})

        # THE OTHER DIRECTION OF THE SAME HOLE. Above, a round the agent returned that the
        # task has no slot for is reported as a discarded round. The MIRROR case -- a round
        # the task DOES contain and the agent never returned -- was silently invisible,
        # because this loop walks the agent's output: no yield, no counter, no note. So a
        # skipped round could not be distinguished from a round that does not exist, and
        # 43% of the corpus sat in that blind spot (toss_up 14,865, bonus 6,154, puzzler 7,
        # which EXTRACTION_SPEC tells agents to skip).
        #
        # Counted by TYPE, because the two populations mean different things: an unreturned
        # wheel/speed_up round is a DEFECT, while an unreturned toss_up/bonus round is the
        # spec working as written until those pipelines exist. Reporting them together
        # would bury the first in the second.
        for trnd in task["rounds"]:
            if trnd.get("label") in seen_labels:
                continue
            if (eid, trnd.get("label")) in not_extracted_seen:
                continue                      # another agent's file already counted it
            not_extracted_seen.add((eid, trnd.get("label")))
            rtype = trnd.get("type") or "unknown"
            if (eid, trnd.get("label")) in deterministic:
                counts["deterministic"] += 1
                counts["deterministic_" + rtype] += 1
                continue
            counts["not_extracted"] += 1
            counts["not_extracted_" + rtype] += 1
            if rtype in ("wheel", "speed_up"):
                # These the agent was asked for, so silence is a real miss.
                failures.append({
                    "file": p.name, "episode": eid, "round": trnd.get("label"),
                    "notes": ["ROUND NOT EXTRACTED: the task file contains %r (type %s) "
                              "and the result never returns it, so its calls are absent "
                              "and no gate can see the omission."
                              % (trnd.get("label"), rtype)]})

        if eid in pb_pairs and not any(x.get("unclear") for x in r.get("rounds", [])):
            # G4: every penalty-box (letter, player) record must be reproduced.
            callers = {who for _, who in all_miss_pairs}
            # A TEAM CAN HAVE TWO NAMES. Team weeks' penalty boxes say `guys`, `men` or
            # `Shari & Amber` where the standings -- and so the readers -- use another label,
            # which failed 35 of n8's 904 G4 calls on names alone. An unknown box name is
            # aliased to a caller only on EVIDENCE: it must carry at least TWO dud letters,
            # every one of them missed by the SAME single caller, and no other alias may
            # claim that caller. One letter is not enough -- it would let any unknown name
            # pass on the letter alone, which is G3's job, not G4's. (2026-10-07)
            _alias = {}
            _by_name = collections.defaultdict(set)
            for _l, _n in pb_pairs[eid]:
                if resolve_name(_n, callers) not in callers:
                    _by_name[_n].add(_l)
            for _n, _ls in _by_name.items():
                if len(_ls) < 2:
                    continue
                _cands = None
                for _l in _ls:
                    _who = {w for l2, w in all_miss_pairs if l2 == _l}
                    _cands = _who if _cands is None else _cands & _who
                if _cands and len(_cands) == 1:
                    _alias[_n] = next(iter(_cands))
            _claimed = collections.Counter(_alias.values())
            _alias = {k: v for k, v in _alias.items() if _claimed[v] == 1}
            # A box naming teams by COLOUR (`yellows`, `red boys`) is translated through the
            # reader's `team_colours`, which takes precedence over the evidence alias above.
            _cmap, _cerr = team_colour_alias(r, callers)
            if _cerr:
                counts["G4_FAIL"] += 1
                per_agent[agent]["G4_FAIL"] += 1
                failures.append({"file": p.name, "episode": eid, "notes": [_cerr]})
            for _l, _n in pb_pairs[eid]:
                if colour_key(_n) in _cmap:
                    _alias[_n] = _cmap[colour_key(_n)]
            for pair in pb_pairs[eid]:
                pair = (pair[0], _alias.get(pair[1]) or resolve_name(pair[1], callers))
                if pair in all_miss_pairs:
                    counts["G4_pass"] += 1
                    per_agent[agent]["G4_pass"] += 1
                else:
                    counts["G4_FAIL"] += 1
                    per_agent[agent]["G4_FAIL"] += 1
                    failures.append({"file": p.name, "episode": eid,
                                     "notes": ["G4 miss %s by %r not attributed that way"
                                               % (pair[0], pair[1])]})
        if eid in pb:
            truth = pb[eid]
            # An ABSTAINED round contributes no misses, so the episode's miss set is
            # short BY DESIGN. Scoring that as failure punishes an agent for correctly
            # declining to guess, and makes a more careful extractor look worse than a
            # reckless one. Report the two populations separately.
            abstained = any(x.get("unclear") for x in r.get("rounds", []))
            bucket = "G3abs" if abstained else "G3"
            # G3 GATES ON RECALL, NOT SET EQUALITY -- because the penalty box is a
            # PARTIAL list, and MEASURED to be one. Across 128 set-equality failures
            # in every run to date, 86.7% were surplus-only: misses we recorded that
            # the box simply does not tabulate. Inspected directly on ep 114770, whose
            # Speed-Up has twelve duds in the prose and three in the box -- and whose
            # other four rounds match the box exactly. 70.6% of surplus misses sit in
            # Speed-Up rounds, where the recapper abbreviates hardest.
            #
            # So set equality measured the recapper's summarising habits, not our
            # accuracy, and its 28% false-alarm rate MASKED the failure that matters:
            # a box letter we never recorded. That is a hole in the miss ledger, which
            # is the single most important output of this pipeline. It gates.
            #
            # Surplus is counted and reported, never failed. It is corroborated
            # independently: a miss ends a turn, so an invented one breaks G2 turn
            # accounting and G5 rotation -- both of which pass on these rounds.
            missing = truth - all_misses      # box lists it, we do not: REAL failure
            surplus = all_misses - truth      # we list it, box does not: expected
            counts["G3_surplus_letters"] += len(surplus)
            if surplus and not missing:
                counts["G3_surplus_only"] += 1
            if not missing:
                # ONE increment. `bucket` IS "G3" whenever `abstained` is false, so the
                # second line below used to add to `counts["G3_pass"]` a SECOND time --
                # doubling every pass while `G3_FAIL` counted once. Since the printed rate
                # is pass/(pass+fail), that INFLATED the headline miss-recall figure
                # whenever anything failed (9 pass + 1 fail printed 18/19 = 94% instead of
                # 90%) and inflated its coverage too, and the wrong number was written into
                # `_validation.json`. A shard caught it by noticing that the summary line
                # said 6/6 where its own per-agent line said 3.
                #
                # The abstained case needs no special term here: it routes to
                # `G3abs_pass` through `bucket`, which is what the old `if not abstained`
                # was reaching for.
                counts[bucket + "_pass"] += 1
                per_agent[agent]["G3_pass"] += 1
            elif abstained:
                counts["G3abs_FAIL"] += 1
                per_agent[agent]["G3_abstained"] += 1
            else:
                counts["G3_FAIL"] += 1
                per_agent[agent]["G3_FAIL"] += 1
                failures.append({"file": p.name, "episode": eid,
                                 "notes": ["G3 penalty box lists %s as missed but the "
                                           "extraction has no such miss (surplus %s "
                                           "is expected and not a failure)"
                                           % (sorted(missing), sorted(surplus))]})

    print("results files      %d" % len(res))
    for k in ("episodes", "rounds", "unparseable_output", "slicer_missed_round"):
        if counts[k]:
            print("  %-22s %d" % (k, counts[k]))
    # ROUND REPRESENTATION, printed before the gates because a gate rate is meaningless
    # without it: a gate cannot fail a round nothing returned.
    if counts["deterministic"]:
        print("  %-22s %d rounds covered by a deterministic pipeline (not the LLM pass)"
              % ("deterministic", counts["deterministic"]))
    if counts["not_extracted"]:
        shown = counts["rounds"] + counts["not_extracted"] + counts["deterministic"]
        print("  %-22s %d of %d task rounds (%.0f%% represented, LLM + deterministic)"
              % ("NOT extracted", counts["not_extracted"], shown,
                 100.0 * (counts["rounds"] + counts["deterministic"]) / max(shown, 1)))
        for rtype in ("wheel", "speed_up", "toss_up", "bonus", "puzzler", "unknown"):
            n = counts["not_extracted_" + rtype]
            if not n:
                continue
            if rtype in ("wheel", "speed_up"):
                why = "A DEFECT -- these were asked for"
            elif rtype == "toss_up":
                # A pipeline DOES exist now; these are rounds it dropped rather than rounds
                # nobody looked at, and the two mean different things.
                why = "extract_tossups.py ran and DROPPED these (see its coverage file)"
            elif rtype == "bonus":
                why = "extract_bonus_rounds.py ran and DROPPED these (see its coverage file)"
            else:
                why = "expected: no pipeline yet, the spec says skip"
            print("  %-22s %-9s %5d   (%s)" % ("", rtype, n, why))
    if counts["G3_surplus_letters"]:
        print("  %-22s %d letters over %d episodes (EXPECTED -- the box is a partial\n"
              "%25slist, heaviest in Speed-Ups; these are misses we have and it omits)"
              % ("G3 surplus", counts["G3_surplus_letters"],
                 counts["G3_surplus_only"], ""))
    if supplied:
        print("  %-22s %d round(s) given an answer from the Compendium fill %s"
              % ("compendium", sum(supplied.values()), dict(supplied)))
        print("  %-22s these gate results are NOT comparable to a run without "
              "--compendium" % "")
    print("\ngates:")
    for g, label in (("G1", "hits reproduce the board"),
                     ("G2", "every turn transition explained"),
                     ("G3", "every penalty-box miss was recorded (recall)"),
                     ("G3abs", "...episodes where agent abstained"),
                     ("G4", "WHO missed matches the penalty box"),
                     ("G5", "player rotation is a consistent cycle"),
                     ("G6", "hit counts match the answer"),
                     ("G7", "money adds up to the recap's own total"),
                     ("G8", "game STATE follows from the actions"),
                     ("G9", "every token held traces back to a call"),
                     ("G10", "an inline speed-up marks its phase"),
                     ("G11", "no call invented from a left-behind aside"),
                     ("G12", "value_form matches the only reading the wheel admits")):
        p_, f_, n_ = counts[g + "_pass"], counts[g + "_FAIL"], counts[g + "_na"]
        tot = p_ + f_
        # COVERAGE IS PRINTED INSIDE THE SAME PARENTHESES AS THE PASS RATE, deliberately,
        # so the two cannot be separated when someone quotes this line. `G8 7/7 pass
        # (100%) n/a=38` invites reporting "G8 100%" -- which is a claim about 7 rounds of
        # 45 and reads as a claim about all of them. I did exactly that when summarising a
        # run whose numbers looked good, having built `math/check.py gate-coverage` to prevent
        # it. Making the honest format the ONLY format is worth more than remembering.
        cov = 100.0 * tot / max(tot + n_, 1)
        print("  %s %-34s %d/%d pass (%d%% of the %d%% it EXAMINES)   n/a=%d"
              % (g, label, p_, tot, 100 * p_ // max(tot, 1), round(cov), n_))
    ords = {k[4:]: v for k, v in counts.items() if k.startswith("ord_")}
    if ords:
        print("\nordering certainty (rounds):")
        for k, v in sorted(ords.items(), key=lambda kv: -kv[1]):
            print("  %-12s %d" % (k, v))
    infs = {k[9:]: v for k, v in counts.items() if k.startswith("inferred_")}
    if infs or counts["gap_markers"]:
        print("\nderived calls: %s   gap markers: %d"
              % (dict(sorted(infs.items())) or "none", counts["gap_markers"]))
    if per_agent:
        print("\nper agent (a systematically confused agent shows up here):")
        for a, c in sorted(per_agent.items()):
            print("  %-18s %s" % (a, "  ".join("%s=%d" % kv for kv in sorted(c.items()))))
    # WHY A GATE COULD NOT EXAMINE A ROUND. Every `G*_na` total was already reported and
    # the REASON was kept nowhere, so "we cannot check 57% of rounds" could not be split
    # into a source limit and something we can fix. The rate carries its denominator in
    # the same string on purpose: a printout that CAN emit a bare percentage eventually
    # will, and that is how 86.7% of FIGURES got quoted as if it were of ROUNDS.
    if na_reasons:
        tot_na = sum(na_reasons.values())
        print("\nwhy a gate could not examine a round (%d n/a note(s) over %d round(s)):"
              % (tot_na, counts["rounds"]))
        for sig, n in na_reasons.most_common(15):
            print("  %5d  (%4.1f%% of %d n/a)  %s" % (n, 100.0 * n / tot_na, tot_na, sig))
        if len(na_reasons) > 15:
            print("  ... %d more reason(s); all of them are in _validation.json"
                  % (len(na_reasons) - 15))

    out = pathlib.Path(args.results) / "_validation.json"
    # NOT TRUNCATED. `failures[:80]` made the worklist a sample: for a 300-episode run the
    # 80 stored rows were 50 n/a, 33 commentary and the few real failures that fit, and
    # `reports/gate_coverage.py` clusters from this list, so it was clustering a sample and
    # reporting it as the set. At census scale that is the difference between a worklist
    # and an anecdote.
    out.write_text(json.dumps({"counts": dict(counts),
                               "per_agent": {k: dict(v) for k, v in per_agent.items()},
                               "na_reasons": dict(na_reasons.most_common()),
                               "failures": failures,
                               "na_rows": na_rows}, indent=2))
    print("\n-> %s  (%d failure row(s), %d n/a row(s), %d distinct n/a reason(s))"
          % (out, len(failures), len(na_rows), len(na_reasons)))
    rs = pathlib.Path(args.results) / "_round_status.ndjson"
    rs.write_text("".join(json.dumps(r) + "\n" for r in round_rows))
    print("-> %s  (%d round row(s))" % (rs, len(round_rows)))
    if failures:
        print("\nfirst few failures:")
        for f in failures[:5]:
            print("  %s %s: %s" % (f.get("episode"), f.get("round", ""),
                                   f.get("notes", f.get("error"))))


if __name__ == "__main__":
    sys.exit(main())
