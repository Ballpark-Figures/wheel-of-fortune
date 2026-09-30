#!/usr/bin/env python3
"""Audit BONUS answers against the second source, and localise the wrong ones.

`extract_answers.py` identifies an answer by CHECKING caps runs from the prose against
the printed board -- same letter count, every revealed letter in the right place. That
is a strong constraint on a long wheel puzzle. On a bonus board it is much weaker: the
answers are short, most cells are blank, and the recap prints the contestant's FAILED
GUESSES in caps right beside the real answer. A wrong guess of the right shape passes
the board gate cleanly, so the gate cannot catch it and neither can anything else
internal to the source.

Two real cases found by hand:

    board `_ TR_P__`  recorded A TRIPLE   -- "She STRUCK OUT W/ A TRIPLE"; A TROPHY fits
    board `A P___LE`  recorded A PUDDLE   -- "IT'S NOT A PUDDLE, POODLE, PEBBLE, or
                                             PICKLE...but they solved A (literal) PUZZLE"

The Angelfire compendium is an INDEPENDENT transcription by a different person from a
different viewing, so where the two overlap it is a genuine external check -- far
stronger than either source's internal consistency. 1,640 bonus rounds overlap.

Every disagreement is adjudicated rather than counted, because the two sources fail in
different ways and the shapes must not be pooled:

  board_ambiguous       both answers fit our board, so the evidence does not choose.
                        These are flagged `disputed_second_source` in answers.csv.
  date_misalignment     the Angelfire row for an adjacent date matches instead.
  angelfire_off_board   their puzzle cannot fit our board at all.

**ANGELFIRE IS NOT AN AUTHORITY — it is a second opinion that says where to look.**
Reading all the disagreements by hand, both sources are wrong in some of them:
`HALBIUT` for HALIBUT is their typo, the 1992 block is their date misalignment, and
one of their rows carries "Yes" from the win column. So this flags and reports; it
never overwrites.

**A REJECTED APPROACH, recorded so it is not re-chased.** Andy does have a consistent
failed-guess vocabulary ("blew it w/", "off target w/", "was close but not good
enough"), and rejecting any answer appearing near one LOOKS like the fix. Measured, it
is not: 4 true positives against 79 false rejections, because his wordplay habitually
weaves the REAL answer into such a sentence -- "She WIPED OUT with CMPA and didn't
have the FLEXIBILITY" is the answer FLEXIBILITY, and the marker describes the letters
she picked. Rejecting 79 correct answers to catch 4 wrong ones is a bad trade.

Writes math/data/shared/bonus_answer_audit.json

Usage:
    python3 math/check.py bonus-answers [--show N]
"""

import argparse
import collections
import csv
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import recap_parse as rp  # noqa: E402

BASE = pathlib.Path(__file__).resolve().parent.parent
SHARED = BASE / "data" / "shared"
STRUCT = BASE / "data" / "local" / "andynwof" / "structure.ndjson"
OUT = SHARED / "bonus_answer_audit.json"

MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"], 1)}



def iso(d):
    m = re.match(r"\s*(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", d or "")
    if not m:
        return None
    mon = MONTHS.get(m.group(2).lower())
    return "%s-%02d-%02d" % (m.group(3), mon, int(m.group(1))) if mon else None


def norm(s):
    return re.sub(r"[^A-Z0-9]", "", (s or "").upper())



def load_bodies():
    """url -> the bonus round's prose, so a disagreement can be read in context."""
    out = {}
    if not STRUCT.exists():
        return out
    for line in STRUCT.open(encoding="utf-8"):
        d = json.loads(line)
        for r in d["rounds"]:
            if r["type"] == "bonus":
                out.setdefault(d["url"], []).append(r["body"])
    return {k: "\n".join(v) for k, v in out.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", type=int, default=12)
    args = ap.parse_args()

    ang = collections.defaultdict(list)
    for r in csv.DictReader((SHARED / "bonus_rounds.csv").open(encoding="utf-8")):
        k = iso(r["date"])
        if k and (r.get("puzzle") or "").strip():
            ang[k].append(r["puzzle"].strip())

    ours = collections.defaultdict(list)
    for r in csv.DictReader((SHARED / "answers.csv").open(encoding="utf-8")):
        if r["round_type"] == "bonus" and r["air_date"]:
            ours[r["air_date"]].append(r)

    bodies = load_bodies()
    stat = collections.Counter()
    kinds = collections.Counter()
    detail = []

    for date in sorted(set(ang) & set(ours)):
        # Several rows a side means the pairing itself is a guess, so skip rather than
        # invent one; 9 dates corpus-wide.
        if len(ang[date]) != 1 or len(ours[date]) != 1:
            stat["skipped (several rows a side)"] += 1
            continue
        stat["compared"] += 1
        theirs, row = ang[date][0], ours[date][0]
        mine, board = row["answer"], row["board_at_solve"]
        if norm(theirs) == norm(mine):
            stat["agree"] += 1
            continue
        stat["disagree"] += 1

        if rp.board_matches(board, theirs):
            kind = "board_ambiguous"
        elif any(norm(p) == norm(mine) for k2 in (-1, 1)
                 for p in ang.get(_shift(date, k2), [])):
            kind = "date_misalignment"
        else:
            kind = "angelfire_off_board"
        kinds[kind] += 1
        detail.append({"date": date, "kind": kind, "ours": mine,
                       "angelfire": theirs, "board": board,
                       "prose": re.sub(r"\s+", " ", bodies.get(row["url"], ""))[:600],
                       "url": row["url"]})

    for k, v in stat.most_common():
        print("%-34s %6d" % (k, v))
    if stat["compared"]:
        print("agreement %.1f%%" % (100.0 * stat["agree"] / stat["compared"]))
    print("\ndisagreement kinds:")
    for k, v in kinds.most_common():
        print("  %-24s %5d" % (k, v))

    OUT.write_text(json.dumps(
        {"compared": stat["compared"], "agree": stat["agree"],
         "disagree": stat["disagree"], "kinds": dict(kinds),
         "detail": detail}, indent=1))
    print("\n-> %s" % OUT)

    print("\nboard_ambiguous -- flagged `disputed_second_source` in answers.csv:")
    for d in detail[:args.show]:
        if d["kind"] != "board_ambiguous":
            continue
        print("  %s  ours %-16r vs angelfire %-16r board %r"
              % (d["date"], d["ours"], d["angelfire"], d["board"]))


def _shift(date, days):
    import datetime
    y, m, dd = (int(x) for x in date.split("-"))
    return (datetime.date(y, m, dd) + datetime.timedelta(days=days)).isoformat()


if __name__ == "__main__":
    main()
