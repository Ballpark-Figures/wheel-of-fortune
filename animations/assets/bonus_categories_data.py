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
                (the user's), in the table's order. Checked against the notebook's saved output.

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


def build():
    sys.path.insert(0, str(MATH))
    from bonus_analysis import load_filtered, last_years, success_by_category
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
    categories = [{"category": c, "puzzles": n, "wins": w, "pct": float(table.loc[c, "success_pct"])}
                  for c, n, w in got]

    out = {"prizes": prizes, "categories": categories}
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
        print(f"{r['category']:<24} {r['puzzles']:>5,}  {r['pct']:>5}%")
