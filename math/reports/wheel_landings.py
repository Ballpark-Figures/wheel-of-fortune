#!/usr/bin/env python3
"""Does a season's wheel in spaces.csv match where the recaps say contestants landed?

For each round of the season, counts every lettered WHEEL hit (not a Speed-Up, no wedge)
whose money the recap STATES (`value_source == "stated"`), by its per-letter value, and
sets that beside how many spaces of that value the layout has. A value on k spaces should
be landed on about k times as often as a value on one space, so the last column scales
each count by the round's single-space values' average: about 1 per space if the layout
is right. Read off the game summary (`games.calls_table`), default episode filter.

It sees only hits with a stated value: a miss, or a hit priced by rule, carries no landing.
A value the layout lacks is printed too (a typo, a wedge the reader left off, or a wrong
layout), so nothing is folded away.

The 2026-10-26 landing checks that set S20's drawings and the S37 yellow $900 were run
from a scratchpad probe; this is the standing version.

    python3 math/check.py wheel-landings -- --season 36
"""
import argparse
import collections
import csv
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import games as G  # noqa: E402

SPACES = BASE / "data" / "shared" / "wheel_layouts" / "spaces.csv"


def layout(season):
    """{round: Counter(per-letter value: spaces)} for the season's cash spaces."""
    out = collections.defaultdict(collections.Counter)
    for r in csv.DictReader(open(SPACES)):
        if int(r["season"]) == season and r["kind"] == "cash":
            out[int(r["round"])][int(r["value"])] += 1
    return out


def landings(season):
    """{round: Counter(per-letter value: stated hits)}."""
    gs = [g for g in G.load_games() if g.get("season") == season and G.keep(g)]
    if not gs:
        raise SystemExit("ABORT: no games for S%d -- the probe is broken" % season)
    df = G.calls_table(gs)
    df = df[(df["round_type"] == "wheel") & (df["phase"] != "speed_up")
            & (df["outcome"] == "hit") & df["wedge"].isna()
            & (df["value_source"] == "stated") & (df["count"] > 0)
            & df["wheel_round"].notna()]
    out = collections.defaultdict(collections.Counter)
    for rnd, v, n in zip(df["wheel_round"], df["value_applied"], df["count"]):
        out[int(rnd)][int(round(v / n))] += 1
    return out, len(gs)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--season", type=int, required=True)
    a = ap.parse_args(argv)
    lay = layout(a.season)
    if not lay:
        raise SystemExit("ABORT: spaces.csv has no S%d" % a.season)
    land, n_games = landings(a.season)
    print("S%d: stated cash landings by per-letter value, %d games" % (a.season, n_games))
    for rnd in sorted(set(lay) | set(land)):
        L, H = lay.get(rnd, collections.Counter()), land.get(rnd, collections.Counter())
        singles = [H[v] for v in L if L[v] == 1]
        unit = sum(singles) / len(singles) if singles else None
        print("\n  Round %d: %d landings (%d of them on values the layout lacks)"
              % (rnd, sum(H.values()), sum(H[v] for v in H if v not in L)))
        print("    %8s %7s %9s %10s" % ("value", "spaces", "landings", "per space"))
        for v in sorted(set(L) | set(H)):
            per = ("%.2f" % (H[v] / unit / L[v])) if unit and L[v] else "-"
            print("    %8s %7d %9d %10s" % ("$%d" % v, L[v], H[v], per))
        print("    (per space = landings / spaces / %s, the mean over the %d one-space values)"
              % ("%.1f" % unit if unit else "n/a", len(singles)))


if __name__ == "__main__":
    main(sys.argv[1:])
