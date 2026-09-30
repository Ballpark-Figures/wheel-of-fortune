#!/usr/bin/env python3
# Inter-agent agreement on deliberately duplicated work.
#
# The gates in validate_extraction.py catch an extraction that is internally
# inconsistent. They cannot catch one that is consistently WRONG in the same way
# every time. Handing the same episodes to two agents and comparing is the check for
# that: if two independent readings of the same prose agree, the reading is probably
# the prose's, not the reader's.
#
# Reported separately for hits and misses, because they have different failure modes
# -- a hit is usually stated outright, while a miss is often INFERRED from the turn
# passing, so misses are where two readers are most likely to diverge.
#
# Usage:
#     python3 math/check.py agent-agreement --results <dir> --a alpha --b delta

import argparse
import collections
import json
import pathlib
import sys


def load(results, agent):
    out = {}
    for p in pathlib.Path(results).glob(agent + "_task_*.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        for r in d.get("rounds", []):
            key = (d.get("episode_id"), r.get("label"))
            out[key] = r.get("calls") or []
    return out


def seq(calls, kinds):
    return [(c.get("letter"), c.get("outcome")) for c in calls
            if c.get("outcome") in kinds]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    args = ap.parse_args()

    A, B = load(args.results, args.a), load(args.results, args.b)
    shared = sorted(set(A) & set(B), key=lambda k: (str(k[0]), str(k[1])))
    if not shared:
        sys.exit("no overlapping rounds between %s and %s" % (args.a, args.b))

    c = collections.Counter()
    diffs = []
    for k in shared:
        a, b = A[k], B[k]
        c["rounds"] += 1
        if [x.get("letter") for x in a] == [x.get("letter") for x in b]:
            c["identical_call_order"] += 1
        amiss = {x.get("letter") for x in a if x.get("outcome") == "miss"}
        bmiss = {x.get("letter") for x in b if x.get("outcome") == "miss"}
        ahit = {x.get("letter") for x in a if x.get("outcome") in ("hit", "buy_vowel_hit")}
        bhit = {x.get("letter") for x in b if x.get("outcome") in ("hit", "buy_vowel_hit")}
        if ahit == bhit:
            c["same_hits"] += 1
        if amiss == bmiss:
            c["same_misses"] += 1
        else:
            diffs.append({"episode": k[0], "round": k[1],
                          "only_%s" % args.a: sorted(amiss - bmiss),
                          "only_%s" % args.b: sorted(bmiss - amiss)})
        c["hit_letters_a"] += len(ahit)
        c["hit_letters_b"] += len(bhit)
        c["miss_letters_a"] += len(amiss)
        c["miss_letters_b"] += len(bmiss)

    n = c["rounds"]
    print("overlapping rounds            %d" % n)
    print("  identical call ORDER        %d  (%d%%)"
          % (c["identical_call_order"], 100 * c["identical_call_order"] // max(n, 1)))
    print("  same HIT set                %d  (%d%%)"
          % (c["same_hits"], 100 * c["same_hits"] // max(n, 1)))
    print("  same MISS set               %d  (%d%%)"
          % (c["same_misses"], 100 * c["same_misses"] // max(n, 1)))
    print("\n  letters found: %s hits=%d misses=%d | %s hits=%d misses=%d"
          % (args.a, c["hit_letters_a"], c["miss_letters_a"],
             args.b, c["hit_letters_b"], c["miss_letters_b"]))
    if diffs:
        print("\nmiss-set disagreements (first 10):")
        for d in diffs[:10]:
            print("  ep %s %s: only_%s=%s only_%s=%s"
                  % (d["episode"], d["round"], args.a, d["only_%s" % args.a],
                     args.b, d["only_%s" % args.b]))
    out = pathlib.Path(args.results) / "_agreement.json"
    out.write_text(json.dumps({"counts": dict(c), "diffs": diffs}, indent=2))
    print("\n-> %s" % out)


if __name__ == "__main__":
    sys.exit(main())
