#!/usr/bin/env python3
"""`N R's to double up` -- the player's money multiplied, or just a wheel space? By season.

RULES.md settled "xN up is the round money multiplied by N" on a one-off probe (5 rounds
only that way, 0 at $500 a letter), measured on the newest seasons. census1 n1610 then found
an S23 round ("three H's to double up", ep78707) that closes only as an ordinary $300
space. Readers follow the brief, so if the wording meant something else in older seasons
they record it wrong -- hence this measurement before reading further back (2026-10-11).

WHAT ARITHMETIC CAN AND CANNOT SAY. The multiplier reading prices the call at (N-1) x the
player's money so far. Any amount that fits is ALSO a possible wheel space, so a close never
PROVES the multiplier. What is informative:
  * the figure lands EXACTLY on (N-1) x the money so far -- a coincidence for a wheel space,
    so evidence FOR the multiplier;
  * the figure leaves a different, plausible wheel amount -- evidence AGAINST it.

For each multiplier-worded call whose player has a stated figure, the call is re-priced at
$0 and the residual R (what the call must have earned for the figure to close) is compared
with the multiplier amount. Every such call lands in exactly one row.

    python3 math/check.py bank-multiplier
"""
import collections
import copy
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import validate_extraction as V  # noqa: E402

RUN = BASE / "data" / "local" / "extraction" / "census1"
WORDED = re.compile(r"\b(?:double|triple|quadruple|quintuple)s?\s+(?:up|her|his|their)\b"
                    r"|\bx\s?\d+\s*(?:up|multiplier)\b", re.I)


def era(season):
    if season is None:
        return "?"
    return "S%d" % season


def main():
    rows = collections.defaultdict(collections.Counter)
    examples = collections.defaultdict(list)
    for res in sorted((RUN / "results").glob("*_task_*.json")):
        ep = re.search(r"_task_(\d+)", res.name).group(1)
        try:
            task = json.load(open(RUN / "tasks" / f"task_{ep}.json"))
            result = json.load(open(res))
        except (OSError, ValueError):
            continue
        season = V._num(task.get("season"))
        for rnd, er, carried in V.walk_rounds(task, result):
            calls = er.get("calls") or []
            for i, c in enumerate(calls):
                worded = bool(c.get("bank_multiplier")) or bool(WORDED.search(c.get("note") or ""))
                if not worded or c.get("outcome") != "hit":
                    continue
                mult = c.get("_bank_x_value")
                cnt = c.get("count") if isinstance(c.get("count"), int) and c["count"] > 0 else 1
                # re-price this one call at $0 and read the residual the figure leaves
                e2 = copy.deepcopy(er)
                c2 = e2["calls"][i]
                for k in ("bank_multiplier", "_bank_x_value", "value_derived"):
                    c2.pop(k, None)
                c2.update({"value": 0, "value_form": "leading", "wedge": None})
                rs = []
                V._g7(rnd, e2, [], continues_fragment=bool(carried), season=season,
                      residuals=rs)
                mine = [x for x in rs if x["player"] == V.first_name(str(c.get("player")))
                        or x["player"] == str(c.get("player"))]
                mine = [x for x in mine if isinstance(x.get("stated"), (int, float))
                        and isinstance(x.get("priced"), (int, float))]
                if not mine:
                    rows[era(season)]["no stated figure for that player -- cannot tell"] += 1
                    continue
                R = int(mine[0]["stated"] - mine[0]["priced"])
                wheel = R > 0 and R % cnt == 0 and 100 <= R // cnt <= 5000 and (R // cnt) % 50 == 0
                if mult and R == mult:
                    k = "FITS the multiplier exactly (evidence for it)"
                elif mult and wheel:
                    k = "contradicts the multiplier, fits a wheel space (evidence against it)"
                elif not mult and wheel:
                    k = "multiplier not computable; a wheel space fits"
                else:
                    k = "fits neither"
                rows[era(season)][k] += 1
                if len(examples[k]) < 3:
                    examples[k].append("ep%s %s: R=%d, multiplier=%s, count=%d"
                                       % (ep, er.get("label"), R, mult, cnt))
    if not rows:
        sys.exit("no multiplier-worded calls found -- the probe is broken, not the data")
    keys = ["FITS the multiplier exactly (evidence for it)",
            "contradicts the multiplier, fits a wheel space (evidence against it)",
            "multiplier not computable; a wheel space fits", "fits neither",
            "no stated figure for that player -- cannot tell"]
    print("multiplier-worded hits ('N R's to double up', 'x4 up') in census1, by season")
    print("%-6s %6s %8s %8s %7s %8s  total" % ("season", "FOR", "AGAINST", "no-mult", "neither",
                                                "no-fig"))
    tot = collections.Counter()
    for s in sorted(rows, key=lambda x: (x == "?", int(x[1:]) if x != "?" else 0)):
        r = rows[s]
        tot.update(r)
        print("%-6s %6d %8d %8d %7d %8d  %d" % (s, *(r[k] for k in keys), sum(r.values())))
    print("%-6s %6d %8d %8d %7d %8d  %d" % ("ALL", *(tot[k] for k in keys), sum(tot.values())))
    for k in keys[:4]:
        if examples[k]:
            print("\n  %s:" % k)
            for e in examples[k]:
                print("    " + e)


if __name__ == "__main__":
    main()
