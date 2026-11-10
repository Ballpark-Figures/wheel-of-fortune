"""Scene 15's numbers: how much of a puzzle R, S, T, L, N and E cover, and the bonus round's
letters over time.

Each value from the math pipeline, nothing new computed here:

  pies     -- each of R, S, T, L, N, E as a % of all letters (15i-k), and Other, the rest:
              english  `next_letter.letter_shares` over hangman's word list, each word's letters
                       weighted by its frequency (`hangman_weights`, round(10 ** zipf), the
                       user's approval 2026-11-10). No saved figure to check against: printed.
              regular  `letter_shares` over every regular puzzle's answer, once a puzzle, no
                       final spin, all dates: regular.ipynb's "Letters by appearance and by
                       frequency" (cell 23), checked against its saved output.
              bonus    the last window of bonus.ipynb's letters in the answers (cell 17,
                       `bonus_analysis.window_shares` weighted by letters), the window ending
                       BONUS_PIE_END (the user's: the last 5 years, the VO's "below 30%"),
                       checked against its saved output.
  lines    -- 15n-r's charts, WINDOW-year windows by their last year (the user's):
              guesses      bonus.ipynb cell 15: a letter's % of the rounds whose base pick
                           (three consonants and a vowel, the Wild Card letter out; `base_pick`)
                           chose it, every choosable consonant and vowel
              appearances  bonus.ipynb cell 17: a letter's % of the window's answer letters
              Both over `load_filtered`'s rounds with an air date; checked against the
              notebook's saved output.

Run it to refresh the committed cache (needs math/'s local data and the hangman repo):
    .venv/bin/python animations/assets/bonus_letters_data.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "bonus_letters_cache.json"

GIVEN = list("RSTLNE")                 # the pies' six, in the script's order
WINDOW = 5                             # the notebook's TOP_WINDOW; the script's "5-Year"
BONUS_PIE_END = 2026                   # the bonus pie's window: 2022-2026 (the user's)

# the notebooks' saved output (2026-11-10)
REGULAR_PUZZLES, REGULAR_LETTERS = 18_586, 409_903
REGULAR_PCT = {"E": 11.20, "T": 7.86, "N": 7.25, "R": 6.69, "S": 6.38, "L": 4.82}   # 2 dp
BONUS_PUZZLES, BONUS_LETTERS = 6_162, 66_472
BONUS_PIE_PCT = {"E": 7.2, "R": 4.5, "N": 6.2, "L": 3.3, "T": 5.2, "S": 3.3}       # 1 dp
PICK_ROUNDS = 6_036
PICK_PCT = {(1996, "C"): 71.4, (1996, "M"): 65.0, (1996, "D"): 62.6, (1996, "A"): 54.0,
            (1996, "O"): 28.3, (2026, "C"): 53.6, (2026, "M"): 53.3, (2026, "D"): 49.6,
            (2026, "H"): 36.0, (2026, "A"): 44.0, (2026, "O"): 39.9}
APPEAR_PCT = {(1996, "C"): 4.5, (1996, "B"): 3.9, (1996, "H"): 3.7, (1996, "M"): 3.0,
              (2026, "G"): 4.4, (2026, "H"): 4.0, (2026, "D"): 3.4, (2026, "M"): 2.5}


def _pie(shares):
    """The six as % of all letters, and Other, the rest."""
    six = {l: float(shares[l]) for l in GIVEN}
    return {**six, "other": 100 - sum(six.values())}


def build():
    sys.path.insert(0, str(MATH))
    from next_letter import letter_shares, hangman_weights
    from load import load_regular_calls
    from bonus_analysis import (load_filtered, window_shares, base_pick, answer_letters,
                                PICK_CONSONANTS, PICK_VOWELS)

    # English text
    words = hangman_weights()
    english, _ = letter_shares(list(words), list(words.values()))

    # regular rounds (regular.ipynb cells 4 and 23, all dates, no final spin)
    calls = load_regular_calls()
    answers = calls[~calls["final_spin"]].drop_duplicates(["episode_id", "round_label"])["answer"]
    regular, n_letters = letter_shares(answers)
    assert (len(answers), int(n_letters)) == (REGULAR_PUZZLES, REGULAR_LETTERS), \
        f"regular: {len(answers):,} puzzles, {int(n_letters):,} letters"
    for l, v in REGULAR_PCT.items():
        assert round(regular[l], 2) == v, f"regular {l}: {regular[l]:.2f}, notebook {v}"

    # the bonus round (bonus.ipynb cells 15 and 17, all dates)
    bonus, _ = load_filtered()
    ap = bonus[bonus["air_date"].notna()]
    in_answer = [answer_letters(a) for a in ap["answer"]]
    n = [len(x) for x in in_answer]
    assert (len(ap), sum(n)) == (BONUS_PUZZLES, BONUS_LETTERS), f"bonus: {len(ap):,}, {sum(n):,}"
    appear = window_shares(ap["air_date"], in_answer, WINDOW, weights=n)
    for l, v in BONUS_PIE_PCT.items():
        got = appear[BONUS_PIE_END].get(l, 0.0)
        assert round(float(got), 1) == v, f"bonus pie {l}: {got:.1f}, notebook {v}"
    for (y, l), v in APPEAR_PCT.items():
        assert round(float(appear[y][l]), 1) == v, f"appearances {l} to {y}: {appear[y][l]:.1f}"

    picked = [base_pick(p, w) for p, w in zip(ap["picks"], ap["wild_card_pick"])]
    keep = [b is not None for b, _ in picked]
    pk = ap[keep]
    base = [b for b, _ in picked if b is not None]
    assert len(pk) == PICK_ROUNDS, f"{len(pk):,} rounds with a base pick"
    cons = window_shares(pk["air_date"], [c for c, v in base], WINDOW)
    vows = window_shares(pk["air_date"], [[v] for c, v in base], WINDOW)
    for (y, l), v in PICK_PCT.items():
        got = (vows if l in PICK_VOWELS else cons)[y][l]
        assert round(float(got), 1) == v, f"guesses {l} to {y}: {got:.1f}, notebook {v}"

    ends = sorted(appear)
    assert ends == sorted(cons) == sorted(vows), "the charts' windows differ"
    series = lambda share, letters: {l: [round(float(share[y].get(l, 0.0)), 3) for y in ends]
                                     for l in letters}
    out = {"pies": {"english": _pie(english), "regular": _pie(regular),
                    "bonus": _pie(appear[BONUS_PIE_END])},
           "bonus_pie_years": [BONUS_PIE_END - WINDOW + 1, BONUS_PIE_END],
           "lines": {"window": WINDOW, "ends": [int(y) for y in ends],
                     "guess_cons": series(cons, PICK_CONSONANTS),
                     "guess_vowels": series(vows, PICK_VOWELS),
                     "appear_cons": series(appear, PICK_CONSONANTS),
                     "appear_vowels": series(appear, PICK_VOWELS)}}
    CACHE.write_text(json.dumps(out, indent=1) + "\n")
    return out


def load():
    return json.loads(CACHE.read_text())


if __name__ == "__main__":
    d = build()
    for name, pie in d["pies"].items():
        six = sum(v for k, v in pie.items() if k != "other")
        print(f"{name:<8} RSTLNE {six:.1f}%: " + ", ".join(f"{k} {v:.2f}" for k, v in pie.items()))
    L = d["lines"]
    print(f"windows of {L['window']} years ending {L['ends'][0]}-{L['ends'][-1]}")
    for key in ("guess_cons", "guess_vowels", "appear_cons", "appear_vowels"):
        print(key)
        for l, v in L[key].items():
            print(f"  {l} " + " ".join(f"{x:5.1f}" for x in v))
