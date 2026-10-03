#!/usr/bin/env python3
"""Would the ledger NOTICE if a rule we price with were WRONG?

`check.py rule-coverage` says how many rounds DISCRIMINATE each rule. This asks the
prior question, and it is the one that decides whether that report means anything:
**set each rule's wired value to its own competing reading and count how many rounds stop
closing.** A rule whose rounds all close either way is a rule the corpus cannot check,
however many "confirmations" have been filed against it.

WHY THIS IS A STANDING CHECK AND NOT A ONE-OFF. On 2026-10-03 the coverage report's
discrimination counts roughly doubled on nothing at all: a patched wrapper restated a
signature it did not own, every call under it raised, the exception was swallowed to `None`,
and `None is not True` made every rule read as discriminating. The report was unable to tell
a crash from a finding, and nothing in the suite would have caught it -- the numbers simply
got better. A report that grades the rules needs a report that grades it.

READ IT AS A FLOOR, NOT A SCORE. `DETECTS` means at least one round breaks when the rule is
wrong, so the corpus has some purchase on it. The RATIO matters more than the fact: 62 of 113
rounds breaking is a rule the data has a real grip on; 3 of 30 is a rule resting on three
rounds, and the next extraction could move it.

    python3 math/check.py rule-mutation
"""
import argparse
import collections
import json
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE / "reports"))
import validate_extraction as V            # noqa: E402
import rule_coverage as RC                 # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-ratio", type=float, default=0.05,
                    help="flag a rule whose break ratio falls below this as THIN")
    args = ap.parse_args()

    team = {}
    for line in RC.STRUCT.open(encoding="utf-8"):
        d = json.loads(line)
        team[str(d.get("id"))] = V.rp.is_team_episode(d.get("rounds"))
    results = RC.load_results(team)

    print("=" * 78)
    print("RULE MUTATION -- set each rule WRONG; do any rounds notice?")
    print("=" * 78)
    print("  A rule whose rounds close either way cannot be checked by this corpus,")
    print("  however many confirmations have been filed against it.\n")
    print("%-18s %8s %8s %7s  %s"
          % ("rule", "closes", "breaks", "ratio", "verdict"))
    print("-" * 78)

    tally = collections.Counter()
    for rule in RC.RULES:
        spec = RC.ALT.get(rule.key)
        alt_round = RC.ALT_ROUND.get(rule.key)
        alt_ctx = RC.ALT_CTX.get(rule.key)
        if spec is None and alt_round is None and alt_ctx is None:
            continue
        base = broke = 0
        for (_eid, _label), (er, trnd, season, tm) in results.items():
            if trnd is None:
                continue
            try:
                hit = (bool(rule.exercise(er)) if rule.exercise
                       else bool(rule.wedges)
                       and bool(RC.agent_wedges(er) & set(rule.wedges)))
            except Exception:
                hit = False
            if not hit or RC._closes(trnd, er, season, tm) is not True:
                continue
            base += 1
            if RC.discriminates(rule, trnd, er, season, tm):
                broke += 1
        ratio = (broke / base) if base else 0.0
        if not base:
            verdict, key = "no closing round to mutate", "NO DATA"
        elif not broke:
            verdict, key = "!! BLIND -- every round closes either way", "BLIND"
        elif ratio < args.min_ratio:
            verdict, key = "DETECTS, but thinly (%.0f%% of rounds)" % (100 * ratio), "THIN"
        else:
            verdict, key = "DETECTS a wrong rule", "DETECTS"
        tally[key] += 1
        print("%-18s %8d %8d %6.0f%%  %s" % (rule.key, base, broke, 100 * ratio, verdict))

    print("\n  " + ", ".join("%s=%d" % kv for kv in sorted(tally.items())))
    if RC.CRASHES:
        print("\n  !! %d G7 call(s) RAISED during this run. A crash is not a finding, and"
              % len(RC.CRASHES))
        print("     the whole reason this report exists is that one once read as one.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
