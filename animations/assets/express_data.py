"""Scene 12's numbers: the prize round and the Express.

Each value from its notebook or module, nothing new computed here:

  letters -- the model's chances on PUZZLE with the board at SHOWN (12c-e, the user's board):
             the pattern rates 05, 07 and 09 call letters with (next_letter.PatternRates over
             first_guess.puzzle_answers, with hangman's fallback; vowel_strategy_data's
             `_steps`). The top 10 of all 26 letters (12d), its top consonant and top vowel;
             the build asserts the script's condition, the top letter a consonant and 61/72 of
             it below the top vowel, which 12f calls. Then the Express (12h-k): the top consonant as the pickup,
             RIDE_CALLS of the likeliest letter of all, each asserted a hit, and MISS (the
             user's: by then every absent letter is at 0%), asserted absent.
  prizes  -- prizes.ipynb's first cell (12c, the user's): the priced Prize Puzzle and
             prize-wedge prizes of games aired since 2021-10-31 (09's window), each kind's %
             in one band under $7,000, $1,000 bands to $15,000 and one band of $15,000 or more
             (the user's), checked against the saved output.
  thirds  -- spin_or_solve.wheel_thirds(3): the lose thirds (Bankrupt, Lose a Turn) of the S44
             Round 3 wheel's 72, asserted 11, the script's 11/72 (12e).
  express -- wedges.ipynb's "Should the Express be boarded?" (cells 15, 17 and 23, at its
             settings), over the pickups it decides: Actual, the % boarded; Model, the % where
             the ride model says boarding is better; Worth 0, the same with the Express paying
             $0 a consonant (`express_decision.score` at value 0, the notebook's "Changing the
             Express's value" cell; the user, 2026-11-10). The build checks the notebook's saved
             output (397 decided, 322 boarded, ride 348; the $250 row's ride 74.6%).

Run it to refresh the committed cache (needs math/'s local data, several minutes):
    .venv/bin/python animations/assets/express_data.py
"""
import json
import pathlib
import sys
from fractions import Fraction

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "express_cache.json"

PUZZLE = "PROVIDENCE, RHODE ISLAND"    # the script's
CATEGORY = "ON THE MAP"                # the script's
HIDDEN_A = "PVDH"                      # 12a: everything filled in but these (the script's)
SHOWN = "CL"                           # 12c-k: the board (the user's, 2026-11-10)
RIDE_CALLS = 5                         # 12j: "5 letters" (the script's)
MISS = "T"                             # 12k: the miss (the user's)
BARS = 10                              # 12d: "top 10 letters" (the script's)
LOSE_THIRDS = 11                       # the script's 11/72

# wedges.ipynb's settings (cells 15, 17, 23)
USABLE_ONLY = True
THEME_FILTER = True
EX_START = "2016-10-28"
EX_BAND = 5
CHECK_VALUE = 250                      # a saved row of the value table, to check against
NOTEBOOK = {"n": 397, "boarded": 322, "ride": 348, "ride_250": 74.6}
# prizes.ipynb (cell 1), games aired since PRIZE_SINCE: its saved output, (priced, mean, median)
PRIZE_SINCE = "2021-10-31"             # 09's pinned window (prize_wedge_data.SINCE)
PRIZE_BIN = 1000                       # the band width (the user's, 2026-11-10; the notebook's is $500)
PRIZE_LOW = 7000                       # one pooled band below here (the user's, 2026-11-10)
PRIZE_TOP = 15000                      # $500 bands to here, then one pooled band from here up
                                       # (the user's; it holds the five Prize Puzzles at $15,000)
NOTEBOOK_PRIZES = {"Prize wedge": (197, 8876, 8305), "Prize Puzzle": (916, 9675, 9000)}


def prizes():
    """prizes.ipynb cell 1's priced prizes by kind (a round named Prize Puzzle or PP, or a
    prize wedge), each kind's % in one band below PRIZE_LOW, every PRIZE_BIN band from
    PRIZE_LOW to PRIZE_TOP, and one band from PRIZE_TOP up (12c, the user's)."""
    import re
    import pandas as pd
    from games import load_games

    games = [g for g in load_games() if g['label'] == 'broadcast'
             and g['air_date'] and g['air_date'] >= PRIZE_SINCE]
    p = pd.DataFrame([dict(x) for g in games for x in g['prizes']])
    pp = re.compile(r'PP|Prize Puzzle', re.I)
    p['kind'] = p['round_label'].map(lambda s: 'Prize Puzzle' if pp.search(str(s)) else 'Prize wedge')
    priced = p[p['worth'].notna()]
    inner = (PRIZE_TOP - PRIZE_LOW) // PRIZE_BIN
    n_bands = inner + 2                           # the first and last pooled
    out = {"since": PRIZE_SINCE, "bin": PRIZE_BIN, "low": PRIZE_LOW, "top": PRIZE_TOP,
           "kinds": {}}
    for kind, (n, mean, median) in NOTEBOOK_PRIZES.items():
        x = priced[priced['kind'] == kind]['worth']
        got = (len(x), round(x.mean()), round(x.median()))
        assert got == (n, mean, median), f"{kind}: {got}, notebook {(n, mean, median)}"
        band = ((x - PRIZE_LOW) // PRIZE_BIN + 1).astype(int).clip(lower=0, upper=n_bands - 1)
        counts = band.value_counts().reindex(range(n_bands), fill_value=0)
        assert counts.sum() == len(x), "a prize in no band"
        out["kinds"][kind] = {"n": len(x), "mean": float(x.mean()), "median": float(x.median()),
                              "pct": [float(100 * c / len(x)) for c in counts],
                              "under_low": int((x < PRIZE_LOW).sum()),
                              "over_top": int((x >= PRIZE_TOP).sum())}
        assert counts[0] == out["kinds"][kind]["under_low"]
        assert counts[n_bands - 1] == out["kinds"][kind]["over_top"]
    return out


def letters():
    import next_letter as N
    from bonus_analysis import answer_words
    from first_guess import puzzle_answers
    from load import load_regular_calls
    from vowel_strategy_data import _steps

    calls = load_regular_calls()
    rates = N.PatternRates([w for a in puzzle_answers(calls[~calls["final_spin"]])
                            for w in answer_words(a) or []], fallback=N.hangman_weights())
    words = answer_words(PUZZLE)
    present = set().union(*map(N.letter_set, words))
    vowels = set("AEIOU")
    assert set(SHOWN) <= present and MISS not in present
    every = lambda c: [l for l in N.LETTERS if l not in c]
    board = _steps(rates, words, list(SHOWN), every, lambda c: len(c) > len(SHOWN))[0]
    ch = board["chances"]
    top = sorted(((l, p) for l, p in ch.items() if p > 0), key=lambda lp: (-lp[1], lp[0]))[:BARS]
    consonant = max((l for l in ch if l not in vowels), key=lambda l: (ch[l], l))
    vowel = max((l for l in ch if l in vowels), key=lambda l: (ch[l], l))
    assert top[0][0] not in vowels, "the top letter is a vowel"
    assert consonant in dict(top) and vowel in dict(top)
    assert ch[vowel] < ch[consonant] and ch[vowel] > ch[consonant] * (72 - LOSE_THIRDS) / 72, \
        "the script's condition does not hold"
    # 12f calls the top vowel before the answer (the user, 2026-11-10); the ride starts
    # after it and the pickup
    called = list(SHOWN) + [vowel, consonant]
    ride = _steps(rates, words, called, every, lambda c: len(c) == len(called) + RIDE_CALLS)
    assert all(s["hit"] for s in ride), [s["pick"] for s in ride]
    spaces = [ch_ for w in words for ch_ in w if ch_ in N.LETTERS]
    copies = lambda l: spaces.count(l)
    return {"puzzle": PUZZLE, "category": CATEGORY, "hidden_a": HIDDEN_A, "shown": SHOWN,
            "top": [{"letter": l, "chance": p} for l, p in top],
            "consonant": consonant, "vowel": vowel,
            "pickup": {"letter": consonant, "copies": copies(consonant)},
            "ride": [{"letter": s["pick"], "copies": copies(s["pick"]), "tie": s["tie"],
                      "chance": s["chances"][s["pick"]], "fallback": s["fallback"]} for s in ride],
            "miss": MISS, "fallback": board["fallback"]}


def thirds():
    import spin_or_solve as sos
    t = sos.wheel_thirds(3)
    lose = sum(x for x, _, _, kind in t if kind == "lose")
    assert lose == LOSE_THIRDS, lose
    return {"lose": lose, "of": sum(x for x, *_ in t)}


def express():
    """wedges.ipynb cells 15, 17 and 23 at its settings, then `ed.score` at $1,000 and $0."""
    import re
    import numpy as np
    import pandas as pd
    import statsmodels.api as sm
    from scipy.special import expit
    import express_decision as ed
    import mystery_decision as md
    from games import load_games
    from load import load_regular_calls, attempts
    from reports.games import usable_ids
    from bonus_analysis import answer_words
    from letter_walk import LetterWalk, puzzle_answers
    from win_models import attempt_solver

    calls = load_regular_calls()
    regular = calls[~calls['final_spin']]
    att = attempts(regular, True, True)
    all_games = [g for g in load_games() if g['label'] == 'broadcast']
    usable = usable_ids(all_games) if USABLE_ONLY else None
    answers = puzzle_answers(regular)
    walk = LetterWalk([w for a in answers for w in answer_words(a) or []])
    _, can_solve = attempt_solver(regular, att)

    start = pd.Timestamp(EX_START)
    ex_games = [g for g in all_games if g['air_date'] is not None and pd.Timestamp(g['air_date']) >= start]
    ex_used = [g for g in ex_games if (not USABLE_ONLY or g['episode_id'] in usable)
               and not (THEME_FILTER and g['theme']['weird_rules'])]
    ex_calls = calls[calls['air_date'] >= start]
    ex_rounds, _ = ed.express_rounds(ex_calls, ex_games)
    ex_cells = md.cell_table(md.measure(ex_rounds, EX_BAND))
    dec_rounds, _ = ed.express_rounds(ex_calls, ex_used)
    ex_fit, _ = md.after_round_fit([(g, i, None) for g, i, _, _ in dec_rounds])
    trips = [p['worth'] for g in ex_games for p in g['prizes']
             if p['worth'] is not None and re.search(r'PP|Prize Puzzle', p['round_label'] or '', re.I)]
    prize = float(np.mean(trips))

    ex_picks = ed.pickups(dec_rounds, None)
    rc, _ = ed.ride_calls(ex_picks, answer_words, can_solve)
    R = pd.DataFrame({'const': 1.0, 'filled': rc['filled %'], 'vowel': rc['vowel'].astype(float),
                      'L': rc['L'].astype(float)})
    rm = sm.Logit(rc['missed'].astype(int), R).fit(disp=False).params
    p_miss_ride = lambda v, c, L, vowel: float(expit(rm['const'] + rm['filled'] * (v + c)
                                                     + rm['vowel'] * vowel + rm['L'] * L))
    # the ride model only: the notebook's greedy and fitted models are not shown
    walks, _ = ed.walk(ex_picks, EX_BAND, can_solve, walk.best_letter,
                       {'ride': (p_miss_ride, True)}, answer_words)
    at = lambda v: ed.score(walks, ex_cells, ex_fit, EX_BAND, prize, v)[0]
    d, d0, dc = at(ed.RIDE_VALUE), at(0), at(CHECK_VALUE)
    out = {"n": len(d), "boarded": int(d['boarded'].sum()),
           "ride": int(d['ride: board is better'].sum()),
           "actual": float(100 * d['boarded'].mean()),
           "model": float(100 * d['ride: board is better'].mean()),
           "worth_0": float(100 * d0['ride: board is better'].mean()),
           "check_250": float(100 * dc['ride: board is better'].mean()),
           "value": ed.RIDE_VALUE, "vowel_cost": ed.VOWEL_COST}
    got = (out["n"], out["boarded"], out["ride"], round(out["check_250"], 1))
    assert got == tuple(NOTEBOOK.values()), f"{got}, notebook {tuple(NOTEBOOK.values())}"
    assert len(d0) == len(d)
    return out


def build():
    sys.path.insert(0, str(MATH))
    sys.path.insert(0, str(HERE))
    out = {"letters": letters(), "thirds": thirds(), "express": express(), "prizes": prizes()}
    CACHE.write_text(json.dumps(out, indent=1) + "\n")
    return out


def load():
    return json.loads(CACHE.read_text())


if __name__ == "__main__":
    d = build()
    L, t, e = d["letters"], d["thirds"], d["express"]
    print(f"{L['puzzle']}, {L['shown']} showing: top {BARS} "
          + " ".join(f"{r['letter']} {100 * r['chance']:.1f}%" for r in L["top"])
          + f"; consonant {L['consonant']}, vowel {L['vowel']}  (next_letter.PatternRates; "
          + (f"hangman's list for {', '.join(L['fallback'])})" if L["fallback"] else "no fallback)"))
    for kind, k in d["prizes"]["kinds"].items():
        print(f"{kind}: {k['n']} priced since {d['prizes']['since']}, mean ${k['mean']:,.0f}, "
              f"median ${k['median']:,.0f}; {k['under_low']} under ${d['prizes']['low']:,}, "
              f"{k['over_top']} at ${d['prizes']['top']:,}+ "
              f"(prizes.ipynb; matches its saved output)")
    print(f"lose thirds on the S44 Round 3 wheel: {t['lose']}/{t['of']} = "
          f"{Fraction(t['lose'], t['of'])}  (spin_or_solve.wheel_thirds)")
    print(f"Express: pickup {L['pickup']['letter']} x{L['pickup']['copies']}; ride "
          + " ".join(f"{s['letter']} x{s['copies']}{' (tie)' if s['tie'] else ''}" for s in L["ride"])
          + f"; miss {L['miss']}")
    print(f"{e['n']} pickups decided (wedges.ipynb, matches its saved output): Actual "
          f"{e['actual']:.1f}% boarded ({e['boarded']}), Model {e['model']:.1f}% ({e['ride']}), "
          f"Worth $0 {e['worth_0']:.1f}%; check: $250 {e['check_250']:.1f}%")
