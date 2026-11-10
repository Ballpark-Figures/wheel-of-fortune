"""Scene 13's numbers: the final spin.

Each value from its notebook or module, nothing new computed here:

  rounds -- 13b's "Rounds per game": final_spin.ipynb's "Main-game puzzles per game" (the
            count asked for in chat 2026-11-09, games.main_puzzles over games.keep), the S18-on
            games (the user's, 2026-11-10) in the four bins 3 or fewer / 4 / 5 / 6 or more
            (the user's). Asserted against that chat's printed S18-on row.
  calls  -- the letters on THE FINAL COUNTDOWN (the script's), each the likeliest of its kind
            under the pattern rates 05, 07, 09 and 12 call letters with (next_letter.PatternRates
            over first_guess.puzzle_answers, with hangman's fallback; vowel_strategy_data's
            `_steps`): 13d the likeliest consonant on the empty board, 13e the likeliest vowel
            (the script's "first vowel guess"), then the likeliest consonant each time until one
            consonant of the answer is left (13f, misses kept: the user's), and that one (13g).
            Each call's seat in turn from yellow (yellow, blue, red: 12's order), its copies,
            and whether it is a hit, asserted against the answer.
  value  -- the $600 landing (the script's) + $1,000 (the rule, final_spin.ipynb's FS_BONUS
            note): $1,600 a consonant copy; vowels free.

Run it to refresh the committed cache (a minute or so; needs math/'s local data):
    .venv/bin/python animations/assets/final_spin_data.py
"""
import json
import pathlib
import sys
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "final_spin_cache.json"

PUZZLE = "THE FINAL COUNTDOWN"         # the script's
CATEGORY = "SONG LYRICS"               # the script's
LANDING = 600                          # 13c: the script's
BONUS = 1000                           # the final spin's $1,000 a consonant
SEATS = ["yellow", "blue", "red"]      # the turn order from the spinner (12's NEXT)
BINS = [("3 or fewer", lambda n: n <= 3), ("4", lambda n: n == 4), ("5", lambda n: n == 5),
        ("6 or more", lambda n: n >= 6)]
CHAT_S18 = {"3 or fewer": 1, "4": 3877, "5": 1082, "6 or more": 101 + 5}   # 2026-11-09


def rounds():
    import games
    s18 = Counter(games.main_puzzles(g) for g in games.load_games()
                  if games.keep(g) and (g.get("season") or 0) >= 18)
    bins = {name: sum(v for n, v in s18.items() if test(n)) for name, test in BINS}
    assert bins == CHAT_S18, bins
    n = sum(bins.values())
    return {"games": n, "bins": [{"label": k, "games": v, "pct": 100 * v / n}
                                 for k, v in bins.items()]}


def calls():
    import next_letter as N
    from bonus_analysis import answer_words
    from first_guess import puzzle_answers
    from load import load_regular_calls
    from vowel_strategy_data import _steps

    data = load_regular_calls()
    rates = N.PatternRates([w for a in puzzle_answers(data[~data["final_spin"]])
                            for w in answer_words(a) or []], fallback=N.hangman_weights())
    words = answer_words(PUZZLE)
    present = set().union(*map(N.letter_set, words))
    vowels = set("AEIOU")
    of = lambda keep: (lambda c: [l for l in N.LETTERS if l not in c and keep(l)])
    consonant, vowel = of(lambda l: l not in vowels), of(lambda l: l in vowels)
    left = lambda c: len(present - vowels - set(c))
    first = _steps(rates, words, [], consonant, lambda c: len(c) == 1)
    e = _steps(rates, words, [first[0]["pick"]], vowel, lambda c: len(c) == 2)
    called = [first[0]["pick"], e[0]["pick"]]
    rest = _steps(rates, words, called, consonant, lambda c: left(c) == 0)
    steps = first + e + rest
    assert steps[1]["pick"] in vowels and all(s["pick"] not in vowels for s in rest)
    assert left([s["pick"] for s in steps[:-1]]) == 1 and steps[-1]["hit"], "13g's letter"
    spaces = [ch for w in words for ch in w if ch in N.LETTERS]
    out = []
    for k, s in enumerate(steps):
        l = s["pick"]
        assert s["hit"] == (l in present)
        out.append({"letter": l, "seat": SEATS[k % 3], "hit": s["hit"],
                    "copies": spaces.count(l), "chance": s["chances"][l], "tie": s["tie"],
                    "fallback": s["fallback"]})
    return out


def build():
    sys.path.insert(0, str(MATH))
    sys.path.insert(0, str(HERE))
    out = {"puzzle": PUZZLE, "category": CATEGORY, "landing": LANDING,
           "value": LANDING + BONUS, "rounds": rounds(), "calls": calls()}
    CACHE.write_text(json.dumps(out, indent=1) + "\n")
    return out


def load():
    return json.loads(CACHE.read_text())


if __name__ == "__main__":
    d = build()
    r = d["rounds"]
    print(f"Rounds per game, S18 on ({r['games']:,} games; final_spin.ipynb, games.main_puzzles): "
          + ", ".join(f"{b['label']} {b['games']:,} ({b['pct']:.1f}%)" for b in r["bins"]))
    print(f"{d['puzzle']}: " + " ".join(
        f"{c['seat'][0]}:{c['letter']}{'' if c['hit'] else ' MISS'}"
        f"{'x' + str(c['copies']) if c['copies'] > 1 else ''}{' (tie)' if c['tie'] else ''}"
        f"{' *' if c['fallback'] else ''}" for c in d["calls"])
          + f"  (next_letter.PatternRates; * hangman's list); ${d['value']:,} a consonant")
