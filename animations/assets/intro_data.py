"""Scene 01's numbers: the Speed-Up of September 20, 2018 (S36, episode 37283).

Every value comes from the pipeline, written to the committed intro_cache.json so the
render never reads math/:
  category, answer, the calls  -- the game summary, games.load_games() (math/games.py):
                                  the episode's Speed-Up round
  each call's ROUND MONEY       -- that player's running sum of `value_applied` over the
                                  round's calls (the method the user approved 2026-11-04)
  pre-round scores              -- each player's `banked` totals summed over the rounds
                                  BEFORE the Speed-Up (same approval); checked below to
                                  add up to the game's final totals with the Speed-Up
  final scores                  -- the summary's `totals`
  seats (red / yellow / blue)   -- the recap's own HTML: each name is coloured by seat
                                  (#ff0000 / #ffcc00 / #0000ff); the most common colour
                                  on each name decides
  the wheel                     -- math/data/shared/wheel_layouts/spaces.csv, S36 Round 4
                                  (the Speed-Up's wheel)
  the W yellow did not call      -- MISSED_LETTER (the script's "just guessing a W"): its
                                  count in the answer, times the Speed-Up rate, added to
                                  yellow's final score (the user asked for the total to
                                  count up by the W's money, 2026-11-04)
  the landing space             -- the user's choice (2026-11-04): the yellow $700,
                                  position 7; the recap does not say which $700. It is
                                  checked to be worth the Speed-Up rate less $1,000.

Run it to refresh the cache (needs math/'s local data):
    .venv/bin/python animations/assets/intro_data.py
"""
import collections
import csv
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "intro_cache.json"
PAGES = MATH / "data" / "local" / "andynwof" / "pages"
SPACES = MATH / "data" / "shared" / "wheel_layouts" / "spaces.csv"

AIR_DATE = "2018-09-20"
WHEEL_ROUND = 4
LANDING = 7                 # the user's choice of $700
SEAT_COLORS = {"#ff0000": "red", "#ffcc00": "yellow", "#0000ff": "blue"}
SPEED_UP_BONUS = 1000       # a Speed-Up consonant pays the landed value plus $1,000
MISSED_LETTER = "W"         # the consonant the script says yellow could have called


def _seats(url, players):
    """{player: seat} from the colour the recap's HTML gives each name."""
    for page in sorted(PAGES.glob("*.json")):
        posts = json.load(open(page))
        posts = posts if isinstance(posts, list) else posts.get("posts", [])
        for p in posts:
            if p.get("URL", p.get("link")) == url:
                votes = collections.defaultdict(collections.Counter)
                for col, name in re.findall(r'color:\s*(#[0-9a-fA-F]{6})[^>]*>\s*([^<]+?)\s*<',
                                            p["content"]):
                    if name in players and col.lower() in SEAT_COLORS:
                        votes[name][SEAT_COLORS[col.lower()]] += 1
                seats = {n: votes[n].most_common(1)[0][0] for n in players if votes[n]}
                if sorted(seats.values()) != ["blue", "red", "yellow"]:
                    raise SystemExit(f"seats not settled by the recap's colours: {dict(votes)}")
                return seats
    raise SystemExit(f"no recap page for {url}")


def build():
    sys.path.insert(0, str(MATH))
    import games
    game = [g for g in games.load_games() if g.get("air_date") == AIR_DATE]
    assert len(game) == 1, len(game)
    game = game[0]
    k = [r["index"] for r in game["rounds"] if r["type"] == "speed_up"]
    assert len(k) == 1, k
    su = game["rounds"][k[0]]
    seat = _seats(game["url"], game["players"])

    money = collections.Counter()
    calls = []
    for c in su["calls"]:
        if c["outcome"] != "hit":
            continue
        money[c["player"]] += c["value_applied"]
        calls.append({"letter": c["letter"], "seat": seat[c["player"]], "count": c["count"],
                      "round_money": money[c["player"]]})
    pre = collections.Counter()
    for r in game["rounds"][:k[0]]:
        for p, b in (r.get("banked") or {}).items():
            pre[p] += b["total"]
    final = {p: game["totals"][p]["total"] for p in game["players"]}
    for p in game["players"]:
        banked = (su["banked"].get(p) or {}).get("total", 0)
        assert pre[p] + banked == final[p], (p, pre[p], banked, final[p])

    spaces = [(r["value"], r["kind"], r["color"]) for r in csv.DictReader(open(SPACES))
              if int(r["season"]) == game["season"] and int(r["round"]) == WHEEL_ROUND]
    assert len(spaces) == 24
    assert int(spaces[LANDING][0]) + SPEED_UP_BONUS == su["speed_up_rate"]

    return {
        "source": f"games.load_games(), episode {game['episode_id']}; {SPACES.relative_to(HERE.parent.parent)}",
        "episode_id": game["episode_id"], "air_date": AIR_DATE, "season": game["season"],
        "url": game["url"], "category": su["category"], "answer": su["answer"],
        "names": {s: p for p, s in seat.items()},
        "solver": seat[su["solver"]], "rate": su["speed_up_rate"], "calls": calls,
        "pre_round": {seat[p]: pre[p] for p in game["players"]},
        "final": {seat[p]: final[p] for p in game["players"]},
        "wheel": {"season": game["season"], "round": WHEEL_ROUND, "spaces": spaces},
        "landing": LANDING,
        "missed": _missed(su["answer"], su["speed_up_rate"], final[su["solver"]], calls),
    }


def _missed(answer, rate, solver_final, calls):
    """MISSED_LETTER: how many times it is in the answer, what it would have paid, and the
    solver's total with that money too. It must be a consonant nobody called."""
    assert MISSED_LETTER not in "AEIOU"
    assert MISSED_LETTER not in {c["letter"] for c in calls}
    n = answer.count(MISSED_LETTER)
    return {"letter": MISSED_LETTER, "count": n, "money": n * rate,
            "total": solver_final + n * rate}


def load():
    return json.load(open(CACHE))


if __name__ == "__main__":
    data = build()
    CACHE.write_text(json.dumps(data, indent=1) + "\n")
    print(f"-> {CACHE.name}  ({data['source']})")
    print(f"  {data['category']}: {data['answer']}, rate ${data['rate']:,}, seats {data['names']}")
    for c in data["calls"]:
        print(f"  {c['letter']} x{c['count']}  {c['seat']:<6} round money ${c['round_money']:,}")
    print(f"  pre-round {data['pre_round']}  final {data['final']}")
    print(f"  lands on space {data['landing']}: {data['wheel']['spaces'][data['landing']]}")
    m = data["missed"]
    print(f"  missed {m['letter']} x{m['count']} = ${m['money']:,}; yellow would have had "
          f"${m['total']:,}")
