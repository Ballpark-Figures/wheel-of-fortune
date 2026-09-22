#!/usr/bin/env python3
"""Tests for the validator's own reasoning, not for any extraction.

The case that motivated `board_inconsistent` is real and is kept here verbatim: the
first trial batch after the board-coverage fix had exactly one G1 failure left, and it
was not an extraction error at all -- the recap had printed a nine-cell board for an
eight-letter word. A gate that charges a source defect to the agent sends the next
person to re-read prose that was never wrong.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from validate_extraction import board_inconsistent  # noqa: E402

FAILS = 0


def check(label, got, want):
    global FAILS
    ok = (got == want) if want is None else (want in (got or ""))
    if not ok:
        FAILS += 1
        print("FAIL %s\n  got  %r\n  want %r" % (label, got, want))


# The measured case: episode 156856's Mystery Round. DRENCHED is eight letters and the
# recap printed nine cells, lighting an E that BEACHES shows blank twice over.
check("156856 as printed",
      board_inconsistent("SUN-DRENCHED BEACHES",
                         "S _ N - D R _ E N C H _ D    _ _ A C H _ S"),
      "19 cells for a 18-letter answer")
check("156856 as it must actually have been",
      board_inconsistent("SUN-DRENCHED BEACHES",
                         "S _ N - D R _ N C H _ D    _ _ A C H _ S"),
      None)

# A letter is revealed at EVERY occurrence or none -- the physical board has no way to
# light one E and not the other.
check("split reveal", board_inconsistent("BEACHES E", "_ E A C H _ S _"),
      "E revealed at one occurrence and blank at another")
check("wrong letter in a cell", board_inconsistent("BEACHES", "_ X A C H E S"),
      "board shows 'X' where the answer has 'E'")

# Ordinary boards must not trip it, revealed or blank.
check("clean partial", board_inconsistent("HAPPY SMILING FACES",
                                          "_ A P P Y S _ I L I N G F A C E S"), None)
check("clean full", board_inconsistent("BEACHES", "B E A C H E S"), None)
check("clean empty", board_inconsistent("BEACHES", "_ _ _ _ _ _ _"), None)
# Punctuation and digits are part of the puzzle, not separators to be eaten.
check("apostrophe and digits",
      board_inconsistent("IT'S 5 O'CLOCK", "_ T ' S 5 O ' C L O C _"), None)

# Nothing to check against is not a failure.
check("no answer", board_inconsistent(None, "_ E A C H _ S"), None)
check("no board", board_inconsistent("BEACHES", None), None)

print("ALL PASS" if not FAILS else "%d FAILED" % FAILS)
sys.exit(1 if FAILS else 0)
