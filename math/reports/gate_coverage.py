#!/usr/bin/env python3
"""Which rounds is NOTHING checking, and which defects are the SAME defect?

Two blind spots this exists to close, both found the hard way.

1. A PASS RATE HIDES COVERAGE. Reporting "G8 100% pass" sounds like a strong claim and
   is not: on the final5 trial G8 examined 11 rounds of 129, so the 100% describes 8.5%
   of the batch. The letter gates (G1 board, G6 counts, G3/G4 penalty box) really do run
   at 94-100% coverage; the MONEY gates do not, and a round every gate declines is a
   round we are trusting on the agent's word alone. This prints coverage beside pass
   rate, and lists the rounds no gate examined.

2. THE SAME ROOT CAUSE READ ONE AT A TIME LOOKS LIKE THREE ONE-OFFS. The house minimum
   sat in 19 rounds across five trials and failed G7 three times; each failure was read
   in isolation and explained away locally -- one as a wedge value, one as the
   `$N (count X's)` question -- so a rule affecting 1,044 corpus rounds went unnoticed
   for five trials. Grouping failures by SIGNATURE rather than by round is what makes a
   recurring cause look recurring.

Usage:
    python3 math/check.py gate-coverage data/local/extraction/final5
    python3 math/check.py gate-coverage data/local/extraction/final*   # pooled
"""

import argparse
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import validate_extraction as V  # noqa: E402

GATES = ("G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8", "G9", "G10",
         "G11", "G12")

# A failure's SIGNATURE: the note with every episode-specific token removed, so two
# reports of the same underlying cause collapse to one row. The patterns and the function
# now live in `validate_extraction` because the validator needs the same normalisation to
# count n/a REASONS, and two copies of a clusterer is how the crossword detector came to
# exist in three versions that disagreed (782 rounds vs 765). Behaviour here is unchanged.
signature = V.note_signature


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+", type=pathlib.Path)
    ap.add_argument("--min-gates", type=int, default=3,
                    help="flag rounds examined by fewer than this many gates")
    args = ap.parse_args()

    counts = collections.Counter()
    sigs = collections.Counter()
    sig_where = collections.defaultdict(list)
    thin = []
    n_rounds = 0

    for run in args.runs:
        vp = run / "results" / "_validation.json"
        if not vp.exists():
            print("!! %s has no _validation.json -- run validate_extraction.py first" % run)
            continue
        v = json.loads(vp.read_text())
        for g in GATES:
            for k in ("pass", "FAIL", "na"):
                counts[(g, k)] += v["counts"].get("%s_%s" % (g, k), 0)
        # ROUND REPRESENTATION. A gate cannot fail a round nothing returned, so the gate
        # table below describes only the rounds that arrived. This says how many did.
        counts[("_repr", "extracted")] += v["counts"].get("rounds", 0)
        # Rounds covered DETERMINISTICALLY (toss-ups) are represented too -- they are simply
        # not in the LLM output the gates walk. Leaving them out of the numerator while the
        # validator had taken them out of the denominator read as 76% for an 86% trial.
        counts[("_repr", "deterministic")] += v["counts"].get("deterministic", 0)
        counts[("_repr", "missing")] += v["counts"].get("not_extracted", 0)
        for rtype in ("wheel", "speed_up", "toss_up", "bonus", "puzzler", "unknown"):
            counts[("_missing", rtype)] += v["counts"].get("not_extracted_" + rtype, 0)
        for f in v.get("failures", []):
            for note in f.get("notes", []):
                if " n/a" in note or " note:" in note:
                    continue
                s = signature(note)
                sigs[s] += 1
                sig_where[s].append("%s ep%s %s" % (run.name, f.get("episode"),
                                                    f.get("round")))

    ex, det = counts[("_repr", "extracted")], counts[("_repr", "deterministic")]
    miss = counts[("_repr", "missing")]
    if ex or miss:
        print("=" * 78)
        print("ROUND REPRESENTATION -- read this BEFORE the gate table")
        print("=" * 78)
        tot = ex + det + miss
        print("  %d of %d task rounds represented  (%.0f%%)  = %d by the LLM pass + %d "
              "deterministic" % (ex + det, tot, 100.0 * (ex + det) / max(tot, 1), ex, det))
        for rtype in ("wheel", "speed_up", "toss_up", "bonus", "puzzler", "unknown"):
            n = counts[("_missing", rtype)]
            if n:
                tag = ("<- A DEFECT" if rtype in ("wheel", "speed_up")
                       else "expected until its pipeline exists")
                print("     not extracted: %-9s %5d   %s" % (rtype, n, tag))
        print("  A gate rate below describes ONLY the extracted rounds.\n")
    print("=" * 78)
    print("GATE COVERAGE -- a pass rate says nothing about the rounds a gate SKIPS")
    print("=" * 78)
    # WHY a gate is thin matters more than THAT it is, and a bare "<- thin" on every low row
    # says they share a cause when they do not. Three different reasons, and only one is a
    # defect worth acting on:
    #
    #   SOURCE LIMIT   the recaps do not print what the gate needs. G8 needs a standings line
    #                  after the round and only 66% of wheel rounds have one, so its ceiling is
    #                  structural at ~25% and no amount of extraction moves it.
    #   RARE EVENT     the gate guards a phenomenon that is genuinely uncommon. G11 watches for
    #                  a call invented from a "left behind" aside, which occurs in 50 of 48,968
    #                  rounds corpus-wide -- 0.1% -- so 0% coverage in an 880-episode sample is
    #                  EXPECTED, not a broken gate. Its narrow pattern also catches only about
    #                  1 in 8 of the phrasings: 399 rounds carry one of its phrases loosely.
    #   NOT WIRED      the check exists but nothing calls it. That is the actionable kind.
    WHY_THIN = {
        "G8": "SOURCE LIMIT -- needs a standings line the recaps often do not print; "
              "structural ceiling ~25%",
        "G9": "SOURCE LIMIT -- needs a token whose provenance the prose states",
        "G10": "RARE EVENT -- only a round holding an inline speed-up can be examined",
        "G11": "RARE EVENT -- the aside it guards occurs in 50 of 48,968 rounds (0.1%); "
               "0% here is expected, and its pattern sees ~1 of 8 phrasings",
    }
    print("  gate  examined    n/a   coverage   pass")
    for g in GATES:
        p, fl, na = counts[(g, "pass")], counts[(g, "FAIL")], counts[(g, "na")]
        ex = p + fl
        if ex + na == 0:
            continue
        cov = 100.0 * ex / (ex + na)
        print("  %-5s %7d %7d    %5.1f%%   %s%s"
              % (g, ex, na, cov,
                 "%5.1f%%" % (100.0 * p / ex) if ex else "    --",
                 "   <- thin" if cov < 40 else ""))
        if cov < 40 and g in WHY_THIN:
            print("          %s" % WHY_THIN[g])

    print()
    print("=" * 78)
    print("DEFECT CLUSTERS -- the same cause, however many rounds it touched")
    print("=" * 78)
    if not sigs:
        print("  no failures across these runs")
    for s, n in sigs.most_common():
        print("  x%-3d %s" % (n, s))
        if n > 1:
            for w in sig_where[s][:4]:
                print("        %s" % w)
    print()
    print("A cluster with n>1 is a RULE or SPEC gap, not a bad round. Read it as one.")


if __name__ == "__main__":
    main()
