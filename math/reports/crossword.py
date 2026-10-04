"""How many Crossword rounds are ABANDONED for want of a grid, and what would gate them?

RULE 5 marks a Crossword round `unclear` when it has neither a printed grid nor a
complete word set, because without one the hits cannot be checked against an answer.
Three extraction agents independently reported the same consequence: the prose is
complete and the money reconciles to the dollar, yet the round yields ZERO calls.

That trade is the user's to make, not the pipeline's, so this only measures it: how
many rounds it costs, and which OTHER gates would still hold them if the calls were
kept. G1 and G6 need an answer; G2, G5 and G7 do not.
"""
import collections
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import recap_parse as rp  # noqa: E402

# A Crossword round is identified by its LABEL **or** by its CATEGORY: the recapper puts
# the clue in the category slot, and sometimes the round keeps an ordinary label while only
# the category says what it is -- `Round 1` with `CROSSWORD (? MILK)`, `Eggland's Best
# Mystery Round` with `CROSSWORD (SAND ?)`. Counting by label alone undercounted: 765
# rounds instead of 782, and 322 gridless instead of 326.
#
# Deliberately NOT extended to a bare `BLANK` category or a `POKER ___` clue shape. Those
# match in S10-S11, which PREDATES the Crossword round -- one recap records its debut
# outright: "Tonight marks the debut of a new round called the Crossword round" (S33).
XWORD = re.compile(r"Crossword", re.I)
XWORD_CAT = re.compile(r"^\s*CROSSWORD\b", re.I)


def is_crossword(r):
    """Now a THIN WRAPPER, kept so this script stays the regression test for the shared one.

    This was the third of three independent crossword detectors. It disagreed with the
    others -- 782 rounds here against 765 for the label-only copy in `validate_extraction`,
    which meant G6's crossword n/a was being applied to 17 rounds that ARE crosswords. The
    detector now lives once, in `recap_parse.round_format`, and this function delegates to
    it. The value of keeping this script pointed at the same question is that its own count
    is an independent check: `round_format` returns 783, the one extra being a `Crossowrd`
    typo round that the old regexes missed and that genuinely is a crossword.
    """
    return "crossword" in rp.round_format(r.get("label"), r.get("category")).split("|")
# A money figure the recap states, which is what G7 reconciles against.
MONEY = re.compile(r"\$[\d,]+")
SOLVE = re.compile(r"(?:solve[sd]?|reads|IDed|named)[^.$\n]{0,90}?for \$", re.I)


def main(path=str(pathlib.Path(__file__).resolve().parent.parent / "data" / "local" / "andynwof" / "structure.ndjson")):
    v = collections.Counter()
    by_season = collections.Counter()
    for raw in open(path):
        ep = json.loads(raw)
        for r in ep.get("rounds") or []:
            if r["type"] != "wheel" or not is_crossword(r):
                continue
            v["crossword rounds, total"] += 1
            has_grid = bool(r.get("boards") or r.get("board_states"))
            body = r.get("body") or ""
            if has_grid:
                v["  has a printed grid -> gateable by G1/G6 today"] += 1
                continue
            v["  NO grid -> currently abandoned"] += 1
            by_season[ep.get("season")] += 1
            if SOLVE.search(body):
                v["      ...but states a SOLVE figure -> G7 could gate it"] += 1
            elif MONEY.search(body):
                v["      ...states some money figure -> G7 may gate it"] += 1
            else:
                v["      ...no money figure at all -> only G2/G5 would hold it"] += 1
    for k, c in v.most_common():
        print("%-56s %5d" % (k, c))
    total = v["crossword rounds, total"]
    nogrid = v["  NO grid -> currently abandoned"]
    if total:
        print("\nabandoned share of all Crossword rounds: %.1f%%" % (100.0 * nogrid / total))
    print("\nby season:")
    for s in sorted(x for x in by_season if x is not None):
        print("  S%-3s %3d" % (s, by_season[s]), end="")
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
