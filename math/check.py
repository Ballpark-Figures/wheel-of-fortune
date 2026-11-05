#!/usr/bin/env python3
"""One command for every standing check, grouped by the question it answers.

    python3 math/check.py all            every report that needs no arguments
    python3 math/check.py rules          the rule table: do we trust what we price with?
    python3 math/check.py conflicts      where two sources disagree, or a recap is wrong
    python3 math/check.py coverage       what we extracted, and how much is really checked
    python3 math/check.py gate-coverage  one report by name
    python3 math/check.py --list         what exists

WHY THIS FILE EXISTS. Each report under `reports/` began as its own top-level script,
written to answer one question in one conversation and then abandoned -- so the answers
aged out silently and the same detector got rewritten in three disagreeing copies. A
report nobody can find is a report nobody re-runs, and an un-re-run measurement is just a
number somebody once quoted. Every report is therefore reachable from here, and `all`
makes the whole set a single gate after any change to the pipeline.

TWO REPORTS ARE DELIBERATELY NOT IN `all`: `run-diff` and `agent-agreement` compare two
things the caller has to name, so there is no honest default. `check.py --list` marks them.
"""
import argparse
import importlib
import pathlib
import sys
import time
import traceback

BASE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

# The extraction trials, in the order they were run. Every report that pools across runs
# takes all of them; a report that can only look at ONE is run once per directory rather
# than being handed a single default, because "sufficiency over final5" reported as the
# sufficiency figure is the denominator failure this project keeps relearning.
RUNS = ("final5", "rand1", "rand2", "pre34", "armA", "xword", "derive")
RUN_DIRS = [BASE / "data/local/extraction" / r for r in RUNS]

# name -> (module, group, default argv, one-line purpose)
# A default argv of None means the report needs arguments the caller must supply, so it is
# excluded from `all` / the group runs rather than guessed at.
REPORTS = {
    # ---- do we trust our rules? -------------------------------------------------------
    "wedge-cash": ("wedge_cash", "rules", ["--runs"] + [str(d) for d in RUN_DIRS],
        "derive each wedge's cash value from the money gaps it leaves"),
    "wedge-notation": ("wedge_notation", "rules", [],
                       "every notation the recapper uses for a wedge, and how often"),
    "wrong-answers": ("wrong_answers", "coverage", [],
                      "contestants' wrong answers recorded, with text, per round type"),
    "run-status": ("run_status", "coverage", [],
                   "dispatched shards done/partial/empty, from the results on disk"),
    "phase-flag": ("phase_flag", "coverage", [],
                   "splitter's two-phase hint vs the phases census1 readers marked"),
    "prize-boundary": ("prize_boundary", "rules", [],
                       "prize-wedge letter: G7 at $0 vs $500 per letter, S28-S31"),
    "wedge-residuals": ("wedge_residuals", "rules", [],
                        "unwritten-value wedges in figures that fail, and by how much"),
    "singles": ("singles", "rules", [],
                "'$X A and B singles': G7 under the joint vs per-letter reading"),
    "prize-folding": ("prize_folding", "rules", [],
                      "does a prize FOLD into the round figure or sit beside it, by season"),
    "rule-coverage": ("rule_coverage", "rules", [],
                      "is each rule CONFIRMED, and in which ERAS -- readiness as a number"),
    "rule-mutation": ("rule_mutation", "rules", [],
                      "set each rule WRONG -- would the coverage report even notice?"),
    "round-starter": ("round_starter", "rules", [],
                      "who starts each round -- the check RULES.md deferred to QA"),
    "data-quality": ("data_quality", "coverage", [],
                     "ONE TABLE: what we have, what is CHECKED, and how much was right"),
    "bonus-picks": ("bonus_picks", "conflicts", [],
                    "board-solved bonus picks against an independent read of the prose"),
    "tossup-cross": ("tossup_cross", "conflicts", [],
                     "toss-up buzzers: the roster method against a prose read"),
    # ---- where are we wrong, or unsure? -----------------------------------------------
    # Not a defect hunt: a MODE comparison. Two runs over the SAME episodes, differing only
    # in who decides which rounds exist -- our splitter, or the extractor reading the whole
    # recap. Reported per arm, because the hard cases and a fair sample are different sets.
    # Counted in distinct EPISODES and SHARDS, never claim rows: a claim filed once is a
    # lead, the same claim from six shards is a finding, and row counts inflate with both.
    # 39% of every contradiction ever filed was a doc disagreeing with the code or with
    # itself. This asks the question that would have caught all of them.
    # Four separate not-a-board reports were each inviting their own narrow patch. This asks
    # the general question -- are this round's boards states of ONE puzzle? -- and finds all
    # four plus two classes nobody had named.
    "board-states": ("board_states", "conflicts", [],
                     "boards that are not successive states of one puzzle"),
    "doc-drift": ("doc_drift", "conflicts", [],
                  "does what the docs say about each wedge match what the code prices"),
    "claims": ("claims", "conflicts", [],
               "every claim a run filed, clustered, with how many shards agree"),
    "mode-compare": ("mode_compare", "conflicts", ["we1", "s34run", "we1"],
                     "whole-episode vs sliced extraction over the same episodes"),
    "board-typos": ("board_typos", "conflicts", [],
                    "puzzles whose answer is lost to a mistyped board"),
    "answer-vs-board": ("answer_vs_board", "conflicts", [],
                        "answers that contradict the board the recap printed"),
    "bonus-sources": ("bonus_sources", "conflicts", [],
                      "the two independent bonus-pick sources against each other"),
    "answer-vs-compendium": ("answer_vs_compendium", "conflicts", [],
        "do our puzzle answers match the Compendium's transcription"),
    "bonus-answers": ("bonus_answers", "conflicts", [],
                      "bonus answers against the second source, and where ours is wrong"),
    "crossword-sets": ("crossword_sets", "conflicts",
                       [["--results"] + [str(d / "results") for d in RUN_DIRS]],
                       "Compendium crossword word sets against what the recaps say"),
    "llm-vs-deterministic": ("llm_vs_deterministic", "conflicts",
                             [["--runs"] + [str(BASE / "data/local/extraction" / r)
                                            for r in ("whole",)]],
                             "the LLM's toss-up and bonus work against the pattern extractor"),
    "agent-agreement": ("agent_agreement", "conflicts", None,
                        "two agents on the same episodes  (--results --a --b)"),
    # ---- can we trust the extraction? -------------------------------------------------
    "identity": ("identity", "coverage",
                 [["--runs"] + [str(d) for d in RUN_DIRS]],
                 "does each player's money add up to the figure the recap states"),
    "gaps": ("gaps", "coverage", [],
             "every gap sorted IN THERE / DERIVABLE / UNRECOVERABLE"),
    "gate-coverage": ("gate_coverage", "coverage", [str(d) for d in RUN_DIRS],
        "pass rate BESIDE coverage, plus defect clusters"),
    "categories": ("categories", "coverage", [],
        "do we have a CATEGORY for every round, and from which source"),
    "money-gaps": ("money_gaps", "coverage", [str(d) for d in RUN_DIRS],
        "is an unpriced round a SOURCE ceiling or OUR backlog"),
    "wild-card-rounds": ("wild_card_rounds", "rules", [],
        "which rounds the Wild Card is on the wheel: every landing on it, by money round"),
    "mw-flip": ("mw_flip", "rules", [],
        "what a won Mystery Wedge flip paid -- car, spree or cash -- by air date"),
    "bank-multiplier": ("bank_multiplier", "rules", [],
        "'N R's to double up': multiplied money or a wheel space, by season"),
    "category-bonus-era": ("category_bonus_era", "rules", [],
        "what a paid category bonus was worth, by season, printed vs worked out"),
    "space-1000": ("space_1000", "rules", [],
        "which seasons have a plain $1,000 wheel space, counted from reader hits"),
    "wheel-landings": ("wheel_landings", "rules", None,
        "does a season's wheel in spaces.csv match the recaps' stated landings (--season N)"),
    "money-fails": ("money_fails", "coverage", [],
        "the money rounds that do NOT add up, sorted: recap error, small slip, or by wedge"),
    "round-coverage": ("round_coverage", "coverage", [],
        "HOW BAD IS IT: money and letters over EVERY money round, nothing excluded"),
    "games": ("games", "conflicts", [],
        "the game summary (games.py): banked money against printed solve figures and final standings"),
    "usable-audit": ("usable_audit", "conflicts", [],
        "could a USABLE game still be missing a win? gap checks by tier, and backed-out values tested"),
    "sufficiency": ("sufficiency", "coverage",
                    [["--run", str(d)] for d in RUN_DIRS],
                    "is the extraction enough to ANSWER the strategy question"),
    "turn-accounting": ("turn_accounting", "coverage",
                        [["--run", str(d)] for d in RUN_DIRS],
                        "does the extraction account for every turn the prose announces"),
    "round-headers": ("round_headers", "coverage", [],
                      "round headers the slicer does not recognise -- silently lost rounds"),
    "merged-rounds": ("merged_rounds", "coverage", [],
                      "rounds that SWALLOW a neighbour, so a whole round disappears"),
    "crossword": ("crossword", "coverage", [],
                  "crossword rounds abandoned for want of a grid, and what would gate them"),
    "inferred-calls": ("inferred_calls", "coverage",
                       [[str(d / "results")] for d in RUN_DIRS],
                       "every call an agent marked `inferred`, for checking by hand"),
    "inferred-summary": ("inferred_calls", "coverage", [["--summary"]],
                         "how much the analyses read is the reader's inference: ordering, inferred calls"),
    "run-diff": ("run_diff", "coverage", None,
                 "A/B two runs over the same episodes  (--before --after)"),
}

GROUPS = ("rules", "conflicts", "coverage")

_HEADLINE = {
    "rules": "DO WE TRUST OUR RULES?",
    "conflicts": "WHERE DO THE SOURCES DISAGREE, OR THE RECAP GET IT WRONG?",
    "coverage": "CAN WE TRUST THE EXTRACTION?",
}


def run_one(name):
    """Run one report. Returns True if it completed, False if it raised.

    A report that raises must NOT take the rest of the run down with it -- half the value
    of `all` is seeing which checks still work after a change, and an exception in one is
    itself a finding. So the traceback is printed and the runner continues.
    """
    mod_name, _group, argv, _purpose = REPORTS[name]
    print("\n" + "-" * 78)
    print("REPORT  %s" % name)
    print("-" * 78)
    mod = importlib.import_module("reports." + mod_name)
    # A list of LISTS means the report can only examine one input at a time, so it is
    # invoked once per input instead of being given a single one that would stand in for
    # all of them.
    batches = argv if (argv and isinstance(argv[0], list)) else [list(argv or [])]
    saved, t0, ok = sys.argv, time.time(), True
    for one in batches:
        if len(batches) > 1:
            print("\n  ... %s" % " ".join(pathlib.Path(a).name for a in one if "/" in a))
        sys.argv = ["check.py " + name] + list(one)
        try:
            mod.main()
        except SystemExit as e:                   # argparse or an explicit exit
            if e.code not in (0, None):
                print("  ** exited %s **" % e.code)
                ok = False
        except Exception:
            traceback.print_exc()
            print("  ** %s RAISED -- that is itself a finding **" % name)
            ok = False
        finally:
            sys.argv = saved
    print("  (%.1fs)" % (time.time() - t0))
    return ok


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("target", nargs="?", default="--list",
                    help="'all', a group (%s), or a report name" % ", ".join(GROUPS))
    ap.add_argument("--list", action="store_true", help="list the reports and exit")
    args, rest = ap.parse_known_args()

    if args.list or args.target == "--list":
        print(__doc__.split("WHY THIS FILE")[0].rstrip() + "\n")
        for g in GROUPS:
            print("%s  -- %s" % (g.upper(), _HEADLINE[g]))
            for name, (_m, grp, argv, purpose) in REPORTS.items():
                if grp != g:
                    continue
                mark = "  " if argv is not None else " *"
                print("   %s %-17s %s" % (mark, name, purpose))
            print()
        print(" * needs arguments, so it is excluded from `all` and the group runs.")
        return 0

    if args.target == "all":
        names = [n for n, v in REPORTS.items() if v[2] is not None]
    elif args.target in GROUPS:
        names = [n for n, v in REPORTS.items()
                 if v[1] == args.target and v[2] is not None]
    elif args.target in REPORTS:
        names = [args.target]
        if rest:                                  # pass the caller's own flags through
            mod, grp, _argv, purpose = REPORTS[args.target]
            REPORTS[args.target] = (mod, grp, rest, purpose)
    else:
        print("unknown target %r -- try --list" % args.target)
        return 2

    ok, bad = [], []
    for n in names:
        (ok if run_one(n) else bad).append(n)

    print("\n" + "=" * 78)
    print("%d report(s) ran, %d raised" % (len(ok), len(bad)))
    if bad:
        print("  raised: %s" % ", ".join(bad))
    print("=" * 78)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
