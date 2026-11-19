"""The bonus video's card numbers. Every value comes from the math/ pipeline, over the
puzzles regular.ipynb, scene 03 and letter_patterns.ipynb all use: load_regular_calls(),
final-spin puzzles set aside, one answer per puzzle, no date filter. Written to the
committed cards_cache.json beside this file so the render never reads math/.

  letters           -- first_guess.letter_rankings: letters by % of puzzles holding them, and
                       by % of all letters (regular.ipynb, "Letters by appearance and by
                       frequency")
  top_consonant     -- first_guess.top_letters over the consonants: how many puzzles have each
                       consonant as the model's first choice, and the % (regular.ipynb, "The
                       most likely consonant from the puzzle's word structure"; scene 03's pie)
  by_length         -- scene 03e's table: top 5 letters per word length 1-10, % of that
                       length's words holding them, read from animations/assets/
                       first_guess_cache.json (a letter under 1% left out, as 03e)
  words_by_length   -- letter_patterns.words_by_length: top 5 words per length 1-10, under 1%
                       left out (the user's, 2026-11-18)
  patterns          -- letter_patterns.one_letter_tables, letter_patterns.ipynb's settings:
                       per card, its rows (pattern, called letter, option(s), %, count) and the
                       threshold used. A card in SIXTY uses 60% where the notebook uses 50%
                       (the user, 2026-11-18: those tables are too long at 50%), with its
                       next-letter rows also dropped where the 50% word table on screen has
                       the same pattern and letter (the notebook's rule 4, against the table
                       actually shown)

Run it to refresh the cache (needs math/'s local data):
    .venv/bin/python bonus/cards_data.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
MATH = ROOT / "math"
CACHE = HERE / "cards_cache.json"
FIRST_GUESS_CACHE = ROOT / "animations" / "assets" / "first_guess_cache.json"
TIER_CACHE = ROOT / "animations" / "assets" / "tier_list_cache.json"

# letter_patterns.ipynb's settings (cells 5, 7, 9)
MIN_AFFIX_LETTERS = 6
NGRAM_SIZES = (2, 3)
DOMINANT_SHARE = 0.8
MIN_APPEARANCES = 300
MIN_APOSTROPHE = 100
MIN_PCT, MIN_COUNT = 50, 100
MIN_PCT_TOP2, MIN_COUNT_TOP2 = 50, 100
CAT_MIN_PUZZLES = 50            # categories.ipynb's MIN_PUZZLES and TOP_MIN_PUZZLES
CAT_TOP_N = 5                   # its TOP_N
NO_CATEGORY = "(no category)"   # left out, as scene 14's table (the user's call, 2026-11-10)
SIXTY = 60                      # the user's threshold for the long cards
SIXTY_CARDS = {"next_whole"}    # the cards that use it

# card -> (top 1 or 2, "word" or "next", whole words or the starts/endings/middles)
CARDS = {
    "words_whole": (1, "word", True),
    "words_parts": (1, "word", False),
    "next_whole":  (1, "next", True),
    "next_parts":  (1, "next", False),
    "pairs_whole": (2, "word", True),
    "pairs_parts": (2, "word", False),
}


def _tables(LP, one_letter, top, pct):
    if top == 1:
        return LP.one_letter_tables(one_letter, NGRAM_SIZES, MIN_AFFIX_LETTERS, top=1,
                                    min_pct=pct, min_count=MIN_COUNT)
    return LP.one_letter_tables(one_letter, NGRAM_SIZES, MIN_AFFIX_LETTERS, top=2,
                                min_pct=pct, min_count=MIN_COUNT_TOP2,
                                top1_pct=MIN_PCT, top1_count=MIN_COUNT)


def _rows(tables, what, whole, top):
    """The card's rows over its tables, by count (then pattern, letter), each with its
    table's name."""
    import pandas as pd
    parts = []
    for name, (word, nxt, _) in tables.items():
        if (name == "Whole words") != whole:
            continue
        t = word if what == "word" else nxt
        if not t.empty:
            parts.append(t.assign(table=name))
    if not parts:
        return []
    t = pd.concat(parts).sort_values(["count", "pattern", "called"], ascending=[False, True, True])
    out = []
    for _, r in t.iterrows():
        row = {"pattern": r["pattern"], "called": r["called"], "table": r["table"],
               "appearances": int(r["appearances"]), "count": int(r["count"]),
               "options": [[r[f"{what}{i}"], float(r[f"{what}{i} %"])] for i in range(1, top + 1)]}
        if top > 1:
            row["together"] = float(r["together %"])
        out.append(row)
    return out


def _categories(calls):
    """categories.ipynb's tables, its settings as on disk (cells 1, 3, 5, 7, 9): every
    regular-play puzzle, final spins included, no date filter."""
    import category_stats as cs
    import crossword_grids as cg
    puzzles = calls.drop_duplicates(["episode_id", "round_label"])[
        ["episode_id", "round_label", "air_date", "category", "answer"]].reset_index(drop=True)
    freq = cs.frequency(puzzles)
    freq = freq[(freq["puzzles"] >= CAT_MIN_PUZZLES) & (freq.index != NO_CATEGORY)]
    tops = cs.top_letters(puzzles, n=CAT_TOP_N, min_puzzles=CAT_MIN_PUZZLES)
    tops = tops[tops.index != NO_CATEGORY]
    sl = cs.letter_distribution(cs.same_letter(puzzles[puzzles["category"] == "SAME LETTER"]))
    known, _ = cg.crossing_letters(cg.load())
    total = sum(known.values())
    import pandas as pd
    cross = pd.Series(known).sort_values(ascending=False).items()   # the notebook's order
    return {
        "n_puzzles": len(puzzles),
        "frequency": [[c, int(n)] for c, n in freq["puzzles"].items()],
        "top_letters": [[c, int(r["puzzles"]),
                         [[cell.split()[0], float(cell.split()[1])]
                          for cell in (r[k] for k in range(1, CAT_TOP_N + 1))]]
                        for c, r in tops.iterrows()],
        "same_letter": [[l, int(r["puzzles"]), float(r["pct"])] for l, r in sl.iterrows()],
        "crossing": [[l, int(n), 100 * n / total] for l, n in cross],
    }


def build():
    sys.path.insert(0, str(MATH))
    import first_guess as fg
    import letter_patterns as LP
    from load import load_regular_calls

    calls = load_regular_calls()
    regular = calls[~calls["final_spin"]]
    answers = fg.puzzle_answers(regular).reset_index(drop=True)

    appear, freq = fg.letter_rankings(answers)

    _, by_len, by_shape = fg.word_groups(answers)
    top, ties, _ = fg.top_letters(answers, by_len, by_shape, fg.CONSONANTS)
    counts = {}
    for t in top:
        counts[t] = counts.get(t, 0) + 1
    top_consonant = [[l, c, 100 * c / len(top)]
                     for l, c in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))]

    by_length = json.loads(FIRST_GUESS_CACHE.read_text())["by_length"]
    words_by_length = {str(n): [[w, p] for w, p in ws]
                       for n, ws in LP.words_by_length(answers.tolist()).items()}

    tiers = json.loads(TIER_CACHE.read_text())["tiers"]
    letters = "".join(l for l, (name, _) in zip(tiers["letters"], tiers["names"])
                      if name in ("TOP", "HIGH"))
    one_letter = LP.count_one_letter(answers.tolist(), letters, min_affix=MIN_AFFIX_LETTERS,
                                     ngram_sizes=NGRAM_SIZES, min_count=MIN_APPEARANCES,
                                     min_apostrophe=MIN_APOSTROPHE, dominant_share=DOMINANT_SHARE)
    base = {1: _tables(LP, one_letter, 1, MIN_PCT), 2: _tables(LP, one_letter, 2, MIN_PCT_TOP2)}
    patterns = {}
    for card, (top_n, what, whole) in CARDS.items():
        if card in SIXTY_CARDS:
            rows = _rows(_tables(LP, one_letter, top_n, SIXTY), what, whole, top_n)
            if what == "next":
                shown = {(r["pattern"], r["called"])
                         for r in _rows(base[top_n], "word", whole, top_n)}
                rows = [r for r in rows if (r["pattern"], r["called"]) not in shown]
            pct = SIXTY
        else:
            rows = _rows(base[top_n], what, whole, top_n)
            pct = MIN_PCT if top_n == 1 else MIN_PCT_TOP2
        patterns[card] = {"min_pct": pct, "rows": rows}

    categories = _categories(calls)

    return {"n_puzzles": len(answers), "letters_called": letters,
            "categories": categories,
            "letters": {"appear": appear, "freq": freq},
            "top_consonant": top_consonant, "top_consonant_ties": ties,
            "by_length": by_length, "words_by_length": words_by_length,
            "patterns": patterns}


def load():
    return json.loads(CACHE.read_text())


if __name__ == "__main__":
    data = build()
    CACHE.write_text(json.dumps(data, indent=1) + "\n")
    print(f"{data['n_puzzles']:,} puzzles; letters called {data['letters_called']}")
    print("appear:", [(l, round(v, 1)) for l, v in data["letters"]["appear"][:5]])
    print("freq:  ", [(l, round(v, 2)) for l, v in data["letters"]["freq"][:5]])
    print("top consonant:", [(l, c, round(p, 2)) for l, c, p in data["top_consonant"]])
    for n, ws in data["words_by_length"].items():
        print(f"  {n:>2}: " + ", ".join(f"{w} {p:.1f}" for w, p in ws))
    c = data["categories"]
    print(f"categories: {c['n_puzzles']:,} puzzles; {len(c['frequency'])} with {CAT_MIN_PUZZLES}+;"
          f" top {c['frequency'][:3]}")
    print("top letters:", c["top_letters"][0])
    print("same letter:", c["same_letter"][:3], "crossing:", [(l, n, round(p, 2)) for l, n, p in c["crossing"][:3]])
    for card, d in data["patterns"].items():
        print(f"{card}: {len(d['rows'])} rows at {d['min_pct']}%")
