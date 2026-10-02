#!/usr/bin/env python3
"""Board states that are NOT successive states of one puzzle — so a board gate would misfire.

Successive boards in a single-puzzle round are the SAME puzzle filling in, so they must share a
cell structure: the same word lengths in the same order, differing only in which cells are
revealed. A round whose boards disagree on that structure is holding something else, and a gate
that compares a round's hits against "the board" will convict a perfectly good round.

This exists because four separate things were being reported one at a time, each inviting its
own narrow patch:

  * `RED LETTER PUZZLE` (S10-S12) prints the solver's red-letter EXTRACT in board position, so
    read as a puzzle state it makes letters appear to UN-REVEAL themselves.
  * the 1992-1998 bonus wheel prints the letters of `WHEEL` with blanks, and a pick within it.
  * bonus-round ENVELOPE displays print items, not cells.
  * home-viewer SWEEPSTAKES puzzles print a board for a puzzle nobody on stage played.

Asking the general question instead finds all of those AND two classes nobody had named:

  SECOND PUZZLE   a format that legitimately carries two puzzles in one round. The PUZZLER
                  (S16-S17) is the big one and accounts for most of the corpus total; the
                  modern `$200K Toss-Up Bonus Round` carries four.
  MIS-ATTRIBUTED  two unrelated puzzles' boards in one round record, which is the absorption
                  signature from the other direction -- `SA_RINA _AR_ENTER ANTS` and
                  `F_N C_M_S F_RST` under one `Round 1`.

NOTHING IS PATCHED HERE AND THAT IS DELIBERATE. A filter keyed on the phrase "RED LETTER" is
the narrow lexical fix this project has repeatedly regretted; what a gate needs is to know that
a round's boards are not one puzzle, which is what this measures. Multi-puzzle round TYPES are
excluded up front, because a Triple Toss-Up or a Fortune Frenzy holding three different puzzles
is correct and not a finding -- 1,379 of them, which is why the naive test looks alarming.

    python3 math/check.py board-states
"""
import collections
import json
import pathlib
import re
import sys

CORPUS = pathlib.Path(__file__).resolve().parent.parent / "data/local/andynwof/structure.ndjson"

# A format whose round legitimately holds more than one puzzle.
SECOND_PUZZLE = re.compile(r"puzzler|toss[- ]?up bonus|red letter", re.I)


def shape(board):
    """A board's CELL STRUCTURE: word lengths in order, blind to which cells are revealed."""
    if isinstance(board, list):
        board = "\n".join(str(x) for x in board)
    return tuple(len(w) for w in re.split(r"[\s/]+", str(board).strip()) if w)


def main(path=None):
    path = pathlib.Path(path) if path else CORPUS
    by_cause = collections.Counter()
    by_season = collections.Counter()
    examples = collections.defaultdict(list)
    single = multi_type = 0
    for raw in path.open():
        ep = json.loads(raw)
        season = ep.get("season")
        for rnd in ep.get("rounds") or []:
            # A round type that holds several puzzles BY DESIGN is not a finding.
            if rnd.get("type") not in ("wheel", "speed_up", "bonus"):
                multi_type += 1
                continue
            boards = rnd.get("boards") or []
            if len(boards) < 2:
                continue
            single += 1
            if len({shape(b) for b in boards}) == 1:
                continue
            label = "%s %s" % (rnd.get("label") or "", rnd.get("category") or "")
            # A crossword's grid rows differ in length by nature.
            if "crossword" in (rnd.get("format") or "").lower():
                cause = "crossword grid (expected)"
            elif SECOND_PUZZLE.search(label):
                cause = "SECOND PUZZLE -- a format that carries two"
            elif season is not None and 16 <= season <= 17:
                cause = "SECOND PUZZLE -- unlabelled, S16-S17 Puzzler era"
            else:
                # A TYPO AND A SECOND PUZZLE ARE NOT THE SAME FINDING and need different
                # handling, so they are split. One puzzle transcribed twice keeps its WORD
                # COUNT and drifts by a cell or two -- `___LE_ _R____S` against
                # `___LE_ CRA__A_S`, which is the board-typos report's territory. Two
                # different puzzles under one round heading disagree wholesale:
                # `SA_RINA _AR_ENTER ANTS` against `F_N C_M_S F_RST`.
                shapes = [shape(b) for b in boards]
                counts = {len(s) for s in shapes}
                spread = max(sum(s) for s in shapes) - min(sum(s) for s in shapes)
                if len(counts) == 1 and spread <= 2:
                    cause = "board TYPO -- one puzzle, a cell or two adrift"
                else:
                    cause = "TWO PUZZLES in one round record -- READ THESE"
            by_cause[cause] += 1
            by_season[season or 0] += 1
            if len(examples[cause]) < 6:
                examples[cause].append(
                    (ep.get("id"), season, rnd.get("label"),
                     [str(b)[:44] for b in boards[:3]]))

    print("single-puzzle rounds with 2+ boards : %d" % single)
    print("multi-puzzle round types, excluded  : %d" % multi_type)
    print("boards DISAGREEING on cell structure: %d\n" % sum(by_cause.values()))
    for cause, n in by_cause.most_common():
        print("  %5d  %s" % (n, cause))
    # The unexplained bucket is the only actionable one, so it is printed with examples.
    key = "TWO PUZZLES in one round record -- READ THESE"
    if examples.get(key):
        print("\n%s\n%s" % ("=" * 78, key))
        print("Two unrelated puzzles under one round record is the ABSORPTION signature seen")
        print("from the other side: the splitter kept one round where the page had two.\n")
        for eid, s, label, bs in examples[key]:
            print("  ep%-8s S%-4s %r" % (eid, s, str(label)[:30]))
            for b in bs:
                print("      %r" % b)
    print("\nby season (all causes): %s"
          % dict(sorted((k, v) for k, v in by_season.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
