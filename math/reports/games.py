#!/usr/bin/env python3
"""IS THE GAME SUMMARY RIGHT? `games.py` banks money for every solve; this checks it.

`games.ndjson` is what every notebook now reads, so its money has to be held against what
the recaps PRINTED, not trusted because it uses the validator's rules. Three checks:

  1. COVERAGE. Of the solved money puzzles, how many have a banked figure, and why not
     for the rest. Every rate prints its denominator.
  2. THE SOLVE FIGURE. Where the reader transcribed the recap's own figure for the solve
     (`stated_totals`, kind `solve`, for the solver), does the summary's cash match it?
     Either with or without the bonus money paid on top, since recaps print it both ways.
     This overlaps G7, which checks the calls against the same figure; what it adds is a
     check of the summary's own banking, the house-minimum lift above all.
     Compared on cash only, and only where the solver won no prize and the puzzle is one
     round (a printed figure for a torn puzzle may cover either half).
  3. THE FINAL STANDINGS. The recap's last standings line is each player's banked total
     for the game. Where the summary knows every round's money, does its cash total match?
     A player whose standings entry names a prize is skipped (the recapper sometimes folds
     a prize's worth into the cash figure, see RULES.md).

KNOWN-POSITIVE: the summary must hold exactly one game per result file and one round per
validator status row, or nothing else is printed.

    python3 math/check.py games
"""
import collections
import json
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))

from games import load_games, RUN, STRUCT, MONEY_TYPES  # noqa: E402
import recap_parse as rp  # noqa: E402
from validate_extraction import first_name, _num, house_floor  # noqa: E402


def pct(n, d):
    return "%6d  (%5.1f%% of %d)" % (n, 100.0 * n / d if d else 0.0, d)


def main(argv=None):
    run = RUN
    games = load_games(run)
    res = run / "results"
    files = len(list(res.glob("*_task_*.json")))
    status = sum(1 for l in (res / "_round_status.ndjson").read_text().splitlines() if l.strip())
    rounds = sum(len(g["rounds"]) for g in games)
    with_status = sum(r["status_row"] for g in games for r in g["rounds"])
    if len(games) != files or with_status != status or rounds != status:
        sys.exit("ABORT: %d games for %d result files; %d rounds, %d with a status row, against "
                 "%d status rows -- the summary does not describe this run"
                 % (len(games), files, rounds, with_status, status))
    print("known-positive OK: %d games = %d result files; %d rounds = %d validator status rows"
          % (len(games), files, rounds, status))
    games = [g for g in games if g["label"] == "broadcast"]
    print("checking the %d broadcast games\n" % len(games))

    # 1. coverage
    solved = [r for g in games for r in g["rounds"]
              if r["type"] in MONEY_TYPES and r["solver"] is not None]
    known = [r for r in solved if r["banked"] is not None]
    print("1. BANKED MONEY, over every solved wheel/Speed-Up puzzle")
    print("  %s  have a banked figure" % pct(len(known), len(solved)))
    why = collections.Counter(r["banked_why_not"] for r in solved if r["banked"] is None)
    for k, n in why.most_common():
        print("  %s  no figure: %s" % (pct(n, len(solved)), k))

    # 2. the printed solve figure
    print("\n2. SUMMARY CASH vs the recap's printed solve figure, for the solver")
    raw = {}
    for g in games:
        p = res / g["file"]
        raw[g["episode_id"]] = {x.get("label"): x for x in json.loads(p.read_text())["rounds"]}
    agree, differ, ex = 0, 0, []
    for g in games:
        for r in g["rounds"]:
            if r["banked"] is None or r["type"] not in MONEY_TYPES or r["continues_fragment"]:
                continue
            b = r["banked"][r["solver"]]
            if b["prizes"]:
                continue
            er = raw[g["episode_id"]].get(r["label"]) or {}
            key = first_name(r["solver"])
            figs = [_num(s.get("amount")) for s in er.get("stated_totals") or []
                    if s.get("kind") == "solve" and first_name(str(s.get("player") or "")) == key
                    and _num(s.get("amount")) is not None]
            if not figs:
                continue
            # The printed figure is the solve's own money; a category bonus or pot paid on
            # top is printed separately or folded in, depending on the recap, so either
            # reading matches.
            if figs[-1] in (b["calls"] + b["floor_lift"], b["cash"]):
                agree += 1
            else:
                differ += 1
                if len(ex) < 12:
                    ex.append((g["episode_id"], r["label"], r["solver"], b["cash"], figs[-1]))
    n = agree + differ
    print("  %s  match" % pct(agree, n))
    print("  %s  differ" % pct(differ, n))
    for e in ex:
        print("      ep%-7s %-28s %-12s summary $%-7s printed $%s" % e)

    # 3. the final standings
    print("\n3. SUMMARY GAME TOTAL (cash) vs the recap's last standings line")
    want = {g["episode_id"] for g in games if not g["totals_missing_rounds"]}
    finals = {}
    with pathlib.Path(STRUCT).open(encoding="utf-8") as fh:
        for line in fh:
            d = json.loads(line)
            if d["id"] not in want:
                continue
            last = None
            for x in d.get("rounds") or []:
                if x.get("type") in MONEY_TYPES:
                    st = rp.parse_standings(x.get("body") or "")
                    last = st or None
            if last:
                finals[d["id"]] = last
    cat = collections.Counter()
    ex = collections.defaultdict(list)
    p_skip = 0
    g_all = g_some = 0
    for g in games:
        st = finals.get(g["episode_id"])
        if not st:
            continue
        by_key = {first_name(w): t for w, t in g["totals"].items()}
        names = {first_name(p) for p in g["players"]} | set(by_key)
        stakes = [b["cash"] for r in g["rounds"] if r["type"] == "toss_up" and r["banked"]
                  for b in r["banked"].values()]
        floors = {house_floor(g["season"], None, team=t) for t in (False, g["team_week"])} - {None}
        ok_all, compared = True, 0
        for e in st:
            if e.get("prize"):
                p_skip += 1
                continue
            key = first_name(e["player"])
            got = by_key.get(key, {}).get("cash", 0)
            printed = e.get("cash")
            compared += 1
            if got == printed:
                cat["match"] += 1
                continue
            ok_all = False
            if printed in floors and got < printed:
                c = "end-of-game minimum: printed is the house floor, the summary is below it"
            elif key not in names:
                c = "the standings name matches no player in the summary"
            elif printed is not None and printed - got in stakes:
                c = "off by exactly one toss-up stake"
            else:
                c = "other: a lead to read, the summary or the recap is wrong"
            cat[c] += 1
            if len(ex[c]) < 6:
                ex[c].append((g["episode_id"], e["player"], got, printed))
        if compared:
            g_some += 1
            g_all += ok_all
    n = sum(cat.values())
    print("  over %d games whose every round's money is known and whose recap prints a final "
          "standings line;\n  %d players compared, %d skipped (a prize in their entry)"
          % (len(finals), n, p_skip))
    for k, v in cat.most_common():
        print("  %s  %s" % (pct(v, n), k))
    print("  %s  games where every compared player matches" % pct(g_all, g_some))
    for k, rows in ex.items():
        print("    %s:" % k)
        for e in rows:
            print("      ep%-7s %-14s summary $%-7s printed $%s" % e)
    print("\n  The summary's game totals are the money BANKED in rounds. They do NOT add the "
          "end-of-game\n  house minimum, and the recaps' standings place a toss-up's money "
          "inconsistently (see `bridge_tossups`).")


if __name__ == "__main__":
    main(sys.argv[1:])
