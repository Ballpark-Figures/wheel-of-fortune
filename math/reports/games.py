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

    winner_by_totals(games)
    prize_backout(games, finals_all(games))


def finals_all(games):
    """{episode_id: the last standings line} over every game, money known or not."""
    want = {g["episode_id"] for g in games}
    out = {}
    with pathlib.Path(STRUCT).open(encoding="utf-8") as fh:
        for line in fh:
            d = json.loads(line)
            if d["id"] not in want:
                continue
            last = None
            for x in d.get("rounds") or []:
                if x.get("type") in MONEY_TYPES:
                    last = rp.parse_standings(x.get("body") or "") or last
            if last:
                out[d["id"]] = last
    return out


def prize_backout(games, finals):
    # 5. could the final standings give a prize's missing worth?
    print("\n5. A WON PRIZE WITH NO WORTH -- could the recap's final standings figure give it?")
    print("  unit: a player holding at least one prize of unknown worth. worth = their printed "
          "final figure\n  minus the cash and known prize worth we banked, which needs every "
          "round of the game priced.")
    cat = collections.Counter()
    by_era = collections.defaultdict(collections.Counter)
    for g in games:
        st = {first_name(e["player"]): e for e in finals.get(g["episode_id"], [])}
        for who, t in g["totals"].items():
            if not t["prizes_unknown"]:
                continue
            e = st.get(first_name(who))
            if g["totals_missing_rounds"]:
                tt = {x for x in blockers(g) if x != "a won prize has no worth"}
                c = ("blocked: only the unpriced Triple Toss-Up" if tt == {"Triple Toss-Up unpriced"}
                     else "blocked: another round's money is unknown")
            elif e is None or e.get("cash") is None:
                c = "no final standings figure for this player"
            else:
                known = t["cash"] + t["prizes"]
                d = e["cash"] - known
                if d > 0:
                    c = ("RECOVERABLE: one prize, its worth is the difference" if t["prizes_unknown"] == 1
                         else "RECOVERABLE as a SUM over %s prizes" % "several")
                elif d == 0:
                    c = "figure equals our cash: the recapper left the worth out"
                else:
                    c = "figure is BELOW our banked money: a conflict"
            cat[c] += 1
            by_era["S37+" if (g["season"] or 0) >= 37 else "pre-S37"][c.startswith("RECOVERABLE")] += 1
    n = sum(cat.values())
    for k, v in cat.most_common():
        print("  %s  %s" % (pct(v, n), k))
    # KNOWN-POSITIVE: where every prize's worth IS known, the same subtraction must give it back.
    kp = collections.Counter()
    for g in games:
        if g["totals_missing_rounds"]:
            continue
        st = {first_name(e["player"]): e for e in finals.get(g["episode_id"], [])}
        for who, t in g["totals"].items():
            e = st.get(first_name(who))
            if t["prizes_unknown"] or not t["prizes"] or e is None or e.get("cash") is None:
                continue
            kp["figure = cash + known worth (folded, method gives the worth back)"
               if e["cash"] == t["cash"] + t["prizes"] else
               "figure = cash only (worth left out)" if e["cash"] == t["cash"] else
               "neither"] += 1
    m = sum(kp.values())
    print("  known-positive, players whose every prize worth is known:")
    for k, v in kp.most_common():
        print("    %s  %s" % (pct(v, m), k))
    for k in sorted(by_era):
        c = by_era[k]
        print("    %-8s %s recoverable" % (k, pct(c[True], c[True] + c[False])))


def season_band(s):
    if s is None:
        return "undated"
    lo = (s // 10) * 10
    return "S%d-S%d" % (max(lo, 10), lo + 9) if s < 40 else "S40-S44"


def winner_check(g):
    """Does the summary's game total pick the player who played the bonus round? Returns
    one verdict string. The house minimum is left out, which cannot change who is highest
    unless every player sits below it."""
    if not g["winner"]:
        return "no bonus-round player recorded"
    if g["totals_missing_rounds"]:
        return "a round's money is unknown"
    tot = {first_name(w): t for w, t in g["totals"].items()}
    if any(t["total"] is None for t in tot.values()):
        return "a won prize has no worth"
    win = first_name(g["winner"])
    if win not in tot:
        return "the bonus player has no total in the summary"
    top = max(t["total"] for t in tot.values())
    leaders = [k for k, t in tot.items() if t["total"] == top]
    if len(leaders) > 1:
        return "tie at the top"
    return "match" if leaders == [win] else "differ: someone else has the highest total"


def blockers(g):
    """Why a game has no complete total: the kinds of round whose money is unknown, plus an
    unknown prize worth."""
    out = set()
    for r in g["rounds"]:
        if r["label"] not in g["totals_missing_rounds"]:
            continue
        if r["type"] == "toss_up":
            out.add("Triple Toss-Up unpriced" if "riple" in r["label"] else
                    "Fortune Frenzy unpriced" if "Frenzy" in r["label"] else "toss-up with no stake")
        elif "gapped" in (r["banked_why_not"] or ""):
            out.add("gapped round (calls missing)")
        else:
            out.add("a call that cannot be priced")
    if any(t["total"] is None for t in g["totals"].values()):
        out.add("a won prize has no worth")
    return out


def winner_by_totals(games):
    # 4. the winner
    print("\n4. DOES THE SUMMARY'S TOTAL PICK THE REAL WINNER (who played the bonus round)?")
    v = {g["episode_id"]: winner_check(g) for g in games}
    cat = collections.Counter(v.values())
    n = len(games)
    print("  over all %d broadcast games, totals = cash + prize worth banked in rounds" % n)
    for k, c in cat.most_common():
        print("  %s  %s" % (pct(c, n), k))
    print("\n  WHICH GAMES ARE LEFT OUT -- the match rate by season band and by team week:")
    by = collections.defaultdict(collections.Counter)
    for g in games:
        by[season_band(g["season"])][v[g["episode_id"]] == "match"] += 1
        by["team week" if g["team_week"] else "not a team week"][v[g["episode_id"]] == "match"] += 1
    for k in sorted(by):
        c = by[k]
        print("    %-16s %s match" % (k, pct(c[True], c[True] + c[False])))
    print("\n  A won prize with no worth, by season band (games, of that band):")
    bands = collections.Counter(season_band(g["season"]) for g in games)
    pz = collections.Counter(season_band(g["season"]) for g in games
                             if v[g["episode_id"]] == "a won prize has no worth")
    for k in sorted(bands):
        print("    %-16s %s" % (k, pct(pz[k], bands[k])))
    print("\n  WHAT BLOCKS a game with no total, by cause (a game can have several), S37+ = the "
          "Triple Toss-Up era:")
    blk = collections.Counter()
    for g in games:
        b = blockers(g)
        if b:
            era = "S37+" if (g["season"] or 0) >= 37 else "pre-S37"
            blk[(" + ".join(sorted(b)), era)] += 1
    for (k, era), c in blk.most_common(12):
        print("    %s  %-8s %s" % (pct(c, n), era, k))
    ex = [(g["episode_id"], g["winner"],
           {w: t["total"] for w, t in g["totals"].items()}) for g in games
          if v[g["episode_id"]].startswith("differ")][:8]
    print("\n  differ, examples:")
    for e in ex:
        print("      ep%-7s winner %-12s totals %s" % e)


if __name__ == "__main__":
    main(sys.argv[1:])
