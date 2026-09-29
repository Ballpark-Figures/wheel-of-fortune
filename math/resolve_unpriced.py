#!/usr/bin/env python3
"""Recover the value of a round's ONE unpriced call, but only where the rules force it.

This is workstream A3, planned and never built. 14 calls in `rand2` alone carry no value
and no wedge -- the recap simply never wrote a figure -- and they block their whole round's
money for no better reason than that nothing enumerates the candidates.

THE ONLY SOUND RULE, and it is the user's: a value may be derived when the rules admit
EXACTLY ONE possibility. Take a round whose stated total is known, price every call that
can be priced, and require exactly one unpriced call. The residual is then that call's
whole payment, and the question is only how to read it:

    per letter   residual / count must be a real space that season
    flat/total   residual itself must be a real space that season

If exactly one reading lands on a real space, the value is forced. If BOTH do, the round
cannot choose and the call stays unknown. If NEITHER does, the residual is not a wheel
payment at all -- a prize worth, a bonus, a defect -- and the round stays unknown too.

**The uniqueness test is NOT reimplemented here.** `validate_extraction._form_implied` is
the same oracle G12 already uses against the same per-season space sets, so this calls it.
A second copy of that logic is exactly how two gates end up disagreeing about what a
season admits.

Reports only. Nothing is written back into any result file: a derived value is a claim
about the data and belongs in a reviewed pipeline step, not in a file that looks extracted.

    python3 math/resolve_unpriced.py --runs math/data/local/extraction/rand2
"""
import argparse
import collections
import glob
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validate_extraction as V  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--show", type=int, default=20)
    args = ap.parse_args()

    stats = collections.Counter()
    resolved, ambiguous = [], []
    for run in args.runs:
        run = pathlib.Path(run)
        tasks = {}
        for f in glob.glob(str(run / "tasks" / "task_*.json")):
            t = json.loads(pathlib.Path(f).read_text(encoding="utf-8"))
            tasks[t["episode_id"]] = t
        for f in sorted(glob.glob(str(run / "results" / "*_task_*.json"))):
            try:
                r = json.loads(pathlib.Path(f).read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            task = tasks.get(r.get("episode_id"))
            if not task:
                continue
            season = task.get("season")
            # Loaded the same way `_g12` loads it -- there is no helper on
            # `validate_extraction`, and guarding on a guessed name (`season_spaces`)
            # silently produced an empty set and a clean, meaningless zero.
            spaces = None
            if season is not None:
                import build_wheel_spaces as _bws
                _label, _sp = _bws.documented_for(season)
                spaces = frozenset(_sp or ()) | frozenset(_bws.TOP_VALUES)
            for rnd, er, carried in V.walk_rounds(task, r):
                if not rnd or carried:
                    continue
                totals = [x for x in (er.get("stated_totals") or [])
                          if x.get("kind") in ("solve", "lost", "round")
                          and V._num(x.get("amount")) is not None]
                if len(totals) != 1:
                    continue
                stated = V._num(totals[0]["amount"])
                who = V.first_name(totals[0].get("player") or "")
                calls = [c for c in (er.get("calls") or [])
                         if V.first_name(c.get("player") or "") == who]
                if not calls:
                    continue
                rate = V._num(er.get("speed_up_rate"))
                priced, unknown = 0, []
                for c in calls:
                    amt, ok = V._call_money(c, rate, season, rnd.get("prose"))
                    if ok:
                        priced += amt
                    else:
                        unknown.append(c)
                if len(unknown) != 1:
                    continue
                stats["rounds with exactly ONE unpriced call"] += 1
                c = unknown[0]
                # Only a call with NO wedge is in scope: a wedge's value is a RULES
                # question (what does this wedge pay?) and belongs in the wedge table,
                # not in a per-round residual.
                if (c.get("wedge") or "").strip():
                    stats["  ...but it carries a WEDGE -- a rules question, skipped"] += 1
                    continue
                stats["  ...and carries no wedge -- IN SCOPE"] += 1
                gap = stated - priced
                n = V._num(c.get("count")) or 1
                if gap <= 0:
                    stats["      residual is zero or negative -- not a payment"] += 1
                    continue
                if not spaces:
                    stats["      no space set for this season"] += 1
                    continue
                if not isinstance(n, int) or n < 2:
                    # A single-letter call cannot distinguish the readings: the residual
                    # IS the value either way. That is not ambiguity, it is resolution.
                    if gap in spaces:
                        stats["      RESOLVED (count 1, residual is a real space)"] += 1
                        resolved.append((r.get("episode_id"), rnd.get("label"),
                                         c.get("letter"), n, gap, gap, "count-1"))
                    else:
                        stats["      count 1 but residual is NOT a space"] += 1
                    continue
                verdict = V._form_implied(gap, n, spaces)
                if verdict is None:
                    stats["      AMBIGUOUS or inadmissible -- left unknown"] += 1
                    ambiguous.append((r.get("episode_id"), rnd.get("label"),
                                      c.get("letter"), n, gap))
                else:
                    per = gap // n if verdict == "total" else gap
                    stats["      RESOLVED by uniqueness (%s)" % verdict] += 1
                    resolved.append((r.get("episode_id"), rnd.get("label"),
                                     c.get("letter"), n, gap, per, verdict))

    for k, v in stats.most_common():
        print("  %-56s %5d" % (k, v))
    print("\nRESOLVED: %d" % len(resolved))
    for e in resolved[:args.show]:
        print("   ep%-8s %-22s %s x%s  residual $%d -> $%d/letter (%s)"
              % (e[0], (e[1] or "")[:22], e[2], e[3], e[4], e[5], e[6]))
    print("\nLEFT UNKNOWN (ambiguous or not a wheel payment): %d" % len(ambiguous))
    for e in ambiguous[:args.show]:
        print("   ep%-8s %-22s %s x%s  residual $%d"
              % (e[0], (e[1] or "")[:22], e[2], e[3], e[4]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
