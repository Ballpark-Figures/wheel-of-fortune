"""Does every answer AGREE with the board the recap printed at the solve?

Found by an extraction agent, not by any gate: ep 48422's Round 2 `known_answer` is the
contestant's MISSOLVE (`...I MARRIED`) rather than the answer (`...I CARRIED`). The
answer string itself was wrong in the corpus, and nothing checked it.

`board_at_solve` is a positional mask of the same length as the answer, so this is a
deterministic check: every REVEALED cell must equal the answer's character at that
position. A disagreement means one of the two is wrong, and either way the row needs a
human look.

The check is one-directional and cannot catch every defect. 48422's board reads
`__RRIED`, so M and C are both blank and the mask cannot tell them apart -- that one is
only visible in the prose. What this finds is the subset the board DOES contradict, which
puts a floor on how common the problem is.
"""
import collections
import csv
import pathlib
import sys

ANSWERS = pathlib.Path(__file__).resolve().parent / "data/shared/answers.csv"
BLANK = set("_?")

# Punctuation differences between the answer string and the printed board are cosmetic
# and would otherwise drown the real defects: 20.6% of rows differ only by a trailing
# period the board omits, an en-dash where the answer has a hyphen, or a curly quote.
# `/` on a board is the recapper's LINE BREAK -- where the puzzle wraps to the next
# board row -- so it stands in for a space. It accounted for 73 of S26's 73 apparent
# contradictions on its own.
_FOLD = {"\u2013": "-", "\u2014": "-", "\u2019": "'", "\u2018": "'",
         "\u201c": '"', "\u201d": '"', "/": " "}


def normalise(s):
    s = "".join(_FOLD.get(ch, ch) for ch in (s or "").strip().upper())
    return s.rstrip(".!?,:;")


def disagreements(answer, board):
    """Positions where a revealed board cell contradicts the answer."""
    if len(answer) != len(board):
        return None                      # a length mismatch is its own defect
    bad = []
    for i, (a, b) in enumerate(zip(answer.upper(), board.upper())):
        if b in BLANK:
            continue
        if a != b:
            bad.append((i, a, b))
    return bad


def main():
    v = collections.Counter()
    by_season = collections.Counter()
    by_method = collections.Counter()
    examples = []
    for r in csv.DictReader(ANSWERS.open(encoding="utf-8")):
        ans, board = normalise(r["answer"]), normalise(r["board_at_solve"])
        v["rows"] += 1
        if not board:
            v["no board_at_solve -- unchecked"] += 1
            continue
        bad = disagreements(ans, board)
        if bad is None:
            v["LENGTH mismatch answer vs board"] += 1
            if len(examples) < 14:
                examples.append(("LEN", r, "answer %d chars, board %d"
                                 % (len(ans), len(board))))
        elif bad:
            v["revealed cell CONTRADICTS the answer"] += 1
            by_season[r["season"]] += 1
            by_method[r["method"]] += 1
            if len(examples) < 14:
                examples.append(("CONTRA", r, ", ".join(
                    "pos %d answer %s vs board %s" % t for t in bad[:3])))
        else:
            v["agrees"] += 1
    for k in ("rows", "agrees", "revealed cell CONTRADICTS the answer",
              "LENGTH mismatch answer vs board", "no board_at_solve -- unchecked"):
        if v[k]:
            print("  %-42s %6d  (%.2f%%)" % (k, v[k], 100.0 * v[k] / v["rows"]))
    if by_method:
        print("\ncontradictions by method:")
        for k, c in by_method.most_common():
            print("  %-28s %5d" % (k, c))
    if by_season:
        print("\ncontradictions by season:")
        for s in sorted(by_season, key=lambda x: int(x) if x.isdigit() else 0):
            print("  S%-3s %3d" % (s, by_season[s]), end="")
        print()
    if examples:
        print("\nexamples:")
        for kind, r, why in examples:
            print("  %-7s S%-3s %-22s %s" % (kind, r["season"], r["round_label"][:22], why))
            print("          answer %r" % r["answer"][:70])
            print("          board  %r" % r["board_at_solve"][:70])
    return 0


if __name__ == "__main__":
    sys.exit(main())
