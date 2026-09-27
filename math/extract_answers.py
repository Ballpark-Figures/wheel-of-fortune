#!/usr/bin/env python3
"""Extract puzzle ANSWERS from recaps, deterministically, with no LLM.

Two strategies, both verified rather than guessed:

1. The recap prints a board with nothing hidden. That board IS the answer.
2. The recap prints a PARTIALLY revealed board and writes the answer out in the
   prose. The board is then a hard constraint -- same letter count, every revealed
   letter in the right place -- so the right caps run can be identified by CHECK
   rather than by guess. Where several distinct caps runs satisfy the board, or
   none does, the puzzle is reported and skipped.

Boards within a round are GROUPED BY LETTER COUNT, because a round can legitimately
hold several different puzzles -- a Triple Toss-Up holds three, a Fortune Frenzy up
to five -- while the several boards of ONE puzzle are just reveal states of the same
string and share a length. The most-revealed board in each group represents it.

Outputs:
    math/data/shared/answers.csv
    math/data/shared/answers_coverage.json

Usage:
    python3 math/extract_answers.py
"""

import collections
import csv
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import recap_parse as rp  # noqa: E402

# The physical board is four rows of 12/13/14 squares, so an answer longer than 52
# letters cannot be one puzzle -- it means two puzzles were merged into one board.
BOARD_CAPACITY = 52
MIN_PLAUSIBLE = 4
# Fewest revealed cells for a prose match to count as verified. See
# recap_parse.revealed_count for the measurement behind it.
REVEAL_MIN = 1

BASE = pathlib.Path(__file__).resolve().parent
SRC = BASE / "data" / "local" / "andynwof" / "structure.ndjson"
OUT = BASE / "data" / "shared" / "answers.csv"
REPORT = BASE / "data" / "shared" / "answers_coverage.json"


MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"], 1)}


def second_source_bonus():
    """air_date -> the Angelfire compendium's puzzle, where it gives exactly one.

    A bonus board is short and mostly blank, so `board_matches` is a much weaker check
    there than on a wheel puzzle -- and the recap prints the contestant's FAILED
    GUESSES in caps right beside the answer, so a wrong guess of the right shape
    passes cleanly. Nothing internal to the source can catch that. The Angelfire
    compendium is an independent transcription by a different person, so where it
    disagrees AND its puzzle also fits our board, the evidence does not pick between
    them and we must not assert ours as settled. Measured over 1,631 overlapping
    rounds: 98.3% agree, and of the disagreements both sources are wrong in some
    cases -- so this FLAGS, it does not overwrite. `audit_bonus_answers.py` reports
    them with the prose for adjudication.
    """
    path = BASE / "data" / "shared" / "bonus_rounds.csv"
    if not path.exists():
        return {}
    seen = collections.defaultdict(list)
    with path.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            m = re.match(r"\s*(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", r["date"] or "")
            puz = (r.get("puzzle") or "").strip()
            if not m or not puz:
                continue
            mon = MONTHS.get(m.group(2).lower())
            if mon:
                seen["%s-%02d-%02d" % (m.group(3), mon, int(m.group(1)))].append(puz)
    return {k: v[0] for k, v in seen.items() if len(v) == 1}


def group_boards(boards):
    """Group reveal-states of the same puzzle; return the most-revealed of each."""
    groups = collections.OrderedDict()
    for b in boards:
        groups.setdefault(rp.board_len(b), []).append(b)
    out = []
    for _, bs in groups.items():
        out.append(min(bs, key=lambda x: x.count("_")))
    return out


# Punctuation differences between the answer and the printed board are cosmetic and
# swamp the real defects if not folded first: trailing periods and dash/quote variants
# account for ~20% of rows, and a `/` on a board is the recapper's LINE BREAK standing in
# for a space -- that one alone produced all 73 of S26's apparent contradictions.
_BOARD_FOLD = {"\u2013": "-", "\u2014": "-", "\u2019": "'", "\u2018": "'",
               "\u201c": '"', "\u201d": '"', "/": " "}


def _fold_for_board(text):
    return "".join(_BOARD_FOLD.get(c, c)
                   for c in (text or "").strip().upper()).rstrip(".!?,:;")


def board_contradicts(answer, board):
    """True when a REVEALED board cell disagrees with the answer at that position.

    `board_at_solve` is a positional mask, so this is deterministic. It caught a real
    defect nothing else could: ep 48422's Round 2 answer was the contestant's MISSOLVE.
    Measured over all 47,756 answers, 36 rows -- 0.08% -- fail it, spread 1-3 per season
    with no concentration.

    One-directional by nature: where the differing letter is BLANK on the board the mask
    cannot choose, which is why 48422 itself does not trip it. A length mismatch is not
    reported here, since 1,384 of 1,386 of those are spacing-only with identical letter
    counts.
    """
    a, b = _fold_for_board(answer), _fold_for_board(board)
    if not b or len(a) != len(b):
        return False
    return any(x != y for x, y in zip(a, b) if y not in "_?")


def disputed(round_type, air_date, answer, board, second):
    """Does an independent source give a DIFFERENT answer that also fits this board?"""
    if round_type != "bonus" or not air_date:
        return False
    theirs = second.get(air_date)
    if not theirs or rp.letters_only(theirs) == rp.letters_only(answer):
        return False
    return rp.board_matches(board, theirs)


def main():
    if not SRC.exists():
        sys.exit(f"missing {SRC} - run build_structure.py first")

    rows, stats = [], collections.Counter()
    by_type = collections.defaultdict(collections.Counter)
    second = second_source_bonus()

    for line in SRC.open(encoding="utf-8"):
        d = json.loads(line)
        for r in d["rounds"]:
            if not r["boards"]:
                stats["round_without_board"] += 1
                continue
            puzzles = group_boards(r["boards"])
            cands = None
            for board in puzzles:
                by_type[r["type"]]["puzzles"] += 1
                how = None
                answer = None

                if rp.is_complete(board):
                    answer, how = board, "complete_board"
                else:
                    if cands is None:
                        # Strip an appended nostalgia puzzle first: it belongs to no
                        # round, and harvesting it gave 105 rounds a second answer.
                        cands = rp.answer_candidates(
                            rp.strip_trailing_filler(r["body"]), r["boards"])
                    # A board revealing NOTHING checks only the candidate's length,
                    # so a prose match against one is an assertion, not a check.
                    hits = ({} if rp.revealed_count(board) < REVEAL_MIN else
                            {rp.letters_only(c): c for c in cands
                             if rp.board_matches(board, c)})
                    if len(hits) == 1:
                        answer, how = next(iter(hits.values())), "prose_matched_board"
                    elif len(hits) > 1:
                        stats["ambiguous_prose"] += 1
                        by_type[r["type"]]["ambiguous"] += 1
                    else:
                        stats["answer_not_recoverable"] += 1
                        by_type[r["type"]]["unrecoverable"] += 1

                if answer is None:
                    continue
                stats[how] += 1
                by_type[r["type"]]["answer"] += 1
                rows.append({
                    "air_date": d.get("air_date") or "",
                    "season": d["season"],
                    "round_label": r["label"],
                    "round_type": r["type"],
                    "category": r["category"] or "",
                    "answer": re.sub(r"\s+", " ", answer).strip(),
                    "n_letters": len(rp.letters_only(answer)),
                    "method": how,
                    "flag": ("over_board_capacity"
                             if len(rp.letters_only(answer)) > BOARD_CAPACITY
                             else "implausibly_short"
                             if len(rp.letters_only(answer)) < MIN_PLAUSIBLE
                             else "disputed_second_source"
                             if disputed(r["type"], d.get("air_date"), answer,
                                         board, second)
                             else "board_contradicts_answer"
                             if board_contradicts(answer, board)
                             else ""),
                    "board_at_solve": board,
                    "url": d["url"],
                })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    cols = ["air_date", "season", "round_label", "round_type", "category",
            "answer", "n_letters", "method", "flag", "board_at_solve", "url"]
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    uniq = {rp.letters_only(r["answer"]) for r in rows}
    total_puzzles = sum(c["puzzles"] for c in by_type.values())
    report = {
        "puzzles_seen": total_puzzles,
        "answers_recovered": len(rows),
        "unique_answers": len(uniq),
        "recovery_pct": round(100 * len(rows) / max(total_puzzles, 1), 1),
        "stats": dict(stats.most_common()),
        "by_round_type": {k: dict(v) for k, v in by_type.items()},
    }
    REPORT.write_text(json.dumps(report, indent=2))

    print(f"puzzles seen        {total_puzzles}")
    print(f"answers recovered   {len(rows)}  ({report['recovery_pct']}%)  "
          f"{len(uniq)} unique")
    for k, v in stats.most_common():
        print(f"  {k:<26} {v}")
    flagged = collections.Counter(r["flag"] for r in rows if r["flag"])
    print(f"  implausible (flagged, kept) {sum(flagged.values())} {dict(flagged)}")
    print("\nby round type:")
    for t, c in sorted(by_type.items(), key=lambda kv: -kv[1]["answer"]):
        print(f"  {t:<10} {c['answer']:>6} / {c['puzzles']:<6} "
              f"({100*c['answer']//max(c['puzzles'],1)}%)   "
              f"ambiguous={c['ambiguous']:<5} unrecoverable={c['unrecoverable']}")
    print(f"\n-> {OUT}\n-> {REPORT}")


if __name__ == "__main__":
    sys.exit(main())
