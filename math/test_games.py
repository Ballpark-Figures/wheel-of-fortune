#!/usr/bin/env python3
"""The game summary's own rules: the Million Dollar Wedge, the house-minimum lift, staleness.

Synthetic cases first, each built so the WRONG rule gives a different answer, then known
cases from census1 where the recap says outright what happened (skipped when the summary
has not been built on this machine).

    python3 math/test_games.py
"""
import json
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import games as G  # noqa: E402

OK = []


def check(cond, what):
    assert cond, what
    OK.append(what)
    print("  PASS  %s" % what)


def call(player, outcome, wedge=None, phase=None, seq=0):
    return {"seq": seq, "player": player, "outcome": outcome, "wedge": wedge, "phase": phase}


def rnd(index, calls, rtype="wheel", wheel_round=None, ordering="exact"):
    for i, c in enumerate(calls):
        c["seq"] = i
        c.setdefault("phase", rtype)
    return {"index": index, "type": rtype, "wheel_round": wheel_round, "label": "R%d" % index,
            "ordering": ordering, "calls": calls}


def test_mdw():
    print("Million Dollar Wedge")
    # Picked up on the game's first spin, solved, never bankrupted: kept.
    p = G.mdw_pickups([rnd(0, [call("Ann", "hit", "MDW"), call("Ann", "solve")], wheel_round=1)])
    check(len(p) == 1 and p[0]["end"] == "kept" and p[0]["first_spin"] is True,
          "a pickup that is solved and never bankrupted is kept, and was the first spin")
    # A wrong letter on the wedge is not a pickup.
    p = G.mdw_pickups([rnd(0, [call("Ann", "miss", "MDW"), call("Bob", "solve")], wheel_round=1)])
    check(p == [], "a wrong letter on the wedge is not a pickup")
    # Someone else solves the pickup round: lost.
    p = G.mdw_pickups([rnd(0, [call("Bob", "hit"), call("Ann", "hit", "MDW"), call("Ann", "miss"),
                               call("Bob", "solve")], wheel_round=1)])
    check(p[0]["end"] == "lost: did not solve" and p[0]["first_spin"] is False,
          "a pickup whose round someone else solves is lost, and was not the first spin")
    # Solved, then a BANKRUPT two rounds later: lost to the bankrupt, not kept.
    p = G.mdw_pickups([rnd(0, [call("Ann", "hit", "MDW"), call("Ann", "solve")], wheel_round=1),
                       rnd(1, [call("Bob", "solve")], wheel_round=2),
                       rnd(2, [call("Ann", "bankrupt"), call("Bob", "solve")], wheel_round=3)])
    check(p[0]["end"] == "lost: bankrupt", "a later BANKRUPT by the holder loses it")
    # A BANKRUPT by someone else does nothing.
    p = G.mdw_pickups([rnd(0, [call("Ann", "hit", "MDW"), call("Ann", "solve")], wheel_round=1),
                       rnd(1, [call("Bob", "bankrupt"), call("Ann", "solve")], wheel_round=2)])
    check(p[0]["end"] == "kept", "another player's BANKRUPT does not touch the holder's wedge")
    # The wheel half of a round typed speed_up counts; a Speed-Up-phase call does not.
    p = G.mdw_pickups([rnd(0, [call("Ann", "hit", "MDW"), call("Ann", "solve")], wheel_round=1),
                       rnd(1, [call("Ann", "bankrupt", phase="wheel"), call("Bob", "solve",
                                                                            phase="speed_up")],
                           rtype="speed_up")])
    check(p[0]["end"] == "lost: bankrupt",
          "a BANKRUPT in the wheel half of a round typed speed_up loses it (ep125816)")
    # Two pickups while one is held (an XL week): both kept, both uncertain.
    p = G.mdw_pickups([rnd(0, [call("Ann", "hit", "MDW"), call("Ann", "solve")], wheel_round=1),
                       rnd(1, [call("Bob", "hit", "MDW"), call("Bob", "solve")], wheel_round=2)])
    check(len(p) == 2 and all(x["end"] == "kept" and x["uncertain"] for x in p),
          "a second pickup while one is held keeps both and marks both uncertain")
    # A gapped later round makes a kept wedge uncertain.
    p = G.mdw_pickups([rnd(0, [call("Ann", "hit", "MDW"), call("Ann", "solve")], wheel_round=1),
                       rnd(1, [call("Bob", "solve")], wheel_round=2, ordering="gapped")])
    check(p[0]["uncertain"], "a gapped round while the wedge is held makes it uncertain")


def er(calls, stated=None, topup=None):
    d = {"type": "wheel", "ordering": "exact", "calls": calls}
    if stated is not None:
        d["stated_totals"] = [{"player": "Ann", "amount": stated, "kind": "solve"}]
    if topup is not None:
        d["floor_topup"] = topup
    return d


def test_floor():
    print("house minimum")
    calls = [{"player": "Ann", "letter": "T", "value": 300, "count": 1, "outcome": "hit"},
             {"player": "Ann", "outcome": "solve"}]
    _, b, why = G.banked([(er(calls), {"prose": ""})], 30, False, "")
    check(why is None and b["calls"] == 300 and b["floor_lift"] == 0 and b["cash"] == 300,
          "no evidence of the minimum: the solve banks what the calls earned")
    _, b, _ = G.banked([(er(calls), {"prose": ""})], 30, False, "solves for the $1,000 minimum")
    check(b["floor_lift"] == 700 and b["cash"] == 1000, "the recap says the minimum applied: lifted")
    _, b, _ = G.banked([(er(calls, stated=1000), {"prose": ""})], 30, False, "")
    check(b["cash"] == 1000, "the transcribed solve figure is exactly the era floor: lifted")
    _, b, _ = G.banked([(er(calls, topup=700), {"prose": ""})], 30, False, "")
    check(b["cash"] == 1000, "the reader recorded the top-up: lifted by it")
    bust = [{"player": "Ann", "letter": "T", "value": 5000, "count": 1, "outcome": "hit"},
            {"player": "Ann", "outcome": "bankrupt"},
            {"player": "Ann", "letter": "N", "value": 2000, "count": 1, "outcome": "hit"},
            {"player": "Ann", "outcome": "solve"}]
    _, b, _ = G.banked([(er(bust), {"prose": ""})], 30, False, "")
    check(b["calls"] == 2000, "a BANKRUPT wipes the money before it")
    prize = er(calls)
    prize["prizes"] = [{"player": "Ann", "state": "won", "item": "trip to Maui", "figure": 6000},
                       {"player": "Ann", "state": "won", "item": "Maui Jim gift tag", "figure": 1000}]
    _, b, _ = G.banked([(prize, {"prose": ""})], 30, False, "")
    check(b["prizes"] == 6000 and b["total"] == 6300,
          "a won prize adds its worth; a gift tag does not (its value is already cash)")
    prize["prizes"].append({"player": "Ann", "state": "won", "item": "a car", "figure": None})
    _, b, _ = G.banked([(prize, {"prose": ""})], 30, False, "")
    check(b["cash"] == 300 and b["total"] is None and b["prizes_unknown"] == 1,
          "a prize with no worth leaves the cash known and the total unknown")


def half(player, state="won", item="1/2 CAR", figure=None):
    return {"player": player, "state": state, "item": item, "figure": figure}


def car_round(label, prizes=(), calls=()):
    return ({"label": label, "type": "wheel"},
            {"label": label, "type": "wheel", "prizes": list(prizes), "calls": list(calls)})


def test_half_car():
    print("1/2 CAR tags")
    solve = lambda p: {"player": p, "outcome": "solve"}
    # One half kept through a round she solves: a held token, not a won prize.
    g = [car_round("R1", [half("Ann")], [solve("Ann")])]
    G.mark_held_halves(g)
    check(G._solver_prizes(g[0][1], "ann") == (0, 0), "a lone half kept through a solve is not a prize")
    # Halves in R1 and R3, solved R3: the car is won in R3, once; R1's half stays a token.
    g = [car_round("R1", [half("Ann")], [solve("Ann")]),
         car_round("R2", [], [solve("Bob")]),
         car_round("R3", [half("Ann")], [solve("Ann")])]
    G.mark_held_halves(g)
    check(G._solver_prizes(g[0][1], "ann") == (0, 0) and G._solver_prizes(g[2][1], "ann") == (0, 1),
          "the second half at a solve wins the car once, in that round")
    # A BANKRUPT between the halves loses the first: no car.
    g = [car_round("R1", [half("Ann")], [solve("Ann")]),
         car_round("R2", [], [{"player": "Ann", "outcome": "bankrupt"}, solve("Bob")]),
         car_round("R3", [half("Ann")], [solve("Ann")])]
    G.mark_held_halves(g)
    check(G._solver_prizes(g[2][1], "ann") == (0, 0), "a BANKRUPT between the halves loses the car")
    # Both halves held but someone else solves: no car that round.
    g = [car_round("R1", [half("Ann", item="1/2 CAR (both halves)")], [solve("Bob")])]
    G.mark_held_halves(g)
    check(G._solver_prizes(g[0][1], "bob") == (0, 0) and G._solver_prizes(g[0][1], "ann") == (0, 0),
          "both halves held while another player solves is no car")
    # An entry the reader priced is a prize whatever the rule says.
    g = [car_round("R1", [half("Ann", figure=14000)], [solve("Ann")])]
    G.mark_held_halves(g)
    check(G._solver_prizes(g[0][1], "ann") == (14000, 0), "a half entry the reader gave a worth stays a prize")
    # Tokens: the Wild Card and the Million Dollar Wedge are not prizes; a trip beside one is.
    e = {"prizes": [half("Ann", item="Wild Card"), half("Ann", item="MDW (Million Dollar Wedge)"),
                    half("Ann", item="Wild Card + a trip to Fiji")]}
    check(G._solver_prizes(e, "ann") == (0, 1), "Wild Card and MDW are tokens; an item naming more is not")


def test_staleness():
    print("staleness")
    with tempfile.TemporaryDirectory() as d:
        run = pathlib.Path(d)
        (run / "results").mkdir()
        (run / "results" / "x_task_1.json").write_text("{}")
        (run / "results" / "_round_status.ndjson").write_text("")
        good = dict(G._fingerprint(run), version=G.VERSION)
        path = run / G.FILENAME
        path.write_text(json.dumps({"_meta": good}) + "\n" + json.dumps({"episode_id": 1}) + "\n")
        check(len(G.load_games(run)) == 1, "a summary matching the results on disk loads")
        (run / "results" / "_round_status.ndjson").write_text("{}\n")
        try:
            G.load_games(run)
            check(False, "a changed status file must be refused")
        except RuntimeError:
            check(True, "a summary built before the status file changed is refused")
        path.write_text(json.dumps({"_meta": dict(good, version=G.VERSION - 1)}) + "\n")
        try:
            G.load_games(run, check=False)
            check(False, "an old version must be refused")
        except RuntimeError:
            check(True, "a summary from an older games.py is refused")


def test_census1():
    path = G.RUN / G.FILENAME
    if not path.exists():
        print("census1 known cases SKIPPED: %s not built here" % path)
        return
    print("census1 known cases")
    every = G.load_games()
    by = {g["episode_id"]: g for g in every if g["episode_id"] in
          (696, 814, 125816, 131328, 138502, 135406, 159, 153272, 358, 81319, 28151, 79352, 110112,
           112837, 71405, 151999, 170353, 49678, 755, 489, 68748, 76393, 111908, 86346)}
    m = by[696]["mdw"]
    check(m[0]["end"] == "kept" and m[0]["first_spin"] and by[696]["winner"] == m[0]["holder"],
          "ep696: 'pick up that MDW right away', kept, and the Van Nests won")
    check(by[814]["mdw"][0]["end"] == "lost: did not solve",
          "ep814: Dianne 'collects the MDW ... then loses the round'")
    check(by[125816]["mdw"][0]["end"] == "lost: bankrupt",
          "ep125816: Ricky 'also loses MDW and WC' to a Round 4 BANKRUPT")
    check(len(by[131328]["mdw"]) == 3, "ep131328 (XL week): three pickups recorded")
    r = [x for x in by[138502]["rounds"] if x["label"] == "SPEED-UP"][0]
    check(r["banked"][r["solver"]]["cash"] == 200,
          "ep138502: Mike 'called only vowels, so the $200 house minimum applied'")
    g = by[135406]
    check(g["players"] == ["K & D", "K & L", "K & M"] and g["totals"]["K & M"]["cash"] == 3000,
          "ep135406 (team week): Mark's $3K toss-up banks to his team, K & M")
    check(len(by[159]["players"]) == 3 and "Mary" not in by[159]["players"],
          "ep159 (team week): a partner's name folds into her team, three contestants")
    lt = [e for e in by[153272]["final_standings"] if e["source"] == "gt"]
    check(len(lt) == 1 and lt[0]["player"] == "L & T" and lt[0]["cash"] == 10000,
          "ep153272: the unreadable 'S10K' entry is GT $29,200 - $11,500 - $7,700")
    oth = [e for e in by[358]["final_standings"] if e["source"] == "others"]
    check(sorted(e["cash"] for e in oth) == [1000, 1000], "ep358: 'Others: $1K each'")
    check(by[81319]["totals"]["Vicki"]["cash"] == 3350,
          "ep81319: Vicki's $350 solve + the S16 $3,000 Puzzler, though the round is gapped")
    j = [r for r in by[28151]["rounds"] if r["label"].startswith("PP")][0]["banked"]["Joseph"]
    check(j["cash"] == 3450 and j["cash_from_calls"] == 2650,
          "ep28151: 'two R's to double up' was rule-priced; the standings put the round at $3,450")
    check(by[79352]["totals"]["Gonzalezes"]["cash"] == 5300,
          "ep79352 (team week): a solve written under partner Merry Jo banks to the Gonzalezes")
    check(by[110112]["totals"]["C & J"]["cash"] == 11350,
          "ep110112 (team week): Charlotte's $3,000 Puzzler banks to C & J")
    check(by[112837]["totals"]["C & K"]["cash"] == 3800,
          "ep112837 (team week): Kevin's Puzzler, marked was_solver, banks to C & K")
    check(not [g["episode_id"] for g in every if any(p not in g["players"] for p in g["totals"])],
          "no game has a total for anyone outside its roster of three")
    check(by[71405]["unassigned_money"] and "christine" not in by[71405]["totals"],
          "ep71405: money under a name the roster cannot place is set aside, not a 4th player")
    tt = lambda ep: next(r for r in by[ep]["rounds"] if "triple" in r["label"].lower())["banked"]
    check(tt(151999)["G&T"]["cash"] == 4000,
          "ep151999 (team week): 'Grace & Tony' and 'Tony' each win a Triple Toss-Up puzzle: $4,000")
    check(tt(170353)["Chamberses"]["cash"] == 10000,
          "ep170353 (team week): Matt, Matt, Wally sweep for the Chamberses: $6,000 + $4,000 bonus")
    d = next(r for r in by[49678]["rounds"] if r["label"] == "Round 4")["banked"]["Diane"]
    check(d["cash"] == 1100 and d["cash_from_calls"] == 600,
          "ep49678: calls price Round 4 at $600; the printed $1,100 and the standings agree")
    j = next(r for r in by[755]["rounds"] if r["label"] == "Jackpot Round")["banked"]["Alex"]
    check(j["cash"] == 1000 and j["cash_source"] == G.SOLVED_FROM_FINAL and by[755]["totals"]["Alex"]["complete"],
          "ep755: Alex's one gapped round is solved from the final $5,000, and his total is complete")
    j = next(r for r in by[489]["rounds"] if r["label"] == "Jackpot Round")["banked"]["Amanda"]
    check(j["cash"] == 6700 and by[489]["totals"]["Amanda"]["cash"] == 24000,
          "ep489: Amanda's unlined Jackpot Round is bridged to the line after Casey's Mystery Round")
    f = {e["contestant"]: e["cash"] for e in by[68748]["final_standings"]}
    check(f == {"Parkers": 2000, "D & M": 17300, "Bechtolds": 5000},
          "ep68748: 'Parkers: DESERVING $2K GOOSEEGG' reads, so 'Thompsons' is D & M by elimination")
    f = {e["contestant"]: e["cash"] for e in by[76393]["final_standings"]}
    check(f == {"Spenser": 23266, "Sam": 1000, "Cheryl": 1000}, "ep76393: 'Sam & Cheryl: $1K each'")
    f = {e["contestant"]: e["cash"] for e in by[111908]["final_standings"]}
    check(f.get("Tom") == 0, "ep111908 (S17): 'Tom: PARTING GIFTS' is a $0 finish before S20")
    f = {e["contestant"]: e["cash"] for e in by[86346]["final_standings"]}
    check(f == {"Darrell": 20827, "Barry": 0, "Gail": 0},
          "ep86346 (S15): 'Others: DOUBLE PARTING GIFTS' is $0 for both unnamed players")


def test_name_collisions():
    print("two contestants on one first-name key")
    a = G.collision_aliases(["A & J", "J & A", "D & J", "J&A"])
    check(set(a) == {"aj", "ja"}, "A & J and J & A get aliases; J&A is J & A written closed up")
    a = G.collision_aliases(["Jennifer A", "Jennifer H", "Jennifer", "Robert"])
    check(set(a) == {"jennifera", "jenniferh"}, "a bare 'Jennifer' beside both is left ambiguous")
    check(G.collision_aliases(["Sarah", "Tom", "Ann"]) == {}, "no collision, no aliases")
    path = G.RUN / G.FILENAME
    if path.exists():
        g = next(x for x in G.load_games() if x["episode_id"] == 64575)
        fin = {e["contestant"]: e["cash"] for e in g["final_standings"]}
        tot = {p: t["cash"] + t["prizes"] for p, t in g["totals"].items()}
        check(fin == tot and len(g["final_standings"]) == 3,
              "ep64575: A & J and J & A bank apart and all three match the final line")


def test_solved_round_is_not_a_fragment():
    print("a solved wheel round is never the first half of the Speed-Up")
    V = G.V
    wheel, su = {"type": "wheel", "known_answers": []}, {"type": "speed_up"}
    check(V.torn_continuation(wheel, su), "no answer and no reader record: still a fragment")
    check(not V.torn_continuation(wheel, su, {"calls": [{"player": "Yaz", "outcome": "solve"}]}),
          "a wheel round with a solve is its own puzzle")
    path = G.RUN / G.FILENAME
    if path.exists():
        g = next(x for x in G.load_games() if x["episode_id"] == 37279)
        su_r = next(r for r in g["rounds"] if r["type"] == "speed_up")
        check(su_r["banked"]["John"]["cash"] == 3000,
              "ep37279: John's Speed-Up is 'three more grand', not his Round 4 calls too")


def test_recap_drops_tossup():
    path = G.RUN / G.FILENAME
    if not path.exists():
        print("recap self-contradiction cases SKIPPED: %s not built here" % path)
        return
    print("recap drops a toss-up from its final line")
    sys.path.insert(0, str(pathlib.Path(G.__file__).resolve().parent / "reports"))
    from reports import games as R
    cases = {997: "Marily", 37182: "Ann Renay", 924: "Stempniewskis", 537: "Mike"}
    by = {g["episode_id"]: g for g in G.load_games() if g["episode_id"] in cases}
    lines = R.round_lines(set(cases))

    def judge(eid):
        g = by[eid]
        raw = {x.get("label"): x for x in json.loads((G.RUN / "results" / g["file"]).read_text())["rounds"]}
        return R.self_contradiction(g, cases[eid], raw, lines.get(eid, {}))
    check(judge(997), "ep997: 'bringing her up to $10,450', then FINAL SCORES $7,450 (a round's line)")
    check(judge(37182), "ep37182: 'up to $8,450' after the $3K toss-up, FINAL SCORES $5,450")
    check(judge(924), "ep924: the final line drops the $3K toss-up while the Tanoues are printed at the floor")
    check(judge(537), "ep537: 'jump to $12,100', final $9,100 -- toss-up money is safe from Bankrupt")


def test_prize_wedges():
    """A pickup counts only with a prize the reader recorded for its holder in that round, and
    is kept only when that prize was won (the user, 2026-10-21)."""
    def rnd(wedge, prizes, banked=None):
        calls = [{"seq": 0, "player": "Ann", "player_as_written": "Ann", "outcome": "hit",
                  "wedge": wedge, "phase": "wheel"},
                 {"seq": 1, "player": "Ann", "player_as_written": "Ann", "outcome": "solve",
                  "wedge": None, "phase": "wheel"}]
        return ({"type": "wheel", "index": 0, "wheel_round": 1, "label": "Round 1", "calls": calls,
                 "ordering": "exact", "banked": banked or {}}, {"prizes": prizes})
    trip = {"player": "Ann", "item": "Greece trip", "state": "won", "figure": "$8,000"}
    r, er = rnd("GREECE", [trip])
    got = G.prize_wedge_pickups([r], [er])
    check(len(got) == 1 and got[0]["end"] == "kept" and got[0]["worth"] == 8000,
          "a won trip on its wedge: kept, worth the reader's figure")
    r, er = rnd("GREECE", [dict(trip, state="missed")])
    got = G.prize_wedge_pickups([r], [er])[0]
    check(got["end"] != "kept" and got["worth"] == 8000,
          "solved, but the reader recorded the prize as missed: NOT kept, still worth its figure")
    r, er = rnd("LAURA GELLER", [{"player": "Ann", "item": "Laura Geller gift tag", "state": "won"}])
    check(G.prize_wedge_pickups([r], [er]) == [], "a gift tag is not a prize-wedge pickup")
    r, er = rnd("YEAR OF FUN", [])
    check(G.prize_wedge_pickups([r], [er]) == [], "no prize recorded: not a prize-wedge pickup")
    r, er = rnd("GREECE", [dict(trip, figure=None)], {"Ann": {"prizes": 7500, "prizes_unknown": 0}})
    check(G.prize_wedge_pickups([r], [er])[0]["worth"] == 7500,
          "no figure, the only won prize: worth is the round's banked prize total")
    r, er = rnd("GREECE", [dict(trip, figure=None), {"player": "Ann", "item": "Spa trip", "state": "won"}],
                {"Ann": {"prizes": 12000, "prizes_unknown": 0}})
    check(G.prize_wedge_pickups([r], [er])[0]["worth"] is None,
          "two prizes won and no figure for the wedge's: no worth")


def test_express():
    """Boarded or declined comes from the reader's `spun` marks, then their note (the user,
    2026-10-21)."""
    def rnd(raw_calls):
        calls = [{"seq": i, "player": c["player"], "letter": c.get("letter"), "outcome": c["outcome"],
                  "wedge": c.get("wedge"), "count": c.get("count"), "letters_filled": 4,
                  "total_letters": 20} for i, c in enumerate(raw_calls)]
        return [{"type": "wheel", "index": 0, "label": "PP/Express Round", "calls": calls}], \
            [{"calls": raw_calls}]
    land = {"player": "Ann", "letter": "N", "outcome": "hit", "wedge": "EXPRESS", "count": 2}
    got = G.express_pickups(*rnd([land, {"player": "Ann", "letter": "T", "outcome": "hit", "spun": False},
                                  {"player": "Ann", "outcome": "solve"}]))[0]
    check(got["choice"] == "boarded" and got["ride"] == "solved" and got["filled"] == 6,
          "a run marked spun: false, then a solve: boarded and solved; 6 of 20 showing")
    got = G.express_pickups(*rnd([land, {"player": "Ann", "letter": "D", "outcome": "miss", "spun": False},
                                  {"player": "Ann", "outcome": "bankrupt"}]))[0]
    check(got["choice"] == "boarded" and got["ride"] == "crashed", "a miss aboard, then BANKRUPT: crashed")
    got = G.express_pickups(*rnd([dict(land, note="Will they hop aboard...NO"),
                                  {"player": "Ann", "letter": "G", "outcome": "hit"}]))[0]
    check(got["choice"] == "declined", "'hop aboard...NO' is a decline, though it says aboard")
    got = G.express_pickups(*rnd([dict(land, note="but doesn't hop aboard"), {"player": "Ann", "outcome": "solve"}]))[0]
    check(got["choice"] == "declined", "'doesn't hop aboard' is a decline")


def main():
    test_mdw()
    test_floor()
    test_half_car()
    test_staleness()
    test_census1()
    test_recap_drops_tossup()
    test_name_collisions()
    test_solved_round_is_not_a_fragment()
    test_prize_wedges()
    test_express()
    print("\n%d checks passed" % len(OK))


if __name__ == "__main__":
    main()
