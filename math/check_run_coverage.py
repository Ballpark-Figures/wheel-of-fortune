#!/usr/bin/env python3
# INDEPENDENT completeness check: does the extraction account for every player turn
# the prose announces?
#
# The gates cannot answer this. G1 compares hit letters to the board, so a dropped run
# containing only MISSES leaves the board unchanged and passes. G5 checks the rotation
# of the runs we DID record, so a cleanly removed run can still leave a valid cycle.
# Counting turns against the prose is the check neither performs.
#
# Getting the measurement right matters more than running it. Three earlier versions
# of this script reported 88, then 60, then 30 apparent shortfalls, and every single
# one inspected by hand turned out to be a SCORE LINE being counted as a player turn:
#
#     Mayur: $2,400/Tom: $3,900/Geri: ZIP          slash-separated
#     Alex: $4K * Heidi: $6K * Kris: $15,415       star-separated
#     Carolyn: $9,986 cash & Rome                  amount plus a prize, own line
#
# A shortfall this reports is therefore worth inspecting by hand before believing it.
#
# Usage:
#     python3 math/check_run_coverage.py --run <extraction dir>

import argparse
import collections
import glob
import json
import pathlib
import re
import sys

NOISE = re.compile(
    r"^(category|final spin|final score|letters|next picks|bonus|prize|featured|note|"
    r"penalty|my rating|gt|grand total|bankrupt trash|rest of|start of|round \d|speed|"
    r"mystery|jackpot|clue|puzzler|unclaimed|this week|trip|up next|tonight|others|"
    r"all |both )", re.I)
RUN = re.compile(r"^\s*([A-Z][A-Za-z.'&\- ]{1,22}):\s*(\S.*)$")
# A SCORE line opens with money or a bare zero-score word. Be careful here: an
# earlier version also excluded lines opening with "NO " and "PR", which swallowed
# GENUINE turns like "Otis: no L on $500" and made the extraction look like it had
# MORE runs than the prose. Erring either way produces a confident wrong number.
SCOREY = re.compile(r"^(\$[\d,]+|ZIP|ZERO|GOOSEEGG|NOTHING)\b", re.I)


def prose_runs(prose):
    out = []
    for line in (prose or "").split("\n"):
        m = RUN.match(line.strip())
        if not m:
            continue
        name, rest = m.group(1).strip(), m.group(2).strip()
        if NOISE.match(name) or SCOREY.match(rest):
            continue
        if not out or out[-1] != name:
            out.append(name)
    return out


def collapse(seq):
    out = []
    for x in seq:
        if not out or out[-1] != x:
            out.append(x)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    args = ap.parse_args()
    run = pathlib.Path(args.run)

    tasks = {}
    for f in glob.glob(str(run / "tasks" / "task_*.json")):
        t = json.loads(pathlib.Path(f).read_text(encoding="utf-8"))
        tasks[t["episode_id"]] = t

    c = collections.Counter()
    short = []
    for f in glob.glob(str(run / "results" / "*_task_*.json")):
        r = json.loads(pathlib.Path(f).read_text(encoding="utf-8"))
        t = tasks.get(r.get("episode_id"))
        if not t:
            continue
        by = {x["label"]: x for x in t["rounds"]}
        for er in r.get("rounds", []):
            rnd = by.get(er.get("label"))
            if not rnd or er.get("unclear"):
                continue
            pr = prose_runs(rnd.get("prose"))
            got = collapse([x.get("player") for x in (er.get("calls") or [])
                            if x.get("outcome") != "gap"])
            c["rounds"] += 1
            if len(pr) > len(got):
                c["fewer_than_prose"] += 1
                short.append((r.get("episode_id"), er.get("label"), pr, got))
            elif len(pr) < len(got):
                c["more_than_prose"] += 1
            else:
                c["matches"] += 1

    n = max(c["rounds"], 1)
    print("run coverage over %d rounds" % c["rounds"])
    for k in ("matches", "fewer_than_prose", "more_than_prose"):
        print("  %-18s %4d  %3d%%" % (k, c[k], 100 * c[k] // n))
    if short:
        print("\nshortfalls to inspect BY HAND (past versions were all false alarms):")
        for eid, lab, pr, got in short[:10]:
            print("  ep %s %s\n      prose: %s\n      ours : %s" % (eid, lab, pr, got))


if __name__ == "__main__":
    sys.exit(main())
