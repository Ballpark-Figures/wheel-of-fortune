"""Scene 14's numbers: bonus prize values and the success rate by category.

Each value from math/bonus_analysis.py, nothing new computed here:

  prizes     -- the bonus prize values of the last YEARS years of air dates (14c): every
                round's `prize_figure`, won or not, the $1,000,000 at $1,000,000 and rounds with
                no figure left out (`last_years` over `load_filtered`'s rounds, the selection
                the notebook's Wild Card EV cell averages). Counted in one band under LOW, BIN
                bands from LOW to TOP, and the $1,000,000 prizes apart (the user's, 2026-11-10). The mean is printed, not
                shown (the VO's "about $50,000").
  categories -- bonus.ipynb's "Success rate by category" table (14d-o): `success_by_category`
                at the notebook's settings (all dates, MIN_ROUNDS), '(no category)' left out
                (the user's), in the table's order, with each one's `odds` (14k's Adjusted Odds):
                `adjusted_odds`, the notebook's season-adjusted odds ratio against the average
                bonus round. Both checked against the notebook's saved output.
  years      -- 14l-p's charts, in WINDOW-year windows by their last year: `moving_win_rate`
                (the notebook's moving average of the % solved) and `window_shares` (its category
                use, a category's % of the window's puzzles) for the categories with COMMON
                puzzles or more. Checked against its saved output.

Run it to refresh the committed cache (needs math/'s local data, about a minute):
    .venv/bin/python animations/assets/bonus_categories_data.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "bonus_categories_cache.json"

YEARS = 5                              # the script's "last 5 years"
BIN = 5000                             # the notebook's PRIZE_BIN
TOP = 100000                           # bands up to here (the notebook's PRIZE_MAX); above it,
                                       # only the $1,000,000 (asserted)
LOW = 40000                            # one pooled band below here (the user's, 2026-11-10)
MILLION = 1_000_000
MIN_ROUNDS = 50                        # the notebook's
NO_CATEGORY = "(no category)"
# the notebook's saved output (2026-11-10): (rounds, wins), in its order
NOTEBOOK = [
    ("ON THE MAP", 117, 56), ("FUN & GAMES", 67, 32), ("WHAT ARE YOU WEARING?", 67, 32),
    ("LIVING THINGS", 77, 35), ("FOOD & DRINK", 194, 81), ("PHRASE", 1544, 621),
    ("EVENT", 252, 101), ("PEOPLE", 136, 54), ("PLACE", 366, 145), ("THING", 1847, 706),
    ("AROUND THE HOUSE", 127, 46), ("PERSON", 313, 112), ("LIVING THING", 114, 40),
    ("WHAT ARE YOU DOING?", 340, 116), ("THINGS", 293, 100),
]
# its significance cell's saved odds ratios against the average bonus round, within seasons
NOTEBOOK_ODDS = {
    "WHAT ARE YOU WEARING?": 1.763, "FUN & GAMES": 1.718, "ON THE MAP": 1.646,
    "LIVING THINGS": 1.583, "FOOD & DRINK": 1.326, "PHRASE": 1.089, "EVENT": 1.066,
    "AROUND THE HOUSE": 1.051, "PEOPLE": 1.016, "LIVING THING": 0.989, "PLACE": 0.962,
    "WHAT ARE YOU DOING?": 0.915, "THING": 0.848, "PERSON": 0.830, "THINGS": 0.807,
}
COMMON = 300                           # 14k: the script's
WINDOW = 5                             # the charts' windows (the notebook's MA_YEARS, TOP_WINDOW)
NOTEBOOK_RECENT = 39.2                 # its moving-average cell: the last 5 calendar years
# its category-use table: (window's last year, category): % of the window's puzzles
NOTEBOOK_SHARES = {
    (1996, "THING"): 55.3, (1996, "PLACE"): 9.7, (1996, "PHRASE"): 9.7, (1996, "PERSON"): 6.8,
    (2018, "WHAT ARE YOU DOING?"): 6.2, (2018, "PERSON"): 5.3,
    (2026, "PHRASE"): 29.3, (2026, "WHAT ARE YOU DOING?"): 20.4, (2026, "PLACE"): 7.5,
    (2026, "THING"): 5.6,
}


def build():
    sys.path.insert(0, str(MATH))
    from bonus_analysis import (load_filtered, last_years, success_by_category, adjusted_odds,
                                win_rate_by_year, moving_win_rate, window_shares)
    bonus, _ = load_filtered()

    rounds = last_years(bonus, YEARS)
    values = rounds["prize_figure"].dropna()
    million = int((values == MILLION).sum())
    rest = values[values != MILLION]
    assert rest.max() <= TOP, f"a prize above ${TOP:,} that is not the $1,000,000: {rest.max()}"
    below = int((rest < LOW).sum())
    bands = {int(b): int(n) for b, n in
             (rest[rest >= LOW] // BIN * BIN).value_counts().sort_index().items()}
    assert below + sum(bands.values()) + million == len(values)
    prizes = {"since": f"{rounds['air_date'].min():%Y-%m-%d}",
              "until": f"{rounds['air_date'].max():%Y-%m-%d}", "rounds": len(rounds),
              "with_figure": len(values), "mean": round(float(values.mean())), "bin": BIN,
              "low": LOW, "below": below, "top": TOP, "bands": bands, "million": million}

    table = success_by_category(bonus, None, None, MIN_ROUNDS).drop(NO_CATEGORY, errors="ignore")
    got = [(c, int(r["rounds"]), int(r["wins"])) for c, r in table.iterrows()]
    assert got == NOTEBOOK, f"the table differs from the notebook's saved output: {got}"
    odds, _ = adjusted_odds(bonus, None, None, MIN_ROUNDS, False)
    got_odds = {c: round(float(odds.loc[c, "odds ratio"]), 3) for c in odds.index}
    assert got_odds == NOTEBOOK_ODDS, f"the odds ratios differ from the notebook's: {got_odds}"
    categories = [{"category": c, "puzzles": n, "wins": w, "pct": float(table.loc[c, "success_pct"]),
                   "odds": float(odds.loc[c, "odds ratio"])}
                  for c, n, w in got]

    # the two charts: WINDOW-year windows by their last year (the notebook's cells 11 and 13)
    by_year, _ = win_rate_by_year(bonus)
    moving = moving_win_rate(by_year, WINDOW)
    last = by_year.loc[by_year.index[-WINDOW:]]
    assert round(100 * (last["mean"] * last["size"]).sum() / last["size"].sum(), 1) == NOTEBOOK_RECENT
    dated = bonus[bonus["air_date"].notna()]
    share = window_shares(dated["air_date"], [[c] for c in dated["category"].fillna(NO_CATEGORY)],
                          WINDOW)
    for (y, c), v in NOTEBOOK_SHARES.items():
        assert round(float(share[y][c]), 1) == v, f"{c} in the window to {y}: {share[y][c]:.1f}, notebook {v}"
    assert list(moving.index) == list(share), "the two charts' windows differ"
    kept = [r["category"] for r in categories if r["puzzles"] >= COMMON]
    years = {"window": WINDOW, "ends": [int(y) for y in moving.index],
             "win_rate": [round(float(v), 3) for v in moving],
             "use": {c: [round(float(share[y].get(c, 0.0)), 3) for y in share] for c in kept}}

    out = {"prizes": prizes, "categories": categories, "years": years}
    CACHE.write_text(json.dumps(out, indent=1) + "\n")
    return out


def load():
    return json.loads(CACHE.read_text())


if __name__ == "__main__":
    d = build()
    p = d["prizes"]
    print(f"prizes: {p['with_figure']:,} of {p['rounds']:,} rounds with a figure, {p['since']} to "
          f"{p['until']}; mean ${p['mean']:,}; {p['below']} under ${p['low']:,}; "
          f"{p['million']} at $1,000,000")
    for b, n in p["bands"].items():
        print(f"  ${b:>7,}  {n}")
    for r in d["categories"]:
        print(f"{r['category']:<24} {r['puzzles']:>5,}  {r['pct']:>5}%  odds {r['odds']:.3f}")
    y = d["years"]
    print(f"windows of {y['window']} years ending {y['ends'][0]}-{y['ends'][-1]}")
    print("  win rate " + " ".join(f"{v:.1f}" for v in y["win_rate"]))
    for c, v in y["use"].items():
        print(f"  {c:<20} " + " ".join(f"{x:.1f}" for x in v))
