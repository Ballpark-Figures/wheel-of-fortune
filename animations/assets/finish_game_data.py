"""Scene 08's numbers: when to stop spinning and solve, once you know the answer.

Two models, each from its notebook, nothing new computed here:

  simple   -- early_rounds.ipynb's first cell ("When to stop spinning and solve"), copied
              verbatim: on the S44 Round 1 wheel in thirds, p_lose = 11/72 (8 Bankrupt thirds,
              3 Lose a Turn), AVG_VALUE = 3 x $14,850 / 61 = $730.33 a letter on a paying spin,
              and the no-minimum cutoff M* = (61/72) x k x AVG_VALUE / (11/72) = $4,050 x k
              (08k-s). With MDW_TAKEN (08u, "No Million"): p_lose = 9/72, AVG_VALUE = $730.95,
              $5,116.67 x k. The house minimum's lower cutoff for one copy is left out, as the
              script's single cutoff per row leaves it out.
  win      -- regular.ipynb's "Rounds 1 and 2: once you know the answer, solve now or spin once
              more?" (math/spin_or_solve.py) at the notebook's settings: Round 1, no prize, the
              MDW not taken, games from SOS_START, USABLE and non-theme-week. The cutoff for k =
              1, 2, 3 copies is `spin_or_solve.threshold`, the sum of your round money and the
              next player's where spinning stops being more often better (08t, "Win % Model").
              Checked against the notebook's saved output.

Run it to refresh the committed cache (needs math/'s local data, about a minute):
    .venv/bin/python animations/assets/finish_game_data.py
"""
import json
import pathlib
import sys
from fractions import Fraction

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "finish_game_cache.json"

COPIES = (1, 2, 3)              # the table's rows (08q-s)
# regular.ipynb's settings (cells 16 and 20)
SOS_START = "2016-10-28"
USABLE_ONLY = True
THEME_FILTER = True
# the notebook's saved output for Round 1, no prize: what `win` must reproduce
NOTEBOOK_WIN = {1: 3836, 2: 8228, 3: 12072}


def simple(mdw_taken):
    """early_rounds.ipynb's first cell, at MDW_TAKEN = `mdw_taken`: p_lose, AVG_VALUE and the
    no-minimum cutoff for each of COPIES."""
    from build_wheel_layouts import S44_ROUND1
    CASH = [v for v in S44_ROUND1 if isinstance(v, int)]
    if mdw_taken:
        AVG_VALUE = 3 * (sum(CASH) + 500) / (3 * len(CASH) + 3)
        BANKRUPT_THIRDS = 6
    else:
        AVG_VALUE = 3 * sum(CASH) / (3 * len(CASH) + 1)
        BANKRUPT_THIRDS = 8
    LOSE_A_TURN_THIRDS = 3
    TOTAL_THIRDS = 72
    assert 3 * len(CASH) + (3 if mdw_taken else 1) == TOTAL_THIRDS - BANKRUPT_THIRDS - LOSE_A_TURN_THIRDS
    p_lose = Fraction(BANKRUPT_THIRDS + LOSE_A_TURN_THIRDS, TOTAL_THIRDS)
    p_win = 1 - p_lose
    return {"lose_thirds": BANKRUPT_THIRDS + LOSE_A_TURN_THIRDS, "total_thirds": TOTAL_THIRDS,
            "p_lose": float(p_lose), "avg_value": AVG_VALUE,
            "cutoffs": {k: float(p_win * k * AVG_VALUE / p_lose) for k in COPIES}}


def win(prize=0):
    """regular.ipynb's spin-or-solve cell for Round 1, the MDW not taken, a `prize` on the
    wheel (its SOS_PRIZES: 0, none, for 08; 9000 for 09i): the cutoff for each of COPIES,
    and how many cases each rests on."""
    import pandas as pd
    import mystery_decision as md
    import spin_or_solve as sos
    from games import load_games
    from load import load_regular_calls
    from reports.games import usable_ids

    calls = load_regular_calls()
    all_games = [g for g in load_games() if g['label'] == 'broadcast']
    usable = usable_ids(all_games) if USABLE_ONLY else None
    sos_games = [g for g in all_games if g['air_date'] is not None and pd.Timestamp(g['air_date']) >= pd.Timestamp(SOS_START)
                 and (not USABLE_ONLY or g['episode_id'] in usable) and not (THEME_FILTER and g['theme']['weird_rules'])]
    sos_calls = calls[calls['air_date'] >= pd.Timestamp(SOS_START)]
    rnd, mdw_taken = 1, False
    pairs = [(g, sos.round_index(g, rnd), None) for g in sos_games if sos.round_index(g, rnd) is not None]
    fit, _ = md.after_round_fit(pairs)
    rows, _ = sos.cases(sos_calls, sos_games, rnd)
    d = sos.decide(rows, fit, rnd, prize, mdw_taken)
    out = {}
    for k, x in d.groupby(d['k'].clip(upper=4)):
        if k in COPIES:
            out[int(k)] = {"cutoff": sos.threshold(x)['threshold $'], "cases": len(x)}
    return out


def build():
    sys.path.insert(0, str(MATH))
    s, s_mdw, w = simple(False), simple(True), win()
    for k, v in NOTEBOOK_WIN.items():
        assert round(w[k]["cutoff"]) == v, f"win-% cutoff for {k}: {w[k]['cutoff']:.0f}, notebook {v}"
    assert s["lose_thirds"] == 11 and round(s["avg_value"], 2) == 730.33   # the notebook's text
    assert round(s_mdw["avg_value"], 2) == 730.95 and round(s_mdw["cutoffs"][1]) == 5117
    out = {"simple": s, "simple_mdw_taken": s_mdw, "win": w}
    CACHE.write_text(json.dumps(out, indent=1) + "\n")
    return out


def load():
    d = json.loads(CACHE.read_text())
    for key in ("simple", "simple_mdw_taken"):
        d[key]["cutoffs"] = {int(k): v for k, v in d[key]["cutoffs"].items()}
    d["win"] = {int(k): v for k, v in d["win"].items()}
    return d


if __name__ == "__main__":
    d = build()
    for key, name in (("simple", "simple, MDW in"), ("simple_mdw_taken", "simple, MDW taken")):
        m = d[key]
        print(f"{name}: p_lose = {m['lose_thirds']}/{m['total_thirds']} = {m['p_lose']:.4f}; "
              f"AVG_VALUE = ${m['avg_value']:,.2f}; cutoffs "
              + ", ".join(f"{k}: ${v:,.2f}" for k, v in m["cutoffs"].items())
              + "  (early_rounds.ipynb, first cell)")
    print("win-% model, Round 1, no prize: " + ", ".join(
        f"{k}: ${v['cutoff']:,.0f} ({v['cases']} cases)" for k, v in d["win"].items())
        + "  (regular.ipynb, spin or solve; matches its saved output)")
