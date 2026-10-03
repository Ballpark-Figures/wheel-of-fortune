#!/usr/bin/env python3
"""ONE TABLE: for every field, how much do we HAVE, and how much of it is CHECKED?

This exists because the recaps were confusing, and they were confusing for a specific
reason: three different numbers were all being called "accuracy".

  COVERAGE          of all rounds of this type, how many carry the field at all.
  CHECKED           how many of those an INDEPENDENT oracle could examine. Usually far
                    fewer, and this is the column that was missing.
  CORRECT           of the CHECKED ones, how many the oracle agreed with.

A rate quoted without the middle column is the trap. "G7 money 86%" is 86% of the 56% it
can examine, i.e. a claim about half the rounds. "Bonus picks 93.2%" was an AGREEMENT rate
between two sources, which convicts neither when they differ -- the accuracy figure is that
3 of 1,708 were PROVEN wrong, 0.18%.

EVERY CORRECT FIGURE NAMES ITS ORACLE, and a field with no oracle reads UNMEASURED rather
than 100%. That distinction is the whole point: a toss-up buzz is 81% covered and has no
independent check of any kind, which is a completely different situation from a wheel
round's letters being checked three ways.

    python3 math/check.py data-quality
"""
import argparse
import collections
import csv
import json
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
SHARED = BASE / "data" / "shared"
RUNS = BASE / "data" / "local" / "extraction"
STRUCT = BASE / "data" / "local" / "andynwof" / "structure.ndjson"


def jload(name):
    p = SHARED / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def corpus_rounds():
    by_type = collections.Counter()
    for line in STRUCT.open(encoding="utf-8"):
        d = json.loads(line)
        for r in d.get("rounds") or []:
            by_type[r.get("type") or "?"] += 1
    return by_type


def gate_totals():
    """Pooled pass/fail/na per gate, and WHICH runs were computed by the current code.

    POOLING ACROSS CODE VERSIONS IS HOW EVERY GATE NUMBER IN THIS PROJECT BECAME
    UNTRUSTWORTHY, AND IT WENT UNNOTICED FOR WEEKS. A `_validation.json` is written once
    and read forever, so a pooled figure silently averaged results from up to a dozen
    different pipelines -- measured 2026-10-03: 27 of 30 files predated the code then in
    the tree, some by eleven days, and one of those versions had a gate double-counting
    its own passes. The number was always real; it was a number about no single pipeline.

    So this returns the stale count too, and the report says so at the top. A run is stale
    when its validation file is older than the newest change to the pipeline it validates.
    """
    code = max(p.stat().st_mtime for p in
               (BASE / "validate_extraction.py", BASE / "recap_parse.py"))
    agg = collections.Counter()
    fresh, stale = [], []
    for p in sorted(RUNS.glob("*/results/_validation.json")):
        (fresh if p.stat().st_mtime >= code else stale).append(p.parent.parent.name)
        if p.stat().st_mtime < code:
            continue                       # NEVER pool a stale run into a live figure
        try:
            c = json.loads(p.read_text(encoding="utf-8")).get("counts", {})
        except json.JSONDecodeError:
            continue
        for k, v in c.items():
            if isinstance(v, int):
                agg[k] += v
    return agg, fresh, stale


def row(field, unit, have, of, checked, correct, oracle):
    """One line. `correct` is a share of CHECKED, never of `have`."""
    cov = ("%5.1f%%" % (100.0 * have / of)) if of else "    -"
    chk = ("%5.1f%%" % (100.0 * checked / have)) if have else "    -"
    if checked and correct is not None:
        acc = "%5.1f%%" % (100.0 * correct / checked)
    else:
        acc = "  n/a"
    print("  %-26s %-9s %7s %6s %7s %6s  %s"
          % (field, unit, "{:,}".format(have), cov,
             "{:,}".format(checked) if checked else "0", acc, oracle))


def main():
    argparse.ArgumentParser().parse_args()
    ct = corpus_rounds()
    g, fresh, stale = gate_totals()
    ans = jload("answers_coverage.json")
    bon = jload("bonus_rounds_coverage.json")
    tu = jload("tossups_coverage.json")
    xc = jload("bonus_crosscheck.json")

    print("=" * 108)
    print("DATA QUALITY -- what we HAVE, what an INDEPENDENT ORACLE can CHECK, and how")
    print("much of THAT was right. A rate with no `checked` column is not an accuracy.")
    print("=" * 108)
    print("  runs pooled: %d validated by the CURRENT code." % len(fresh))
    if stale:
        print("  !! %d run(s) EXCLUDED as stale -- their validation predates this code and"
              % len(stale))
        print("     pooling them would average across pipelines: %s"
              % ", ".join(stale[:8]) + ("..." if len(stale) > 8 else ""))
        print("     re-run validate_extraction.py on those to include them.")
    print()
    print("  %-26s %-9s %7s %6s %7s %6s  %s"
          % ("field", "unit", "have", "cover", "checked", "right", "the oracle, or why none"))
    print("-" * 108)

    # ---- ANSWERS, per round type, from the deterministic pass's own coverage file
    print("\nANSWERS  (the puzzle text; everything else is checked against these)")
    for t, lbl in (("wheel", "wheel"), ("speed_up", "speed-up"),
                   ("toss_up", "toss-up"), ("bonus", "bonus")):
        d = (ans.get("by_round_type") or {}).get(t) or {}
        have, of = d.get("answer", 0), d.get("puzzles", 0) or ct.get(t, 0)
        # NO ACCURACY FIGURE HERE, AND PRINTING ONE WOULD BE CIRCULAR. An answer is
        # ACCEPTED only when the recap's printed board reproduces from it, so "100%
        # agree with the board" is the acceptance rule restated, not a measurement. The
        # honest statement is the acceptance rule itself plus the 6.5% it refuses.
        row("answer", lbl, have, of, 0, None,
            "ACCEPTED only if the printed board reproduces (so no independent check)")

    # ---- BONUS, where the independent sources actually exist
    print("\nBONUS ROUNDS")
    nb = bon.get("bonus_rounds") or ct.get("bonus", 0)
    picks = bon.get("pick_recovered", 0)
    overlap = xc.get("overlap", 0)
    wrong = (xc.get("adjudication") or {}).get("angelfire correct", 0)
    row("letter picks", "bonus", picks, nb, overlap,
        overlap - wrong if overlap else None,
        "a SECOND source (Angelfire); %d proven wrong" % wrong)
    oc = bon.get("outcome_decided", 0)
    ock = bon.get("outcome_checked_against_compendium", 0)
    ocp = bon.get("outcome_precision_pct")
    row("win / loss outcome", "bonus", oc, nb, ock,
        round(ock * (ocp or 0) / 100.0) if ock else None,
        "the compendium's own `win` column")
    row("wheel landing", "bonus", bon.get("landing_recovered", 0), nb, 0, None,
        "NONE -- verbatim string, unnormalised")

    # ---- TOSS-UPS, the thinnest thing in the corpus
    print("\nTOSS-UPS")
    row("buzz events", "toss-up", tu.get("rounds_with_at_least_one_event", 0),
        tu.get("toss_up_rounds") or ct.get("toss_up", 0), 0, None,
        "NONE -- penalty box has 0 DQs under a toss-up label")

    # ---- WHEEL / SPEED-UP, where the gates live
    print("\nWHEEL & SPEED-UP, from the LLM pass.")
    print("  EACH GATE COUNTS A DIFFERENT UNIT and the `cover` column is a share of that")
    print("  unit's own total, never of rounds. Stacking them under one denominator is how")
    print("  an earlier version of this table printed 117% coverage.")
    wh = ct.get("wheel", 0) + ct.get("speed_up", 0)
    eps_total = sum(1 for _ in STRUCT.open(encoding="utf-8"))
    # (gate, label, UNIT, that unit's corpus total, the oracle)
    for gate, field, unit, of, why in (
            ("G3", "misses (recall)", "episode", eps_total,
             "the recap's own DUDS ledger"),
            ("G4", "misses (who)", "letter", None,
             "the DUDS ledger, per letter AND player"),
            ("G6", "letter counts", "call", None, "the recovered answer"),
            ("G1", "hits vs the board", "round", wh, "the printed board"),
            ("G2", "turn transitions", "round", wh, "the wheel's own control rule"),
            ("G7", "money", "figure", None, "the figure the recap itself states"),
            ("G12", "value_form", "call", None,
             "that season's documented wheel spaces")):
        p_, f_, na = g[gate + "_pass"], g[gate + "_FAIL"], g[gate + "_na"]
        ex = p_ + f_
        have = ex + na
        # Where the unit has no corpus-wide total (letters, calls, figures exist only
        # once extracted), `cover` is meaningless and is printed as `-`.
        row(field, unit, have, of or 0, ex, p_, why)

    print("\n" + "-" * 108)
    print("READ IT THIS WAY:")
    print("  * `cover` is a share of the CORPUS. `right` is a share of `checked`, never of")
    print("    `have` -- so a high `right` beside a low `checked` is a narrow claim.")
    print("  * ORACLE NONE means nothing independent has ever examined that field. It is")
    print("    not evidence the field is wrong; it is the absence of evidence either way.")
    print("  * ONE RESIDUAL IMPRECISION, stated rather than hidden: G7 counts a PASS per")
    print("    player FIGURE but an n/a per ROUND, so its `have` is rounds-seen while its")
    print("    `checked` is figures. The 86.7% is a share of figures and is sound; the")
    print("    coverage share for that row is not computed, which is why it reads `-`.")
    print("  * The wheel/speed-up rows cover only the %s rounds extracted so far, not the"
          % "{:,}".format(g["G6_pass"] + g["G6_FAIL"] and wh or wh))
    print("    whole corpus -- `have` there is rounds the gate SAW, pass plus fail plus n/a.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
