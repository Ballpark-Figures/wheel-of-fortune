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


def check_is(label, got, want):
    """Exact comparison. `check` below is substring-based, for reason strings."""
    global FAILS
    if got != want:
        FAILS += 1
        print("FAIL %s\n  got  %r\n  want %r" % (label, got, want))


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


# --- G7, the money gate ------------------------------------------------------------
# Nothing checked money before, and two convention errors reached the spec because of
# it. The cases below are exactly the ones that were got wrong in the wild.
from validate_extraction import _g7, _call_money  # noqa: E402


def money(**kw):
    base = {"outcome": "hit", "value": None, "value_form": None, "count": 1,
            "player": "A"}
    base.update(kw)
    return base


def g7(calls, stated, **extra):
    notes = []
    er = {"calls": calls, "stated_totals": stated}
    er.update(extra)
    return _g7({}, er, notes), notes


# `leading` is the call's TOTAL; `trailing` is PER LETTER. Reading the second as the
# first is the 4,180-call error, and G7 is what would have caught it.
check_is("leading counts once",
      g7([money(letter="T", value=1100, value_form="leading", count=2)],
         [{"player": "A", "amount": 1100}])[0], True)
check_is("trailing multiplies by the count",
      g7([money(letter="S", value=600, value_form="trailing", count=3)],
         [{"player": "A", "amount": 1800}])[0], True)
check_is("...and catches it when the form is wrong",
      g7([money(letter="C", value=5000, value_form="leading", count=3)],
         [{"player": "A", "amount": 15000}])[0], False)

# A bought vowel costs $250; a FREE PLAY one costs nothing. That was the 12-to-3 split.
check_is("a bought vowel costs 250",
      g7([money(letter="E", outcome="buy_vowel_hit"),
          money(letter="T", value=900, value_form="leading")],
         [{"player": "A", "amount": 650}])[0], True)
check_is("a FREE PLAY vowel costs nothing",
      g7([money(letter="E", outcome="buy_vowel_hit", wedge="FREE PLAY"),
          money(letter="T", value=900, value_form="leading")],
         [{"player": "A", "amount": 900}])[0], True)
check_is("a bankrupt banks nothing on its own",
      g7([money(letter=None, outcome="bankrupt")],
         [{"player": "A", "amount": 0}])[0], True)

# A wedge whose cash the recap never writes makes the round unreconcilable. Agents
# flagged several of exactly this shape; it must be n/a, never a failure.
check_is("an unvalued prize wedge makes the round n/a",
      g7([money(letter="N", wedge="GIFT TAG")],
         [{"player": "A", "amount": 1000}])[0], None)
# And with no stated total there is nothing to check against.
check_is("no stated total, nothing to check",
      g7([money(letter="T", value=900, value_form="leading")], None)[0], None)

print("ALL PASS" if not FAILS else "%d FAILED" % FAILS)
sys.exit(1 if FAILS else 0)
