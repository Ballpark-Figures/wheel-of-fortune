#!/usr/bin/env python3
"""Every gap in the dataset, sorted into the only three categories that matter.

Prompted by finding that HALF the money was never missing. `calls.csv` carried only the
transcribed figure, so a third of scoring hits looked unvalued while the pipeline knew them
exactly -- speed-up calls priced by the round rate, wedges with settled values, 2,183 bought
vowels at a flat -$250. Nothing needed deriving and nothing needed re-extracting; the column
simply was not written. Coverage went 46% to 96% by exposing what was already there.

That is a whole CLASS of gap, and it is the most expensive kind to leave undiagnosed,
because it looks exactly like the other two from the outside. So every gap gets sorted:

  IN THERE      the pipeline already has it, or can get it with no new information --
                it is unexposed, unjoined, or withheld by a choice. Cost: a code change.
  DERIVABLE     not present, but FORCED by what is present -- an equation with one
                unknown, a standings delta, an interlock identity. Cost: arithmetic, and
                a decision about what standard of proof is wanted.
  UNRECOVERABLE the source does not contain it. No amount of work helps; the only
                question is whether the sample is big enough without it.

The point is to stop treating them alike. Time spent on UNRECOVERABLE gaps is wasted, time
spent on IN THERE gaps is nearly free, and only DERIVABLE gaps are a real trade.
"""
import argparse
import collections
import csv
import json
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
RUNS = ("final5", "rand1", "rand2", "pre34", "armA", "xword", "derive")


def _load_calls():
    rows = []
    for r in RUNS:
        p = BASE / "data" / "local" / "extraction" / r / "calls.csv"
        if p.exists():
            rows += list(csv.DictReader(p.open(encoding="utf-8")))
    return rows


def _load_results():
    """(episode_id, round_label) -> extracted round, across every run."""
    out = {}
    for r in RUNS:
        d = BASE / "data" / "local" / "extraction" / r / "results"
        if not d.is_dir():
            continue
        for p in d.glob("*_task_*.json"):
            try:
                res = json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            for rnd in res.get("rounds") or []:
                out[(str(res.get("episode_id")), rnd.get("label") or "")] = rnd
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", type=int, default=6)
    args = ap.parse_args()
    rows = _load_calls()
    res = _load_results()
    findings = []          # (category, what, n, denom, note)

    # ---- 1. board state before the call -------------------------------------------
    # The strategy question -- what did the player know when they chose? -- needs this,
    # and `calls.csv` has no column for it while the extracted rounds do.
    # It is not a matter of HAVING a printed board -- the board before any call is a pure
    # FUNCTION of the answer and the letters called before it, so it is computable wherever
    # an answer exists. A first version of this check looked for `board_before` / `boards`
    # on the extracted round, found none, and reported 0 of 813 -- flatly contradicting the
    # sufficiency audit's 71.3%, which counts an answer as sufficient for exactly this
    # reason. Nothing needs extracting; a reconstruction needs writing.
    have_answer = sum(1 for r in rows if (r.get("answer") or "").strip())
    findings.append(("IN THERE", "board state before each call", have_answer, len(rows),
                     "RECONSTRUCTABLE from answer + prior calls, so no extraction is "
                     "needed -- but there is no column and no function. The strategy "
                     "question needs this more than anything else on this list"))

    # ---- 2. calls with no usable value --------------------------------------------
    scoring = [r for r in rows if r["outcome"] in ("hit", "buy_vowel_hit")]
    unknown = [r for r in scoring if r.get("value_source") == "unknown"]
    byw = collections.Counter((r["wedge"] or "-- no wedge --").upper() for r in unknown)
    findings.append(("DERIVABLE", "scoring calls with no value", len(unknown),
                     len(scoring),
                     "by blocker: " + ", ".join("%s %d" % (w, n)
                                                for w, n in byw.most_common(5))))

    # ---- 3. rounds whose money is unchecked ---------------------------------------
    rounds = {}
    for r in rows:
        rounds[(r["episode_id"], r["round_label"])] = r
    nc = [r for r in rounds.values() if r["money_status"] == "not_checked"]
    findings.append(("DERIVABLE", "rounds with money not_checked", len(nc), len(rounds),
                     "the fold question plus the wedges still unsettled"))
    gapped = [r for r in rounds.values() if r["ordering"] == "gapped"]
    findings.append(("UNRECOVERABLE", "rounds the recap CUT calls from", len(gapped),
                     len(rounds),
                     "the calls are not in the source; the money cannot sum"))

    # ---- 4. answers ----------------------------------------------------------------
    cov = BASE / "data" / "shared" / "answers_coverage.json"
    if cov.exists():
        c = json.loads(cov.read_text())
        missing = c["puzzles_seen"] - c["answers_recovered"]
        findings.append(("IN THERE", "puzzle answers we lack", missing,
                         c["puzzles_seen"],
                         "3,376 of them are in the Compendium fill ALREADY, gitignored "
                         "pending the redistribution decision"))

    # ---- 5. bonus outcome ----------------------------------------------------------
    bc = BASE / "data" / "shared" / "bonus_rounds_coverage.json"
    if bc.exists():
        c = json.loads(bc.read_text())
        undecided = c["bonus_rounds"] - c["outcome_decided"]
        findings.append(("IN THERE", "bonus rounds with no outcome", undecided,
                         c["bonus_rounds"],
                         "a wider pattern set reaches 42%% at 95.0%% precision and was "
                         "WITHHELD for the 100%%-measured subset -- a choice, reversible"))

    # ---- 6. toss-ups ---------------------------------------------------------------
    tc = BASE / "data" / "shared" / "tossups_coverage.json"
    if tc.exists():
        c = json.loads(tc.read_text())
        miss = c["toss_up_rounds"] - c["rounds_with_at_least_one_event"]
        why = c.get("dropped") or {}
        findings.append(("DERIVABLE", "toss-up rounds with no buzz event", miss,
                         c["toss_up_rounds"],
                         "top reasons: " + ", ".join("%s %s" % (k[:34], v)
                                                     for k, v in list(why.items())[:2])))

    order = {"IN THERE": 0, "DERIVABLE": 1, "UNRECOVERABLE": 2}
    findings.sort(key=lambda f: (order[f[0]], -f[2]))
    cur = None
    for cat, what, n, denom, note in findings:
        if cat != cur:
            cur = cat
            print("\n=== %s ===" % cat)
        print("  %-34s %6d of %-6d (%4.1f%%)"
              % (what, n, denom, 100.0 * n / denom if denom else 0))
        print("      %s" % note)
    print("\nRead it this way: IN THERE is a code change, DERIVABLE is a decision about "
          "proof,\nUNRECOVERABLE is only a sample-size question. They are not "
          "interchangeable.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
