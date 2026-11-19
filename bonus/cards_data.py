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
  words_by_length   -- letter_patterns.words_by_length: top 5 words per length 1-10; the 1-letter
                       row keeps only words at 1% or more (A and I; the user, 2026-11-19); until then
                       every length dropped words under 1% (2026-11-18)
  patterns          -- letter_patterns.one_letter_tables, letter_patterns.ipynb's settings:
                       per card, its rows (pattern, called letter, option(s), %, count) and the
                       threshold used. A card in CUTS is built with every rule at the
                       notebook's 50%, then keeps only rows whose option is at least its cut
                       (the user, 2026-11-19: p and q at 60%, p after trying 75% and 80%, the word tables staying at
                       50%). Applying the cut to the RULES instead made p longer, not shorter
                       (150 rows at 60%): fewer starts and endings pass, so rule 3 drops fewer
                       whole words. Its next-letter rows are also dropped where the 50% word
                       table on screen has the same pattern and letter (rule 4)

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
CAT_COUNTS_MIN = 100            # card w (the user, 2026-11-19), not the notebook's 50
CAT_LETTERS_MIN = 400           # card x (the user, 2026-11-19)
UNSHOWN_LETTERS, UNSHOWN_SHARE, UNSHOWN_TOP, UNSHOWN_RUN = "OCDP", 0.65, 20, "run7"   # bonus.ipynb's
UNSHOWN_MAX_WORDS, UNSHOWN_COVERAGE = 5, 90                          # its MAX_WORDS, COVERAGE_PCT
UNSHOWN_NOTEBOOK = (15, "___", 231, "WAY", 20.8, "_O_N_", 41, 20)   # its saved output, 2026-11-19
XW_NOTEBOOK = (783, 90.7, 2.7)  # categories.ipynb's saved crosswords, E's and Q's %
CAT_TOP_N = 5                   # its TOP_N
NO_CATEGORY = "(no category)"   # left out, as scene 14's table (the user's call, 2026-11-10)
# regular.ipynb cells 16 and 18: the points before Rounds 2 and 3 and the Triple Toss-Up are
# "after Round 1/2/3" (the user, 2026-11-18: after Round 3 is before the Triple Toss-Up)
MARGIN_POINTS = [("Round 2", "Round 1"), ("Round 3", "Round 2"), ("Triple Toss-Up", "Round 3")]
MARGIN_MIN_BAND = 30            # the notebook's MIN_BAND
MARGIN_RANGE = 10               # its chart's +/-$10,000
# its saved table (players, a, b), 2026-11-18
MARGIN_NOTEBOOK = {"Round 2": (10527, -0.5625, 0.0978), "Round 3": (10527, -0.4767, 0.1203),
                   "Triple Toss-Up": (2868, -0.1932, 0.2331)}
WHO_WINS_BAND = 5               # 06's 5% bands
WHO_WINS_MIN = 30               # fewest turn starts for a band to be drawn (the margins' MIN_BAND)
WHO_WINS_NOTEBOOK = (61790, 44.1)   # regular.ipynb cell 14's saved "Overall" line
ROUND1 = "Won Round 1"          # win_events' row
CELEBRITY_RUN = MATH / "data" / "local" / "extraction" / "celebrity1"
BONUS_MIN_ROUNDS = 50           # bonus.ipynb's MIN_ROUNDS
BONUS_WORDS_NOTEBOOK = (1.46, 6.04)     # its saved ON THE MAP avg_words, avg_word_length
BONUS_SHARE_ROUNDS = 6188       # its cell 30's saved rounds: 2,319 + 3,074 + 795
LEAD_N = 10                     # the user's top 10
SURE_SETS = ("OCDP", "OCDHP")   # the user's CDPO and CDHPO (vowel first, as the run writes them)
CUTS = {"next_whole": 60, "next_parts": 60}   # the user's cuts for the long cards (2026-11-19)
# p also leaves out a row whose next letter is in BASE_RATE_MAX% or more of the words of that
# length anyway (the user, 2026-11-19): first_guess.shares, the main video's measure (card l's
# table), over words of that many letters, or of that shape for a word with an apostrophe
# (first_guess.word_rate's split)
BASE_RATE_CARDS = {"next_whole"}
BASE_RATE_MAX = 50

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


def _base_rate(fg, by_len, by_shape, pattern, letter):
    """% of the words a whole-word pattern stands for (same letter count; same shape when
    it has an apostrophe) that contain `letter`."""
    if "'" in pattern:
        return fg.shares(by_shape[fg.shape(pattern.replace("_", "X"))])[letter]
    return fg.shares(by_len[len(pattern)])[letter]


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
    freq = freq[(freq["puzzles"] >= CAT_COUNTS_MIN) & (freq.index != NO_CATEGORY)]
    tops = cs.top_letters(puzzles, n=CAT_TOP_N, min_puzzles=CAT_LETTERS_MIN)
    tops = tops[tops.index != NO_CATEGORY]
    sl = cs.letter_distribution(cs.same_letter(puzzles[puzzles["category"] == "SAME LETTER"]))
    known, _ = cg.crossing_letters(cg.load())
    total = sum(known.values())
    import pandas as pd
    cross = pd.Series(known).sort_values(ascending=False).items()   # the notebook's order
    xw_sets = cg.word_sets()
    xw_letters = cs.letter_presence(" ".join(ws) for ws in xw_sets.values())
    assert (len(xw_sets), round(xw_letters["E"], 1), round(xw_letters["Q"], 1)) == \
        XW_NOTEBOOK, "crossword letters no longer match categories.ipynb's saved output"
    return {
        "n_puzzles": len(puzzles),
        "frequency": [[c, int(n)] for c, n in freq["puzzles"].items()],
        "top_letters": [[c, int(r["puzzles"]),
                         [[cell.split()[0], float(cell.split()[1])]
                          for cell in (r[k] for k in range(1, CAT_TOP_N + 1))]]
                        for c, r in tops.iterrows()],
        "same_letter": [[l, int(r["puzzles"]), float(r["pct"])] for l, r in sl.iterrows()],
        "crossing": [[l, int(n), 100 * n / total] for l, n in cross],
        # every crossword the Compendium lists, a letter once per puzzle (categories.ipynb's
        # "the most common letters" cell, no date filter)
        "crossword_letters": [[l, float(v)] for l, v in xw_letters.items()],
        "crossword_puzzles": len(xw_sets),
    }


def _margins():
    """regular.ipynb cells 16 and 18 (margins.margin_logits) at the notebook's settings, the
    three points after Rounds 1-3; each fit checked against the notebook's saved table."""
    from games import load_games
    from reports.games import usable_ids
    import margins
    all_games = [g for g in load_games() if g["label"] == "broadcast"]
    usable = usable_ids(all_games)
    games = [g for g in all_games if g["episode_id"] in usable and not g["theme"]["weird_rules"]]
    fits = margins.margin_logits(games, [p for p, _ in MARGIN_POINTS], min_band=MARGIN_MIN_BAND,
                                 band_range=MARGIN_RANGE)
    out = []
    for point, after in MARGIN_POINTS:
        f = fits[point]
        assert (f["players"], round(f["a"], 4), round(f["b"], 4)) == MARGIN_NOTEBOOK[point], \
            f"{point}: {f['players']}, {f['a']:.4f}, {f['b']:.4f}; notebook {MARGIN_NOTEBOOK[point]}"
        out.append({"point": point, "after": after, **f})
    return out


def _who_wins(regular):
    """win_models.solver_by_share_filled: the current player's share of turn starts by 5%
    band of the puzzle filled (the user's pick, 2026-11-18); its starts must add to the
    notebook's 61,790 and its rate to the notebook's 44.1% overall."""
    from win_models import solver_by_share_filled
    bands = solver_by_share_filled(regular, band=WHO_WINS_BAND)
    n = sum(b["starts"] for b in bands)
    overall = 100 * sum(b["rate"] * b["starts"] for b in bands) / n
    assert (n, round(overall, 1)) == WHO_WINS_NOTEBOOK, f"who wins: {n}, {overall:.1f}"
    return [b for b in bands if b["starts"] >= WHO_WINS_MIN]


def _wins_this_turn(regular, eventual):
    """win_models.solved_this_turn_by_share_filled: the same turn starts and bands as
    `_who_wins`, the share where the player starting the turn solves IN THAT TURN (the user,
    2026-11-19). Checked against `_who_wins`: the same starts in every band, and never a
    higher rate (a solve this turn is a win for the current player)."""
    from win_models import solved_this_turn_by_share_filled
    bands = solved_this_turn_by_share_filled(regular, band=WHO_WINS_BAND)
    assert sum(b["starts"] for b in bands) == WHO_WINS_NOTEBOOK[0]
    later = {b["band"]: b for b in eventual}
    for b in bands:
        if b["band"] in later:
            assert b["starts"] == later[b["band"]]["starts"] and \
                b["rate"] <= later[b["band"]]["rate"] + 1e-12, b
    return [b for b in bands if b["starts"] >= WHO_WINS_MIN]


def _unshown():
    """bonus.ipynb's "Most common whole-word patterns after RSTLNE + CDPO, leaving out the
    ones scene 16f shows" (the user, 2026-11-19), with its settings: the board after RSTLNE +
    UNSHOWN_LETTERS, every whole-word pattern most common first, less 16f's (predictable at
    UNSHOWN_SHARE with run7's min_appearances) and completed words (no blank); per pattern the
    words behind it until MAX_WORDS or COVERAGE_PCT. Checked against the notebook's saved
    output (UNSHOWN_NOTEBOOK)."""
    sys.path.insert(0, str(MATH))
    from bonus_analysis import load_filtered, eval_puzzles, build_letters, pattern_table
    meta = json.loads((MATH / "data" / "shared" / "bonus_search" / UNSHOWN_RUN / "meta.json").read_text())
    bonus, _ = load_filtered()
    _, words, _ = eval_puzzles(bonus, meta["start"], meta["end"])
    built = build_letters(UNSHOWN_LETTERS, words, meta["min_affix_letters"], meta["ngram_sizes"])
    at_cut = pattern_table(built, meta["min_appearances"], UNSHOWN_SHARE)
    shown = set(at_cut[(at_cut["kind"] == "whole") & at_cut["predictable"]]["pattern"])
    every = pattern_table(built, 1, UNSHOWN_SHARE)
    whole = every[(every["kind"] == "whole") & ~every["pattern"].isin(shown)]
    whole = whole[whole["pattern"].str.contains("_", regex=False)]
    rows = []
    for r in whole.sort_values(["appearances", "pattern"], ascending=[False, True]).head(UNSHOWN_TOP).itertuples():
        cum, ws = 0.0, []
        for case, n in r.cases[:UNSHOWN_MAX_WORDS]:
            if cum >= UNSHOWN_COVERAGE:
                break
            ws.append([case, 100 * n / r.appearances])
            cum += 100 * n / r.appearances
        rows.append({"pattern": r.pattern, "appearances": int(r.appearances), "words": ws})
    got = (len(shown), rows[0]["pattern"], rows[0]["appearances"], rows[0]["words"][0][0],
           round(rows[0]["words"][0][1], 1), rows[-1]["pattern"], rows[-1]["appearances"], len(rows))
    assert got == UNSHOWN_NOTEBOOK, f"unshown patterns {got} no longer match bonus.ipynb's"
    return rows


def _round1_example():
    """Scene 11's example-game search (win_prob_data, its settings: S39 on, USABLE, the theme
    filter) with Round 1 in place of the $1K toss-up: the most recent game where Round 1's
    money, given to each player in turn, makes each of the three the winner (the user's)."""
    sys.path.insert(0, str(ROOT / "animations" / "assets"))
    import win_prob_data as wp
    from games import load_games
    from win_events import select_games, events
    all_games = [g for g in load_games() if g["label"] == "broadcast"]
    kept, _, _ = select_games(all_games, wp.SEASONS, wp.USABLE_ONLY, wp.THEME_FILTER)
    with_r1 = sorted((g for g in kept if any(r == ROUND1 for r, _, _ in events(g))),
                     key=lambda g: (g["air_date"] or "", g["episode_id"]))
    three = [g for g in with_r1 if wp._winners_with_1k(g, row=ROUND1) == 3]
    assert three, "no game where Round 1 makes all three the winner"
    # newest first; a game scene 11's strips cannot show (two rounds in one column, a tie) is
    # passed over, and named
    passed = []
    for g in reversed(three):
        try:
            ex = wp._example(g, row=ROUND1, column="R1")
        except AssertionError as e:
            passed.append(str(e))
            continue
        return {**ex, "games_with_all_three": len(three), "games_searched": len(with_r1),
                "passed_over": passed}
    raise AssertionError(f"no qualifying game fits the strips: {passed}")


def _celebrity_pie():
    """RSTLNE in Celebrity Wheel's bonus rounds: bonus_letters_data's bonus pie (letters'
    shares, `bonus_analysis.load_filtered`'s gate: the board after RSTLNE matches the answer),
    over every celebrity bonus round (load_bonus_rounds on the celebrity1 game summary, built
    2026-11-18 at the user's say-so)."""
    from load import load_bonus_rounds
    from bonus_analysis import board_matches_answer
    from next_letter import letter_shares
    b = load_bonus_rounds(run=CELEBRITY_RUN)
    keep = [board_matches_answer(x, a) for x, a in zip(b["board_before"], b["answer"])]
    kept = b[keep]
    shares, n = letter_shares(kept["answer"])
    six = {l: float(shares[l]) for l in "RSTLNE"}
    dates = kept["air_date"].dropna()
    return {"pie": {**six, "other": 100 - sum(six.values())}, "rounds": len(kept),
            "dropped": len(b) - len(kept), "letters": int(n),
            "dates": [f"{dates.min():%Y-%m-%d}", f"{dates.max():%Y-%m-%d}"]}


def _bonus():
    """bonus.ipynb (its first cell: load_bonus_rounds, all dates): the category table's words
    and word lengths (cell 5, MIN_ROUNDS 50, '(no category)' left out as scene 14), by puzzles;
    the success rate by 5% band of the puzzle showing after the contestant's letters (cell 30,
    `all_rounds_bin_rate`), checked against the notebook's saved round count."""
    from bonus_analysis import (load_filtered, success_by_category, all_rounds_bin_rate,
                                after_letters_rounds, board_stats)
    bonus, _ = load_filtered()          # its cells 1-2: the board must match the answer
    t = success_by_category(bonus, None, None, BONUS_MIN_ROUNDS)
    t = t[t.index != NO_CATEGORY].sort_values("rounds", ascending=False, kind="stable")
    got = (float(t.loc["ON THE MAP", "avg_words"]), float(t.loc["ON THE MAP", "avg_word_length"]))
    assert got == BONUS_WORDS_NOTEBOOK, f"ON THE MAP: {got}"
    words = [[c, int(r["rounds"]), float(r["avg_words"]), float(r["avg_word_length"])]
             for c, r in t.iterrows()]
    _, after_df = after_letters_rounds(bonus)
    n = len(board_stats(after_df, "board_after"))
    assert n == BONUS_SHARE_ROUNDS, f"{n} rounds after the contestant's letters"
    rate = all_rounds_bin_rate(bonus)
    return {"words": words, "share_rounds": n,
            "share": [{"band": int(b), "rate": float(v)} for b, v in rate.items()]}


def _bonus_sets():
    """Scene 16's run (bonus_patterns_data.context): the top LEAD_N sets with 3 consonants
    and with the Wild Card's 4, each at its own best threshold, ranked unrounded (16e's
    `_top_sets`); and the predictable patterns (16f's `predictable` + `sure_rows`) of
    OCDP and OCDHP at theirs, the two sets the user named."""
    sys.path.insert(0, str(ROOT / "animations" / "assets"))
    import bonus_patterns_data as bpd
    ctx = bpd.context()
    top = bpd._top_sets(ctx["search"], ctx["score"], n=LEAD_N)
    sure = {}
    for letters in SURE_SETS:
        rows = top[str(len(letters) - 1)]
        share = next(r["threshold"] for r in rows if r["letters"] == letters)
        _, listing = bpd.predictable(letters, share, ctx)
        sure[letters] = {"threshold": share, "rows": bpd.sure_rows(listing)}
    cached = json.loads((ROOT / "animations" / "assets" / "bonus_patterns_cache.json").read_text())
    assert top["3"][:5] == cached["top"]["3"] and top["4"][:5] == cached["top"]["4"], \
        "the top 5 differ from scene 16's"
    assert sure["OCDP"]["rows"] == cached["sure"], "OCDP's patterns differ from 16f's"
    return {"run": ctx["run"].name, "top": top, "sure": sure}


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
    # the whole top 5 of every length, except one-letter words: just A and I there, the
    # 1% cut kept for that row only (the user, 2026-11-19)
    words_by_length = {str(n): [[w, p] for w, p in ws]
                       for n, ws in LP.words_by_length(answers.tolist(), min_pct=0).items()}
    words_by_length["1"] = [[w, p] for w, p in
                            LP.words_by_length(answers.tolist(), lengths=[1])[1]]

    tiers = json.loads(TIER_CACHE.read_text())["tiers"]
    letters = "".join(l for l, (name, _) in zip(tiers["letters"], tiers["names"])
                      if name in ("TOP", "HIGH"))
    one_letter = LP.count_one_letter(answers.tolist(), letters, min_affix=MIN_AFFIX_LETTERS,
                                     ngram_sizes=NGRAM_SIZES, min_count=MIN_APPEARANCES,
                                     min_apostrophe=MIN_APOSTROPHE, dominant_share=DOMINANT_SHARE)
    base = {1: _tables(LP, one_letter, 1, MIN_PCT), 2: _tables(LP, one_letter, 2, MIN_PCT_TOP2)}
    patterns = {}
    for card, (top_n, what, whole) in CARDS.items():
        if card in CUTS:
            pct = CUTS[card]
            rows = _rows(base[top_n], what, whole, top_n)
            if what == "next":
                shown = {(r["pattern"], r["called"])
                         for r in _rows(base[top_n], "word", whole, top_n)}
                rows = [r for r in rows if (r["pattern"], r["called"]) not in shown]
            rows = [r for r in rows if r["options"][0][1] >= pct]
            if card in BASE_RATE_CARDS:
                for r in rows:
                    r["base_pct"] = _base_rate(fg, by_len, by_shape, r["pattern"],
                                               r["options"][0][0])
                rows = [r for r in rows if r["base_pct"] < BASE_RATE_MAX]
        else:
            rows = _rows(base[top_n], what, whole, top_n)
            pct = MIN_PCT if top_n == 1 else MIN_PCT_TOP2
            if top_n == 2:
                # a top-two row whose top answer alone reaches the word table's % but
                # misses its count (YOU'RE, 76% of 107) is left out (the user, 2026-11-19)
                rows = [r for r in rows if r["options"][0][1] < MIN_PCT]
        patterns[card] = {"min_pct": pct, "rows": rows}

    categories = _categories(calls)

    return {"n_puzzles": len(answers), "letters_called": letters,
            "categories": categories,
            "margins": _margins(), "who_wins": _who_wins(regular),
            "wins_this_turn": _wins_this_turn(regular, _who_wins(regular)),
            "unshown": _unshown(),
            "round1": _round1_example(), "celebrity": _celebrity_pie(),
            "bonus": _bonus(), "bonus_sets": _bonus_sets(),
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
    print(f"categories: {c['n_puzzles']:,} puzzles; {len(c['frequency'])} with {CAT_COUNTS_MIN}+;"
          f" top {c['frequency'][:3]}")
    print("top letters:", c["top_letters"][0])
    print("same letter:", c["same_letter"][:3], "crossing:", [(l, n, round(p, 2)) for l, n, p in c["crossing"][:3]])
    for card, d in data["patterns"].items():
        print(f"{card}: {len(d['rows'])} rows at {d['min_pct']}%")
    for m in data["margins"]:
        print(f"after {m['after']}: {m['players']} players, a {m['a']:.4f} b {m['b']:.4f}, "
              f"{len(m['bands'])} bands")
    print("who wins:", [(b["band"], round(100 * b["rate"], 1), b["starts"]) for b in data["who_wins"]])
    print("wins this turn:", [(b["band"], round(100 * b["rate"], 1), b["starts"]) for b in data["wins_this_turn"]])
    r1 = data["round1"]
    print(f"round 1: ep{r1['episode_id']} {r1['air_date']}, {r1['games_with_all_three']} of "
          f"{r1['games_searched']} games; winners {[v['winner'] for v in r1['visits']]}")
    b = data["bonus"]
    print("bonus words:", b["words"][:3], f"; share bands {len(b['share'])} over {b['share_rounds']}")
    s = data["bonus_sets"]
    for k, rows in s["top"].items():
        print(f"top {k}:", [(r["letters"], r["threshold"], round(r["ewma"], 1)) for r in rows])
    for k, v in s["sure"].items():
        print(f"sure {k} @ {v['threshold']}: {len(v['rows'])} patterns")
    c = data["celebrity"]
    print(f"celebrity: {c['rounds']} rounds ({c['dropped']} dropped), {c['dates']}, "
          f"RSTLNE {100 - c['pie']['other']:.1f}%")
