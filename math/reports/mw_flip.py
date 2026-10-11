#!/usr/bin/env python3
"""What did a WON Mystery Wedge flip pay -- a car, $10,000 cash, or another prize? By air date.

RULES.md: "a PRIZE worth about $10,000 before S23, and $10,000 CASH from S23 (2005-10-03)
'almost always'", and the checker switches by SEASON. census1 n17 readers found cars on
2005-09-13 to 09-26 (S23, before that date) and again on 2005-10-17 and 10-21 (after it), and
n15 found two in S24. This lists every won flip so the switch can be dated from the data
(2026-10-11).

What the flip paid is read from what the READER recorded: a prize won by the same player in
that round whose item names a car, or a spree/card, or a note saying cash. A flip with none of
those is "unrecorded".

    python3 math/check.py mw-flip
"""
import collections
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import validate_extraction as V  # noqa: E402

RUN = BASE / "data" / "local" / "extraction" / "census1"
CAR = re.compile(r"\b(kia|chevy|chevrolet|scion|hyundai|nissan|toyota|ford|mazda|honda|"
                 r"saturn|pontiac|dodge|jeep|car)\b", re.I)
OTHER = re.compile(r"spree|sonycard|card|gift certificate|shopping", re.I)
CASH = re.compile(r"\$10,?000|\$10K|cash", re.I)


def main():
    rows = []
    for res in sorted((RUN / "results").glob("*_task_*.json")):
        ep = re.search(r"_task_(\d+)", res.name).group(1)
        try:
            task = json.load(open(RUN / "tasks" / f"task_{ep}.json"))
            result = json.load(open(res))
        except (OSError, ValueError):
            continue
        for rd in result.get("rounds") or []:
            for c in rd.get("calls") or []:
                if c.get("flip") != "won":
                    continue
                who = str(c.get("player") or "")
                items = [str(p.get("item") or "") for p in rd.get("prizes") or []
                         if isinstance(p, dict) and str(p.get("player") or "") == who
                         and p.get("state") in ("won", "bankrupted")]
                text = " ".join(items) + " " + (c.get("note") or "")
                if CAR.search(" ".join(items)):
                    kind = "car"
                elif OTHER.search(" ".join(items)):
                    kind = "spree/card"
                elif CASH.search(c.get("note") or ""):
                    kind = "cash"
                else:
                    kind = "unrecorded"
                rows.append((task.get("air_date") or "?", V._num(task.get("season")), kind, ep))
    if not rows:
        sys.exit("no won flips found -- the probe is broken, not the data")
    by = collections.defaultdict(collections.Counter)
    for d, s, k, _ in rows:
        by[d[:7]][k] += 1
    print("won Mystery Wedge flips in census1, by air month: car / spree-card / cash / unrecorded")
    for m in sorted(by):
        if m < "2003" or m > "2008-06":
            continue
        b = by[m]
        print("  %s  car %2d  spree/card %2d  cash %2d  unrecorded %2d"
              % (m, b["car"], b["spree/card"], b["cash"], b["unrecorded"]))
    cars = sorted((d, ep) for d, s, k, ep in rows if k == "car")
    print("\n  every car-paying flip (air date, episode): %s" % cars)
    tot = collections.Counter(k for _, _, k, _ in rows)
    print("  all won flips, every season: %d = %s" % (len(rows), dict(tot)))


if __name__ == "__main__":
    main()
