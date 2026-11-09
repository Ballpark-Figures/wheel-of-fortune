"""Scene 07's numbers for its second half (07j-s): when to start buying vowels.

Every value comes from math/vowel_strategy.py, the regular-play notebook's "Winning the round
after each strategy" (its default settings: the S44 Round 1 wheel, the MDW not taken, no prize
wedge, solving partway through, stopping after the 7th consonant, the value of winning over the
last 5 years of Round 1s):

  strategies -- one per bar of "Performance by Strategy", in the x-axis's order: consonants to
                start 1-6 ("All letters after consonant N"), then All ("Consonants only").
                Each: P(win the round), spent on vowels, and expected winnings under the MEAN and
                the MEDIAN value of winning the round. The bar's three parts (the user's, 07p):
                Average Winnings = P(win) x (value - vowels), Chance of Losing = (1 - P(win)) x
                (value - vowels), Vowel Cost = vowels; they sum to the value.
  value      -- what winning Round 1 is worth WITHOUT the vowels the solver bought, the mean
                ($5,562, 07j's bar, "Average Consonant Earnings") and the median (07s).
  puzzle     -- THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG, PHRASE (the user's, 2026-11-07,
                replacing the script's LIKE AND SUBSCRIBE, whose first call missed), on 05's letter bars
                (tier_list_data.greedy's steps: the same pattern rates, next_letter.PatternRates, that
                pick the strategy's letters; checked against the notebook's letter walk). A
                word whose pattern no puzzle word has takes its rates from hangman's
                frequency-weighted list (next_letter.hangman_weights, the user's rule
                2026-11-06); each step lists those words in `fallback`:
                  any    -- 07m: strategy 1 (consonant first, then the likeliest letter of all),
                            to five letters
                  consonants -- 07n-o: back to one letter, then the likeliest CONSONANT each
                            time until every consonant is up; each step's bars are over all
                            26 letters (07n shows the vowels faded); a last entry, pick
                            None, holds the chances once every consonant is up (07t)

Run it to refresh the committed cache (about a minute; needs math/'s local data):
    .venv/bin/python animations/assets/vowel_strategy_data.py

Or try candidate puzzles, writing nothing: both of 07m-o's letter sequences for each, a missed
letter in brackets, a * on a call where some word's rates came from the fallback, and where a
board reaches a pattern neither list has:
    .venv/bin/python animations/assets/vowel_strategy_data.py --try "PHRASE ONE" "PHRASE TWO"
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "vowel_strategy_cache.json"

PUZZLE = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"   # the user's (2026-11-07)
LINES = "THE QUICK\nBROWN FOX\nJUMPS OVER\nTHE LAZY DOG"   # board.layout's own split of it
CATEGORY = "PHRASE"                 # the user's (2026-11-07)
ANY_LETTERS = 5                     # "continuing until 5 letters have been chosen" (07m)
VALUE_YEARS, VALUE_ROUNDS = 5, [1]  # the notebook's defaults
LAST_CONSONANT = 7
# the bars' order on "Consonants to Start" (07u-x): 1 to 6, then All (consonants only;
# the user named it All, 2026-11-09, over Never)
BARS = [(str(k), f"All letters after consonant {k}") for k in range(1, 7)] + [("All", "Consonants only")]


def _steps(rates, words, called, allowed, done, shown=None, stopped=None):
    """From `called`, the likeliest letter of `allowed` each time until `done(called)`: one entry
    per call, as tier_list_data.greedy writes them, with every uncalled letter of `shown`
    (default `allowed`)'s chance and parts. A board no past word matches raises
    next_letter.NoHistory, unless `stopped` is a list: the error goes in it and the steps so far
    are returned."""
    import next_letter as N

    present = set().union(*map(N.letter_set, words))
    called, steps = list(called), []
    while not done(called):
        allowed_now = allowed(called)
        shown_now = shown or allowed_now
        before = set(rates.fallback_used)
        try:
            ch = rates.chances(words, frozenset(called), shown_now)
            parts = rates.parts(words, frozenset(called), shown_now)
            pick, tie, _ = rates.best_letter(words, frozenset(called), allowed_now)
        except N.NoHistory as e:
            if stopped is None:
                raise
            stopped.append(e)
            break
        steps.append({"called_before": "".join(called), "chances": ch, "parts": parts,
                      "pick": pick, "tie": tie, "hit": pick in present,
                      "fallback": sorted({w for w, _ in rates.fallback_used - before})})
        called.append(pick)
    return steps


def build():
    sys.path.insert(0, str(MATH))
    sys.path.insert(0, str(HERE))
    import vowel_strategy as vs
    import next_letter as N
    from bonus_analysis import answer_words

    regular, att, answers, top, walk, all_words = vs.notebook_inputs()
    models = vs.fit_models(regular, att, True)
    _, q_lose, q_bankrupt = vs.lose_shares(False)
    strategies = vs.win_strategies(LAST_CONSONANT)
    ends, vowels = vs.play_out(answers, top, walk.play, strategies, models["can_solve"], q_lose,
                               q_bankrupt, 1 / 24, False, False)
    vs.add_win(ends, models["control_model"], models["start_model"], len(answers))
    value = {}
    for stat in ("mean", "median"):
        v, n, _, start, end, *_ = vs.round_value(VALUE_YEARS, VALUE_ROUNDS, False, stat)
        value[stat] = {"value": float(v), "rounds": n, "from": str(start), "to": str(end)}
    tables = {stat: vs.strategy_table(ends, vowels, len(answers), value[stat]["value"])
              for stat in value}
    bars = []
    for label, name in BARS:
        row = tables["mean"].loc[name]
        vowels = float(row["spent on vowels $"])
        winnings = {s: float(tables[s].loc[name, "expected winnings $"]) for s in value}
        bars.append({"label": label, "strategy": name,
                     "p_win": float(row["P(win the round) %"]) / 100,
                     "vowel_cost": vowels, "winnings": winnings,
                     # the bar's three parts, bottom to top (07p's), summing to the value
                     "parts": {s: {"winnings": winnings[s],
                                   "losing": value[s]["value"] - vowels - winnings[s],
                                   "vowels": vowels} for s in value}})

    # the puzzle: 05's greedy is the strategy's letter walk (checked here on this puzzle)
    rates = N.PatternRates(all_words, fallback=N.hangman_weights())
    words = answer_words(PUZZLE)
    present = set().union(*map(N.letter_set, words))
    consonants_up = {l for l in present if l in N.CONSONANTS}
    # 07m: the first call from the consonants, every later one from all 26 (05's greedy)
    any_steps = _steps(rates, words, [], lambda c: N.CONSONANTS if not c else N.LETTERS,
                       lambda c: len(c) == ANY_LETTERS)
    # 07n-o: back to the first letter, then consonants until every consonant is up
    cons_steps = [any_steps[0]] + _steps(rates, words, [any_steps[0]["pick"]], lambda c: N.CONSONANTS,
                                         lambda c: consonants_up <= set(c), shown=N.LETTERS)
    # 07t: the chances once every consonant is up, no letter called from them, so the last
    # consonant's row leaves as every other called row does (the user, 2026-11-07)
    called = frozenset(s["pick"] for s in cons_steps)
    before = set(rates.fallback_used)
    cons_steps.append({"called_before": "".join(s["pick"] for s in cons_steps),
                       "chances": rates.chances(words, called, N.LETTERS),
                       "parts": rates.parts(words, called, N.LETTERS),
                       "pick": None, "tie": False, "hit": None,
                       "fallback": sorted({w for w, _ in rates.fallback_used - before})})
    # checked against the notebook's walk, which has no fallback: up to its first missed letter
    # and the last consonant before a step that needed the fallback
    for steps, open_after in ((any_steps, 1), (cons_steps, None)):
        picks = [s["pick"] for s in steps]
        upto = next((i for i, s in enumerate(steps) if s["fallback"]), len(steps))
        cap = sum(p in N.CONSONANTS for p in picks[:upto])
        walked = walk.play(words, present, picks[0], open_after, cap)[0]
        n = min(len(walked), upto)
        assert n and walked[:n] == picks[:n], (walked, picks)

    out = {"value": value, "bars": bars,
           "puzzle": {"puzzle": PUZZLE, "lines": LINES, "category": CATEGORY, "words": words,
                      "any": any_steps, "consonants": cons_steps}}
    CACHE.write_text(json.dumps(out, indent=1) + "\n")
    return out


def load():
    return json.loads(CACHE.read_text())


def try_puzzles(puzzles):
    sys.path.insert(0, str(MATH))
    import next_letter as N
    from bonus_analysis import answer_words
    from first_guess import puzzle_answers
    from load import load_regular_calls

    calls = load_regular_calls()
    rates = N.PatternRates([w for a in puzzle_answers(calls[~calls["final_spin"]])
                            for w in answer_words(a) or []], fallback=N.hangman_weights())
    for puzzle in puzzles:
        words = answer_words(puzzle.upper())
        present = set().union(*map(N.letter_set, words))
        consonants_up = {l for l in present if l in N.CONSONANTS}
        for name, allowed, done in (
                ("07m", lambda c: N.CONSONANTS if not c else N.LETTERS, lambda c: len(c) == ANY_LETTERS),
                ("07n-o", lambda c: N.CONSONANTS, lambda c: consonants_up <= set(c))):
            stopped = []
            steps = _steps(rates, words, [], allowed, done, stopped=stopped)
            end = f"  stops: {stopped[0]}" if stopped else ""
            calls_ = " ".join((s["pick"] if s["hit"] else f"[{s['pick']}]") + ("*" if s["fallback"] else "")
                              for s in steps)
            print(f"{puzzle.upper():<26} {name:<6} {calls_}{end}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--try"]:
        try_puzzles(sys.argv[2:])
        sys.exit()
    d = build()
    for stat, v in d["value"].items():
        print(f"value of winning Round 1 without vowels, {stat}: ${v['value']:,.2f} "
              f"over {v['rounds']:,} solved rounds aired {v['from']} to {v['to']}")
    print(f"{'bar':>6}  {'P(win)':>7}  {'vowels':>8}  {'winnings (mean)':>15}  {'winnings (median)':>17}")
    for b in d["bars"]:
        print(f"{b['label']:>6}  {100 * b['p_win']:6.2f}%  ${b['vowel_cost']:7.2f}  "
              f"${b['winnings']['mean']:14,.2f}  ${b['winnings']['median']:16,.2f}")
    p = d["puzzle"]
    for key in ("any", "consonants"):
        print(f"{p['puzzle']} {key}: " + " ".join(s["pick"] if s["hit"] else f"[{s['pick']}]"
                                                for s in p[key] if s["pick"]))
