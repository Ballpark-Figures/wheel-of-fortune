#!/usr/bin/env python3
"""Which seasons have a plain $1,000 wheel space? Counted from what the readers recorded.

The run brief said "the $1,000 space exists at S17-S28", with no source. census1 batch n22
(2026-10-14) had readers find it at S16, four times. This counts every lettered WHEEL hit
(no wedge, not a speed-up) whose per-letter value is exactly $1,000, by season, over all
such hits with a value -- so each season prints its own denominator.

A reader TRANSCRIBES the value the recap prints, so a zero over thousands of calls is a real
absence and not a reader habit -- but it is evidence about this corpus, not a published rule.

    python3 math/check.py space-1000
"""
import collections
import json
import pathlib
import re

BASE = pathlib.Path(__file__).resolve().parent.parent
RUN = BASE / "data" / "local" / "extraction" / "census1"


def main():
    hit = collections.Counter()
    tot = collections.Counter()
    first = {}
    for res in sorted((RUN / "results").glob("*_task_*.json")):
        ep = re.search(r"_task_(\d+)", res.name).group(1)
        try:
            task = json.load(open(RUN / "tasks" / f"task_{ep}.json"))
            result = json.load(open(res))
        except (OSError, ValueError):
            continue
        s = task.get("season")
        if not s:
            continue
        for rd in result.get("rounds") or []:
            if rd.get("type") == "speed_up" or "peed" in (rd.get("label") or ""):
                continue
            for c in rd.get("calls") or []:
                if c.get("outcome") != "hit" or c.get("wedge") or c.get("phase") == "speed_up":
                    continue
                v, n = c.get("value"), c.get("count") or 0
                if not isinstance(v, (int, float)) or not n:
                    continue
                tot[s] += 1
                per = v if c.get("value_form") == "per_letter" else v / n
                if per == 1000:
                    hit[s] += 1
                    d = task.get("air_date")
                    if d:
                        first[s] = min(first.get(s, d), d)
    if not tot:
        raise SystemExit("ABORT: no wheel hits with a value found -- the probe is broken")
    print("lettered wheel hits priced at $1,000 a letter, by season (of all valued wheel hits)")
    for s in sorted(tot):
        print("  S%-3d %4d of %5d  %s" % (s, hit[s], tot[s],
                                        ("first " + first[s]) if s in first else ""))


if __name__ == "__main__":
    main()
