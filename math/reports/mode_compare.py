#!/usr/bin/env python3
"""Does giving the extractor the WHOLE recap beat handing it pre-sliced round bodies?

The two modes differ in exactly one thing: who decides which rounds exist.

  SLICED        the task carries one `prose` per round, cut by `recap_parse.split_rounds`.
                The extractor cannot notice a round the splitter absorbed, because the
                absorbed round sits INSIDE a slice under a heading nobody flagged.
  WHOLE         the task carries `episode_text` plus a prose-free hint, and the extractor
                enumerates the rounds itself. Costs +11.2% input text, measured.

This compares two runs over THE SAME EPISODES, so every difference is the mode and not the
sample. It reports per ARM, because the interesting episodes and a fair sample are not the
same set and conflating them is how a hard-case number gets quoted as a general one:

  hard      the splitter absorbed a round there, or flags a `suspect_headers` line.
            CANNOT measure general quality. It measures whether the mode fixes what it
            was built for.
  control   a random sample of the same baseline episodes. This is the arm that says
            whether the mode costs anything on ordinary episodes.

WHAT A DIFFERENCE MEANS, and the direction matters:

  rounds only in WHOLE    the mode found a round the sliced run did not. That is the win
                          the mode exists for -- but check it is real, because the splitter
                          now errs GENEROUS and an over-split should be PRUNED by the
                          reader, not extracted.
  rounds only in SLICED   a round the whole-episode reader DROPPED. That is a regression
                          and the thing most worth reading by hand.
  calls / misses          misses are the priority of this corpus, so a mode that finds more
                          rounds but fewer misses is not an improvement.

    python3 math/check.py mode-compare
"""
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import build_calls as B  # noqa: E402
import validate_extraction as V  # noqa: E402

BASE = pathlib.Path(__file__).resolve().parent.parent


def _load_run(run):
    """-> {episode_id: {round_label: {"calls": n, "misses": n, "buzzes": n}}}"""
    d = BASE / "data" / "local" / "extraction" / run
    tasks = {}
    for f in (d / "tasks").glob("task_*.json"):
        try:
            t = json.loads(f.read_text())
        except Exception:
            continue
        tasks[str(t.get("episode_id"))] = t
    out = {}
    for f in sorted((d / "results").glob("*_task_*.json")):
        try:
            res = json.loads(f.read_text())
        except Exception:
            continue
        eid = str(res.get("episode_id"))
        task = tasks.get(eid)
        if task is None:
            continue
        ep = out.setdefault(eid, {})
        for rnd, er, _carried in V.walk_rounds(task, res):
            if er is None:
                continue
            calls = [c for c in (er.get("calls") or []) if c.get("letter")]
            label = V._norm_label(er.get("label"))
            # First reading wins, so a duplicated shard cannot inflate a mode.
            # MONEY is the dimension where the whole-episode text can pay off even when the
            # round list is identical: the penalty box, `BANKRUPT TRASH`, `GT` and the
            # standings lines all sit OUTSIDE the round bodies, so a reader given only a slice
            # cannot use them as oracles. A shard reported that reading them is what pinned
            # four otherwise-unstated figures, which would show up here and nowhere else.
            try:
                ms = B.money_status(rnd or {}, er, season=V._num(task.get("season")))
            except Exception:
                ms = "error"
            ep.setdefault(label, {
                "calls": len(calls),
                "misses": sum(1 for c in calls if c.get("outcome") == "miss"),
                "buzzes": len(er.get("buzzes") or []),
                "picks": len(er.get("picks") or []),
                "type": (rnd or {}).get("type"),
                "recovered": bool((rnd or {}).get("_recovered")),
                "money": ms,
                "raw": er.get("label"),
            })
    return out


def _totals(ep_rounds):
    t = collections.Counter()
    for rounds in ep_rounds.values():
        t["rounds"] += len(rounds)
        for r in rounds.values():
            for k in ("calls", "misses", "buzzes", "picks"):
                t[k] += r[k]
            if r["recovered"]:
                t["recovered_rounds"] += 1
            t["money_" + str(r.get("money"))] += 1
    return t


def main(whole="we1", sliced="s34run", arms="we1"):
    W, S = _load_run(whole), _load_run(sliced)
    arms_path = BASE / "data" / "local" / "extraction" / arms / "arms.json"
    if arms_path.exists():
        a = json.loads(arms_path.read_text())
        groups = [("hard", set(a.get("hard") or [])),
                  ("control", set(a.get("control") or []))]
    else:
        groups = [("all", set(W) | set(S))]

    both = set(W) & set(S)
    print("whole-episode run %-10s episodes with results: %d" % (whole, len(W)))
    print("sliced run        %-10s episodes with results: %d" % (sliced, len(S)))
    print("COMPARABLE (in both): %d" % len(both))
    missing = sorted(set(W) - set(S), key=str)
    if missing:
        print("  in %s only, NOT compared: %s" % (whole, missing[:10]))
    if not both:
        print("\nnothing to compare yet -- the whole-episode run has no results in common.")
        return 0

    for name, members in groups:
        eps = sorted(both & members, key=str) if members else sorted(both, key=str)
        if not eps:
            print("\n=== %s arm: no comparable episodes ===" % name)
            continue
        tw = _totals({e: W[e] for e in eps})
        ts = _totals({e: S[e] for e in eps})
        print("\n=== %s arm: %d episodes ===" % (name.upper(), len(eps)))
        print("%-18s %8s %8s %8s" % ("", "WHOLE", "SLICED", "delta"))
        for k in ("rounds", "calls", "misses", "buzzes", "picks", "recovered_rounds"):
            print("  %-18s %8d %8d %+8d" % (k, tw[k], ts[k], tw[k] - ts[k]))
        # Reported as a COUNT OVER THE SAME ROUNDS in both modes, so `exact` rising while
        # `not_checked` falls is the mode buying real money coverage. A bare percentage would
        # hide that the denominator is identical by construction here.
        keys = sorted({k for k in list(tw) + list(ts) if k.startswith("money_")})
        print("  -- money_status, same rounds both sides --")
        for k in keys:
            print("  %-18s %8d %8d %+8d" % (k.replace("money_", ""), tw[k], ts[k],
                                            tw[k] - ts[k]))

        only_w = collections.Counter()
        only_s = collections.Counter()
        for e in eps:
            for lab in set(W[e]) - set(S[e]):
                only_w[(e, W[e][lab]["raw"], W[e][lab]["type"],
                        W[e][lab]["calls"], W[e][lab]["misses"])] += 1
            for lab in set(S[e]) - set(W[e]):
                only_s[(e, S[e][lab]["raw"], S[e][lab]["type"],
                        S[e][lab]["calls"], S[e][lab]["misses"])] += 1
        print("\n  ROUNDS ONLY IN WHOLE -- found by reading the episode: %d" % len(only_w))
        for (e, lab, ty, c, m), _n in sorted(only_w.items()):
            print("     ep%-8s %-9s %-40r calls=%-3d misses=%d" % (e, ty, str(lab)[:40], c, m))
        print("\n  ROUNDS ONLY IN SLICED -- DROPPED by the whole-episode reader: %d"
              % len(only_s))
        for (e, lab, ty, c, m), _n in sorted(only_s.items()):
            print("     ep%-8s %-9s %-40r calls=%-3d misses=%d" % (e, ty, str(lab)[:40], c, m))

        # A round both modes saw, where the MISS COUNT differs, is the quality question.
        diff = []
        for e in eps:
            for lab in set(W[e]) & set(S[e]):
                if W[e][lab]["misses"] != S[e][lab]["misses"]:
                    diff.append((e, S[e][lab]["raw"], S[e][lab]["misses"],
                                 W[e][lab]["misses"]))
        print("\n  SHARED rounds whose MISS COUNT differs: %d" % len(diff))
        for e, lab, sm, wm in sorted(diff)[:25]:
            print("     ep%-8s %-40r sliced=%-3d whole=%d" % (e, str(lab)[:40], sm, wm))
        if len(diff) > 25:
            print("     ... and %d more" % (len(diff) - 25))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
