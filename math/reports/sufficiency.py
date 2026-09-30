#!/usr/bin/env python3
"""Can the strategy analysis actually be computed from what we extract?

Written after nine gates had been built WITHOUT anyone checking the data against the
questions it exists to answer. Every gate so far tests whether the extraction is
FAITHFUL; none tests whether it is SUFFICIENT. Those are different, and the second is
what decides whether the corpus was worth building.

For every call, a strategy model needs the DECISION STATE the player faced. This
reconstructs that state and reports how much of it is available, so a gap shows up now
rather than after a 40-hour run.

Usage:
    python3 math/check.py sufficiency --run math/data/local/extraction/money
"""

import argparse
import collections
import glob
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import build_calls as B  # noqa: E402
import validate_extraction as V  # noqa: E402

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    args = ap.parse_args()
    run = pathlib.Path(args.run)

    tasks = {}
    for f in glob.glob(str(run / "tasks" / "task_*.json")):
        t = json.loads(pathlib.Path(f).read_text())
        tasks[t["episode_id"]] = t

    have = collections.Counter()
    for f in sorted(glob.glob(str(run / "results" / "*_task_*.json"))):
        d = json.loads(pathlib.Path(f).read_text())
        t = tasks.get(d.get("episode_id"))
        if not t:
            continue
        by_label = {x["label"]: x for x in t["rounds"]}
        for r in d.get("rounds", []):
            rnd = by_label.get(r.get("label")) or {}
            answer = (rnd.get("known_answer") or rnd.get("carried_answer")
                      or r.get("prose_answer")
                      or (rnd.get("known_answers") or [None])[0])
            calls = r.get("calls") or []
            rate = V._num(r.get("speed_up_rate"))
            rtype = rnd.get("type")
            running = collections.defaultdict(int)
            priced_so_far = True
            for i, c in enumerate(calls):
                have["calls"] += 1
                if answer:
                    have["board state before the call"] += 1
                have["letters already called"] += 1
                if c.get("player"):
                    have["the actor"] += 1
                if c.get("outcome"):
                    have["action + outcome"] += 1
                # The money a player stands to lose is what they have accumulated SO
                # FAR. A prize wedge LATER in the round does not make the earlier
                # decisions unknowable, so this is per-call, not a whole-round veto.
                if priced_so_far:
                    have["money at risk, at the moment of the call"] += 1
                # Only a call that actually INVOLVED a spin has a wheel value to know.
                spun, landed = B.spin_info(c, rtype, t.get("season"))
                if spun:
                    have["spins"] += 1
                    if landed != "UNKNOWN":
                        have["  ...of which the wheel value is known"] += 1
                amt, ok = V._call_money(c, rate)
                if not ok:
                    priced_so_far = False
                elif c.get("player"):
                    running[c["player"]] += amt

    n = have["calls"]
    print("decision-state coverage over %d calls\n" % n)
    for k in ("board state before the call", "letters already called", "the actor",
              "action + outcome", "money at risk, at the moment of the call"):
        print("  %-42s %6d  %5.1f%%" % (k, have[k], 100.0 * have[k] / max(n, 1)))
    sp = have["spins"]
    print("\n  %-42s %6d" % ("calls that involved a spin", sp))
    print("  %-42s %6d  %5.1f%%" % ("  ...wheel value known", 
                                    have["  ...of which the wheel value is known"],
                                    100.0 * have["  ...of which the wheel value is known"]
                                    / max(sp, 1)))


if __name__ == "__main__":
    main()
