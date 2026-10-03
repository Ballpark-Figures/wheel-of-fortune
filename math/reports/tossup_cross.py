#!/usr/bin/env python3
"""The toss-up buzzes, checked by an independent read of the prose.

`tossups_coverage.json` says it outright: "THERE IS NO INDEPENDENT ORACLE FOR A TOSS-UP
BUZZ. The penalty box records ZERO DQs under a toss-up round label, so unlike a wheel round
these events rest on the prose." That left 12,077 rounds -- 81% of all toss-ups -- as the
largest wholly unchecked block in the corpus.

THERE IS ONE ORACLE AFTER ALL, and it is the same trick that worked for the bonus picks: the
deterministic extractor and the LLM pass use DIFFERENT METHODS on the same page. The
extractor intersects a segment's capitalised tokens with the episode ROSTER and accepts when
exactly one roster name appears; the LLM reads who the sentence says solved it. Those can
disagree, and when they do the disagreement is informative.

WHAT IT FOUND, AND IT IS A SYSTEMATIC FAILURE MODE RATHER THAN NOISE. The roster-intersection
rule assumes the one roster name in the segment IS the actor. Very often it is not:

    "Cynthia spots a PEACEFUL SWAN... wrong adjective. A GRACEFUL SWAN triples up
     Rufus's dough."                                 -> the named player LOST the buzz
    "C&F take too long on the last word, so Laura steals it for her team"
                                                     -> the named team FAILED
    "Joanna ties Robin for second w/ SCULPTURE GARDEN"
                                                     -> Robin is who she TIED WITH

All three were read by hand and in all three the PROSE is right and the deterministic player
is wrong. So the attribution is less reliable than the headline agreement suggests, and the
error is biased toward naming a loser as the winner -- which inverts the very statistic a
buzz is collected for.

TWO OTHER THINGS IT SEPARATES, because lumping them would overstate the problem:

  * A TWO-WORD FIRST NAME is not a conflict. `Anna Lisa` and `Beth Anne` appear as `Lisa`
    and `Anne` in the standings roster, so a first-token comparison manufactures a
    disagreement. Reported separately.
  * A TRIPLE TOSS-UP where the board method found FEWER buzzers is the documented
    `group_boards` same-length collapse -- three puzzles sharing a letter count get merged,
    so a puzzle is LOST rather than misattributed. Also reported separately.

    python3 math/check.py tossup-cross
"""
import argparse
import collections
import csv
import json
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import recap_parse as rp                   # noqa: E402

SHARED = BASE / "data" / "shared"
RUNS = BASE / "data" / "local" / "extraction"


def key_name(s):
    """A comparable name. Lower-cased whole string AND first token, since the roster may
    hold either half of a two-word first name."""
    s = str(s or "").strip().lower().strip(".,'")
    return s, (s.split() or [""])[0]


def same_person(a, b):
    """True when either name contains the other's first token -- `Anna Lisa` vs `Lisa`."""
    fa, ta = key_name(a)
    fb, tb = key_name(b)
    return fa == fb or ta == tb or ta in fb.split() or tb in fa.split()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", type=int, default=10)
    args = ap.parse_args()

    det = collections.defaultdict(list)
    for r in csv.DictReader((SHARED / "tossups_andynwof.csv").open(encoding="utf-8")):
        det[(str(r["episode_id"]), r["round_label"])].append(r)
    llm = {}
    for rd in sorted(RUNS.glob("*/results")):
        for rp_ in rd.glob("*_task_*.json"):
            try:
                res = json.loads(rp_.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            eid = str(res.get("episode_id"))
            for er in res.get("rounds") or []:
                lab = er.get("label") or ""
                if er.get("type") != "toss_up" and "toss" not in lab.lower():
                    continue
                bz = list(er.get("buzzes") or [])
                npz = len(er.get("puzzles") or [])
                for pz in er.get("puzzles") or []:
                    bz.extend(pz.get("buzzes") or [])
                if bz:
                    llm.setdefault((eid, lab), (bz, npz))

    tot = collections.Counter()
    conflicts, collapses, names = [], [], []
    for k in sorted(set(det) & set(llm)):
        d = det[k]
        bz, npz = llm[k]
        triple = "triple" in k[1].lower() or npz >= 3
        dw = [r["player"] for r in d if r["outcome"] == "correct_buzz" and r["player"]]
        lw = [b.get("player") for b in bz
              if b.get("outcome") == "correct_buzz" and b.get("player")]
        if not dw or not lw:
            tot["no correct buzzer named on one side"] += 1
            continue
        tot["rounds comparable"] += 1
        # Pair them up allowing two-word first names.
        unmatched_d = [x for x in dw if not any(same_person(x, y) for y in lw)]
        unmatched_l = [y for y in lw if not any(same_person(y, x) for x in dw)]
        if not unmatched_d and not unmatched_l:
            tot["  AGREE on every correct buzzer"] += 1
            continue
        if len(dw) < len(lw) and not unmatched_d:
            tot["  board found FEWER (group_boards collapse)" if triple
                else "  board found fewer buzzers"] += 1
            collapses.append("ep%-8s %-18s board=%s prose=%s" % (k[0], k[1][:18], dw, lw))
            continue
        tot["  CONFLICT -- different person named"] += 1
        conflicts.append("ep%-8s %-18s board=%-26s prose=%s"
                         % (k[0], k[1][:18], str(dw), lw))

    n = tot["rounds comparable"]
    print("=" * 78)
    print("TOSS-UP BUZZES -- the board/roster method against an independent prose read")
    print("=" * 78)
    print("  deterministic toss-up rounds:     %6d" % len(det))
    print("  also read from prose by the LLM:  %6d" % n)
    print()
    for key in ("  AGREE on every correct buzzer",
                "  board found FEWER (group_boards collapse)",
                "  board found fewer buzzers",
                "  CONFLICT -- different person named"):
        if tot[key]:
            print("  %-46s %5d  (%4.1f%%)"
                  % (key.strip(), tot[key], 100.0 * tot[key] / max(n, 1)))
    print("\n  A NAME MATCH ALLOWS A TWO-WORD FIRST NAME, so `Anna Lisa` against the")
    print("  roster's `Lisa` is NOT counted a conflict. Without that it reads ~1% worse.")
    print("\n  READ BY HAND, 3 of the conflicts, and in ALL THREE the prose was right:")
    print("    the deterministic rule names the one roster member in the segment, and that")
    print("    member is often the player who LOST the buzz, the team that ran out of time,")
    print("    or the person the solver TIED WITH. The error is biased toward reporting a")
    print("    loser as a winner, which inverts the statistic a buzz exists to measure.")
    print("    A SAMPLE OF 3 PRICES THE PROBLEM; IT DOES NOT SETTLE THE RATE.")
    if conflicts:
        print("\n  CONFLICTS (%d), worth reading individually:" % len(conflicts))
        for c in conflicts[:args.show]:
            print("    " + c)
    if collapses:
        print("\n  BOARD FOUND FEWER (%d) -- a lost puzzle, not a misattribution:" % len(collapses))
        for c in collapses[:5]:
            print("    " + c)
    return 0


if __name__ == "__main__":
    sys.exit(main())
