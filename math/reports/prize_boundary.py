#!/usr/bin/env python3
"""When did a PRIZE-wedge letter start paying $500? G7 under $0 and under $500, by season.

The validator prices a prize-wedge consonant at $0 before S29 and $500 from S29. The
published date (wheeloffortunehistory.fandom.com, "Prize Wedge"; Season 30 timeline) is
September 2012, i.e. Season 30 -- and five census1 readers filed S29 rounds closing at $0.
This prices every extracted round holding a prize-wedge hit in S28-S31 BOTH ways with G7
itself (no second money path), so the boundary is measured rather than argued.

Read the "closes ONLY" counts; a round closing under both readings does not discriminate.

    python3 math/check.py prize-boundary
"""
import collections
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import validate_extraction as V  # noqa: E402

SEASONS = (28, 29, 30, 31)


def main():
    orig = V.wedge_cash
    force = {"value": None}

    def priced(wedge, count, season=None, prose=None, letter=None, flip=None):
        if (force["value"] is not None and (wedge or "").strip()
                and V.normalize_wedge(wedge) is None):
            return force["value"] * (count if isinstance(count, int) and count > 0 else 1), True
        return orig(wedge, count, season, prose, letter, flip)

    V.wedge_cash = priced
    seen = {}
    try:
        for res in (BASE / "data" / "local" / "extraction").glob("*/results/*_task_*.json"):
            ep = re.search(r"_task_(\d+)\.json", res.name).group(1)
            tp = res.parent.parent / "tasks" / f"task_{ep}.json"
            try:
                task, result = json.load(open(tp)), json.load(open(res))
            except (OSError, ValueError):
                continue
            season = V._num(task.get("season"))
            if season not in SEASONS:
                continue
            for rnd, er, carried in V.walk_rounds(task, result):
                if not any((c.get("wedge") or "").strip() and V.normalize_wedge(c.get("wedge")) is None
                           and c.get("outcome") == "hit" for c in er.get("calls") or []):
                    continue
                out = []
                for v in (0, 500):
                    force["value"] = v
                    out.append(V._g7(rnd, er, [], continues_fragment=bool(carried), season=season))
                seen[(ep, er.get("label"))] = (season, out[0], out[1])
    finally:
        V.wedge_cash = orig
    if not seen:
        sys.exit("no prize-wedge rounds found in S28-S31 -- the probe is broken, not the data")
    print("prize-wedge rounds, G7 priced at $0/letter and at $500/letter (distinct episode/round)")
    for s in SEASONS:
        rows = [v for v in seen.values() if v[0] == s]
        only0 = sum(1 for _, a, b in rows if a is True and b is not True)
        only500 = sum(1 for _, a, b in rows if b is True and a is not True)
        both = sum(1 for _, a, b in rows if a is True and b is True)
        print("  S%d: %3d rounds | closes ONLY at $0: %2d | ONLY at $500: %2d | both: %2d"
              % (s, len(rows), only0, only500, both))


if __name__ == "__main__":
    main()
