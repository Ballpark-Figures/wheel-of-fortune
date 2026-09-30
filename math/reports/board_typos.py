#!/usr/bin/env python3
"""How many puzzles lose their answer to a MISTYPED BOARD?

`board_matches` requires the candidate's letter count to equal the board's cell count,
which is right: it is the constraint that turns "find the answer in the prose" from a
guess into a check. But it means a recapper who types one cell too many or too few
destroys the match, and the puzzle is reported as having no answer at all. The defect
is invisible in that report -- it looks identical to a puzzle whose answer was simply
never written down.

Episode 156856 is the worked example: `SUN-DRENCHED BEACHES` printed as
`S _ N - D R _ E N C H _ D`, nine cells for the eight of DRENCHED. The answer was
rejected, so the round reached the extraction agents with `known_answers: []`, and G1
then had nothing to check the board against.

This MEASURES the class. It changes nothing and adopts no answer: a near-match is not
evidence enough to record a puzzle answer, and `answers.csv` stays as it is. The
question it answers is how much is at stake -- one round, or hundreds.

Usage:
    python3 math/check.py board-typos [--show N]
"""

import argparse
import collections
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import recap_parse as rp  # noqa: E402
import extract_answers as ea  # noqa: E402

BASE = pathlib.Path(__file__).resolve().parent.parent
SRC = BASE / "data" / "local" / "andynwof" / "structure.ndjson"


def cells(s):
    return re.sub(r"[^A-Z0]", "", (s or "").upper().replace("_", "0"))


def plain(s):
    return re.sub(r"[^A-Z0]", "", (s or "").upper().replace("?", "0"))


def off_by_one_match(board, cand):
    """Does `cand` match `board` if exactly one board cell is removed?

    Only the INSERTED-cell direction is tested, because that is the one a recapper
    actually produces (a stray square typed into a word) and because deleting a cell
    from the candidate would mean dropping a letter of the answer, which no typo in
    the board can justify. Returns the index of the droppable cell, or None.
    """
    b, c = cells(board), plain(cand)
    if len(b) != len(c) + 1 or not c:
        return None
    for i in range(len(b)):
        trial = b[:i] + b[i + 1:]
        if all(x == "0" or x == y for x, y in zip(trial, c)):
            return i
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", type=int, default=8)
    args = ap.parse_args()
    if not SRC.exists():
        sys.exit("missing %s - run build_structure.py first" % SRC)

    stat = collections.Counter()
    hits = []
    for line in SRC.open(encoding="utf-8"):
        d = json.loads(line)
        for rnd in d["rounds"]:
            boards = rnd["boards"]
            if not boards:
                continue
            groups = ea.group_boards(boards)
            cands = rp.answer_candidates(rnd["body"], boards)
            for board in groups:
                stat["puzzles with a board"] += 1
                if rp.is_complete(board):
                    stat["answer found normally"] += 1
                    continue
                # Mirror extract_answers exactly: dedupe candidates by letters, and
                # treat several DISTINCT matches as no answer, not as one.
                exact = {rp.letters_only(c): c for c in cands
                         if rp.board_matches(board, c)}
                if len(exact) == 1:
                    stat["answer found normally"] += 1
                    continue
                if len(exact) > 1:
                    stat["ambiguous already (several exact)"] += 1
                    continue
                near = [(c, off_by_one_match(board, c)) for c in cands]
                near = [(c, i) for c, i in near if i is not None]
                # Several different near-matches means the evidence is not decisive,
                # which is the same reason the exact matcher skips ambiguous puzzles.
                uniq = {rp.letters_only(c) for c, _ in near}
                if len(uniq) == 1:
                    stat["NO answer, but ONE off-by-one candidate"] += 1
                    hits.append((d.get("url"), rnd.get("label"), board, near[0][0]))
                elif len(uniq) > 1:
                    stat["NO answer, several off-by-one candidates"] += 1
                else:
                    stat["NO answer, no near candidate either"] += 1

    for k, v in stat.most_common():
        print("%-42s %6d" % (k, v))
    n = stat["puzzles with a board"]
    if n:
        print("\nsingle-candidate off-by-one rescuable: %d  (%.2f%% of puzzles"
              " with a board)" % (stat["NO answer, but ONE off-by-one candidate"],
                                  100.0 * stat["NO answer, but ONE off-by-one candidate"] / n))
    print("\nexamples:")
    for url, label, board, cand in hits[:args.show]:
        print("  %s  %s" % (label, url))
        print("     board %r" % board)
        print("     cand  %r" % cand)


if __name__ == "__main__":
    main()
