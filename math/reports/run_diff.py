#!/usr/bin/env python3
# A/B two extraction runs over the SAME episodes.
#
# Exists because a gate percentage moving between runs is ambiguous when the episodes
# also changed -- a harder draw and a worse extractor look identical. Holding the
# episodes fixed and diffing per round makes the cause visible: rounds that went from
# abstained to extracted are recovered data, rounds that moved the other way are a
# regression, and calls appearing or vanishing say how much was at stake.
#
# Usage:
#     python3 math/check.py run-diff --before <dir> --after <dir>

import argparse
import collections
import json
import pathlib
import sys


def load(d):
    """(episode_id, round_label) -> (n_calls, unclear)."""
    out = {}
    for p in pathlib.Path(d).glob("*_task_*.json"):
        if p.name.startswith("_"):
            continue
        try:
            r = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        for rnd in r.get("rounds", []):
            key = (r.get("episode_id"), rnd.get("label"))
            calls = rnd.get("calls") or []
            out[key] = (len(calls), bool(rnd.get("unclear")))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", required=True)
    ap.add_argument("--after", required=True)
    args = ap.parse_args()

    A, B = load(args.before), load(args.after)
    shared = sorted(set(A) & set(B), key=lambda k: (str(k[0]), str(k[1])))
    if not shared:
        sys.exit("no rounds in common")

    c = collections.Counter()
    recovered, regressed = [], []
    for k in shared:
        (na, ua), (nb, ub) = A[k], B[k]
        c["rounds"] += 1
        c["calls_before"] += na
        c["calls_after"] += nb
        if ua and not ub:
            c["recovered"] += 1
            recovered.append((k, nb))
        elif ub and not ua:
            c["regressed"] += 1
            regressed.append((k, na))
        elif nb > na:
            c["more_calls"] += 1
        elif nb < na:
            c["fewer_calls"] += 1
    c["unclear_before"] = sum(1 for k in shared if A[k][1])
    c["unclear_after"] = sum(1 for k in shared if B[k][1])

    print("rounds in common          %d" % c["rounds"])
    print("unclear BEFORE            %d" % c["unclear_before"])
    print("unclear AFTER             %d" % c["unclear_after"])
    print("  recovered (unclear -> extracted)  %d" % c["recovered"])
    print("  regressed (extracted -> unclear)  %d" % c["regressed"])
    print("calls BEFORE              %d" % c["calls_before"])
    print("calls AFTER               %d   (%+d)"
          % (c["calls_after"], c["calls_after"] - c["calls_before"]))
    print("  rounds with more calls  %d" % c["more_calls"])
    print("  rounds with fewer calls %d" % c["fewer_calls"])
    if recovered:
        print("\nrecovered rounds (now yielding calls):")
        for (eid, lab), n in recovered[:15]:
            print("  ep %s  %-26s %d calls" % (eid, lab, n))
    if regressed:
        print("\nREGRESSED rounds (investigate):")
        for (eid, lab), n in regressed[:15]:
            print("  ep %s  %-26s lost %d calls" % (eid, lab, n))


if __name__ == "__main__":
    sys.exit(main())
