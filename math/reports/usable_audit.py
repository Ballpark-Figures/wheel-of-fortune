#!/usr/bin/env python3
"""USABLE AUDIT: could a game counted USABLE still be missing a win? (2026-10-20, the user's ask)

A VERIFIED game's totals all equal the recap's final figures, so a missing or misattributed
round makes it WRONG unless a second error cancels it to the dollar. Two tiers have no such
protection: COMPLETE NOT CHECKED (no final line to compare against) and the WEAKER matches (a
value was BACKED OUT of the final line, and a backed-out value absorbs whatever is missing).
This report looks for the evidence a missing win would leave, over every USABLE game, split
by tier, and tests each backed-out value against something independent of the final line.

    python3 math/check.py usable-audit

1. GAP CHECKS, per USABLE game:
   - a money round with a SOLVE call that banks nothing;
   - a toss-up with a correct buzz that banks nothing;
   - a money round with calls but no solve recorded (every main-game puzzle is solved);
   - a round in the task file that the summary does not have.
   NOT checked: a round banked to someone other than its solver -- the summary sets the
   banked player FROM the solver, so that test can never fire (a check by construction).
   Known-positive: the solved-banks-nothing test fires on 18 rounds outside USABLE (gapped
   calls, an unpriceable call, an unplaceable solver), so its zero inside USABLE is real.
2. BACKED-OUT VALUES (the WEAKER tier):
   - a prize worth derived from the final line, against the worth PRINTED for the same prize
     in any other round of the SAME SEASON (worths change);
   - a round solved from the final line, against the part of it its own calls already price
     (the solved figure can never be below what the calls price);
   - a house-minimum lift read from the final line, against the solver's calls (a lift is
     only possible when the calls are below the minimum).
Every rate prints its denominator."""
import collections
import json
import re
import sys
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from games import load_games, RUN, MONEY_TYPES, SOLVED_FROM_FINAL, _TOKEN_ITEM, _HALF_CAR_ITEM  # noqa: E402
import validate_extraction as V  # noqa: E402
from reports.games import (game_verdict, round_lines, backout_contradictions, USABLE, WEAKER,
                           CONTRADICTED, pct)  # noqa: E402

EXAMPLES = 8


def norm_item(s):
    s = re.sub(r"\(.*?\)", " ", str(s or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def main(argv=None):
    games = [g for g in load_games() if g["label"] == "broadcast"]
    res = RUN / "results"
    raw = {g["episode_id"]: {x.get("label"): x for x in
                             json.loads((res / g["file"]).read_text())["rounds"]} for g in games}
    lines = round_lines({g["episode_id"] for g in games})
    import reread
    ledger = reread.load_ledger()
    adjs = reread.load_adjudications()
    contra = backout_contradictions(games, raw)
    tier, contradicted = {}, []
    for g in games:
        v, how, _ = game_verdict(g, raw[g["episode_id"]], lines.get(g["episode_id"], {}),
                                 ledger.get(g["episode_id"]), contra.get(g["episode_id"]),
                                 adjs.get(g["episode_id"]))
        if v in USABLE:
            tier[g["episode_id"]] = (v, how)
        elif v == CONTRADICTED:
            contradicted.append(g)
    usable = [g for g in games if g["episode_id"] in tier]
    print("over the %d USABLE games of %d broadcast games, by tier:" % (len(usable), len(games)))
    by_tier = collections.Counter(tier[g["episode_id"]][0] for g in usable)
    for k in USABLE:
        print("  %s  %s" % (pct(by_tier[k], len(usable)), k))

    # ---- 1. gap checks --------------------------------------------------------------------
    print("\n1. GAP CHECKS -- the evidence a missing win would leave (games with at least one):")
    gaps = collections.defaultdict(collections.Counter)
    ex = collections.defaultdict(list)
    for g in usable:
        t = tier[g["episode_id"]][0]
        task = json.loads((RUN / "tasks" / ("task_%d.json" % g["episode_id"])).read_text())
        have = {r.get("task_label") or r["label"] for r in g["rounds"]} | {r["label"] for r in g["rounds"]}
        found = set()
        for r in g["rounds"]:
            if r.get("continued_by") is not None:
                continue                       # its money is banked with the Speed-Up
            if r["type"] in MONEY_TYPES and r["calls"]:
                solvers = [c["player"] for c in r["calls"] if c["outcome"] == "solve"]
                if solvers and not r["banked"]:
                    found.add("a solved money round banks nothing")
                    ex["a solved money round banks nothing"].append((g["episode_id"], t[:8], r["label"]))
                elif not solvers and not r.get("final_spin"):
                    found.add("a money round with calls has no solve recorded")
                    ex["a money round with calls has no solve recorded"].append(
                        (g["episode_id"], t[:8], r["label"]))
            if r["type"] == "toss_up" and not r.get("puzzles"):
                won = [b for b in r.get("buzzes") or [] if b.get("outcome") == "correct_buzz"]
                if won and not r["banked"]:
                    found.add("a won toss-up banks nothing")
                    ex["a won toss-up banks nothing"].append((g["episode_id"], t[:8], r["label"]))
        missing = [x["label"] for x in task["rounds"]
                   if x.get("type") in MONEY_TYPES + ("toss_up",) and x["label"] not in have]
        if missing:
            found.add("a task round the summary does not have")
            ex["a task round the summary does not have"].append((g["episode_id"], t[:8], missing))
        for k in found:
            gaps[k][t] += 1
        if not found:
            gaps["(none)"][t] += 1
    for k in sorted(gaps, key=lambda k: (k == "(none)", k)):
        n = sum(gaps[k].values())
        print("  %s  %s" % (pct(n, len(usable)), k))
        for t in USABLE:
            if gaps[k][t]:
                print("        %s  in %s" % (pct(gaps[k][t], by_tier[t]), t))
        for e in ex[k][:EXAMPLES]:
            print("          ep%s %s" % (e[0], e[1:]))

    # ---- 2. backed-out values --------------------------------------------------------------
    # the WEAKER games AND the ones already set aside as CONTRADICTED, so the tests below
    # still show what put them there
    weak = [g for g in usable if tier[g["episode_id"]][0] == WEAKER] + contradicted
    print("\n2. BACKED-OUT VALUES in the %d WEAKER games and the %d CONTRADICTED ones"
          % (len(weak) - len(contradicted), len(contradicted)))
    for g in contradicted:
        for why in contra[g["episode_id"]]:
            print("    CONTRADICTED ep%s: %s" % (g["episode_id"], why))
    # every printed worth of every prize, corpus-wide, by normalised item name
    printed = collections.defaultdict(set)
    for g in games:
        for er in raw[g["episode_id"]].values():
            for pz in er.get("prizes") or []:
                if isinstance(pz, dict) and V._num(pz.get("figure")) is not None:
                    printed[(g["season"], norm_item(pz.get("item")))].add(int(V._num(pz.get("figure"))))
    worth = collections.Counter()
    wex = collections.defaultdict(list)
    for g in weak:
        for who, t in g["totals"].items():
            if t.get("prizes_derived") is None:
                continue
            items = [pz for er in raw[g["episode_id"]].values() for pz in er.get("prizes") or []
                     if isinstance(pz, dict) and pz.get("state") == "won"
                     and V.first_name(str(pz.get("player") or "")) == V.first_name(who)
                     and V._num(pz.get("figure")) is None
                     and not V._GIFT_TAG_ITEM.search(str(pz.get("item") or ""))
                     and not _TOKEN_ITEM.search(str(pz.get("item") or ""))
                     and not _HALF_CAR_ITEM.search(str(pz.get("item") or ""))]
            if len(items) != 1:
                k = "a SUM over several unknown prizes -- no single printing to test"
            else:
                seen = printed.get((g["season"], norm_item(items[0].get("item")))) or set()
                if not seen:
                    k = "no other round prints this prize's worth"
                elif t["prizes_derived"] in seen:
                    k = "EQUALS a worth printed for the same prize elsewhere"
                else:
                    k = "DIFFERS from every printing of the same prize"
                    wex[k].append((g["episode_id"], who, items[0].get("item"), t["prizes_derived"],
                                   sorted(seen)[:4]))
            worth[k] += 1
    n = sum(worth.values())
    print("  a prize worth derived from the final line (unit: a player):")
    for k, v in worth.most_common():
        print("    %s  %s" % (pct(v, n), k))
    for e in wex["DIFFERS from every printing of the same prize"][:EXAMPLES]:
        print("        ep%s %s %r derived $%s, printed elsewhere %s" % e)
    solved = collections.Counter()
    sex = []
    lifts = collections.Counter()
    for g in weak:
        for r in g["rounds"]:
            for who, b in (r["banked"] or {}).items():
                if b.get("cash_source") == SOLVED_FROM_FINAL:
                    # only what the solver's calls price AFTER their last BANKRUPT: a
                    # Bankrupt wipes the round's money before it
                    mine = [c for c in r["calls"] if c["player"] == who]
                    last = max((i for i, c in enumerate(mine) if c["outcome"] == "bankrupt"),
                               default=-1)
                    priced = sum(c["value_applied"] for c in mine[last + 1:]
                                 if isinstance(c.get("value_applied"), int))
                    if b["cash"] >= priced:
                        solved["at least what its own calls price"] += 1
                    else:
                        solved["BELOW what its own calls already price -- impossible"] += 1
                        sex.append((g["episode_id"], r["label"], who, b["cash"], priced))
                if b.get("floor_evidence") == "final standings":
                    lifts["the calls were below the minimum (a lift was possible)"
                          if (b.get("calls") or 0) < b["cash"] else
                          "the calls were NOT below it -- a lift cannot explain this"] += 1
    n = sum(solved.values())
    print("  a round solved from the final line (unit: a round):")
    for k, v in solved.most_common():
        print("    %s  %s" % (pct(v, n), k))
    for e in sex[:EXAMPLES]:
        print("        ep%s %s %s solved $%s, its calls already price $%s" % e)
    n = sum(lifts.values())
    print("  a house-minimum lift read from the final line (unit: a round):")
    for k, v in lifts.most_common():
        print("    %s  %s" % (pct(v, n), k))


if __name__ == "__main__":
    main()
