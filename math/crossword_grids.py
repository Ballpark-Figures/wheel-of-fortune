"""Crossword grids read from the recaps' HTML, and the letters on their crossing squares.

THE USER'S CALL (2026-11-16): the crossing letters come from parsing the grid the recap
PRINTS as an HTML table, a deterministic read, not an LLM one. Nothing else in the pipeline
reads these tables (the text export strips them), and the Compendium gives only each
crossword's WORD SET, not where the words cross.

How a grid is read:
  * A recap page (`data/local/andynwof/pages/*.json`, the raw WordPress posts) is matched to
    its episode by post id (`structure.ndjson`'s `id`), so non-broadcast episodes drop out
    as everywhere else (`load.NON_BROADCAST`, `FAN_GAMES`, `UNAIRED`).
  * A table is a GRID when every cell holds at most one character (a letter, `_` for an
    unrevealed square, or nothing), and it has at least one across run and one down run of
    two or more filled squares. A post's grids are its crossword shown at different moments;
    the one with the most revealed letters is used.
  * Checked 2026-11-16 by reading every grid not fully matched to its word set (14 of 306):
    all were real crosswords, the mismatches being the Compendium and the recap disagreeing
    (a Compendium typo BIRHTDAY, WEB vs WEBS, DADS vs MOMS, a grid printed a column short).
    Every crossing square was printed as a letter, so the fill below decided none of them.
  * The word set is the Compendium's for that air date (`CATEGORY == CROSSWORD`, one per
    date). Each across and down run (a SLOT) is matched to the words of its length that fit
    its revealed letters; a slot with exactly one fit takes that word, and fitting repeats
    until nothing changes. A `_` square is filled from its slot's word.
  * A CROSSING square is one inside both an across slot and a down slot. Its letter is the
    revealed one, else the filled one; if neither, it is `None` and counted as unknown.

`load()` returns one record per grid; `crossing_letters()` the letter counts. Every count
says what it is over.
"""
from __future__ import annotations

import collections
import csv
import glob
import html
import json
import pathlib
import re
import string
from html.parser import HTMLParser

BASE = pathlib.Path(__file__).resolve().parent
PAGES = BASE / "data" / "local" / "andynwof" / "pages"
STRUCTURE = BASE / "data" / "local" / "andynwof" / "structure.ndjson"
COMPENDIUM = BASE / "data" / "local" / "compendium" / "compendium_syndicated.csv"
LETTERS = set(string.ascii_uppercase)


class _Tables(HTMLParser):
    """Every <table> in a post as a list of rows of cell texts."""

    def __init__(self):
        super().__init__()
        self.tables, self._t, self._row, self._cell = [], None, None, None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self._t = []
        elif tag == "tr" and self._t is not None:
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell is not None:
            self._row.append("".join(self._cell))
            self._cell = None
        elif tag == "tr" and self._row is not None:
            self._t.append(self._row)
            self._row = None
        elif tag == "table" and self._t is not None:
            self.tables.append(self._t)
            self._t = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)


def _grid(table):
    """The table as a rectangular grid of '' / '_' / letter, or None if it is not one."""
    rows = []
    for row in table:
        cells = []
        for c in row:
            c = html.unescape(c).replace("\xa0", " ").strip().upper()
            if len(c) > 1 or (c and c not in LETTERS and c != "_"):
                return None
            cells.append(c)
        rows.append(cells)
    if len(rows) < 2:
        return None
    w = max(len(r) for r in rows)
    rows = [r + [""] * (w - len(r)) for r in rows]
    return rows


def _slots(g):
    """Across and down runs of 2+ filled squares, each a list of (row, col)."""
    out = []
    h, w = len(g), len(g[0])
    for r in range(h):
        run = []
        for c in range(w + 1):
            if c < w and g[r][c]:
                run.append((r, c))
            else:
                if len(run) >= 2:
                    out.append(("across", run))
                run = []
    for c in range(w):
        run = []
        for r in range(h + 1):
            if r < h and g[r][c]:
                run.append((r, c))
            else:
                if len(run) >= 2:
                    out.append(("down", run))
                run = []
    return out


def _fill(g, slots, words):
    """Fill '_' squares from the word set; returns (filled grid, slots resolved)."""
    g = [row[:] for row in g]
    pool = collections.Counter(words)
    done = set()
    changed = True
    while changed:
        changed = False
        for i, (_, cells) in enumerate(slots):
            if i in done:
                continue
            pat = [g[r][c] for r, c in cells]
            fits = {w for w in pool if pool[w] > 0 and len(w) == len(pat)
                    and all(p == "_" or p == ch for p, ch in zip(pat, w))}
            if len(fits) == 1:
                word = fits.pop()
                pool[word] -= 1
                for (r, c), ch in zip(cells, word):
                    g[r][c] = ch
                done.add(i)
                changed = True
    return g, len(done)


def _word_sets():
    """air date -> the Compendium's crossword word set (letters only per word)."""
    out = {}
    with COMPENDIUM.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["CATEGORY"].strip().upper() == "CROSSWORD":
                out[r["DATE"]] = ["".join(ch for ch in w if ch in LETTERS)
                                  for w in r["PUZZLE"].upper().split()]
    return out


def _episodes():
    """post id -> (air date, season), broadcast episodes only."""
    import load
    drop = set(load.NON_BROADCAST) | set(load.FAN_GAMES) | set(load.UNAIRED)
    out = {}
    with STRUCTURE.open(encoding="utf-8") as fh:
        for line in fh:
            ep = json.loads(line)
            if ep["id"] not in drop and ep.get("air_date"):
                out[ep["id"]] = (ep["air_date"][:10], ep.get("season"))
    return out


def load():
    """One record per broadcast episode whose recap prints a crossword grid."""
    eps, words = _episodes(), _word_sets()
    out = {}
    for f in sorted(glob.glob(str(PAGES / "*.json"))):
        for post in json.load(open(f, encoding="utf-8"))["posts"]:
            if post["ID"] not in eps:
                continue
            p = _Tables()
            p.feed(post["content"])
            grids = [g for g in map(_grid, p.tables) if g]
            grids = [g for g in grids if {k for k, _ in _slots(g)} == {"across", "down"}]
            if not grids:
                continue
            g = max(grids, key=lambda g: sum(ch in LETTERS for row in g for ch in row))
            date, season = eps[post["ID"]]
            ws = words.get(date)
            slots = _slots(g)
            filled, resolved = _fill(g, slots, ws) if ws else (g, 0)
            cells = collections.Counter(rc for _, run in slots for rc in run)
            crossings = [filled[r][c] if filled[r][c] in LETTERS else None
                         for (r, c), n in cells.items() if n >= 2]
            rec = {"episode_id": post["ID"], "air_date": date, "season": season,
                   "word_set": ws, "slots": len(slots), "slots_resolved": resolved,
                   "grid": ["".join(ch or "." for ch in row) for row in filled],
                   "letters": sum(ch in LETTERS for row in g for ch in row),
                   "crossings": crossings}
            # one record per episode: a recap can be in two pages (2026-09-17)
            old = out.get(post["ID"])
            if old is None or rec["letters"] > old["letters"]:
                out[post["ID"]] = rec
    return sorted(out.values(), key=lambda r: r["air_date"], reverse=True)


def crossing_letters(records):
    """Counts of the letters on crossing squares, and how many squares were unknown."""
    known = collections.Counter(ch for r in records for ch in r["crossings"] if ch)
    unknown = sum(ch is None for r in records for ch in r["crossings"])
    return known, unknown


if __name__ == "__main__":
    recs = load()
    known, unknown = crossing_letters(recs)
    full = sum(r["word_set"] is not None and r["slots_resolved"] == r["slots"] for r in recs)
    print(f"{len(recs):,} episodes with a printed grid; {sum(r['word_set'] is not None for r in recs):,} "
          f"with a Compendium word set; {full:,} with every slot matched to a word")
    print(f"{sum(known.values()):,} crossing squares with a letter, {unknown:,} unknown")
    for r in recs[:3]:
        print(r["air_date"], r["word_set"], r["crossings"], *r["grid"], sep="\n  ")
