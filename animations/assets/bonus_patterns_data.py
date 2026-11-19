"""Scene 16's numbers: the letter combos players pick, the search model's current top combos,
and the patterns its best set leaves on the board.

Each value from the math pipeline (`math/bonus_analysis.py`), nothing new computed here:

  combos   -- 16d: the COMBOS combinations players picked most in the last WINDOW-year window
              (bonus.ipynb cell 15: `base_pick`, the Wild Card letter out, counted by
              `window_shares`), checked against the notebook's saved output. Only the letters
              are shown; with each, the letters its predictable patterns put on PUZZLE's
              board (the run's set at its own best threshold, the user's; `word_predictions`,
              checked on the best set: its wrong puzzles are score_letters' scored-0 ones),
              right or wrong.
  top      -- 16e: per number of consonants, the TOP_SETS sets with the highest final EWMA
              in the run (results.csv), each at its own best threshold, ranked unrounded
              (re-scored: results.csv rounds to 2 dp); each #1 checked against the run's last
              leader (`bonus_analysis.py leaders`). The user's, replacing the leaders' runs.
  sure     -- 16f: every predictable pattern of the run's best 3-consonant set at its own
              threshold (results.csv's top by final EWMA), scored with the run's settings
              (`build_letters` + `score_letters`); the case and its %.
  open     -- 16g: the OPEN_ROWS words, starts and endings (no interior runs, the user's call)
              on that set's board whose top OUTCOMES cases cover the most puzzle words (the
              user's ranking; a case under MIN_PCT is not shown, the user's) among those
              NOT predictable (a blank
              left, top case at or under the threshold), counted
              the same way (`pattern_table`), each with its top SHOWN cases and %.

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
TOP_SETS = 5                           # 16e: the user's top 5 current combos
OPEN_ROWS = 8                          # 16g: the user's 8
OUTCOMES = 3                           # 16g: ranked by the words its top 3 cover (the user's, was 5)
SHOWN = 3                              # 16g: at most 3 shown (the user's, over the script's 5)
MIN_PCT = 5                            # 16g: no case under 5% shown (the user's)
PUZZLE = "WATCHING A VIDEO"            # 16a-d's puzzle (the script's)

# bonus.ipynb cell 15's saved output, the 2022-2026 window (2026-11-10)
COMBO_PCT = {"CDM A": 6.6, "CDM O": 3.5, "CMP A": 3.4, "GHP O": 3.0, "CDH A": 2.6,
             "CHM A": 2.2}


def _predicted_for(letters, words, meta, search):
    """For one of d's combos (`letters`, consonants then the vowel): the run's set at its own
    best threshold (the highest final EWMA, the higher threshold on a tie, as bonus.ipynb cell
    46), and every letter its predictable patterns put on PUZZLE's board after RSTLNE plus the
    combo: [word, position, letter, right]."""
    from bonus_analysis import (GIVEN, build_letters, after_guess, word_predictions,
                                _predicted)
    name = letters[-1] + "".join(c for c in meta["consonants"] if c in letters[:-1])
    rows = search[search["letters"] == name]
    assert len(rows), f"{name} is not in the run"
    best = rows.sort_values(["final EWMA %", "threshold"], ascending=False).iloc[0]
    built = build_letters(name, words, meta["min_affix_letters"], meta["ngram_sizes"])
    predicted_case, _, outer, _ = _predicted(built, meta["min_appearances"],
                                             float(best["threshold"]))
    out = []
    for w, word in enumerate(PUZZLE.split()):
        board = "".join(c if c in GIVEN or not c.isalpha() else "_" for c in word)
        pattern = after_guess(board, word, set(letters))
        for pos, ch in sorted(word_predictions(pattern, word, predicted_case, outer,
                                               meta["min_affix_letters"],
                                               meta["ngram_sizes"]).items()):
            out.append([w, pos, ch, ch == word[pos]])
    return {"letters": letters, "threshold": float(best["threshold"]), "inferred": out}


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


def _top_sets(search, score, n=TOP_SETS):
    """16e: per number of consonants, the `n` (TOP_SETS) letter sets with the highest final EWMA,
    each at its own best threshold, ranked UNROUNDED: results.csv rounds to 2 dp (run7's top
    two 3-consonant sets tie there), so the candidates' tied thresholds are re-scored
    (`score(letters, share)` gives the unrounded final EWMA)."""
    out = {}
    for k, rows in search.groupby("consonants"):
        best = rows.groupby("letters")["final EWMA %"].max()
        cutoff = best.nlargest(n).iloc[-1]
        ranked = []
        for letters, v in best[best >= cutoff - 0.01].items():   # every set that could place
            ties = rows[(rows["letters"] == letters) & (rows["final EWMA %"] == v)]
            ranked.append(max((score(letters, float(t)), letters, float(t))
                              for t in ties["threshold"]))
        ranked.sort(reverse=True)
        out[str(k)] = [{"letters": l, "threshold": t, "ewma": round(e, 4)}
                       for e, l, t in ranked[:n]]
    return out


def context(run_name=RUN):
    """The run's settings and results, the puzzles it scores, and `score(letters, share)`
    (the unrounded final EWMA): what build() and the bonus video's cards both start from."""
    sys.path.insert(0, str(MATH))
    import pandas as pd
    from bonus_analysis import (load_filtered, all_rounds_bin_rate, eval_puzzles, build_letters,
                                score_letters)

    run = MATH / "data" / "shared" / "bonus_search" / run_name
    meta = json.loads((run / "meta.json").read_text())
    meta.setdefault("ngram_sizes", [])
    search = pd.read_csv(run / "results.csv")
    bonus, _ = load_filtered()
    bin_rate = all_rounds_bin_rate(bonus, meta["start"], meta["end"])
    eval_df, words, _ = eval_puzzles(bonus, meta["start"], meta["end"])

    cache = {}

    def score(letters_, share_):
        if letters_ not in cache:
            cache[letters_] = build_letters(letters_, words, meta["min_affix_letters"],
                                            meta["ngram_sizes"])
        return score_letters(letters_, cache[letters_], meta["min_appearances"], share_,
                             bin_rate, meta["half_life"], series=True)[2].iloc[-1] * 100

    return {"run": run, "meta": meta, "search": search, "bonus": bonus, "bin_rate": bin_rate,
            "eval_df": eval_df, "words": words, "score": score}


def sure_rows(listing):
    """16f's rows from score_letters' listing: every predictable pattern, its case and %."""
    return [{"kind": r.kind, "pattern": r.pattern, "case": r.case,
             "pct": round(float(r._asdict()["_7"]), 1)}
            for r in listing[["kind", "n", "pattern", "case", "case count", "appearances",
                              "case %"]].itertuples()]


def predictable(letters, share, ctx):
    """(summary, listing) of `letters` at threshold `share`: build_letters + score_letters at
    the run's settings."""
    from bonus_analysis import build_letters, score_letters
    meta = ctx["meta"]
    built = build_letters(letters, ctx["words"], meta["min_affix_letters"], meta["ngram_sizes"])
    return score_letters(letters, built, meta["min_appearances"], share, ctx["bin_rate"],
                         meta["half_life"])


def build(run_name=RUN):
    sys.path.insert(0, str(MATH))
    from bonus_analysis import build_letters, score_letters, pattern_table

    ctx = context(run_name)
    run, meta, search, bonus = ctx["run"], ctx["meta"], ctx["search"], ctx["bonus"]
    bin_rate, eval_df, words, score = ctx["bin_rate"], ctx["eval_df"], ctx["words"], ctx["score"]
    import pandas as pd

    top = _top_sets(search, score)
    # the known-positive: each #1 is the run's last leader (`leaders`, judged unrounded)
    lead_path = run / "leaders.csv"
    if lead_path.exists():
        lead = pd.read_csv(lead_path)
        for k, rows in top.items():
            last = lead[lead["consonants"] == int(k)].iloc[-1]
            assert (rows[0]["letters"], rows[0]["threshold"]) == (
                last["letters"], float(last["threshold"])), f"{k}: {rows[0]} vs {last.to_dict()}"
    best = search[(search["letters"] == top["3"][0]["letters"])
                  & (search["threshold"] == top["3"][0]["threshold"])].iloc[0]
    letters, share = best["letters"], float(best["threshold"])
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

    # the known-positive for word_predictions: a puzzle with a wrong prediction is exactly a
    # puzzle score_letters scores 0
    from bonus_analysis import word_predictions, _predicted
    pc, _, outer, _ = _predicted(built, meta["min_appearances"], share)
    wrong = sum(any(any(ch != w[p] for p, ch in word_predictions(
        pat, w, pc, outer, meta["min_affix_letters"], meta["ngram_sizes"]).items())
        for pat, w, _ in puzzle) for puzzle in built["boards"])
    assert wrong == summary["scored 0"], f"{wrong} puzzles wrong, score_letters {summary['scored 0']}"

    table = pattern_table(built, meta["min_appearances"], share)
    pred = table[table["predictable"]]
    # the known-positive: pattern_table's predictable rows are score_letters' listing
    a = sorted(zip(pred["kind"], pred["n"], pred["pattern"], [c[0][0] for c in pred["cases"]]))
    b = sorted(zip(listing["kind"], listing["n"], listing["pattern"], listing["case"]))
    assert a == b, "pattern_table and score_letters disagree on the predictable patterns"

    sure = sure_rows(listing)
    # no interior runs (the user's call, 2026-11-10: most are bare blanks that say nothing)
    opn = table[~table["predictable"] & table["pattern"].str.contains("_")
                & (table["kind"] != "interior")]
    # ranked by the puzzle words its top OUTCOMES cases cover (the user's, 2026-11-10)
    opn = opn.assign(top=[sum(n for _, n in c[:OUTCOMES]) for c in opn["cases"]])
    opn = opn.sort_values(["top", "pattern"], ascending=[False, True]).head(OPEN_ROWS)
    open_rows = [{"kind": r.kind, "pattern": r.pattern, "appearances": int(r.appearances),
                  "top_words": int(r.top),
                  # cases under MIN_PCT left out (the user's, 2026-11-10)
                  "outcomes": [{"case": c, "pct": round(100 * n / r.appearances, 1)}
                               for c, n in r.cases[:SHOWN]
                               if 100 * n / r.appearances >= MIN_PCT]}
                 for r in opn.itertuples()]

    combos = _combos(bonus)
    combos["predicted"] = [_predicted_for(c, words, meta, search) for c in combos["letters"]]
    out = {"run": run_name, "run_current": current, "letters": letters, "threshold": share,
           "puzzle": PUZZLE, "combos": combos, "top": top, "sure": sure, "open": open_rows}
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
