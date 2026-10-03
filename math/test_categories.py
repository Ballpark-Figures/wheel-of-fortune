#!/usr/bin/env python3
"""The category fill must collapse NOTATION and preserve DISAGREEMENT.

88% of recap-vs-Compendium category conflicts are one category spelled two ways, and the
recap is the one abbreviating (`WAYD?`). Collapsing those is the whole value of the fill.
Collapsing a real difference would silently rewrite the data, so both directions get a test.

    python3 math/test_categories.py
"""
import sys

from categories import norm_category

OK = []


def same(a, b, what):
    assert norm_category(a) == norm_category(b), \
        "%s: %r and %r should be ONE category (got %r vs %r)" \
        % (what, a, b, norm_category(a), norm_category(b))
    OK.append(what)
    print("  PASS  %s" % what)


def differ(a, b, what):
    assert norm_category(a) != norm_category(b), \
        "%s: %r and %r collapsed to %r -- a real difference was erased" \
        % (what, a, b, norm_category(a))
    OK.append(what)
    print("  PASS  %s" % what)


def main():
    # --- notation the two sources genuinely disagree on, measured by frequency ---------
    same("WAYD?", "WHAT ARE YOU DOING?", "the recap's WAYD? abbreviation (1,792 rounds)")
    same("WAYW?", "WHAT ARE YOU WEARING?", "WAYW? (277 rounds)")
    same("BEFORE AND AFTER", "BEFORE & AFTER", "and vs ampersand (393 rounds)")
    same("FOOD AND DRINK", "FOOD & DRINK", "and vs ampersand again")
    same("PHRASE (PRIZE PUZZLE)", "PHRASE", "the recap's format annotation (207 rounds)")
    same("EVENT (PUZZLER)", "EVENT", "the (PUZZLER) annotation")
    same("PHRASE (w/ a ? at the end)", "PHRASE", "a free-text annotation")
    same("THE 80's", "THE 80'S", "possessive case (66 rounds)")
    same("THING", "THINGS", "plural drift, which runs BOTH ways 23 times each")
    same("LIVING THING", "LIVING THINGS", "plural drift on a two-word category")

    # --- and the things that must NOT collapse ---------------------------------------
    differ("EVENT", "THING", "two real categories")
    differ("PERSON", "PLACE", "two real categories")
    differ("FILL IN THE BLANK", "BLANK", "a shorter name is not the same name")
    differ("THE 60's", "THE SIXTIES", "a spelled-out decade is left as a conflict")
    differ("SONG & ARTIST", "SONG/ARTIST", "a slash is not an ampersand")
    differ("CROSSWORD", "GRADUATION DAY", "a category and a clue are not one category")
    differ("OCCUPATION", "PHRASE", "a Puzzler join artifact stays visible")

    # --- THE CLUE IS A SEPARATE FIELD, and the recap prints it where a category goes.
    # `CLUE/BONUS` is populated on 783 of 783 Compendium CROSSWORD rows, so a recap value
    # matching the clue is not a disagreement -- the two sources are reporting different
    # fields. build() keys that decision on exactly this predicate.
    same("GRADUATION DAY", "Graduation Day", "a clue matches case-insensitively")
    differ("GRADUATION DAY", "CROSSWORD", "the clue must not be mistaken for the category")
    same("FILL IN THE BLANK", "FILL IN THE BLANK", "a category equals itself")

    # --- display is never the normalised form ---------------------------------------
    assert norm_category("WHAT ARE YOU DOING?") == "WHAT ARE YOU DOING", \
        "normalisation is for comparison only"
    OK.append("the normalised form strips punctuation, so it is not for display")
    print("  PASS  the normalised form is for comparison, never display")

    # --- the test must be able to FAIL ----------------------------------------------
    if norm_category("PERSON") == norm_category("EVENT"):
        sys.exit("FAIL: everything collapses -- the test proves nothing")
    if norm_category("WAYD?") != norm_category("WHAT ARE YOU DOING?"):
        sys.exit("FAIL: nothing collapses -- the fill would do no work")
    print("  PASS  the checks can both collapse and distinguish, so they can fail")

    print("\nALL PASS (%d)" % len(OK))


if __name__ == "__main__":
    sys.exit(main())
