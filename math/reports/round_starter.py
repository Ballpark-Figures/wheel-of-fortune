#!/usr/bin/env python3
"""Who starts each round -- the check RULES.md deferred to post-extraction QA.

RULES.md tested three formulations with regex-level parsing, got ~chance on all three, and
concluded: "this cannot be checked with regex-level parsing -- identifying who SOLVED from
prose is too noisy. **Defer it to post-extraction QA**, where the solver is an explicit
`solve` outcome and the check becomes trivial." That condition now holds, so this runs it.

THE TWO FORMULATIONS, and they differ only in what the rotation is measured FROM:

  WINNER    rounds 2+ begin with the next seat clockwise from whoever WON the previous
            round. RULES.md assigns this to the 1990s.
  STARTER   rounds 2+ begin with the next seat clockwise from whoever BEGAN the previous
            round, regardless of who won. RULES.md assigns this to the modern era.

SEAT ORDER IS DERIVED, NOT ASSUMED, and that is the part that decides whether this report
means anything. It comes from the WITHIN-ROUND ROTATIONS: in a wheel round control passes
clockwise, so the sequence of distinct callers in a round is a window onto the seating. The
longest consistent cycle across an episode's rounds is taken as the order, and an episode
whose rounds disagree is REPORTED AND DROPPED rather than forced -- a wrong seat order would
make both formulations look like chance, which is exactly the result RULES.md got.

    python3 math/check.py round-starter
"""
import argparse
import collections
import json
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
RUNS = BASE / "data" / "local" / "extraction"
WHEELISH = ("wheel", "speed_up")


def callers(er):
    """Distinct callers in order, collapsing consecutive repeats -- one entry per TURN."""
    out = []
    for c in er.get("calls") or []:
        p = c.get("player")
        if p and (not out or out[-1] != p):
            out.append(p)
    return out


def seat_order(rounds):
    """A cyclic seat order from the within-round rotations, or None if they disagree.

    Builds the successor relation from every consecutive pair of turns and refuses when two
    rounds imply different successors for the same player -- a contradiction means the
    rotation was broken (a gap, a re-entry after a Bankrupt) and the order is not safe.
    """
    succ = {}
    for er in rounds:
        seq = callers(er)
        for a, b in zip(seq, seq[1:]):
            if a == b:
                continue
            if succ.setdefault(a, b) != b:
                return None
    if len(succ) < 2:
        return None
    # Walk it; it must close into a single cycle covering every player seen.
    start = next(iter(succ))
    order, cur = [start], start
    while True:
        nxt = succ.get(cur)
        if nxt is None or nxt == start:
            break
        if nxt in order:
            return None
        order.append(nxt)
        cur = nxt
    return order if len(order) == len(set(succ) | set(succ.values())) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", type=int, default=6)
    args = ap.parse_args()

    tally = collections.defaultdict(collections.Counter)
    dropped = collections.Counter()
    seen_eps = set()
    for rd in sorted(RUNS.glob("*/results")):
        tasks = {}
        for tp in (rd.parent / "tasks").glob("task_*.json"):
            try:
                d = json.loads(tp.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            tasks[str(d.get("episode_id"))] = d
        for rp in rd.glob("*_task_*.json"):
            try:
                res = json.loads(rp.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            eid = str(res.get("episode_id"))
            task = tasks.get(eid)
            if task is None or eid in seen_eps:
                continue
            seen_eps.add(eid)
            season = task.get("season")
            if season is None:
                continue
            types = {r.get("label"): r.get("type") for r in (task.get("rounds") or [])}
            rounds = [er for er in (res.get("rounds") or [])
                      if (er.get("type") or types.get(er.get("label"))) in WHEELISH]
            order = seat_order(rounds)
            if not order:
                dropped["seat order not derivable"] += 1
                continue
            nxt = {p: order[(i + 1) % len(order)] for i, p in enumerate(order)}
            era = "1990s (S10-S23)" if season <= 23 else "modern (S24+)"
            prev = None
            for er in rounds:
                seq = callers(er)
                solvers = [c.get("player") for c in (er.get("calls") or [])
                           if c.get("outcome") == "solve" and c.get("player")]
                cur = {"starter": seq[0] if seq else None,
                       "winner": solvers[-1] if solvers else None}
                if prev and cur["starter"]:
                    for form in ("winner", "starter"):
                        who = prev.get(form)
                        if who in nxt:
                            tally[era][form + (
                                " OK" if nxt[who] == cur["starter"] else " no")] += 1
                prev = cur
    print("=" * 78)
    print("WHO STARTS EACH ROUND -- the check RULES.md deferred to post-extraction QA")
    print("=" * 78)
    print("  episodes examined:            %d" % len(seen_eps))
    for k, n in dropped.most_common():
        print("  dropped, %-28s %d" % (k, n))
    print("\n  %-18s %10s %10s   %s" % ("era", "from WINNER", "from STARTER", "verdict"))
    print("-" * 78)
    for era in ("1990s (S10-S23)", "modern (S24+)"):
        t = tally[era]
        w, wn = t["winner OK"], t["winner OK"] + t["winner no"]
        s, sn = t["starter OK"], t["starter OK"] + t["starter no"]
        if not wn and not sn:
            continue
        wr = 100.0 * w / wn if wn else 0
        sr = 100.0 * s / sn if sn else 0
        verdict = ("STARTER" if sr > wr + 10 else
                   "WINNER" if wr > sr + 10 else "neither separates")
        print("  %-18s %4d/%-5d %3.0f%% %4d/%-5d %3.0f%%   %s"
              % (era, w, wn, wr, s, sn, sr, verdict))
    print("\n  Each transition is counted under BOTH formulations, so the two denominators")
    print("  are the same transitions read two ways -- not two different samples.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
