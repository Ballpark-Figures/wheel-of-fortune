"""Scene 11's numbers: win % for things that happen in a game, and two example games.

Nothing new is computed here:

  table     -- math/win_events.py, prize_round.ipynb's table, at the notebook's settings (S39 on,
               USABLE, the theme filter): for each of the scene's rows, "% who did it won the
               game" (Win %) and "% win if given to each player" (Adjusted Win %). Default's
               33.3% is the script's. Checked against the notebook's saved output.
  examples  -- the two games of 11e-g, by the script's rule:
               1. the most recent sample game with a $1K toss-up;
               2. the most recent one whose $1K toss-up, given to each player in turn, makes the
                  most different players the winner (2: no sample game makes all three).
               For each: every player's money by the scene's columns (TU1 .. R4) and total, the
               order the $1K visits the players, and who wins each time (win_events'
               `moved_totals` and `share`). The R4 column is Round 4 or, when the final spin
               came during Round 4, its Speed-Up; both examples have exactly one of them, and the
               columns add up to each total (asserted).
  seats     -- which player sat red, yellow and blue: the colour the recap prints each name in
               (the raw post, data/local/andynwof/pages). The game summary's roster is sorted by
               name, so it cannot say.

Run it to refresh the committed cache (needs math/'s local data, about a minute):
    .venv/bin/python animations/assets/win_prob_data.py
"""
import glob
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "win_prob_cache.json"

# prize_round.ipynb's settings (its first cell)
SEASONS = (39, None)
USABLE_ONLY = True
THEME_FILTER = True

# the scene's rows: (row label, win_events row), in the table's order; None = the script's 33.3%
ROWS = [
    ("Default", None),
    ("$1000 Toss-Up", "Won the $1K toss-up"),
    ("$2000 Toss-Up", "Won the $2K toss-up"),
    ("Round 1 Win", "Won Round 1"),
    ("Round 2 Win", "Won Round 2"),
    ("Prize Wedge Pickup", "Picked up a prize wedge"),
    ("Prize Wedge Win", "Kept a prize wedge"),
    ("Round 3 Win", "Won the Prize Puzzle round"),
    ("Triple Toss-Up", "Won a Triple Toss-Up puzzle"),
    ("TTU Sweep", "Swept the Triple Toss-Up"),
    ("Round 4 Win", "Won Round 4"),
    ("Round 4 Win (Final Spin)", "Won the Speed-Up"),
]
DEFAULT_PCT = 33.3                     # the script's
# the notebook's saved output (2026-11-09): what the table must reproduce, (Win %, Adjusted)
NOTEBOOK = {
    "Won the $1K toss-up": (43.3, 34.8), "Won the $2K toss-up": (47.6, 36.8),
    "Won Round 1": (48.8, 42.7), "Won Round 2": (49.0, 43.1),
    "Won the Prize Puzzle round": (77.5, 73.9), "Won a Triple Toss-Up puzzle": (43.0, 36.9),
    "Swept the Triple Toss-Up": (63.3, 54.4), "Won Round 4": (41.9, 38.5),
    "Won the Speed-Up": (51.3, 44.9), "Picked up a prize wedge": (50.5, 40.7),
    "Kept a prize wedge": (68.2, 52.5),
}
COLUMNS = ["TU1", "TU2", "R1", "R2", "R3", "TTU", "R4"]
SEATS = ("red", "yellow", "blue")
TOSSUP_1K = "Won the $1K toss-up"


def _column(g, i, r):
    """The scene's column for round `i` of game `g`, or None for one it does not show."""
    from win_events import PRIZE_ROUND, STAKE
    if r["type"] == "toss_up":
        if r.get("puzzles"):
            return "TTU"
        m = STAKE.search(r["label"])
        stake = (m.group(1) or m.group(2)) if m else None
        return {"1": "TU1", "2": "TU2"}.get(stake)
    if r["type"] == "wheel":
        if PRIZE_ROUND.search(r["label"]):
            return "R3"
        return {1: "R1", 2: "R2", 4: "R4"}.get(r["wheel_round"])
    if r["type"] == "speed_up":
        return "R4"
    return None


def _seats(episode_id, players):
    """{seat: player} from the colour the recap prints each name in."""
    hues = {"ff0000": "red", "ffcc00": "yellow", "ff9900": "yellow", "0000ff": "blue"}
    for f in sorted(glob.glob(str(MATH / "data/local/andynwof/pages/*.json"))):
        d = json.load(open(f))
        for p in (d if isinstance(d, list) else d.get("posts", [])):
            if isinstance(p, dict) and p.get("ID") == episode_id:
                seat = {}
                for name in players:
                    m = re.findall(r"color:\s*#([0-9a-fA-F]{6})[^>]*>\s*(?:<[^>]+>\s*)*"
                                   + re.escape(name), p["content"])
                    seen = {hues.get(h.lower()) for h in m}
                    assert len(seen) == 1 and None not in seen, f"ep{episode_id} {name}: {m[:5]}"
                    seat[seen.pop()] = name
                assert sorted(seat) == sorted(SEATS), f"ep{episode_id}: {seat}"
                return seat
    raise LookupError(f"ep{episode_id} not in the raw pages")


def _example(g, row=TOSSUP_1K, column="TU1"):
    """One example game: money by seat and column, totals, and the visits of event `row`'s
    money (the $1K toss-up by default; the bonus video's cards pass Round 1, column R1)."""
    from win_events import totals, events, moved_totals, share
    tot = totals(g)
    seat_of = {v: k for k, v in _seats(g["episode_id"], g["players"]).items()}
    money = {s: {c: 0 for c in COLUMNS} for s in SEATS}
    used = set()
    for i, r in enumerate(g["rounds"]):
        col = _column(g, i, r)
        if col is None:
            assert r["type"] == "bonus" or not r["banked"], f"ep{g['episode_id']}: {r['label']} unshown"
            continue
        assert col not in used, f"ep{g['episode_id']}: two rounds in {col}"
        used.add(col)
        for p, b in (r["banked"] or {}).items():
            money[seat_of[p]][col] += (b["cash"] or 0) + (b["prizes"] or 0)
    for p, s in seat_of.items():
        assert sum(money[s].values()) == tot[p], f"ep{g['episode_id']} {p}: columns do not add up"
    (who, amount), = [(w, m) for r_, w, m in events(g) if r_ == row]
    assert money[seat_of[who]][column] == amount
    # the $1K's visits: its holder first, then the other two in seat order after the holder
    k = SEATS.index(seat_of[who])
    order = [SEATS[(k + j) % 3] for j in range(3)]
    visits = []
    for s in order:
        p = {v: q for q, v in seat_of.items()}[s]
        moved = moved_totals(tot, who, p, amount)
        winner = [q for q in g["players"] if share(moved, q) == 1]
        assert len(winner) == 1, f"ep{g['episode_id']}: a tie with the $1K on {p}"
        visits.append({"holder": s, "totals": {seat_of[q]: v for q, v in moved.items()},
                       "winner": seat_of[winner[0]]})
    return {"episode_id": g["episode_id"], "air_date": g["air_date"], "season": g["season"],
            "players": {s: p for p, s in seat_of.items()}, "money": money, "amount": amount,
            "visits": visits}


def _winners_with_1k(g, row=TOSSUP_1K):
    """How many different players win when the $1K toss-up (or event `row`'s money) goes to
    each in turn."""
    from win_events import totals, events, moved_totals, share
    tot = totals(g)
    if any(v is None for v in tot.values()):
        return 0
    (who, amount), = [(w, m) for r_, w, m in events(g) if r_ == row]
    return sum(share(moved_totals(tot, who, p, amount), p) == 1 for p in g["players"])


def build():
    sys.path.insert(0, str(MATH))
    from games import load_games
    from win_events import select_games, tally, events
    all_games = [g for g in load_games() if g["label"] == "broadcast"]
    kept, _, _ = select_games(all_games, SEASONS, USABLE_ONLY, THEME_FILTER)
    rows, _, _, _ = tally(kept)
    table = []
    for label, key in ROWS:
        if key is None:
            table.append({"row": label, "win": DEFAULT_PCT, "adjusted": DEFAULT_PCT, "source": "the script"})
            continue
        x = rows[key]
        win = round(100 * x["won"] / x["n"], 1)
        adj = round(100 * x["cf_won"] / x["cf_n"], 1)
        assert (win, adj) == NOTEBOOK[key], f"{key}: {(win, adj)}, notebook {NOTEBOOK[key]}"
        table.append({"row": label, "win": win, "adjusted": adj, "source": key, "times": x["n"]})
    with_1k = sorted((g for g in kept if any(row == TOSSUP_1K for row, _, _ in events(g))),
                     key=lambda g: (g["air_date"] or "", g["episode_id"]))
    first = with_1k[-1]
    most = max(_winners_with_1k(g) for g in with_1k)
    second = [g for g in with_1k if _winners_with_1k(g) == most][-1]
    out = {"table": table, "examples": [_example(first), _example(second)],
           "second_rule": {"most_winners": most, "games_with_1k": len(with_1k)}}
    CACHE.write_text(json.dumps(out, indent=1) + "\n")
    return out


def load():
    return json.loads(CACHE.read_text())


if __name__ == "__main__":
    d = build()
    for r in d["table"]:
        print(f"{r['row']:<26} Win {r['win']:>5}%  Adjusted {r['adjusted']:>5}%  ({r['source']})")
    print(f"example 2's rule: {d['second_rule']['most_winners']} different winners is the most any of "
          f"the {d['second_rule']['games_with_1k']} games with a $1K toss-up allows")
    for e in d["examples"]:
        print(f"ep{e['episode_id']} {e['air_date']} S{e['season']}: "
              + ", ".join(f"{s} {e['players'][s]}" for s in SEATS))
        for s in SEATS:
            print(f"  {s:<6} " + " ".join(f"{c}:{v:>6,}" for c, v in e["money"][s].items())
                  + f"  total {sum(e['money'][s].values()):,}")
        for v in e["visits"]:
            print(f"  $1K on {v['holder']}: " + ", ".join(f"{s} {v['totals'][s]:,}" for s in SEATS)
                  + f"  -> {v['winner']} wins")
