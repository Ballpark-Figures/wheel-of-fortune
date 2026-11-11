"""Scene 17's numbers: the Wild Card.

Each value from wedges.ipynb's Wild Card section (cells wc02, wc04, wc08 and wc10, at its
settings) through math/wild_card_decision.py and math/bonus_analysis.py, nothing new
computed here but two counts:

  bonus  -- wc04's "A card held into the bonus round" (17g-h): `wild_card_bonus_ev`, the
            search run's best final EWMA with 4 consonants less with 3 (the gain), times the
            average bonus prize of the last WC_BONUS_YEARS years, the $1,000,000 included
            (the prize), = the EV. Checked against the saved output (6.32 points, $50,499,
            $3,192).
  usage  -- 17i, per pickup (the user's, 2026-11-10, as Express's bars): Model, wc08's
            P(spent) under the best threshold rule over the scored pickups ("all" row,
            27.6%); Actual, the share of those SAME scored pickups the holder really spent
            in the main game (a count of `end` the notebook never printed over this set).
            The build checks wc02's saved table over all 818 pickups (10 / 18 / 23 / 6 spent
            in Rounds 1-4) and wc08's 478 scored and 27.6%.
  rule   -- wc04's best threshold rule (17j-m): `best_thresholds` + `rule_label`, checked
            against the saved text; each round's wedges are its S44 cash values
            (`cash_values(n)`, Mystery, Express and the MDW's third left out) at or above
            its threshold, one per value, highest first.

Run it to refresh the committed cache (needs math/'s local data, several minutes):
    .venv/bin/python animations/assets/wild_card_data.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "wild_card_cache.json"

# wedges.ipynb's settings (cells wd02, mw02, wc02, wc04)
USABLE_ONLY = True
THEME_FILTER = True
WC_START = "2016-10-28"                # MW_START
WC_BAND = 5                            # MW_BAND
WC_SEARCH_RUN = MATH / "data" / "shared" / "bonus_search" / "run6"
WC_BONUS_YEARS = 5
WIN_YEARS = 5
# its saved output (2026-11-10)
NOTEBOOK_BONUS = (6.32, 50499, 3192)                   # points, prize, EV
NOTEBOOK_SPENT = {1: 10, 2: 18, 3: 23, 4: 6}           # wc02, all 818 pickups
NOTEBOOK_PICKUPS = 818
NOTEBOOK_SCORED = (478, 27.6)                          # wc08's "all" row: pickups, P(spent) %
NOTEBOOK_RULE = {1: "$800 or more", 2: "$3,500 or more", 3: "$850 or more", 4: "$5,000 or more"}


def wild_card():
    import numpy as np
    import pandas as pd
    import wild_card_decision as wc
    from games import load_games
    from load import load_regular_calls
    from reports.games import usable_ids
    from bonus_analysis import answer_words, load_filtered, bonus_win_and_prize, wild_card_bonus_ev
    from letter_walk import LetterWalk, puzzle_answers

    # wd02
    calls = load_regular_calls()
    regular = calls[~calls['final_spin']]
    all_games = [g for g in load_games() if g['label'] == 'broadcast']
    usable = usable_ids(all_games) if USABLE_ONLY else None
    answers = puzzle_answers(regular)
    walk = LetterWalk([w for a in answers for w in answer_words(a) or []])

    # wc02
    start = pd.Timestamp(WC_START)
    wc_games = [g for g in all_games if g['air_date'] is not None and pd.Timestamp(g['air_date']) >= start]
    wc_order = [g for g in wc_games if wc.mystery_second(g)]
    wc_used = [g for g in wc_order if (not USABLE_ONLY or g['episode_id'] in usable)
               and not (THEME_FILTER and g['theme']['weird_rules'])]
    wc_picks = wc.pickups(wc_used)
    assert len(wc_picks) == NOTEBOOK_PICKUPS, len(wc_picks)
    spent = {n: sum(1 for p in wc_picks if p['end'] == f'spent in Round {n}') for n in NOTEBOOK_SPENT}
    assert spent == NOTEBOOK_SPENT, f"{spent}, notebook {NOTEBOOK_SPENT}"

    # wc04
    bonus_rounds, _ = load_filtered()
    wcb = wild_card_bonus_ev(bonus_rounds, pd.read_csv(WC_SEARCH_RUN / 'results.csv'), WC_BONUS_YEARS)
    got = (round(100 * wcb['gain'], 2), round(wcb['prize']), round(wcb['ev']))
    assert got == NOTEBOOK_BONUS, f"{got}, notebook {NOTEBOOK_BONUS}"
    kb = bonus_win_and_prize(bonus_rounds, WIN_YEARS)
    knock_on = kb['p_win'] * kb['prize']
    wc_loaded, wc_seats = wc.loaded_rounds(calls[calls['air_date'] >= start], wc_order)
    wc_cells, wc_fits = {}, {}
    for n in range(1, wc.LAST_ROUND + 1):
        wc_cells[n], _ = wc.round_cells(wc_loaded, wc_seats, wc_order, n, WC_BAND)
        wc_fits[n], _ = wc.round_fit(wc_used, n)
    wc_values = {n: wc.cash_values(n) for n in wc_cells}
    wc_rows, wc_scored, _ = wc.score_chances(wc_picks, wc_loaded, wc_seats,
                                             {g['episode_id']: g for g in wc_used},
                                             wc_cells, wc_fits, knock_on, walk, WC_BAND)
    wc_rule, _ = wc.best_thresholds(wc_rows, wc_picks, wc_scored, wc_values, wcb['ev'])
    labels = wc.rule_label(wc_values, wc_rule)
    assert labels == NOTEBOOK_RULE, f"{labels}, notebook {NOTEBOOK_RULE}"

    # wc08's "all" row, and the actual over the same pickups
    w = wc.worth(wc_rows, wc_picks, wc_scored, wc_values, wc_rule, wcb['ev'])
    model = 100 * float(np.mean([v['P(spent)'] for v in w.values()]))
    assert (len(w), round(model, 1)) == NOTEBOOK_SCORED, f"{(len(w), round(model, 1))}, notebook {NOTEBOOK_SCORED}"
    really = sum(1 for pid in w if wc_picks[pid]['end'].startswith('spent'))
    actual = 100 * really / len(w)

    rounds = {}
    for n in sorted(wc_values):
        t = wc.thresholds(wc_values, n)[wc_rule[n]]
        rounds[n] = sorted((int(v) for v in wc_values[n] if t is not None and v >= t), reverse=True)
    return {"bonus": {"gain_pts": 100 * float(wcb['gain']), "prize": float(wcb['prize']),
                      "ev": float(wcb['ev'])},
            "usage": {"pickups": len(w), "spent": really, "actual": actual, "model": model,
                      "all_pickups": len(wc_picks), "all_spent": sum(spent.values())},
            "rule": {"labels": {str(n): s for n, s in labels.items()},
                     "values": {str(n): v for n, v in rounds.items()}}}


def build():
    sys.path.insert(0, str(MATH))
    out = wild_card()
    CACHE.write_text(json.dumps(out, indent=1) + "\n")
    return out


def load():
    return json.loads(CACHE.read_text())


if __name__ == "__main__":
    d = build()
    b, u, r = d["bonus"], d["usage"], d["rule"]
    print(f"bonus round: {b['gain_pts']:.2f} points x ${b['prize']:,.0f} = ${b['ev']:,.0f}  (wedges.ipynb wc04)")
    print(f"usage, per scored pickup: model {u['model']:.1f}% (wc08), actual {u['actual']:.1f}% "
          f"({u['spent']} of {u['pickups']} spent; over all {u['all_pickups']} pickups "
          f"{u['all_spent']} spent, wc02)")
    for n, vals in r["values"].items():
        print(f"Round {n}: {r['labels'][n]} -> " + ", ".join(f"${v:,}" for v in vals))
