#!/usr/bin/env python3
"""How completely are contestants' WRONG ANSWERS captured, per round type?

Counts, over every LLM result in a run, the wrong attempts the readers recorded and how
many carry the text of what was said:
  * wheel / speed-up  -- a call with `outcome: wrong_solve`, text in `said`
  * toss-up           -- a buzz with `outcome: wrong_buzz`, text in `said`
  * bonus             -- a round with `outcome: bonus_fail`; text in `said`, or `blank: true`
                         for a contestant who produced nothing

NOTHING INDEPENDENT CHECKS THESE. The recap's penalty box lists letter misses, never wrong
solves, so the only check is turn order (a wrong solve must end the turn). These are
counts of what was RECORDED, not of what HAPPENED: a wrong attempt the reader missed is
invisible here. Only a second independent read could catch it.

    python3 math/check.py wrong-answers
"""
import collections
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
RUN = BASE / "data" / "local" / "extraction" / "census1"


def main():
    c = collections.Counter()
    eps = 0
    for p in (RUN / "results").glob("*_task_*.json"):
        try:
            r = json.loads(p.read_text())
        except ValueError:
            continue
        eps += 1
        for rd in r.get("rounds", []):
            for x in rd.get("calls") or []:
                if x.get("outcome") == "wrong_solve":
                    c["wheel"] += 1
                    c["wheel_said"] += bool(x.get("said"))
            for b in rd.get("buzzes") or []:
                if b.get("outcome") == "wrong_buzz":
                    c["tossup"] += 1
                    c["tossup_said"] += bool(b.get("said"))
            if rd.get("type") == "bonus":
                c["bonus_rounds"] += 1
                if rd.get("outcome") == "bonus_fail":
                    c["bonus"] += 1
                    c["bonus_said"] += bool(rd.get("said"))
                    c["bonus_blank"] += bool(rd.get("blank"))
    if not (c["wheel"] or c["tossup"] or c["bonus"]):
        raise SystemExit("no wrong attempts found -- the probe is broken, not the data")
    pct = lambda a, b: "%d of %d (%.1f%%)" % (a, b, 100.0 * a / b) if b else "0 of 0"
    print("wrong answers recorded by readers, over %d episodes in %s (NOT independently checked)"
          % (eps, RUN.name))
    print("  wheel/speed-up wrong solves: %d; text captured %s"
          % (c["wheel"], pct(c["wheel_said"], c["wheel"])))
    print("  toss-up wrong buzzes:        %d; text captured %s"
          % (c["tossup"], pct(c["tossup_said"], c["tossup"])))
    print("  bonus rounds lost:           %d of %d bonus rounds; text captured %s, "
          "recorded as a blank %s"
          % (c["bonus"], c["bonus_rounds"], pct(c["bonus_said"], c["bonus"]),
             pct(c["bonus_blank"], c["bonus"])))


if __name__ == "__main__":
    main()
