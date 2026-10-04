"""Round headers the SPLITTER could not parse -- the places it admits doubt.

A header the splitter misses does not fail loudly. Its text stays glued inside the
PRECEDING round's body, so the round is absorbed rather than shortened, and no gate can
fire on a round that never arrives. 262 such rounds were recovered on 2026-10-01 by fixing
header SHAPES rather than naming sponsors; this report watches for the next one.

THIS FILE NO LONGER OWNS A DETECTOR. It reads `suspect_headers`, which
`recap_parse.split_rounds` now attaches to every round, so the report and the pipeline
cannot disagree about what looks like a header. They did before, and it mattered: this
report's private copy carried TWO filter bugs, either of which alone hid the single
commonest absorbed round -- `MILLION DOLLAR BONUS ROUND #3`, 170 occurrences -- from the
report whose whole purpose was to find it.

  * It tested the splitter's regex against the extracted LABEL rather than the LINE. The
    label `MILLION DOLLAR BONUS ROUND` matches the bonus pattern; the line `...ROUND #3`
    does not, because the pattern anchors the whole line. The line is all the splitter sees.
  * It skipped any label `round_type()` could classify -- which is every one of them, since
    round_type falls back to a PREFIX match and so answers "bonus" for a line the splitter
    will not split on.

A detector that cannot see the thing it was built for is worse than no detector, because
its silence reads as a clean bill of health. Hence one copy, in the module that does the
splitting.

A line that still classifies to a REAL round type is the urgent case: the splitter is
absorbing a round it could name. A line classifying "unknown" is usually one of the
recapper's annotation headings (`SOLE DUD OF THE ROUND`, `SWEEPSTAKES PUZZLE`) and is
carried deliberately rather than excluded -- an exclusion list is another chance to guess
wrong and lose a round in silence.
"""
import collections
import pathlib
import json
import re
import sys

import recap_parse as RP

# A line that LOOKS like a round header: short, ends in 'Round'/'Up'/'Puzzle', or is
# 'Something Round: CATEGORY'. Deliberately loose -- this is a candidate generator,
# and every candidate is then tested against the real slicer, so a false candidate costs
# nothing.
#
# WIDENED 2026-10-01, AND THE OLD PATTERN WAS BLIND TO THE COMMONEST LOST ROUND. Two
# defects, both of which hid the SPONSORED BONUS header -- the single class that actually
# costs us rounds:
#
#   * `$` and `#` were absent from the character class, so `EC $100K Bonus Round` and
#     `Latitude Margaritaville $100K Bonus Round` could never match. Every sponsored bonus
#     header carries a dollar sign.
#   * the terminator was case-SENSITIVE, so `MILLION DOLLAR BONUS ROUND #6` could not
#     match either, and a trailing `#N` ended the line after the keyword.
#
# Found when an extraction agent reported four of its fifteen episodes missing a whole
# round -- three bonus rounds folded into the Speed-Up's prose and one second PP/Express --
# while this report, whose entire job is to find exactly that, reported 48 occurrences and
# none of them these. A detector that cannot see the thing it was built for is worse than
# no detector, because its silence reads as a clean bill of health.
#
# The length cap is also raised: `Latitude Margaritaville $100K Bonus Round` is 41
# characters before the keyword alone.
CANDIDATE = re.compile(
    r"^\s*([A-Z][A-Za-z0-9'’&.\-/$#, ]{2,64}?"
    r"(?:Round|Up|Puzzle|Frenzy|Puzzler))"
    r"\s*(?:#\s*\d+)?\s*(?::\s*.*)?$", re.I)


def main(path=str(pathlib.Path(__file__).resolve().parent.parent / "data" / "local" / "andynwof" / "structure.ndjson")):
    real = collections.Counter()
    ann = collections.Counter()
    eps = collections.defaultdict(set)
    scanned = rounds = 0
    for raw in open(path):
        ep = json.loads(raw)
        scanned += 1
        for rnd in ep.get("rounds", []):
            rounds += 1
            # Fall back to computing it, so the report still works against a structure file
            # written before `suspect_headers` existed.
            for line in (rnd.get("suspect_headers")
                         if rnd.get("suspect_headers") is not None
                         else RP.suspect_headers(rnd.get("body") or "")):
                kind = RP.round_type(line)
                (real if kind != "unknown" else ann)[(kind, line)] += 1
                eps[line].add(ep.get("id"))

    print("episodes scanned: %d   rounds: %d" % (scanned, rounds))
    print("suspect header lines: %d  (%d distinct)"
          % (sum(real.values()) + sum(ann.values()), len(real) + len(ann)))

    # THE URGENT SET. A line the splitter would not split on, naming a round kind we DO
    # recognise, is a round being absorbed under a heading we could have parsed.
    print("\nABSORBING A ROUND IT COULD NAME -- fix these: %d occurrence(s)"
          % sum(real.values()))
    if not real:
        print("  (none)")
    for (kind, line), c in real.most_common():
        print("  %5d  %-9s %-52s %s" % (c, kind, line[:52], sorted(eps[line])[:2]))

    print("\nUNCLASSIFIED header-shaped lines -- mostly the recapper's annotation "
          "headings: %d occurrence(s), %d distinct" % (sum(ann.values()), len(ann)))
    for (_k, line), c in ann.most_common(25):
        print("  %5d  %-52s %s" % (c, line[:52], sorted(eps[line])[:2]))
    if len(ann) > 25:
        print("  ... and %d more distinct line(s)" % (len(ann) - 25))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
