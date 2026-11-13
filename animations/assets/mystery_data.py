"""Scene 10's numbers: should the Mystery Wedge be flipped?

Every value from wedges.ipynb's "Should the Mystery Wedge be flipped?" cell (math/
mystery_decision.py), at the notebook's settings, nothing new computed here:

  appearances -- p's table: the % of pickups where flipping is better ("should flip %"),
                 by how many times the consonant appears (4 or more pooled)
  money       -- the same, by the round money the player held at the pickup, in the
                 notebook's bands; money_scene, q's table, the same pickups with the top two
                 bands as one, $7,500 or more (the user, 2026-11-10)
  flipped     -- u's graph: of the 518, how many the player flipped (the notebook's "they
                 flipped in 370 (71.4%)"), the Actual beside flip_better's Model (58.3%)
  margin      -- r's table: the same, by the margin to the higher-ranked opponent before
                 the round; and s's Historical Flip %, the % of those SAME pickups the
                 player flipped (the notebook's `flipped %`; the user, 2026-11-09, over cell
                 21's wider set)
The build checks it reproduces the notebook's saved output (518 pickups decided, flipping
better in 302, and every rate in the three tables).

The rule's values the scene also shows: a won flip $10,000 (FLIP_VALUE), a declined
pickup $1,000 a letter (MYSTERY_VALUE), each flip 50%.

Run it to refresh the committed cache (needs math/'s local data, a few minutes):
    .venv/bin/python animations/assets/mystery_data.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "mystery_cache.json"

# wedges.ipynb's settings (cells 15 and 17)
USABLE_ONLY = True
THEME_FILTER = True
MW_START = "2016-10-28"
MW_BAND = 5
MYSTERY_VALUE = 1000
FLIP_VALUE = 10000
# its margin and round-money bands (cell 17)
INF = float("inf")
MARGIN_EDGES = [-INF, -10000, -5000, -2000, 0, 2000, 5000, 10000, INF]
MARGIN_LABELS = ["below -10K", "-10K to -5K", "-5K to -2K", "-2K to 0", "0 to 2K", "2K to 5K",
                 "5K to 10K", "10K or more"]
MONEY_EDGES = [-INF, 0, 1000, 2500, 5000, 7500, 10000, INF]
MONEY_LABELS = ["below $0", "$0-999", "$1,000-2,499", "$2,500-4,999", "$5,000-7,499",
                "$7,500-9,999", "$10,000 or more"]
# q's bands: the notebook's, the top two as one (the user, 2026-11-10)
SCENE_MONEY_EDGES = [-INF, 0, 1000, 2500, 5000, 7500, INF]
SCENE_MONEY_LABELS = MONEY_LABELS[:5] + ["$7,500 or more"]
# the notebook's saved output: what the build must reproduce
NOTEBOOK = {
    "n": 518, "flip_better": 302, "flipped": 370,
    "appearances": {"1": 77.7, "2": 53.7, "3": 28.4, "4 or more": 2.9},
    "money": {"$0-999": 70.2, "$1,000-2,499": 59.2, "$2,500-4,999": 38.7,
              "$5,000-7,499": 22.7, "$7,500-9,999": 0.0, "$10,000 or more": 0.0},
    "margin": {"below -10K": 86.9, "-10K to -5K": 80.6, "-5K to -2K": 68.1, "-2K to 0": 55.1,
               "0 to 2K": 54.2, "2K to 5K": 19.5, "5K to 10K": 18.2, "10K or more": 11.1},
    "margin_flipped": {"below -10K": 72.1, "-10K to -5K": 76.5, "-5K to -2K": 72.3,
                       "-2K to 0": 66.7, "0 to 2K": 74.6, "2K to 5K": 68.3,
                       "5K to 10K": 70.5, "10K or more": 59.3},
}


def decisions():
    """wedges.ipynb cell 17's `mw_decisions`, at its settings."""
    import pandas as pd
    import mystery_decision as md
    from games import load_games
    from load import load_regular_calls
    from reports.games import usable_ids

    calls = load_regular_calls()
    all_games = [g for g in load_games() if g['label'] == 'broadcast']
    usable = usable_ids(all_games) if USABLE_ONLY else None
    start = pd.Timestamp(MW_START)
    mw_games = [g for g in all_games if g['air_date'] is not None and pd.Timestamp(g['air_date']) >= start]
    mw_used = [g for g in mw_games if (not USABLE_ONLY or g['episode_id'] in usable)
               and not (THEME_FILTER and g['theme']['weird_rules'])]
    mw_calls = calls[calls['air_date'] >= start]
    mw_rounds, _ = md.mystery_rounds(mw_calls, mw_games)
    cells = md.cell_table(md.measure(mw_rounds, MW_BAND))
    kept, _ = md.games_with_mystery(mw_used, mw_calls)
    fit, _ = md.after_round_fit(kept.values())
    dec_rounds, _ = md.mystery_rounds(mw_calls, mw_used)
    d, _ = md.decide(dec_rounds, cells, fit, MW_BAND, MYSTERY_VALUE, FLIP_VALUE)
    return d


def _rates(d, key, col):
    """{band: (pickups, % of them where `col` holds)}, bands in order, empty ones left out."""
    g = d.groupby(key, observed=True)[col]
    return {str(k): {"pickups": int(len(s)), "pct": float(100 * s.mean())} for k, s in g}


def build():
    sys.path.insert(0, str(MATH))
    import pandas as pd

    d = decisions()
    appearances = d['letters'].clip(upper=4).map(lambda n: f'{n}' if n < 4 else '4 or more')
    margin = pd.cut(d['margin before the round'], MARGIN_EDGES, labels=MARGIN_LABELS)
    money = pd.cut(d['round money'], MONEY_EDGES, right=False, labels=MONEY_LABELS)
    out = {
        "n": len(d), "flip_better": int(d['flip is better'].sum()),
        # u's graph: of the same pickups, how many the player flipped (the notebook's
        # "they flipped in 370 (71.4%)"), beside flip_better's should-flip
        "flipped": int(d['flipped'].sum()),
        "appearances": _rates(d, appearances, 'flip is better'),
        "money": _rates(d, money, 'flip is better'),
        "money_scene": _rates(d, pd.cut(d['round money'], SCENE_MONEY_EDGES, right=False,
                                        labels=SCENE_MONEY_LABELS), 'flip is better'),
        "margin": _rates(d, margin, 'flip is better'),
        "margin_flipped": _rates(d, margin, 'flipped'),
        "flip_value": FLIP_VALUE, "mystery_value": MYSTERY_VALUE,
    }
    assert (out["n"], out["flip_better"], out["flipped"]) == (
        NOTEBOOK["n"], NOTEBOOK["flip_better"], NOTEBOOK["flipped"]), out
    for key in ("appearances", "money", "margin", "margin_flipped"):
        got = {k: round(v["pct"], 1) for k, v in out[key].items()}
        assert got == NOTEBOOK[key], f"{key}: {got}, notebook {NOTEBOOK[key]}"
    # q's bands are the notebook's, the top two pooled: the same pickups, the same flips
    top = [out["money"][k] for k in MONEY_LABELS[5:]]
    pooled = out["money_scene"]["$7,500 or more"]
    assert pooled["pickups"] == sum(b["pickups"] for b in top), pooled
    assert round(pooled["pct"] * pooled["pickups"]) == round(
        sum(b["pct"] * b["pickups"] for b in top)), pooled
    assert all(out["money_scene"][k] == out["money"][k] for k in MONEY_LABELS[1:5])
    CACHE.write_text(json.dumps(out, indent=1) + "\n")
    return out


def load():
    return json.loads(CACHE.read_text())


if __name__ == "__main__":
    d = build()
    print(f"{d['n']} Mystery pickups decided; flipping better in {d['flip_better']}; "
          f"flipped in {d['flipped']}  "
          f"(wedges.ipynb; matches its saved output)")
    for key, name in (("appearances", "appearances"), ("money", "round money held"),
                      ("money_scene", "round money held, q's bands"),
                      ("margin", "margin, should flip"), ("margin_flipped", "margin, flipped")):
        print(f"  {name}: " + ", ".join(f"{k} {v['pct']:.1f}% of {v['pickups']}"
                                         for k, v in d[key].items()))
