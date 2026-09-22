#!/usr/bin/env python3
"""Parse the recovered Bonus Puzzle Compendium month pages into rows.

Source schema is already tabular:
    DATE | CATEGORY | PUZZLE | LETTERS | PRIZE | WIN | COMMENTS

`LETTERS` is the point of this source — it records the consonants and vowel the
contestant PICKED on top of the free RSTLNE. Nothing else public has that.

Validation applied per row (a row that fails is reported, not silently dropped):
  - the puzzle must contain at least one letter
  - picked letters must be letters, and must not include any of RSTLNE (those are free)
  - in the modern format the pick is 3 consonants + 1 vowel

Writes math/data/shared/bonus_rounds.csv (small enough to commit, and it is the
only surviving copy of a dead site).

Usage:
    python3 math/parse_bonus.py
"""

import argparse
import collections
import csv
import html
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent
SRC = BASE / "data" / "local" / "bonus_compendium"
OUT = BASE / "data" / "shared" / "bonus_rounds.csv"

FREE = set("RSTLNE")
VOWELS = set("AEIOU")

# The free RSTLNE did not always exist. Before it, contestants picked five consonants
# and a vowel from the WHOLE alphabet, so a pick containing R/S/T/L/N/E is perfectly
# legal in that era and must not be flagged.
#
# DERIVED FROM THIS DATA, not from a source that gave only the year: the last
# six-letter pick is 1988-09-30 and the first four-letter pick is 1988-10-03, the
# Season 6 premiere Monday. The boundary is therefore pinned to that weekend, as
# tightly as the surviving coverage allows.
RSTLNE_FREE_FROM = "1988-10-03"

MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"], 1)}


def iso_date(d):
    m = re.match(r"\s*(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", d or "")
    if not m:
        return None
    mon = MONTHS.get(m.group(2).lower())
    return f"{int(m.group(3)):04d}-{mon:02d}-{int(m.group(1)):02d}" if mon else None
HEADERS = ["date", "category", "puzzle", "letters", "prize", "win", "comments"]


def cells(row_html):
    return [
        html.unescape(re.sub(r"<[^>]+>", " ", c)).replace("\xa0", " ").strip()
        for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row_html, re.S | re.I)
    ]


# A bonus-round pick renders as spaced single letters: "C D M O", "B F C I".
PICK_RE = re.compile(r"^(?:[A-Z]\s+){2,6}[A-Z]$")


def realign(c):
    """Repair rows where the CATEGORY cell is omitted, collapsing the row left.

    Some rows carry no category, so they arrive with 5 or 6 cells instead of 7 and
    every field after DATE is shifted one to the left. The LETTERS cell is the one
    unmistakable anchor -- spaced single letters -- so find it and pad the category
    slot until it sits in its proper column.

    Returns (cells, was_realigned).
    """
    idx = next((i for i, x in enumerate(c) if PICK_RE.match(x.strip().upper())), None)
    if idx is None or idx == 3 or idx > 3:
        return c, False
    return c[:1] + [""] * (3 - idx) + c[1:], True


WIN_TOKENS = {"YES", "NO", "Y", "N"}

# A pick is spaced single letters ("C D M O"). Anything else in that column -- a
# prize name, a dollar amount -- means the row lost its LETTERS cell and the prize
# slid left into it.
PICK_CELL = re.compile(r"^(?:[A-Z]\s+){1,6}[A-Z]$")


def rescue_letters_cell(rec):
    """Move a non-pick value out of LETTERS, rather than validating it as a pick."""
    val = rec["letters"].strip()
    if not val or PICK_CELL.match(val.upper()):
        return False
    if not rec["prize"].strip():
        rec["prize"] = val
    else:
        rec["comments"] = (val + " " + rec["comments"]).strip()
    rec["letters"] = ""
    return True


def realign_tail(rec):
    """Repair the PRIZE / WIN / COMMENTS drift.

    Where a row carries no PRIZE cell, WIN slides left into the prize slot and the
    comment slides into WIN -- e.g. prize="Yes", win="Finally.". The WIN column is
    the anchor here: it only ever holds Yes or No, so a Yes/No sitting in PRIZE says
    the row is short by one and everything after it needs pushing right.

    Returns True if the row was changed.
    """
    if rec["prize"].strip().upper() in WIN_TOKENS and \
            rec["win"].strip().upper() not in WIN_TOKENS:
        rec["comments"] = (rec["win"] + " " + rec["comments"]).strip()
        rec["win"] = rec["prize"]
        rec["prize"] = ""
        return True
    return False


def parse_page(path):
    s = path.read_text(encoding="utf-8", errors="replace")
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", s, re.S | re.I)
    out = []
    for r in rows:
        c = cells(r)
        c = [x for x in c]
        if not c:
            continue
        joined = " ".join(c).upper()
        if "PUZZLE" in joined and "CATEGORY" in joined:   # header row
            continue
        # some pages carry a leading empty cell; drop it before anchoring
        if c and not c[0].strip() and len(c) > len(HEADERS):
            c = c[1:]
        if len(c) < 4:
            continue
        c, fixed = realign(c)
        rec = dict(zip(HEADERS, (c + [""] * len(HEADERS))[: len(HEADERS)]))
        tail_fixed = realign_tail(rec)
        rescued = rescue_letters_cell(rec)
        rec["realigned"] = ",".join(
            x for x in ("category" if fixed else "", "tail" if tail_fixed else "",
                        "letters_cell" if rescued else "") if x)
        if not rec["puzzle"].strip():        # dateline with no episode data
            continue
        out.append(rec)
    return out


def validate(rec):
    """Return a list of problems with this row (empty == clean)."""
    problems = []
    puzzle = rec["puzzle"].upper()
    if not any(ch.isalpha() for ch in puzzle):
        problems.append("puzzle has no letters")

    picked = [ch for ch in rec["letters"].upper() if ch.isalpha()]
    if picked:
        date = iso_date(rec.get("date", ""))
        freebie_era = date is None or date >= RSTLNE_FREE_FROM
        if freebie_era and set(picked) & FREE:
            problems.append("pick includes a free RSTLNE letter")
        if len(set(picked)) != len(picked):
            problems.append("duplicate letter in pick")
        cons = [c for c in picked if c not in VOWELS]
        vows = [c for c in picked if c in VOWELS]
        if len(picked) == 4 and not (len(cons) == 3 and len(vows) == 1):
            problems.append("4-letter pick is not 3 consonants + 1 vowel")
        if not freebie_era and len(picked) == 6 and len(vows) != 1:
            problems.append("pre-freebie pick is not 5 consonants + 1 vowel")
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true",
                    help="write only rows that pass validation")
    args = ap.parse_args()

    pages = sorted(SRC.glob("*.html"))
    if not pages:
        sys.exit(f"no pages at {SRC} — run fetch_bonus_compendium.py first")

    all_rows, problems = [], collections.Counter()
    realigned = 0
    tail_realigned = 0
    per_year = collections.Counter()
    with_letters = 0

    for page in pages:
        year = page.stem.split("-")[0]
        for rec in parse_page(page):
            rec["source_page"] = page.name
            probs = validate(rec)
            rec["problems"] = "; ".join(probs)
            for p in probs:
                problems[p] += 1
            if rec["letters"].strip():
                with_letters += 1
            if rec["realigned"]:
                realigned += 1
            if "tail" in rec["realigned"]:
                tail_realigned += 1
            per_year[year] += 1
            if probs and args.strict:
                continue
            all_rows.append(rec)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=HEADERS + ["source_page", "realigned", "problems"])
        w.writeheader()
        w.writerows(all_rows)

    print(f"pages parsed        {len(pages)}")
    print(f"rows written        {len(all_rows)}")
    print(f"  with a letter pick {with_letters}")
    print(f"  realigned rows    {realigned}  (of which tail prize/win/comments: {tail_realigned})")
    if problems:
        print("validation problems:")
        for p, n in problems.most_common():
            print(f"  {n:>5}  {p}")
    else:
        print("validation problems: none")
    print("\nrows per year:")
    for y in sorted(per_year):
        print(f"  {y}: {per_year[y]}")
    print(f"\n-> {OUT}")


if __name__ == "__main__":
    sys.exit(main())
