#!/usr/bin/env python3
"""Cross-check the two INDEPENDENT bonus-pick sources against each other.

`bonus_rounds.csv`          — recovered from the dead Angelfire compendium
`bonus_picks_andynwof.csv`  — extracted from Andy Nguyen's recaps

They were transcribed by different people, from different viewings, decades apart.
Where they overlap they are a genuine external check on each other -- far stronger
evidence than either source's internal consistency. Disagreements are not noise to
be averaged away; each one localises a real defect in one source or the other.

Known disagreement shapes, all of which this surfaces:
  - a consecutive-date SWAP, i.e. one source's rows shifted by one against the dates
  - a prize name sitting in the LETTERS column (the Angelfire misalignment residue)
  - a puzzle word matching the 4-letter pick shape (andynwof extractor false positive)

Writes math/data/shared/bonus_crosscheck.json

Usage:
    python3 math/crosscheck_bonus.py
"""

import collections
import csv
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent / "data" / "shared"
ANG = BASE / "bonus_rounds.csv"
ANDY = BASE / "bonus_picks_andynwof.csv"
OUT = BASE / "bonus_crosscheck.json"

MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"], 1)}


def iso(d):
    m = re.match(r"\s*(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", d or "")
    if not m:
        return None
    mon = MONTHS.get(m.group(2).lower())
    return f"{int(m.group(3)):04d}-{mon:02d}-{int(m.group(1)):02d}" if mon else None


def main():
    for f in (ANG, ANDY):
        if not f.exists():
            sys.exit(f"missing {f}")

    ang, ang_rows = {}, {}
    for r in csv.DictReader(ANG.open()):
        k = iso(r["date"])
        pick = "".join(c for c in r["letters"].upper() if c.isalpha())
        if k and pick:
            ang[k] = pick
            ang_rows[k] = r
    andy = {r["air_date"]: r["pick"] for r in csv.DictReader(ANDY.open()) if r["air_date"]}

    both = sorted(set(ang) & set(andy))
    agree, disagree = [], []
    for k in both:
        (agree if set(ang[k]) == set(andy[k]) else disagree).append(k)

    # Classify each disagreement so the report localises the defect.
    dates = sorted(set(ang) | set(andy))
    idx = {d: i for i, d in enumerate(dates)}
    classified = collections.Counter()
    details = []
    for k in disagree:
        a, b = ang[k], andy[k]
        kind = "unexplained"
        if not a.isalpha() or len(a) > 6:
            kind = "angelfire_letters_column_holds_non_pick"
        else:
            # does this date's pick match a NEIGHBOURING date in the other source?
            i = idx[k]
            for j in (i - 1, i + 1):
                if 0 <= j < len(dates):
                    n = dates[j]
                    if andy.get(n) and set(a) == set(andy[n]):
                        kind = "consecutive_date_swap"
                        break
                    if ang.get(n) and set(b) == set(ang[n]):
                        kind = "consecutive_date_swap"
                        break
        classified[kind] += 1
        details.append({"date": k, "angelfire": a, "andynwof": b, "kind": kind,
                        "puzzle": ang_rows[k].get("puzzle", "")})

    pct = 100 * len(agree) / max(len(both), 1)
    report = {
        "angelfire_picks": len(ang),
        "andynwof_picks": len(andy),
        "overlap": len(both),
        "exact_agreement": len(agree),
        "agreement_pct": round(pct, 1),
        "disagreements": len(disagree),
        "disagreement_kinds": dict(classified.most_common()),
        "detail": details,
    }
    OUT.write_text(json.dumps(report, indent=2))

    print(f"angelfire picks   {len(ang)}")
    print(f"andynwof picks    {len(andy)}")
    print(f"overlap           {len(both)}")
    print(f"\nEXACT AGREEMENT   {len(agree)}/{len(both)} = {pct:.1f}%")
    print(f"disagreements     {len(disagree)}")
    for k, v in classified.most_common():
        print(f"  {k:<42} {v:>4}")
    print(f"\n-> {OUT}")


if __name__ == "__main__":
    sys.exit(main())
