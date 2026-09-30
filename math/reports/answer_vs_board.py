"""Do the answers AGREE with the boards the recaps printed? A standing report.

The CHECK itself lives in `extract_answers` (`board_contradicts`, `board_omits_number`),
which is also what writes the flags into `answers.csv`. This script only reports over the
corpus, so there is ONE definition rather than two that drift apart -- an earlier version
of this file carried its own positional comparison and disagreed with the extractor's
once the extractor's got better.

Its history is worth keeping, because every refinement changed the answer by an order of
magnitude and each earlier number would have been reported as fact:

  raw positional compare            1,831 rows (3.83%)  -- mostly punctuation
  + fold dashes/quotes/trailing `.`   159 rows (0.33%)
  + fold `/`, the board's LINE BREAK   36 rows (0.08%)
  + compare WORDS and LETTERS, not      2 rows with genuinely wrong letters,
    punctuation POSITIONS               plus two classes worth separating

The two real classes it ends up with:
  * `answer_omits_number_cell` -- the board prints `#` per digit and the harvested answer
    drops the numeric WORD, so `THERE ARE # SIDES TO A PENTAGON` becomes `THERE ARE SIDES
    TO A PENTAGON`. Genuinely incomplete, and NOT recoverable from the board, which shows
    only how many digits there were. Needs the prose or outside knowledge.
  * `board_word_breaks_differ` -- identical letters, different segmentation
    (`FOOTLONG HOTDOG` vs `_OOT__NG H_T _OG`). Not a claim that either side is wrong, but
    it matters for `n_letters` and for reconstructing a board.

And the class it CANNOT see: where the differing letter is BLANK on the board, the mask
cannot choose. Ep 48422's answer was the contestant's MISSOLVE (`...I MARRIED` for
`...I CARRIED`) and its board reads `__RRIED`, so both fit. The upper bound on that class
is the 2,756 rounds (10.0%) that narrate a wrong guess at all.
"""
import collections
import csv
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from extract_answers import (  # noqa: E402
    _board_words, board_contradicts, board_omits_number)

ANSWERS = pathlib.Path(__file__).resolve().parent.parent / "data/shared/answers.csv"


def main():
    v = collections.Counter()
    by_season = collections.Counter()
    letter_defects = []
    for r in csv.DictReader(ANSWERS.open(encoding="utf-8")):
        ans, board = r["answer"], r["board_at_solve"]
        v["rows"] += 1
        if not board:
            v["no board_at_solve -- unchecked"] += 1
            continue
        if board_omits_number(ans, board):
            v["answer omits a number cell the board shows"] += 1
            by_season[r["season"]] += 1
            continue
        if not board_contradicts(ans, board):
            v["agrees"] += 1
            continue
        # letters vs segmentation: the distinction that decides whether it is a defect
        a, b = "".join(_board_words(ans)), "".join(_board_words(board))
        if len(a) != len(b) or any(x != y for x, y in zip(a, b) if y not in "_?#"):
            v["LETTERS differ -- a real defect"] += 1
            letter_defects.append(r)
        else:
            v["only the WORD BREAKS differ"] += 1
    order = ("rows", "agrees", "only the WORD BREAKS differ",
             "answer omits a number cell the board shows",
             "LETTERS differ -- a real defect", "no board_at_solve -- unchecked")
    for k in order:
        if v[k]:
            print("  %-46s %6d  (%.2f%%)" % (k, v[k], 100.0 * v[k] / v["rows"]))
    if letter_defects:
        print("\nreal defects, needing a human:")
        for r in letter_defects:
            print("  S%-4s %-20s answer=%r" % (r["season"], r["round_label"][:20],
                                               r["answer"][:48]))
            print("        board =%r" % r["board_at_solve"][:48])
    if by_season:
        print("\nnumber-cell omissions by season:")
        for s in sorted(by_season, key=lambda x: int(x) if str(x).isdigit() else 0):
            print("  S%-3s %2d" % (s, by_season[s]), end="")
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
