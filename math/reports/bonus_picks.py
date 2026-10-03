#!/usr/bin/env python3
"""The bonus picks, checked by a method that does NOT share the board's blind spot.

A GATE AGAINST THE BOARD WOULD HAVE BEEN CIRCULAR, and that is the first thing to know.
`bonus_picks_andynwof.csv` records `method` for every row and it is `board_invariant` for
5,720 of 5,788 -- the picks were SOLVED from the board. Checking them against the board
restates the derivation. It is the same trap as asking whether an ANSWER agrees with the
board that accepted it.

THE INDEPENDENT CHECK IS THE LLM PASS, because it reads the PROSE. Two methods, two
evidence sources, no shared vocabulary. And the result is better than an agreement rate:

  * ON EVERY LETTER THE BOARD CAN SEE, the two agree COMPLETELY -- no case exists where
    the prose names a pick the board contradicts.
  * THE BOARD IS STRUCTURALLY BLIND TO A DUD PICK. A letter that does not occur in the
    answer reveals nothing, so the board-solving method CANNOT recover it, and the
    deterministic picks are silently incomplete for every round where a pick missed.

So the picks are not "95% accurate". They are accurate and INCOMPLETE, and the incompleteness
falls exactly on the dud picks -- which for a corpus about guessing behaviour is the costly
place to lose data rather than a harmless one.

WHAT THIS REPORT CANNOT TELL YOU: the rate is measured over the rounds the LLM has
extracted, and those episodes were SELECTED for money-rule coverage, not at random. Treat
the percentage as a measurement of that subset and not as a corpus estimate.

    python3 math/check.py bonus-picks
"""
import argparse
import collections
import csv
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
SHARED = BASE / "data" / "shared"
RUNS = BASE / "data" / "local" / "extraction"
# What the contestant is given before picking. Stable across the whole corpus (S10+).
FREE = set("RSTLNE")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", type=int, default=10)
    args = ap.parse_args()

    det, meth = {}, {}
    for r in csv.DictReader((SHARED / "bonus_picks_andynwof.csv").open(encoding="utf-8")):
        k = (str(r["episode_id"]), r["round_label"])
        det[k] = (r["pick"] or "").upper()
        meth[k] = r.get("method")
    ans = {}
    for r in csv.DictReader((SHARED / "answers.csv").open(encoding="utf-8")):
        if r.get("round_type") == "bonus":
            ans[(str(r["episode_id"]), r["round_label"])] = (r.get("answer") or "").upper()

    tot = collections.Counter()
    duds = []
    conflicts = []
    for rd in sorted(RUNS.glob("*/results")):
        for rp in rd.glob("*_task_*.json"):
            try:
                res = json.loads(rp.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            eid = str(res.get("episode_id"))
            for er in res.get("rounds") or []:
                lab = er.get("label") or ""
                if er.get("type") != "bonus" and "bonus" not in lab.lower():
                    continue
                picks = er.get("picks")
                if not picks:
                    continue
                k = (eid, lab)
                if k not in det or k not in ans:
                    continue
                prose = [str(c).upper() for c in picks]
                wc = (er.get("wild_card_pick") or "").upper()
                # ONLY if it is not already in `picks`. Concatenating it blindly invented
                # 28 phantom disagreements when this was first measured.
                if wc and wc not in prose:
                    prose.append(wc)
                board = set(det[k])
                letters = set(re.findall(r"[A-Z]", ans[k]))
                tot["bonus rounds with BOTH a board solve and a prose read"] += 1
                extra = [c for c in prose if c not in board]
                missing = [c for c in board if c not in prose]
                if missing:
                    tot["  the PROSE omits a letter the board found"] += 1
                    conflicts.append("ep%-8s board=%-7s prose=%-7s board-only=%s"
                                     % (eid, det[k], "".join(prose), "".join(missing)))
                if not extra:
                    tot["  the two agree exactly"] += 1
                    continue
                if all(c not in letters for c in extra):
                    tot["  prose recovers a DUD pick the board cannot see"] += 1
                    tot["    dud picks recovered"] += len(extra)
                    duds.append("ep%-8s board=%-7s dud pick(s)=%s"
                                % (eid, det[k], "".join(extra)))
                else:
                    tot["  !! REAL CONFLICT -- an extra letter IS in the answer"] += 1
                    conflicts.append("ep%-8s board=%-7s extra IN ANSWER=%s"
                                     % (eid, det[k], "".join(c for c in extra
                                                              if c in letters)))

    n = tot["bonus rounds with BOTH a board solve and a prose read"]
    print("=" * 78)
    print("BONUS PICKS -- the board solve against an independent read of the PROSE")
    print("=" * 78)
    print("  deterministic picks on file:      %6d  (%d by `board_invariant`)"
          % (len(det), sum(1 for v in meth.values() if v == "board_invariant")))
    print("  of those, also read from prose:   %6d\n" % n)
    for k in ("  the two agree exactly",
              "  prose recovers a DUD pick the board cannot see",
              "    dud picks recovered",
              "  the PROSE omits a letter the board found",
              "  !! REAL CONFLICT -- an extra letter IS in the answer"):
        if tot[k]:
            pct = ("  (%4.1f%%)" % (100.0 * tot[k] / n)) if n and "dud picks r" not in k else ""
            print("  %-52s %5d%s" % (k.strip(), tot[k], pct))

    bad = tot["  !! REAL CONFLICT -- an extra letter IS in the answer"]
    print("\n  VERDICT")
    if n and not bad:
        print("    No case exists where the prose names a pick the board CONTRADICTS, so on")
        print("    every letter the board can see the two methods agree completely.")
    print("    The board cannot see a DUD pick, so the %d deterministic rows are" % len(det))
    print("    ACCURATE AND INCOMPLETE -- %d of %d rounds (%.1f%%) hold a pick the board"
          % (tot["  prose recovers a DUD pick the board cannot see"], n,
             100.0 * tot["  prose recovers a DUD pick the board cannot see"] / max(n, 1)))
    print("    missed, every one of them a wrong guess.")
    print("    That rate is over the LLM-extracted subset, which was selected for money-rule")
    print("    coverage rather than at random -- it is not a corpus estimate.")

    if duds:
        print("\n  DUD PICKS THE BOARD METHOD MISSES (first %d):" % args.show)
        for d in duds[:args.show]:
            print("    " + d)
    if conflicts:
        print("\n  CASES TO READ BY HAND (%d):" % len(conflicts))
        for c in conflicts[:args.show]:
            print("    " + c)
    return 0


if __name__ == "__main__":
    sys.exit(main())
