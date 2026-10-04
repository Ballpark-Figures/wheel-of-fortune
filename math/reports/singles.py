#!/usr/bin/env python3
"""Is `$X A and B singles` one figure for both letters, or $X EACH?

Six census1 claims said the spec's joint reading was wrong. This prices both readings with
G7 itself -- the same gate, so no second money path -- over every extracted round whose
text carries the wording and whose calls show the two letters back to back with the first
priced at $X. A round is counted once per (episode, round, letter pair), whichever run
read it last on disk.

Verdicts are G7's: True reconciles, False contradicts, None could not be checked. The
joint reading leaves the second call unpriced, so its usual failure is None, not False --
read the "closes ONLY" rows, which are the discriminating ones.

    python3 math/check.py singles
"""
import collections
import copy
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import validate_extraction as V  # noqa: E402

RX = re.compile(r"\$([\d,.]+)(K?) ([A-Z])(?:'s)? and (?:an? )?([A-Z])(?:'s)? singles", re.I)


def main():
    seen = {}
    for res in (BASE / "data" / "local" / "extraction").glob("*/results/*_task_*.json"):
        ep = re.search(r"_task_(\d+)\.json", res.name).group(1)
        task_p = res.parent.parent / "tasks" / f"task_{ep}.json"
        if not task_p.exists():
            continue
        try:
            task, result = json.load(open(task_p)), json.load(open(res))
        except (OSError, ValueError):
            continue
        season = V._num(task.get("season"))
        for rnd, er, carried in V.walk_rounds(task, result):
            prose = rnd.get("prose") or rnd.get("body") or task.get("episode_text") or ""
            calls = er.get("calls") or []
            for m in RX.finditer(prose):
                x = float(m.group(1).replace(",", "")) * (1000 if m.group(2) else 1)
                a, b = m.group(3).upper(), m.group(4).upper()
                for i in range(len(calls) - 1):
                    ca, cb = calls[i], calls[i + 1]
                    if (str(ca.get("letter")).upper(), str(cb.get("letter")).upper()) != (a, b):
                        continue
                    if V._num(ca.get("value")) != x:
                        continue
                    joint, each = copy.deepcopy(er), copy.deepcopy(er)
                    joint["calls"][i + 1].update(value=None, value_form=None)
                    each["calls"][i + 1].update(value=x, value_form=ca.get("value_form"))
                    g7 = lambda e: V._g7(rnd, e, [], continues_fragment=bool(carried),
                                         season=season)
                    seen[(ep, er.get("label"), a, b)] = (season, x, g7(joint), g7(each),
                                                         res.parent.parent.name)
    n = len(seen)
    if not n:
        sys.exit("no '$X A and B singles' rounds found -- the probe is broken, not the data")
    joint_ok = sum(1 for v in seen.values() if v[2] is True)
    each_ok = sum(1 for v in seen.values() if v[3] is True)
    only_each = [k for k, v in seen.items() if v[3] is True and v[2] is not True]
    only_joint = [k for k, v in seen.items() if v[2] is True and v[3] is not True]
    print("'$X A and B singles' rounds extracted: %d (distinct episode/round/pair)" % n)
    print("  G7 reconciles, per-letter reading: %d of %d" % (each_ok, n))
    print("  G7 reconciles, joint reading:      %d of %d" % (joint_ok, n))
    print("  closes ONLY per-letter: %d of %d" % (len(only_each), n))
    print("  closes ONLY jointly:    %d of %d" % (len(only_joint), n))
    print("  all verdict pairs (joint, per-letter): %s"
          % dict(collections.Counter((v[2], v[3]) for v in seen.values())))
    for k in sorted(only_joint):
        v = seen[k]
        print("    only-joint  ep%s %r %s/%s  S%s $%d  run=%s" % (k + (v[0], v[1], v[4])))


if __name__ == "__main__":
    main()
