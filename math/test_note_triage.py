#!/usr/bin/env python3
"""A gate note is a FAILURE, an n/a, or commentary -- and they are not one worklist.

All three used to land in `failures`, which was then cut to 80 rows. For a 300-episode
run the stored worklist was 50 n/a rows, 33 commentary rows, and whatever real failures
fit in the remainder -- while `reports/gate_coverage.py` clusters from that list and
reported it as the set. These tests pin the triage and the normalisation.

    python3 math/test_note_triage.py
"""
import sys

import validate_extraction as V

OK = []


def eq(got, want, what):
    assert got == want, "%s: got %r want %r" % (what, got, want)
    OK.append(what)
    print("  PASS  %s" % what)


def main():
    # --- triage -------------------------------------------------------------------
    eq(V.classify_note("G7 FAIL: Michael calls total 3600 but the recap states 2700"),
       "FAIL", "a FAIL note is a failure")
    eq(V.classify_note("G7 n/a: the recap prints no total for this round"),
       "na", "an n/a note is not a failure")
    eq(V.classify_note("G1 n/a SOURCE BOARD INCONSISTENT (S revealed at one occurrence)"),
       "na", "an n/a note without a colon is still an n/a")
    eq(V.classify_note("G7 note: the stated figure folds a prize worth $7,759"),
       "note", "commentary is neither")
    eq(V.classify_note("SLICER MISSED THIS ROUND: the task file has no round labelled 'X'"),
       "FAIL", "a slicer miss is a failure, not commentary")

    # --- the n/a signature groups by REASON, not by contestant --------------------
    a = V.na_signature("G7 n/a: Thomas has 2 figures ([a, b]) that do not partition "
                       "the round's money")
    b = V.na_signature("G7 n/a: Jessica has 3 figures ([c, d]) that do not partition "
                       "the round's money")
    eq(a, b, "two contestants, one reason -> one bucket")
    assert "WHO" in a, "the player should be normalised away, got %r" % a
    OK.append("the player is normalised to WHO")
    print("  PASS  the player is normalised to WHO")

    c = V.na_signature("G7 n/a: D & C have 2 figures ([a]) that do not partition "
                       "the round's money")
    eq(c, a, "a TEAM written as initials lands in the same bucket as an individual")
    d2 = V.na_signature("G7 n/a: L & A have 3 figures ([b]) that do not partition "
                        "the round's money")
    eq(d2, c, "two different teams -> one bucket")

    # --- but genuinely different reasons must NOT collapse ------------------------
    d = V.na_signature("G7 n/a: the recap prints no total for this round, so there is "
                       "nothing to reconcile the calls against")
    e = V.na_signature("G7 n/a: a gapped round is missing calls by definition, so the "
                       "money cannot be expected to add up")
    assert d != e, "two different reasons collapsed into one bucket"
    OK.append("different reasons stay separate")
    print("  PASS  different reasons stay separate")

    # --- amounts and counts are normalised, so one reason is one row --------------
    f = V.na_signature("G7 n/a: subtracting the prize worth $7,759 from Steve's stated "
                       "$18,359 gives a negative")
    g = V.na_signature("G7 n/a: subtracting the prize worth $8,798 from Wanda's stated "
                       "$29,207 gives a negative")
    eq(f, g, "different amounts, one reason -> one bucket")

    # --- note_signature stays byte-identical for gate_coverage -------------------
    # It is REUSED by reports/gate_coverage.py for FAIL clustering, so the player strip
    # must live only in na_signature. If this fails, that report's output just changed.
    plain = "G7 FAIL: Michael calls total 3600 but the recap states 2700 (off by 900)"
    eq(V.note_signature(plain),
       "G7 FAIL: Michael calls total N but the recap states N (off by N)",
       "note_signature leaves a bare player name alone")

    # --- the tests must be able to FAIL ------------------------------------------
    if V.classify_note("G7 n/a: anything") == "FAIL":
        sys.exit("FAIL: triage cannot tell n/a from a failure -- the test proves nothing")
    if V.na_signature("G7 n/a: Thomas has 1") == V.na_signature("G7 n/a: totally other"):
        sys.exit("FAIL: the signature collapses everything -- the test proves nothing")
    print("  PASS  the checks above can distinguish, so they can fail")

    print("\nALL PASS (%d)" % len(OK))


if __name__ == "__main__":
    sys.exit(main())
