#!/usr/bin/env python3
"""WHY can't we price a round -- is it the SOURCE, or is it us?

`money_status` says 56.8% of one 300-episode run is `not_checked`, and that one number
carries two completely different situations:

  * the recap PRINTS NO TOTAL to reconcile against -- a source limit, a ceiling, nothing
    to do about it; and
  * a wedge value we have not settled, or a torn round whose halves we do not join -- OURS,
    and a backlog item.

Reporting them together makes the ceiling look like a backlog, or the backlog look like a
ceiling, depending on which way you want to read it. This splits them.

It answers a question the user asked directly (2026-10-03): "how much of that is from
rounds where there isn't enough information to reconcile, and how much is from rounds
where it probably is possible but we haven't given the LLM a chance to do it?" The answer
on `s34run` was 94.1% source / 5.9% ours -- and the measurement was a throwaway script
until this file existed, which is exactly the habit CLAUDE.md's "NOTHING CHECKS THE
CHECKER" section exists to break.

KNOWN-POSITIVE, and the report refuses to run without it: its own `not_checked` total must
equal `build_calls.money_status`'s. The two walk the same rounds through the same function,
so a mismatch means this report is measuring something else -- which is how a zero or a
flattering split would otherwise sail through.

Usage:
    python3 math/check.py money-gaps data/local/extraction/s34run
    python3 math/check.py money-gaps data/local/extraction/s34run data/local/extraction/we1
"""
import argparse
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import build_calls as B  # noqa: E402
import validate_extraction as V  # noqa: E402

# WHICH SIDE OF THE LINE EACH REASON FALLS ON. Matched against the n/a note's SIGNATURE,
# so one entry covers every contestant and every amount. A reason that matches nothing is
# reported as UNCLASSIFIED rather than folded into either side -- a new blocker must not
# be able to hide inside "source limit", which is the comfortable answer.
SOURCE = (
    ("prints no total", "the recap prints no total for the round"),
    ("gapped round is missing calls", "the recap CUT calls from the round"),
    ("not state", "a figure the recap does not state readably"),
    ("readable form", "a figure the recap does not state readably"),
    ("SOURCE BOARD INCONSISTENT", "the recap's own board contradicts itself"),
    ("caller the prose never names", "the recap never names the caller"),
)
OURS = (
    ("unpriced wedge", "a wedge value we have not settled"),
    ("not fully priced", "a wedge value we have not settled"),
    ("continues a wheel fragment", "a torn round: we do not join its halves"),
    ("covers BOTH", "a torn round: we do not join its halves"),
    ("season is unknown", "the season is unresolved, so the house floor cannot apply"),
    ("do not partition", "stated figures do not partition the round's money"),
    ("converts to a Speed-Up", "a mid-round speed-up conversion we do not model"),
    ("carries a prize", "the prize-fold question is unsettled"),
    ("house minimum", "the house-minimum top-up is not reconciled"),
    ("names no player", "an unpriced call we could not attribute"),
)


def bucket(sig):
    for frag, label in SOURCE:
        if frag in sig:
            return "SOURCE", label
    for frag, label in OURS:
        if frag in sig:
            return "OURS", label
    return "UNCLASSIFIED", sig[:70]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+", type=pathlib.Path)
    args = ap.parse_args()

    for run in args.runs:
        one_run(run)


def one_run(run):
    tasks = {}
    for p in (run / "tasks").glob("task_*.json"):
        t = json.loads(p.read_text())
        tasks[t.get("episode_id") or t.get("id")] = t
    if not tasks:
        print("!! %s has no tasks/" % run)
        return

    mstat = collections.Counter()
    # THE MONEY ROUNDS ALONE. Toss-ups and bonus rounds carry no running money, so they can
    # never reconcile and belong in no money denominator; folding them in made "55% not
    # checked" mean mostly "toss-ups have no total", which hid the money rounds that really
    # are unchecked (the user, 2026-10-10). So the wheel/speed-up population is reported
    # separately, with its own reasons.
    mstat_money = collections.Counter()
    reasons_money = collections.Counter()
    sides = collections.Counter()
    reasons = collections.Counter()
    unpriced = collections.defaultdict(lambda: {"rounds": set(), "seasons": set()})
    seen = set()
    for p in sorted((run / "results").glob("*_task_*.json")):
        try:
            r = json.loads(p.read_text())
        except json.JSONDecodeError:
            continue
        eid = r.get("episode_id")
        t = tasks.get(eid)
        if not t:
            continue
        season = V._num(t.get("season"))
        for rnd, er, _carried in V.walk_rounds(t, r):
            if not rnd:
                continue
            key = (eid, er.get("label"))
            if key in seen:
                continue
            seen.add(key)
            st = B.money_status(rnd, er, season=season)
            mstat[st] += 1
            money_round = (rnd.get("type") or "") in ("wheel", "speed_up")
            if money_round:
                mstat_money[st] += 1
            if st != "not_checked":
                continue
            notes = []
            V._g7(rnd, er, notes, season=season)
            na = [n for n in notes if V.classify_note(n) == "na"]
            if not na:
                # Every n/a path appends a note as of 2026-10-03. One that does not is a
                # DEFECT in the gate, not an empty bucket, so it is named rather than
                # quietly counted as source.
                sides["UNCLASSIFIED"] += 1
                reasons[("UNCLASSIFIED", "the gate returned n/a with NO reason -- fix _g7")] += 1
                if money_round:
                    reasons_money[("UNCLASSIFIED", "the gate returned n/a with NO reason")] += 1
                continue
            side, label = bucket(V.na_signature(na[0]))
            sides[side] += 1
            if money_round:
                reasons_money[(side, label)] += 1
            if label == "a wedge value we have not settled":
                prose = rnd.get("prose") or ""
                _num_rate = V._num(er.get("speed_up_rate"))
                for c in er.get("calls") or []:
                    w = (c.get("wedge") or "").strip()
                    _, ok = V._call_money(c, _num_rate, season, prose)
                    if not ok:
                        u = unpriced[(" ".join(w.upper().split())[:40] if w else
                                      "(no wedge) outcome=%s value=%r"
                                      % (c.get("outcome"), c.get("value")))]
                        u["rounds"].add(key)
                        if season:
                            u["seasons"].add(season)
            reasons[(side, label)] += 1

    rounds = sum(mstat.values())
    na = mstat["not_checked"]
    print("=" * 78)
    print("MONEY GAPS -- %s" % run.name)
    print("=" * 78)
    if not rounds:
        print("  no rounds walked")
        return
    print("  rounds walked %d" % rounds)
    for k in ("exact", "derived", "unreconciled", "not_checked", "known_wrong"):
        print("    %-13s %5d  (%4.1f%% of %d rounds)"
              % (k, mstat[k], 100.0 * mstat[k] / rounds, rounds))

    # THE KNOWN-POSITIVE. Without this the split could be measuring a different
    # population and look perfectly reasonable.
    tallied = sum(sides.values())
    if tallied != na:
        print("\n  !! ABORT: %d not_checked rounds but %d classified. This report and "
              "build_calls disagree, so the split below would be about a different "
              "population. Fix that before reading any number here." % (na, tallied))
        return
    print("\n  known-positive OK: %d classified == %d not_checked from build_calls"
          % (tallied, na))

    # The money rounds alone -- the denominator a money figure should be quoted over.
    mr = sum(mstat_money.values())
    if mr:
        print("\n  MONEY ROUNDS ONLY (wheel + speed-up; toss-ups and bonus rounds excluded): %d"
              % mr)
        for k in ("exact", "derived", "unreconciled", "not_checked", "known_wrong"):
            print("    %-13s %5d  (%4.1f%% of %d money rounds)"
                  % (k, mstat_money[k], 100.0 * mstat_money[k] / mr, mr))
        if sum(reasons_money.values()) != mstat_money["not_checked"]:
            print("    !! money-round reasons (%d) do not total its not_checked (%d)"
                  % (sum(reasons_money.values()), mstat_money["not_checked"]))
        print("    why the %d money rounds were not checked:" % mstat_money["not_checked"])
        for (side, label), n in reasons_money.most_common():
            print("      %5d  (%4.1f%% of %d money rounds)  %-12s %s"
                  % (n, 100.0 * n / mr, mr, side, label))

    if not na:
        print("\n  nothing unpriced -- no gap to split")
        return
    print("\n  WHY those %d could not be priced:" % na)
    for (side, label), n in reasons.most_common():
        print("    %5d  (%4.1f%% of %d n/a)  %-12s %s"
              % (n, 100.0 * n / na, na, side, label))
    print()
    for side in ("SOURCE", "OURS", "UNCLASSIFIED"):
        if sides[side] or side != "UNCLASSIFIED":
            print("    %-14s %5d  (%4.1f%% of %d n/a)"
                  % (side, sides[side], 100.0 * sides[side] / na, na))
    if unpriced:
        print("\n  WHICH WEDGES block the %d 'not settled' rounds (a round can hold several):"
              % reasons[("OURS", "a wedge value we have not settled")])
        for w, u in sorted(unpriced.items(), key=lambda kv: -len(kv[1]["rounds"]))[:25]:
            ss = sorted(u["seasons"])
            print("    %4d round(s)  S%s-S%s  %s" % (len(u["rounds"]), ss[0] if ss else "?",
                                                    ss[-1] if ss else "?", w))
    print("\n  SOURCE is the ceiling -- the recap does not carry what a reconciliation")
    print("  needs. OURS is the backlog. UNCLASSIFIED is a reason this report has never")
    print("  seen and must be sorted before either number is quoted.")


if __name__ == "__main__":
    sys.exit(main())
