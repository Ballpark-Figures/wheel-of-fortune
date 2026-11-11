"""Scene 16's numbers: the letter combos players pick, the search model's leaders over time,
and the patterns its best set leaves on the board.

Each value from the math pipeline (`math/bonus_analysis.py`), nothing new computed here:

  combos   -- 16d: the COMBOS combinations players picked most in the last WINDOW-year window
              (bonus.ipynb cell 15: `base_pick`, the Wild Card letter out, counted by
              `window_shares`), checked against the notebook's saved output. Only the letters
              are shown.
  leaders  -- 16e: the last LEADER_RUNS runs of the search model's leader, per number of
              consonants, newest first (`bonus_analysis.py leaders`, the run's
              leader_runs.csv). None until that file exists: the scene shows a STUB.
  sure     -- 16f: every predictable pattern of the run's best 3-consonant set at its own
              threshold (results.csv's top by final EWMA), scored with the run's settings
              (`build_letters` + `score_letters`); the case and its %.
  open     -- 16g: the OPEN_ROWS words, starts and endings (no interior runs, the user's call)
              on that set's board with the most appearances that are NOT predictable (a blank
              left, top case at or under the threshold), counted
              the same way (`pattern_table`), each with its top OUTCOMES cases and %.

The run is RUN (the user's choice 2026-11-10: a new search on today's data, run7). `--run`
picks another, e.g. run6 while run7 is not done; the cache records which.

Run it to refresh the committed cache (needs math/'s local data):
    .venv/bin/python animations/assets/bonus_patterns_data.py
"""
import argparse
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "bonus_patterns_cache.json"

RUN = "run7"
WINDOW = 5                             # the notebook's TOP_WINDOW
COMBOS = 6                             # 16d: the user's "players' top 6"
LEADER_RUNS = 5                        # 16e: the user's "last 5 runs"
OPEN_ROWS = 8                          # 16g: the user's 8
OUTCOMES = 5                           # 16g: the script's "up to their top 5 outcomes"

# bonus.ipynb cell 15's saved output, the 2022-2026 window (2026-11-10)
COMBO_PCT = {"CDM A": 6.6, "CDM O": 3.5, "CMP A": 3.4, "GHP O": 3.0, "CDH A": 2.6,
             "CHM A": 2.2}


def _combos(bonus):
    from bonus_analysis import base_pick, window_shares
    ap = bonus[bonus["air_date"].notna()]
    picked = [base_pick(p, w) for p, w in zip(ap["picks"], ap["wild_card_pick"])]
    keep = [b is not None for b, _ in picked]
    base = [b for b, _ in picked if b is not None]
    share = window_shares(ap[keep]["air_date"], [["".join(c) + " " + v] for c, v in base],
                          WINDOW)
    last = max(share)
    top = sorted(share[last].items(), key=lambda kv: (-kv[1], kv[0]))[:COMBOS]
    for name, v in top:
        assert COMBO_PCT.get(name) == round(float(v), 1), f"combo {name}: {v:.1f}"
    assert [n for n, _ in top] == list(COMBO_PCT), [n for n, _ in top]
    return {"years": [last - WINDOW + 1, last],
            "letters": [n.replace(" ", "") for n, _ in top]}


def _leaders(run):
    import pandas as pd
    path = run / "leader_runs.csv"
    if not path.exists():
        print(f"16e: {path} not there yet: the scene shows a STUB")
        return None
    runs = pd.read_csv(path)
    out = {}
    for k, d in runs.groupby("consonants"):
        last = d.tail(LEADER_RUNS).iloc[::-1]
        out[str(k)] = [{"letters": r.letters, "first": r.first, "last": r.last,
                        "puzzles": int(r.puzzles)} for r in last.itertuples()]
    return out


def build(run_name=RUN):
    sys.path.insert(0, str(MATH))
    import pandas as pd
    from bonus_analysis import (load_filtered, all_rounds_bin_rate, eval_puzzles, build_letters,
                                score_letters, pattern_table)

    run = MATH / "data" / "shared" / "bonus_search" / run_name
    meta = json.loads((run / "meta.json").read_text())
    meta.setdefault("ngram_sizes", [])
    search = pd.read_csv(run / "results.csv")
    best = search[search["consonants"] == 3].nlargest(1, "final EWMA %").iloc[0]
    letters, share = best["letters"], float(best["threshold"])

    bonus, _ = load_filtered()
    bin_rate = all_rounds_bin_rate(bonus, meta["start"], meta["end"])
    eval_df, words, _ = eval_puzzles(bonus, meta["start"], meta["end"])
    built = build_letters(letters, words, meta["min_affix_letters"], meta["ngram_sizes"])
    summary, listing = score_letters(letters, built, meta["min_appearances"], share, bin_rate,
                                     meta["half_life"])
    current = len(eval_df) == meta["puzzles"]
    print(f"{run_name}: best 3-consonant set {letters} @ {share:g}, final EWMA "
          f"{summary['final EWMA %']:.2f}% (results.csv {best['final EWMA %']:.2f}%), "
          f"{len(listing)} predictable patterns; {len(eval_df):,} puzzles now, "
          f"{meta['puzzles']:,} in the run" + ("" if current else "  <-- RUN IS STALE"))
    if current:
        assert round(float(summary["final EWMA %"]), 2) == round(float(best["final EWMA %"]), 2)

    table = pattern_table(built, meta["min_appearances"], share)
    pred = table[table["predictable"]]
    # the known-positive: pattern_table's predictable rows are score_letters' listing
    a = sorted(zip(pred["kind"], pred["n"], pred["pattern"], [c[0][0] for c in pred["cases"]]))
    b = sorted(zip(listing["kind"], listing["n"], listing["pattern"], listing["case"]))
    assert a == b, "pattern_table and score_letters disagree on the predictable patterns"

    sure = [{"kind": r.kind, "pattern": r.pattern, "case": r.case,
             "pct": round(float(r._asdict()["_7"]), 1)}
            for r in listing[["kind", "n", "pattern", "case", "case count", "appearances",
                              "case %"]].itertuples()]
    # no interior runs (the user's call, 2026-11-10: most are bare blanks that say nothing)
    opn = table[~table["predictable"] & table["pattern"].str.contains("_")
                & (table["kind"] != "interior")]
    opn = opn.sort_values(["appearances", "pattern"], ascending=[False, True]).head(OPEN_ROWS)
    open_rows = [{"kind": r.kind, "pattern": r.pattern, "appearances": int(r.appearances),
                  "outcomes": [{"case": c, "pct": round(100 * n / r.appearances, 1)}
                               for c, n in r.cases[:OUTCOMES]]}
                 for r in opn.itertuples()]

    out = {"run": run_name, "run_current": current, "letters": letters, "threshold": share,
           "combos": _combos(bonus), "leaders": _leaders(run), "sure": sure, "open": open_rows}
    CACHE.write_text(json.dumps(out, indent=1) + "\n")
    return out


def load():
    return json.loads(CACHE.read_text())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default=RUN)
    out = build(ap.parse_args().run)
    print(f"16d combos {out['combos']}")
    for r in out["sure"]:
        print(f"  sure {r['kind']:9s} {r['pattern']:8s} {r['case']:6s} {r['pct']}")
    for r in out["open"]:
        print(f"  open {r['kind']:9s} {r['pattern']:8s} {r['appearances']:5d}  "
              + "  ".join(f"{o['case']} {o['pct']}" for o in r["outcomes"]))
