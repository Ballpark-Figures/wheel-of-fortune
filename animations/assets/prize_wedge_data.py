"""Scene 09's numbers: the prize wedge.

Each value from its notebook or module, nothing new computed here:

  prizes  -- prizes.ipynb's first cell, the PRIZE WEDGE prizes (09d, "Prize Values"; the user,
             2026-11-09, over all main-game prizes): every priced prize won in a round whose
             name does not say Prize Puzzle / PP, in games aired since SINCE, in the
             notebook's BIN-wide bands (cell 3's). SINCE is the date the notebook's saved
             output was run from (today minus YEARS = 5 on 2026-10-31), pinned so the chart
             does not move with the date it is rendered; the build checks it reproduces that
             output (197 priced, mean $8,876, median $8,305).
  letters -- the model's calls on PUZZLE (09e-h): its first consonant, then the likeliest VOWEL
             each time (the user, 2026-11-09), three of them, by the pattern rates 05 and 07
             call letters with (next_letter.PatternRates over first_guess.puzzle_answers, with
             hangman's fallback: vowel_strategy_data's `--try` set-up, its `_steps`). Each
             step's `fallback` lists the words whose rates came from hangman's list.
  win     -- regular.ipynb's spin-or-solve thresholds for Round 1 with a $9,000 prize on the
             wheel (SOS_PRIZES), the MDW not taken, the Win % model (09i; the user picked
             Round 1): finish_game_data.win(prize=9000), checked against the notebook's saved
             output ($6,400 / $10,032 / $13,025).

Run it to refresh the committed cache (needs math/'s local data, about two minutes):
    .venv/bin/python animations/assets/prize_wedge_data.py
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "prize_wedge_cache.json"

PUZZLE = "BALLPARK AND SIGNIFICANT FIGURES"   # the script's
CATEGORY = "SAME NAME"                         # the script's
VOWELS_CALLED = 3                              # "the first three vowels" (09f)
SINCE = "2021-10-31"                           # the notebook's saved run: 5 years before 2026-10-31
BIN = 500                                      # the notebook's band width, $
PRIZE = 9000                                   # regular.ipynb's SOS_PRIZES
NOTEBOOK_PRIZES = {"n": 197, "mean": 8876, "median": 8305}
NOTEBOOK_WIN = {1: 6400, 2: 10032, 3: 13025}


def prizes():
    """prizes.ipynb cell 1's prize-wedge prizes since SINCE, priced, in BIN-wide bands."""
    import pandas as pd
    from games import load_games

    games = [g for g in load_games() if g['label'] == 'broadcast']
    games = [g for g in games if g['air_date'] and g['air_date'] >= SINCE]
    p = pd.DataFrame([dict(x, episode_id=g['episode_id'], air_date=g['air_date'])
                      for g in games for x in g['prizes']])
    PRIZE_PUZZLE = re.compile(r'PP|Prize Puzzle', re.I)
    p['kind'] = p['round_label'].map(lambda s: 'Prize Puzzle' if PRIZE_PUZZLE.search(str(s)) else 'Prize wedge')
    wedge = p[p['kind'] == 'Prize wedge']
    priced = wedge[wedge['worth'].notna()]
    bands = (priced['worth'] // BIN).astype(int).value_counts().sort_index()
    return {"since": SINCE, "until": max(g['air_date'] for g in games), "games": len(games),
            "n": len(priced), "unknown": len(wedge) - len(priced),
            "mean": float(priced['worth'].mean()), "median": float(priced['worth'].median()),
            "min": float(priced['worth'].min()), "max": float(priced['worth'].max()),
            "bin": BIN, "bands": {int(b) * BIN: int(v) for b, v in bands.items()}}


def letters():
    """The first consonant, then VOWELS_CALLED vowels, each the likeliest of its kind."""
    import next_letter as N
    from bonus_analysis import answer_words
    from first_guess import puzzle_answers
    from load import load_regular_calls
    from vowel_strategy_data import _steps

    calls = load_regular_calls()
    rates = N.PatternRates([w for a in puzzle_answers(calls[~calls["final_spin"]])
                            for w in answer_words(a) or []], fallback=N.hangman_weights())
    words = answer_words(PUZZLE)
    vowels = [l for l in N.LETTERS if l not in N.CONSONANTS]
    first = _steps(rates, words, [], lambda c: N.CONSONANTS, lambda c: len(c) == 1)
    then = _steps(rates, words, [first[0]["pick"]], lambda c: vowels,
                  lambda c: len(c) == 1 + VOWELS_CALLED)
    return {"puzzle": PUZZLE, "category": CATEGORY, "words": words,
            "consonant": first[0], "vowels": then}


def build():
    sys.path.insert(0, str(MATH))
    sys.path.insert(0, str(HERE))
    from finish_game_data import win

    pz = prizes()
    assert (pz["n"], round(pz["mean"]), round(pz["median"])) == tuple(NOTEBOOK_PRIZES.values()), pz
    w = win(PRIZE)
    for k, v in NOTEBOOK_WIN.items():
        assert round(w[k]["cutoff"]) == v, f"cutoff for {k}: {w[k]['cutoff']:.0f}, notebook {v}"
    out = {"prizes": pz, "letters": letters(), "win": w, "prize": PRIZE}
    CACHE.write_text(json.dumps(out, indent=1) + "\n")
    return out


def load():
    d = json.loads(CACHE.read_text())
    d["prizes"]["bands"] = {int(k): v for k, v in d["prizes"]["bands"].items()}
    d["win"] = {int(k): v for k, v in d["win"].items()}
    return d


if __name__ == "__main__":
    d = build()
    p = d["prizes"]
    print(f"prize-wedge prizes, games aired {p['since']} to {p['until']} ({p['games']:,} games): "
          f"{p['n']} priced, {p['unknown']} unknown left out; mean ${p['mean']:,.0f}, median "
          f"${p['median']:,.0f}, range ${p['min']:,.0f} to ${p['max']:,.0f}  (prizes.ipynb; matches "
          f"its saved output)")
    print("  bands: " + ", ".join(f"${b:,}: {n}" for b, n in p["bands"].items()))
    L = d["letters"]
    steps = [L["consonant"], *L["vowels"]]
    print(f"{L['puzzle']}: " + " ".join((s["pick"] if s["hit"] else f"[{s['pick']}]")
                                        + ("*" if s["fallback"] else "") for s in steps)
          + "  (first consonant, then the likeliest vowel each time; * = a word on hangman's list)")
    print("win-% model, Round 1, a $9,000 prize: " + ", ".join(
        f"{k}: ${v['cutoff']:,.0f} ({v['cases']} cases)" for k, v in d["win"].items())
        + "  (regular.ipynb, spin or solve; matches its saved output)")
