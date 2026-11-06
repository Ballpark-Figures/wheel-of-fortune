"""Scene 03's numbers: the first guess from word structure.

Every value comes from math/first_guess.py (the model moved out of regular.ipynb, which the
notebook also imports) over the notebook's puzzles: load.load_regular_calls(), final-spin
puzzles set aside, no date filter. Written to the committed first_guess_cache.json so the
render never reads math/.

  n_puzzles, n_episodes       -- puzzles and distinct episodes in that set (a)
  first_puzzle                -- the earliest air date's lowest-numbered round (a)
  answers                     -- every puzzle's answer, by air date then round: the
                                 grid's boards, the first is first_puzzle (a, b)
  six_word                    -- the first of them that is one 6-letter word, and its
                                 index: the board b zooms in on (the user's call)
  by_length                   -- top 5 letters by % of words of each length 1-10 containing
                                 them, words without an apostrophe (d, e)
  example                     -- EXAMPLE_PHRASE's words through the model: each letter's
                                 stacked parts per word, top 10 letters and top 10
                                 consonants (f-h); the phrase is the script's clue
  top_consonant               -- the model's top consonant over every puzzle, T / N / R / S
                                 and the rest as other (j-m)
  examples                    -- per letter, the most recent puzzle meeting the script's
                                 criterion whose model top consonant is that letter, with no
                                 punctuation but IT'S's apostrophe (j, k, l, n)
  shapes                      -- per apostrophe shape: words, the top letter and %, and the
                                 words above PIE_MIN of the shape (p-x)

Run it to refresh the cache (needs math/'s local data):
    .venv/bin/python animations/assets/first_guess_data.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "first_guess_cache.json"

LENGTHS = range(1, 11)       # 03e's table (the user's call, 2026-11-05)
TOP_PER_LENGTH = 5
EXAMPLE_PHRASE = "A GIVEN PUZZLE"
TOP_SHOWN = 10
PIE_MIN = 5.0                # a word gets its own slice above this % (the user's call)
PIE_LETTERS = ["T", "N", "R", "S"]
SHAPES = ["_'_", "__'_", "___'_", "____'_", "_____'_", "______'_", "_______'_",
          "_'__", "__'__", "___'__", "____'__"]


def _criteria(fg):
    """The script's example puzzle for each top consonant (03j, k, l, n)."""
    def lens(ws):
        return [fg.n_letters(w) for w in ws if fg.letter_set(w)]
    return {
        "T": lambda ws: 3 in lens(ws) and 4 in lens(ws),
        "N": lambda ws: sum(n >= 7 for n in lens(ws)) >= 2,
        "R": lambda ws: 5 in lens(ws) and 6 in lens(ws),
        "S": lambda ws: "IT'S" in ws,
    }


def _plain(answer, letter):
    """No punctuation but the one the example is about: letters and spaces only, except
    the S puzzle's IT'S (the user's call, 2026-11-05)."""
    if letter == "S":
        answer = answer.replace("IT'S", "ITS", 1)
    return all(ch.isalpha() or ch == " " for ch in answer)


def build():
    sys.path.insert(0, str(MATH))
    sys.path.insert(0, str(HERE.parent))
    import first_guess as fg
    from bonus_analysis import answer_words
    from load import load_regular_calls
    from assets.board import layout

    calls = load_regular_calls()
    regular = calls[~calls["final_spin"]]
    puzzles = fg.puzzles(regular).reset_index(drop=True)
    answers = fg.puzzle_answers(regular).reset_index(drop=True)
    all_words, by_len, by_shape = fg.word_groups(answers)

    ordered = puzzles.sort_values(["air_date", "round_label"], kind="stable")
    first = ordered.iloc[0]
    answers = [a.upper() for a in ordered["answer"]]
    six_word = next(({"index": i, "answer": a} for i, a in enumerate(answers)
                     if a.isalpha() and len(a) == 6), None)

    by_length = {str(n): [[l, v] for l, v in fg.ranked(fg.shares(by_len[n]))[:TOP_PER_LENGTH]]
                 for n in LENGTHS}

    words = answer_words(EXAMPLE_PHRASE)
    stacked = fg.stacked_chances(words, fg.rates(by_len, fg.LETTERS),
                                 fg.rates(by_shape, fg.LETTERS), fg.LETTERS)
    order = sorted(fg.LETTERS, key=lambda c: (-sum(stacked[c]), c))
    cons = [c for c in order if c in fg.CONSONANTS]
    example = {"phrase": EXAMPLE_PHRASE, "words": words,
               "top": [[c, stacked[c]] for c in order[:TOP_SHOWN]],
               "top_consonants": [[c, stacked[c]] for c in cons[:TOP_SHOWN]]}

    top, ties, _ = fg.top_letters(answers, by_len, by_shape, fg.CONSONANTS)
    n = len(top)
    pie = [[l, 100 * top.count(l) / n] for l in PIE_LETTERS]
    pie.append(["other", 100 * sum(t not in PIE_LETTERS for t in top) / n])

    crit = _criteria(fg)
    examples = {}
    recent = puzzles.assign(top=top).sort_values(["air_date", "round_label"],
                                                 ascending=[False, True])
    for letter, ok in crit.items():
        for _, p in recent.iterrows():
            ws = answer_words(p["answer"].upper()) or []
            if p["top"] != letter or not ok(ws) or not _plain(p["answer"].upper(), letter):
                continue
            try:
                layout(p["answer"].upper())
            except ValueError:
                continue
            examples[letter] = {"answer": p["answer"].upper(), "category": p["category"],
                                "air_date": f"{p['air_date']:%Y-%m-%d}",
                                "episode_id": int(p["episode_id"]),
                                "round": p["round_label"]}
            break

    shapes = {}
    for s in SHAPES:
        counts = fg.shape_word_counts(all_words, s)
        total = sum(counts.values())
        letter, pct = fg.ranked(fg.shares(by_shape[s]))[0]
        big = [[w, 100 * c / total] for w, c in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
               if 100 * c / total > PIE_MIN]
        shapes[s] = {"words": total, "top_letter": letter, "top_pct": pct, "pie": big,
                     "pie_other": 100 - sum(v for _, v in big)}

    return {"n_puzzles": n, "n_episodes": int(puzzles["episode_id"].nunique()),
            "top_consonant_ties": ties,
            "first_puzzle": {"answer": first["answer"].upper(), "category": first["category"],
                             "air_date": f"{first['air_date']:%Y-%m-%d}",
                             "episode_id": int(first["episode_id"]), "round": first["round_label"]},
            "answers": answers,
            "six_word": six_word,
            "by_length": by_length, "example": example, "top_consonant": pie,
            "examples": examples, "shapes": shapes}


def load():
    return json.loads(CACHE.read_text())


if __name__ == "__main__":
    data = build()
    CACHE.write_text(json.dumps(data, indent=1) + "\n")
    print(json.dumps(data, indent=1))
