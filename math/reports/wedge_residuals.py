#!/usr/bin/env python3
"""Which wedges sit in the money figures that DO NOT CLOSE, and by how much?

For every player figure G7 compares in census1, collect the wedges on that player's calls
whose cash value the recap did not write (so the validator supplied it, or a rule did).
A wedge whose figures fail with ONE repeated residual is a rule that is wrong or missing;
a wedge with scattered residuals is extraction noise or a prize worth folded into the
figure. Read the residual column, not the fail count.

  residual = stated - priced: positive means the recap credits MORE than we priced.

    python3 math/check.py wedge-residuals                 # top wedges
    python3 math/check.py wedge-residuals -- --wedge "GIFT TAG"   # one wedge, by season
"""
import argparse
import collections
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import validate_extraction as V  # noqa: E402

RUN = BASE / "data" / "local" / "extraction" / "census1"


def norm(w):
    return " ".join(w.upper().split())[:30]


def collect():
    """[(wedge, season, verdict, residual or None)] over every compared player figure."""
    out = []
    for res in sorted((RUN / "results").glob("*_task_*.json")):
        ep = re.search(r"_task_(\d+)", res.name).group(1)
        try:
            task = json.load(open(RUN / "tasks" / f"task_{ep}.json"))
            result = json.load(open(res))
        except (OSError, ValueError):
            continue
        season = V._num(task.get("season"))
        for rnd, er, carried in V.walk_rounds(task, result):
            rs = []
            V._g7(rnd, er, [], continues_fragment=bool(carried), season=season, residuals=rs)
            for x in rs:
                v = x["verdict"]
                if v == "DOES NOT CLOSE":
                    verdict = "fail"
                elif v.startswith("closes"):
                    verdict = "close"
                else:
                    continue
                ws = {norm(c["wedge"]) for c in er.get("calls") or []
                      if str(c.get("player")) == x["player"]
                      and (c.get("wedge") or "").strip() and c.get("value") is None
                      and c.get("outcome") in ("hit", "miss")}
                r = None
                if (verdict == "fail" and isinstance(x["stated"], (int, float))
                        and isinstance(x["priced"], (int, float))):
                    r = int(x["stated"] - x["priced"])
                for w in ws:
                    out.append((w, season, verdict, r, ep))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--wedge")
    a = ap.parse_args(argv)
    rows = collect()
    if not rows:
        sys.exit("no compared figures carry an unwritten wedge -- the probe is broken")
    if a.wedge:
        w = norm(a.wedge)
        mine = [r for r in rows if r[0] == w]
        if not mine:
            sys.exit("no figures carry wedge %r" % w)
        print("%s, by season: closes / fails (of player figures), top residuals" % w)
        for s in sorted({r[1] for r in mine}, key=lambda x: (x is None, x)):
            ss = [r for r in mine if r[1] == s]
            cl = sum(r[2] == "close" for r in ss)
            fl = [r for r in ss if r[2] == "fail"]
            print("  S%-4s %4d close / %3d fail (of %d)  %s  e.g. ep%s"
                  % (s, cl, len(fl), len(ss),
                     collections.Counter(r[3] for r in fl).most_common(3),
                     fl[0][4] if fl else "-"))
        return
    cl, fl = collections.Counter(), collections.Counter()
    res, seas = collections.defaultdict(list), collections.defaultdict(set)
    for w, s, v, r, _ in rows:
        (cl if v == "close" else fl)[w] += 1
        if v == "fail":
            res[w].append(r)
            seas[w].add(s)
    print("wedges with no written value, in census1 player figures G7 compares")
    print("%-30s %6s %6s  %-9s  top residuals (stated - priced)" % ("wedge", "close", "FAIL", "seasons"))
    for w in sorted(set(cl) | set(fl), key=lambda k: -fl[k])[:40]:
        s = sorted(x for x in seas[w] if x)
        print("%-30s %6d %6d  %-9s  %s" % (w, cl[w], fl[w], "S%s-S%s" % (s[0], s[-1]) if s else "",
                                            collections.Counter(res[w]).most_common(4)))


if __name__ == "__main__":
    main()
