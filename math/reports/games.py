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
import re
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))

from games import (load_games, RUN, STRUCT, MONEY_TYPES, standings_player, SOLVED_FROM_FINAL,  # noqa: E402
                   adjudicated_rounds, final_floors)
import recap_parse as rp  # noqa: E402
from validate_extraction import first_name, _num, house_floor, _GIFT_TAG_ITEM  # noqa: E402


EXAMPLES = 6


def pct(n, d):
    return "%6d  (%5.1f%% of %d)" % (n, 100.0 * n / d if d else 0.0, d)


OVERRIDE = "round standings (overrides rule-priced calls)"     # games.apply_overrides
WEAKER = "MATCHES, but a value was chosen by or backed out of the FINAL line itself (weaker)"
# The four ways the final line can supply a value, i.e. what puts a game in WEAKER
WEAK_FLOOR = "a sub-floor solve lifted to the house minimum"
WEAK_BONUS = "an S10-S12 bonus settled at $500 or $1,000"
WEAK_FINAL_LINE = "a round's cash or prize worth backed out of the LAST standings line"
WEAK_OVERRIDE = "a rule-priced round overridden by the standings"
WEAK_DERIVED = "a prize worth backed out of the FINAL line (derive_prize_worths)"
WEAK_SOLVED = "a player's one unpriced round solved from the FINAL line"
WEAK_LEDGER = "a player's rounds taken from the re-read ledger, which adds up to the FINAL line"
WEAK_ADJ = "a disputed round settled by the adjudication re-read, which then adds up to the FINAL line"
WEAK_ORDER = (WEAK_FLOOR, WEAK_BONUS, WEAK_FINAL_LINE, WEAK_OVERRIDE, WEAK_DERIVED, WEAK_SOLVED,
              WEAK_LEDGER, WEAK_ADJ)
# CASH USABLE adds the games whose every CASH figure is accounted for but a prize worth is not
CASH_VERIFIED = "CASH VERIFIED: every player's cash matches the recap; a prize's worth is unknown"
CASH_COMPLETE = "CASH COMPLETE, NOT CHECKED: no final standings, every round priced, a prize worth unknown"
# USABLE = these four game-level verdicts (the user's official figure, 2026-10-19)
USABLE = ("VERIFIED: every player's total matches the recap",
          "VERIFIED, with a value backed out of a MID-GAME standings line",
          "COMPLETE, NOT CHECKED: no final standings, but every round and prize is priced",
          WEAKER)


def main(argv=None):
    global EXAMPLES
    argv = list(argv or [])
    if "--examples" in argv:
        EXAMPLES = int(argv[argv.index("--examples") + 1])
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
    src = collections.Counter(r["banked"][r["solver"]].get("cash_source") for r in known)
    for k, n in src.most_common():
        print("  %s  banked, cash_source = %s" % (pct(n, len(solved)), k))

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
            if b["prizes"] or b.get("cash_source") != "calls":
                continue      # a stated figure IS the cash, so comparing it is circular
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
    print("\n3. EVERY PLAYER'S GAME TOTAL vs the recap's last standings line")
    finals = {g["episode_id"]: g["final_standings"] for g in games if g.get("final_standings")}
    cat = collections.Counter()
    skip = collections.Counter()
    wrong_by = collections.Counter()
    ex = collections.defaultdict(list)
    g_all = g_some = 0
    for g in games:
        st = finals.get(g["episode_id"])
        if not st:
            continue
        by_key = {first_name(w): t for w, t in g["totals"].items()}
        names = {first_name(p) for p in g["players"]} | set(by_key)
        stakes = [b["cash"] for r in g["rounds"] if r["type"] == "toss_up" and r["banked"]
                  for b in r["banked"].values()]
        floors = final_floors(g["season"], g["team_week"], g.get("air_date"))
        ok_all, compared = True, 0
        for e in st:
            who = standings_player(e["player"], g)
            key = first_name(who) if who else None
            t = g["totals"].get(who) if who else None
            if t is not None and not t["complete"]:
                skip["a round of theirs is unpriced"] += 1
                continue
            if t is not None and t["prizes_unknown"]:
                skip[("their prize worth was DERIVED from this figure, so comparing is circular"
                      if t.get("prizes_derived") is not None else
                      "a prize of theirs has no worth")] += 1
                continue
            printed = e.get("cash")
            cash = (t or {}).get("cash", 0)
            worth = (t or {}).get("prizes", 0)
            compared += 1
            if (t or {}).get("from_ledger"):
                # accepted BECAUSE it adds up to this figure, so it is not a check of it
                cat["match by construction: rounds from the re-read ledger"] += 1
                continue
            if printed == cash + worth:
                cat["match" if not worth else "match, prize worth folded into the figure"] += 1
                continue
            if worth and printed == cash:
                cat["match, figure is cash only (prize worth left out)"] += 1
                continue
            if printed in floors and cash + worth < printed:
                cat["match once the end-of-game house minimum is applied"] += 1
                continue
            ok_all = False
            if who is None:
                c = "the standings name matches no player in the summary"
            elif printed is not None and printed - cash - worth in stakes:
                c = "WRONG: off by exactly one toss-up stake"
            elif printed is not None and cash + worth - printed in stakes:
                c = "WRONG: off by exactly one toss-up stake"
            else:
                c = "WRONG: other -- the summary or the recap is wrong"
            cat[c] += 1
            if who is not None:
                ms = {r["money_status"] for r in g["rounds"]
                      if r["type"] in MONEY_TYPES and who in (r["banked"] or {})}
                wrong_by[("a round of theirs the validator already calls unreconciled"
                          if "unreconciled" in ms else
                          "their rounds are all exact/derived: the error is outside the round checks"
                          if ms and ms <= {"exact", "derived"} else
                          "no unreconciled round, but some were never checked")] += 1
            if len(ex[c]) < EXAMPLES:
                ex[c].append((g["episode_id"], g["season"], e["player"], cash + worth, printed))
        if compared:
            g_some += 1
            g_all += ok_all
    n = sum(cat.values())
    print("  over %d games whose recap prints a final standings line: %d players compared" % (len(finals), n))
    for k, v in skip.most_common():
        print("  %6d  not compared: %s" % (v, k))
    for k, v in cat.most_common():
        print("  %s  %s" % (pct(v, n), k))
    print("  %s  games where every compared player matches" % pct(g_all, g_some))
    # THE GAME-LEVEL VERDICT, over EVERY game: is each player's total confirmed by the recap?
    lines = round_lines({g["episode_id"] for g in games})
    import reread
    ledger = reread.load_ledger()
    adjs = reread.load_adjudications()
    gv, weak, mixed = collections.Counter(), collections.Counter(), 0
    contra = backout_contradictions(games, raw)
    bonus_gap = collections.Counter()       # USABLE games whose WON bonus has no value
    for g in games:
        v, how, mx = game_verdict(g, raw[g["episode_id"]], lines.get(g["episode_id"], {}),
                                  ledger.get(g["episode_id"]), contra.get(g["episode_id"]),
                                  adjs.get(g["episode_id"]))
        gv[v] += 1
        if v in USABLE and bonus_unvalued(g):
            bonus_gap[v] += 1
        if v == WEAKER:
            weak[" + ".join(w for w in WEAK_ORDER if w in how) or "none of the four (a bug)"] += 1
        mixed += mx
    print("\n  GAME-LEVEL, over all %d broadcast games: is EVERY player's total confirmed?" % len(games))
    for k, v in gv.most_common():
        print("    %s  %s" % (pct(v, len(games)), k))
    print("  the weaker matches, by what the FINAL line supplied (a game may have several):")
    for k, v in weak.most_common():
        print("    %s  %s" % (pct(v, gv[WEAKER]), k))
    # USABLE, THE OFFICIAL GAME-LEVEL FIGURE (the user's choice, 2026-10-19): every value in
    # the game is accounted for. NOT the same as checked -- the parts say which are.
    usable = sum(gv[k] for k in USABLE)
    print("\n  USABLE, over all %d broadcast games: every value in the game is accounted for" % len(games))
    print("    %s  USABLE" % pct(usable, len(games)))
    for k in USABLE:
        print("      %s  %s" % (pct(gv[k], len(games)), k))
    # THE BONUS ROUND IS NOT IN THE TOTALS (they are the main game, as the final line is), so
    # USABLE never asked whether a WON bonus prize has a value. Printed beside it, not folded
    # in: whether it should count is the user's call (asked 2026-10-20).
    # THE BONUS ROUND ON ITS OWN (the user, 2026-10-20: regular play and the bonus round are
    # judged apart): over every WON bonus round, does the prize have a value, and from where?
    src = collections.Counter()
    for g in games:
        b = next((r for r in g["rounds"] if r["type"] == "bonus"), None)
        if not b or not b.get("prize_won"):
            continue
        src["recorded by the census reader" if _num(b.get("prize_figure")) is not None else
            "re-read: the recap prints the prize's worth" if b.get("prize_value_source") == "printed" else
            "re-read: backed out of the winner's grand total (minus the main-game final)"
            if b.get("prize_value_source") == "grand total" else "NO VALUE"] += 1
    nw = sum(src.values())
    print("\n  THE BONUS ROUND, judged on its own: over all %d WON bonus rounds, does the prize "
          "have a value?" % nw)
    print("    %s  BONUS VALUED" % pct(nw - src["NO VALUE"], nw))
    for k, v in src.most_common():
        print("      %s  %s" % (pct(v, nw), k))
    nb = sum(bonus_gap.values())
    print("\n  USABLE AND THE BONUS ROUND VALUED, over all %d broadcast games: a won bonus prize "
          "must have a value too" % len(games))
    print("    %s  USABLE with the bonus valued" % pct(usable - nb, len(games)))
    print("    %s  USABLE, but a WON bonus prize has no value recorded" % pct(nb, len(games)))
    for k in USABLE:
        if bonus_gap[k]:
            print("        %s  in %s" % (pct(bonus_gap[k], gv[k]), k))
    cu = usable + gv[CASH_VERIFIED] + gv[CASH_COMPLETE] - mixed
    print("\n  CASH USABLE, over all %d broadcast games: every player's CASH is accounted for "
          "(for questions that need no prize worth)" % len(games))
    print("    %s  CASH USABLE" % pct(cu, len(games)))
    for k in ("USABLE", CASH_VERIFIED, CASH_COMPLETE):
        print("      %s  %s" % (pct(usable if k == "USABLE" else gv[k], len(games)), k))
    print("     -%s  less: a round solved from the final line holds an unknown prize worth in its cash"
          % pct(mixed, len(games)).lstrip())
    w = sum(wrong_by.values())
    print("  the WRONG ones (named players), by what the validator already says of their rounds:")
    for k, v in wrong_by.most_common():
        print("    %s  %s" % (pct(v, w), k))
    for k, rows in ex.items():
        print("    %s:" % k)
        for e in rows:
            print("      ep%-7s S%-3s %-14s summary $%-7s printed $%s" % e)
    print("\n  The summary's game totals are the money BANKED in rounds. They do NOT add the "
          "end-of-game\n  house minimum (whether they should is undecided), so a figure that "
          "matches only once it is\n  applied is counted as a match, separately.")

    winner_by_totals(games)
    prize_backout(games)
    money_by_round_type(games)


RECAP_LEDGER = ("RECAP CONTRADICTS ITSELF, by the re-read: its wins agree with ours round by "
                "round, its final line does not add them up")
RECAP_ADJ = ("RECAP CONTRADICTS ITSELF, by adjudication: every disputed round settled from the "
             "recap, and its final line still does not add them up")
CONTRADICTED = ("CONTRADICTED: a value backed out of the FINAL line disagrees with the game's "
                "own evidence")


def _norm_item(s):
    s = re.sub(r"\(.*?\)", " ", str(s or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def backout_contradictions(games, raw):
    """{episode_id: [reason]} -- the games where a value BACKED OUT of the final line is
    contradicted by evidence the final line did not produce (2026-10-20, the user's call:
    such a game is not USABLE, as a WRONG game is not, since the backed-out value is then
    absorbing an error elsewhere). Two tests, both in `check.py usable-audit` too:

      - a round SOLVED FROM THE FINAL LINE whose figure is BELOW what its own calls already
        price after the solver's last BANKRUPT -- a solve is never worth less than its letters;
      - a prize worth DERIVED from the final line that differs from every worth printed for
        the same prize (normalised name) in the SAME SEASON -- trip worths change between
        seasons, so other seasons are no evidence. A same-name prize can be another package,
        so this one is the weaker of the two."""
    from games import SOLVED_FROM_FINAL, _TOKEN_ITEM, _HALF_CAR_ITEM
    printed = collections.defaultdict(set)
    for g in games:
        for er in raw[g["episode_id"]].values():
            for pz in er.get("prizes") or []:
                if isinstance(pz, dict) and _num(pz.get("figure")) is not None:
                    printed[(g["season"], _norm_item(pz.get("item")))].add(int(_num(pz.get("figure"))))
    out = collections.defaultdict(list)
    for g in games:
        for r in g["rounds"]:
            for who, b in (r["banked"] or {}).items():
                if b.get("cash_source") != SOLVED_FROM_FINAL:
                    continue
                mine = [c for c in r["calls"] if c["player"] == who]
                last = max((i for i, c in enumerate(mine) if c["outcome"] == "bankrupt"), default=-1)
                priced = sum(c["value_applied"] for c in mine[last + 1:]
                             if isinstance(c.get("value_applied"), int))
                if b["cash"] < priced:
                    out[g["episode_id"]].append(
                        "%s %s: solved from the final line at $%d, its own calls price $%d"
                        % (r["label"], who, b["cash"], priced))
        for who, t in g["totals"].items():
            if t.get("prizes_derived") is None:
                continue
            items = [pz for er in raw[g["episode_id"]].values() for pz in er.get("prizes") or []
                     if isinstance(pz, dict) and pz.get("state") == "won"
                     and first_name(str(pz.get("player") or "")) == first_name(who)
                     and _num(pz.get("figure")) is None
                     and not _GIFT_TAG_ITEM.search(str(pz.get("item") or ""))
                     and not _TOKEN_ITEM.search(str(pz.get("item") or ""))
                     and not _HALF_CAR_ITEM.search(str(pz.get("item") or ""))]
            if len(items) != 1:
                continue
            seen = printed.get((g["season"], _norm_item(items[0].get("item")))) or set()
            if seen and t["prizes_derived"] not in seen:
                out[g["episode_id"]].append(
                    "%s %r: worth derived as $%d, printed that season as %s"
                    % (who, items[0].get("item"), t["prizes_derived"], sorted(seen)))
    return dict(out)


def game_verdicts(games=None):
    """{episode_id: game-level verdict} for every BROADCAST game, by the same `game_verdict`
    and inputs `check.py games` uses, so an analysis can hold itself to the official
    standard instead of re-deriving it (CLAUDE.md: analyses read the summary, never walk it)."""
    import reread
    games = [g for g in (games if games is not None else load_games()) if g["label"] == "broadcast"]
    raw = {g["episode_id"]: {x.get("label"): x for x in
                             json.loads((RUN / "results" / g["file"]).read_text())["rounds"]}
           for g in games}
    lines = round_lines({g["episode_id"] for g in games})
    ledger, adjs = reread.load_ledger(), reread.load_adjudications()
    contra = backout_contradictions(games, raw)
    return {g["episode_id"]: game_verdict(g, raw[g["episode_id"]], lines.get(g["episode_id"], {}),
                                          ledger.get(g["episode_id"]), contra.get(g["episode_id"]),
                                          adjs.get(g["episode_id"]))[0]
            for g in games}


def usable_ids(games=None):
    """The episode ids of the USABLE games (every win in the main game accounted for) -- the
    standard a MONEY analysis holds itself to (the user, 2026-10-20)."""
    return {eid for eid, v in game_verdicts(games).items() if v in USABLE}


def bonus_unvalued(g):
    """True when the game's bonus round was WON and no value exists for the prize: neither
    the census reader's `prize_figure` nor the bonus re-read's `prize_value` (printed, or
    backed out of the winner's grand total)."""
    b = next((r for r in g["rounds"] if r["type"] == "bonus"), None)
    return bool(b and b.get("prize_won") and _num(b.get("prize_figure")) is None
                and b.get("prize_value") is None)


def game_verdict(g, rawr, lines, led, contra=None, adj=None):
    """(verdict, how, mixed) -- the GAME-LEVEL verdict of section 3 for one game, so every
    report that needs a game's tier asks the same question (`check.py usable-audit` does).

    `rawr` is the game's {label: extracted round}, `lines` its round standings, `led` its
    re-read ledger. `how` is what the final line supplied, for a WEAKER game; `mixed` says a
    round solved from the final line holds an unknown worth in its cash."""
    st = g.get("final_standings")
    if not st:
        full = (not g.get("unassigned_money")
                and all(t["complete"] and not t["prizes_unknown"] for t in g["totals"].values()))
        cash_full = (not g.get("unassigned_money")
                     and all(t["complete"] for t in g["totals"].values()))
        return ("COMPLETE, NOT CHECKED: no final standings, but every round and prize is priced"
                if full else CASH_COMPLETE if cash_full
                else "incomplete: no final standings, and a round is unpriced"), set(), False
    verdicts, how = [], set()
    floors = final_floors(g["season"], g["team_week"], g.get("air_date"))
    for e in st:
        who = standings_player(e["player"], g)
        if who is None:
            verdicts.append("name")
            continue
        t = g["totals"].get(who) or {"cash": 0, "prizes": 0, "prizes_unknown": 0, "complete": True}
        if not t["complete"]:
            verdicts.append("unpriced")
            continue
        if t["prizes_unknown"]:
            # ONE VALUE MISSING AND SOLVABLE COUNTS (the user's rule, restated 2026-10-19):
            # a worth backed out of the final line is a weaker match, as a final-line value
            # is elsewhere; a printed figure equal to our cash confirms the cash and leaves
            # only the worth unknown, which a cash question can use
            pr = e.get("cash")
            if t.get("prizes_derived") is not None:
                verdicts.append("lifted")
                how.add(WEAK_DERIVED)
            elif pr is not None and (pr == t["cash"] + t["prizes"]
                                     or (pr in floors and t["cash"] + t["prizes"] < pr)):
                verdicts.append("cash")
            else:
                verdicts.append("worth")
            continue
        pr, cash, worth = e.get("cash"), t["cash"], t["prizes"]
        ok = (pr == cash + worth or (worth and pr == cash)
              or (pr in floors and cash + worth < pr))
        bs = [x["banked"][who] for x in g["rounds"] if who in (x["banked"] or {})]
        rs = [b for b in bs if str(b.get("cash_source") or "").startswith("round standings")
              or b.get("worth_source") == "round standings"]
        if not ok:
            if self_contradiction(g, who, rawr, lines):
                verdicts.append("recap")
            elif ledger_contradiction(g, who, led):
                verdicts.append("recap_ledger")
            elif adjudicated_rounds(g, who, adj, strict=True) is not None:
                # every disputed round settled from the recap, the rest agreed by two reads,
                # and the total still is not the final line: the recap disagrees with itself
                verdicts.append("recap_adj")
            else:
                verdicts.append("wrong")
        elif t.get("from_ledger"):
            verdicts.append("lifted")
            how.add(WEAK_LEDGER)
        elif t.get("from_adjudication"):
            verdicts.append("lifted")
            how.add(WEAK_ADJ)
        elif t.get("floor_from_standings") or any(b.get("from_final") for b in rs):
            verdicts.append("lifted")
            # WHAT the final line supplied, so the weaker row can be split by mechanism
            how |= {k for k, hit in (
                (WEAK_FLOOR, any(b.get("floor_evidence") == "final standings" for b in bs)),
                (WEAK_BONUS, any(b.get("bonus_evidence") == "final standings" for b in bs)),
                (WEAK_FINAL_LINE, any(b.get("from_final") for b in rs)),
                (WEAK_OVERRIDE, any(b.get("cash_source") == OVERRIDE for b in bs)),
                (WEAK_SOLVED, any(b.get("cash_source") == SOLVED_FROM_FINAL for b in bs))) if hit}
        else:
            verdicts.append("mid" if rs else "ok")
    if len(st) != 3 and not g["team_week"]:
        verdicts.append("roster")
    # a round solved from the final line with a prize of unknown worth in it holds cash AND
    # worth together: fine for the total, so not for a cash question
    mixed = bool(not g.get("unassigned_money")
                 and not {"wrong", "recap", "name", "roster", "unpriced", "worth"} & set(verdicts)
                 and any(t.get("cash_includes_prize") for t in g["totals"].values()))
    if g.get("unassigned_money"):
        # money under a name the roster cannot place: a player looks short, but that is
        # the roster's failure, not a wrong total (games.py, 2026-10-19)
        v = "unverifiable: a standings name or the roster does not line up"
    elif "wrong" in verdicts:
        v = "WRONG: at least one player's total disagrees with the recap"
    elif "recap" in verdicts:
        v = "RECAP CONTRADICTS ITSELF: two of its printed figures cannot both be right"
    elif "recap_ledger" in verdicts:
        v = RECAP_LEDGER
    elif "recap_adj" in verdicts:
        v = RECAP_ADJ
    elif "name" in verdicts or "roster" in verdicts:
        v = "unverifiable: a standings name or the roster does not line up"
    elif "unpriced" in verdicts:
        v = "unverifiable: a round of some player's is unpriced"
    elif "worth" in verdicts:
        v = "unverifiable: a prize has no worth"
    elif "cash" in verdicts:
        v = CASH_VERIFIED
    elif "lifted" in verdicts:
        v = CONTRADICTED if contra else WEAKER
    elif "mid" in verdicts:
        v = "VERIFIED, with a value backed out of a MID-GAME standings line"
    else:
        v = "VERIFIED: every player's total matches the recap"
    return v, how, mixed


def round_lines(ids):
    """{episode_id: {round label: parsed standings after it}} for the money rounds."""
    out = {}
    with pathlib.Path(STRUCT).open(encoding="utf-8") as fh:
        for line in fh:
            d = json.loads(line)
            if d["id"] in ids:
                out[d["id"]] = {x.get("label"): rp.parse_standings(x.get("body") or "")
                                for x in d.get("rounds") or [] if x.get("type") in MONEY_TYPES}
    return out


def ledger_contradiction(g, who, led):
    """Is this player's disagreement with the final line the RECAP's own, by the re-read?
    True only when the reader's ledger for them (reread2) is complete, it agrees with OUR
    money in EVERY round -- the census read and the re-read independently found the same
    wins at the same figures -- and that sum is not the printed final figure. Two reads
    agreeing round by round against a final line that does not add up is the recap
    disagreeing with itself (2026-10-20). A toss-up the reader gave no figure takes our
    stake, as `games.apply_ledger` does; any round where the two reads differ is no verdict."""
    c = (led or {}).get(who)
    if not c or c["dropped"] or not c["wins"]:
        return False
    by_label = {r["label"]: r for r in g["rounds"]}
    theirs = collections.Counter()
    for w in c["wins"]:
        r = by_label.get(w.get("round"))
        if r is None:
            return False
        cash = w.get("cash")
        if not isinstance(cash, int):
            ours = (r.get("banked") or {}).get(who) if r["type"] == "toss_up" else None
            if ours is None or w.get("prize"):
                return False
            cash = ours["cash"]
        if w.get("prize"):
            if not isinstance(w.get("prize_worth"), int):
                return False
            cash += w["prize_worth"]
        theirs[w["round"]] += cash
    ours = collections.Counter()
    for r in g["rounds"]:
        b = (r.get("banked") or {}).get(who)
        if b and (b["cash"] or b["prizes"]):
            ours[r["label"]] += (b["cash"] or 0) + (b["prizes"] or 0)
    return +theirs == +ours


def self_contradiction(g, who, rawr, lines):
    """Is this player's disagreement with the final standings the RECAP's own? True only when
    their figures agree with every standings line up to some round, that round is theirs,
    our money for it equals the figure the recap printed for the solve, and the line after it
    does not agree -- two printed facts in one recap that cannot both be right."""
    from games import assign_contestants
    cash, total = collections.Counter(), collections.Counter()    # per player: cash, cash + worth
    prev = prev_cash = prev_total = None     # the last line that agreed for `who`, and ours then
    since = []                               # the rounds since that line
    # Every round's line, then FINAL SCORES after the last round: a toss-up dropped from the
    # final line alone used to go unseen, since the final line is not a round's line
    # (2026-10-20: ep37182 "Ann Renay ... was up to $8,450", FINAL SCORES $5,450; ep924, whose
    # own GRAND TOTAL includes the $3,000 its final line leaves out).
    steps = [(r, lines.get(r["task_label"]) or []) for r in g["rounds"]]
    final = [{"player": e.get("contestant") or e["player"], "cash": e.get("cash")}
             for e in g.get("final_standings") or []]
    steps.append((None, final))
    last_money = next((q for q in reversed(g["rounds"]) if q["type"] in MONEY_TYPES), None)
    r = None
    for step, st in steps:
        if step is not None:
            r = step
            for p, x in (r["banked"] or {}).items():
                cash[p] += x["cash"] or 0
                total[p] += (x["cash"] or 0) + (x["prizes"] or 0)
            since.append(r)
            if r["type"] not in MONEY_TYPES or r.get("continued_by") is not None:
                continue
        if r is None:
            continue
        b = (r["banked"] or {}).get(who)
        if not st:
            continue
        got = assign_contestants([e["player"] for e in st], g["players"])
        fig = {m: e["cash"] for e, m in zip(st, got) if m is not None and e.get("cash") is not None}
        if who not in fig:
            return False
        if fig[who] in (cash[who], total[who]):
            prev, prev_cash, prev_total, since = fig, cash.copy(), total.copy(), []
            continue
        mine = [q for q in since if who in (q["banked"] or {})]
        # 1. THEIR SOLVE, and our money for it IS the recap's printed figure for it -- and it
        # is their ONLY money since the last line that agreed, so an earlier round with no
        # line after it cannot hide here (2026-10-19: ep15993 Luke, Round 1 priced $2,000
        # against a printed $9,500, surfacing at the next round's line). A toss-up between
        # is allowed: its stake is printed in its heading.
        if r["solver"] == who and b and [q for q in mine if q["type"] != "toss_up"] == [r]:
            if b.get("cash_source") == "stated":
                # the cash is the reader's transcription of the recap's figure (2026-10-19:
                # ep37188 Colleen, $3,200 printed, her next line $2,000 more); not when a
                # bonus was added on top, which the figure may or may not include
                return not b["extras"]
            if b.get("cash_source") != "calls":
                return False
            er = rawr.get(r["label"]) or {}
            key = first_name(who)
            figs = [_num(x.get("amount")) for x in er.get("stated_totals") or []
                    if x.get("kind") == "solve" and first_name(str(x.get("player") or "")) == key]
            return bool(figs) and figs[-1] in (b["calls"] + b["floor_lift"], b["cash"])
        # 2. A TOSS-UP THE RECAP AWARDED THEM, AND ITS NEXT LINE LEAVES IT OUT (2026-10-19:
        # ep997 "Marily solves JERRY SEINFELD, bringing her up to $10,450", then FINAL
        # SCORES $7,450). Their only money since the last line is toss-ups, their figure did
        # not move, and every other player's figure moved exactly as ours did -- so the
        # recap did not give the stake to someone else; it dropped it.
        if (prev is not None and mine and all(q["type"] == "toss_up" for q in mine)
                and fig[who] == prev.get(who)):
            others = [p for p in fig if p != who and p in prev]
            # on FINAL SCORES a player below the end-of-game house minimum is printed AT it
            # (ep924: the Tanoues, $1K, finish "$2K"), which is not money moving to them
            floors = (final_floors(g["season"], g["team_week"], g.get("air_date"))
                      if step is None or step is last_money else set())
            return bool(others) and all(
                fig[p] - prev[p] in (cash[p] - prev_cash[p], total[p] - prev_total[p])
                or (fig[p] in floors and total[p] < fig[p])
                for p in others)
        return False
    return False


def prize_backout(games):
    # 5. a prize's missing worth, from the final standings (games.derive_prize_worths)
    print("\n5. A WON PRIZE WITH NO WORTH -- backed out of the recap's final standings figure")
    print("  unit: a player holding at least one prize of unknown worth. games.py's "
          "`derive_prize_worths`:\n  their printed final figure minus the cash and known "
          "worth we banked, when every round of theirs is priced.")
    cat = collections.Counter()
    by_era = collections.defaultdict(collections.Counter)
    for g in games:
        for who, t in g["totals"].items():
            if not t["prizes_unknown"]:
                continue
            if t.get("prizes_derived") is not None:
                c = ("DERIVED: one prize" if t["prizes_unknown"] == 1
                     else "DERIVED, as a SUM over several prizes")
            else:
                c = "none: " + (t.get("derived_why") or "?")
            cat[c] += 1
            by_era["S37+" if (g["season"] or 0) >= 37 else "pre-S37"][c.startswith("DERIVED")] += 1
    n = sum(cat.values())
    for k, v in cat.most_common():
        print("  %s  %s" % (pct(v, n), k))
    for k in sorted(by_era):
        c = by_era[k]
        print("    %-8s %s derived" % (k, pct(c[True], c[True] + c[False])))
    # KNOWN-POSITIVE: where every prize's worth IS known, the same subtraction must give it back.
    kp = collections.Counter()
    for g in games:
        st = {}
        for e in g.get("final_standings") or []:
            st.setdefault(standings_player(e["player"], g), e)
        for who, t in g["totals"].items():
            e = st.get(who)
            if (t["prizes_unknown"] or not t["prizes"] or not t["complete"] or e is None
                    or e.get("cash") is None):
                continue
            kp["figure = cash + known worth (folded, the method gives the worth back)"
               if e["cash"] == t["cash"] + t["prizes"] else
               "figure = cash only (worth left out)" if e["cash"] == t["cash"] else
               "neither"] += 1
    m = sum(kp.values())
    print("  known-positive, players whose every prize worth is known and every round priced:")
    for k, v in kp.most_common():
        print("    %s  %s" % (pct(v, m), k))


def season_band(s):
    if s is None:
        return "undated"
    lo = (s // 10) * 10
    return "S%d-S%d" % (max(lo, 10), lo + 9) if s < 40 else "S40-S44"


def winner_check(g, derived=False):
    """Does the summary's game total pick the player who played the bonus round? Returns
    one verdict string. The house minimum is left out, which cannot change who is highest
    unless every player sits below it."""
    if not g["winner"]:
        return "no bonus-round player recorded"
    tot = {first_name(w): t for w, t in g["totals"].items()}
    if not all(t["complete"] for t in tot.values()):
        return "a round's money is unknown"
    val = {k: (t["total"] if t["total"] is not None or not derived else t.get("total_derived"))
           for k, t in tot.items()}
    if any(x is None for x in val.values()):
        return "a won prize has no worth"
    win = first_name(g["winner"])
    if win not in tot:
        return "the bonus player has no total in the summary"
    top = max(val.values())
    leaders = [k for k, x in val.items() if x == top]
    if len(leaders) > 1:
        return "tie at the top"
    return "match" if leaders == [win] else "differ: someone else has the highest total"


def blockers(g):
    """Why a game has no complete total: the kinds of round whose money is unknown, plus an
    unknown prize worth."""
    out = set()
    missing = {l for t in g["totals"].values() for l in t["missing_rounds"]}
    for r in g["rounds"]:
        if r["label"] not in missing:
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
    vd = {g["episode_id"]: winner_check(g, derived=True) for g in games}
    n = len(games)
    print("  over all %d broadcast games, totals = cash + prize worth banked in rounds. A player's "
          "total is\n  complete when every round they could have banked in is priced." % n)
    for name, vv in (("LLM worths only (`total`)", v),
                     ("plus worths backed out of the final standings (`total_derived`)", vd)):
        print("  %s:" % name)
        for k, c in collections.Counter(vv.values()).most_common():
            print("    %s  %s" % (pct(c, n), k))
    print("\n  WHICH GAMES ARE LEFT OUT -- the match rate WITH derived worths, by season band and "
          "by team week:")
    by = collections.defaultdict(collections.Counter)
    for g in games:
        ok = vd[g["episode_id"]] == "match"
        by[season_band(g["season"])][ok] += 1
        by["team week" if g["team_week"] else "not a team week"][ok] += 1
    for k in sorted(by):
        c = by[k]
        print("    %-16s %s match" % (k, pct(c[True], c[True] + c[False])))
    print("\n  A won prize with no worth even after deriving, by season band (games, of that band):")
    bands = collections.Counter(season_band(g["season"]) for g in games)
    pz = collections.Counter(season_band(g["season"]) for g in games
                             if vd[g["episode_id"]] == "a won prize has no worth")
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
          if vd[g["episode_id"]].startswith("differ")][:8]
    print("\n  differ, examples:")
    for e in ex:
        print("      ep%-7s winner %-12s totals %s" % e)


def round_kind(r):
    if r["type"] == "toss_up":
        lab = (r["label"] or "").upper()
        return ("Triple Toss-Up" if "TRIPLE" in lab else "Fortune Frenzy" if "FRENZY" in lab
                else "toss-up")
    return r["type"]


def money_by_round_type(games):
    # 6. is every KIND of round priced, in every era?
    print("\n6. IS EVERY KIND OF ROUND PRICED? Solved money-bearing rounds with banked money, by kind "
          "and season band")
    print("  (a round nobody solved banks nothing and is left out; a bonus round is not game "
          "money). A column of\n  low numbers here is a whole kind of round the totals are "
          "missing -- the Triple Toss-Up gap read 0% in S37+.")
    tab = collections.defaultdict(collections.Counter)
    for g in games:
        band = season_band(g["season"])
        for r in g["rounds"]:
            if r["type"] not in MONEY_TYPES + ("toss_up",) or r.get("continued_by") is not None:
                continue
            if r["type"] in MONEY_TYPES and (not r["calls"] or r["banked_why_not"] == "nobody solved"):
                continue
            if r["type"] == "toss_up" and r["banked"] == {}:
                continue      # priced, nobody won it
            tab[(round_kind(r), band)][r["banked"] is not None] += 1
    for (kind, band) in sorted(tab):
        c = tab[(kind, band)]
        print("    %-15s %-8s %s priced" % (kind, band, pct(c[True], c[True] + c[False])))


if __name__ == "__main__":
    main(sys.argv[1:])
