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
    cases -- so this FLAGS, it does not overwrite. `math/check.py bonus-answers` reports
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


def _revealed(b):
    """Positions that are lit, as a {index: char} map. Blanks and separators ignored."""
    return {i: ch for i, ch in enumerate(b) if ch not in "_ /"}


def _same_puzzle(prev_best, b):
    """Is `b` another reveal-state of the puzzle `prev_best` belongs to?

    TWO tests, and both are needed:

    * NO CONFLICT -- a lit cell the two share must hold the SAME letter. Different
      puzzles of equal length disagree almost immediately (`HOWL_NG ___D` against
      `RO_R_NG _I__` differ at position 0), which is what length alone could not see.
    * REVEALS DO NOT GO BACKWARDS -- within one puzzle the board only ever gains
      letters, so a board with FEWER lit cells than the best so far is the start of the
      next puzzle. This is what separates two same-length puzzles whose early boards are
      nearly blank and therefore conflict nowhere.
    """
    if rp.board_len(prev_best) != rp.board_len(b):
        return False
    a, c = _revealed(prev_best), _revealed(b)
    for i, ch in c.items():
        if i in a and a[i] != ch:
            return False
    return len(c) >= len(a)


def group_boards(boards):
    """Group reveal-states of the same puzzle; return the most-revealed of each.

    Grouping used to key on board LENGTH alone, which silently MERGED two puzzles of
    equal length and kept only the more-revealed one. On a Triple Toss-Up that costs a
    whole answer: ep 174156's `HOWLING WIND` and `ROARING FIRE` are both 12 characters,
    so the round yielded 2 answers instead of 3. Measured across the corpus, **478 of
    1,300 Triple Toss-Up rounds (36.8%) were short, for 533 missing answer rows.**

    Groups are CONTIGUOUS runs, because a multi-puzzle toss-up plays one puzzle to its
    solve before the next begins -- so a board joins the run in progress or starts a new
    one, and never rejoins an earlier run.
    """
    runs = []
    for b in boards:
        if runs and _same_puzzle(runs[-1][-1], b):
            runs[-1].append(b)
        else:
            runs.append([b])
    return [min(bs, key=lambda x: x.count("_")) for bs in runs]


# A board is a positional mask of the answer, but the two disagree about PUNCTUATION
# constantly and that is not a defect. Three classes, all cosmetic:
#   * hyphen vs space as a word separator -- `YELLOW-BELLIED` against `YELLOW BELLIED`
#   * apostrophe POSITION -- `YOU'VE` against `_O_V'E`, `FOOL'S` against `__OLS'`
#   * a trailing period, a colon, or `.` inside initials -- `J.R.` against `_ R`
# A first version compared the two strings position by position and flagged all of it:
# 36 rows, of which ~31 were punctuation and the letters agreed exactly. The check has to
# be about LETTERS and WORD STRUCTURE, which is what the board actually encodes.
_BOARD_FOLD = {"\u2013": "-", "\u2014": "-", "\u2019": "'", "\u2018": "'",
               "\u201c": '"', "\u201d": '"'}
# `/` is the recapper's LINE BREAK on a board and stands in for a space; a HYPHEN is a
# word separator the two sources disagree about, so both normalise to a space.
# A PERIOD, COLON, COMMA and SEMICOLON separate too, because the board gives initials
# their own cells: `J.R.` is printed `_ R` and `M.D.` is printed `M D`. Only the marks
# that sit INSIDE a word are dropped.
# `&` is a CELL on the board -- `PEA_S PLATEA_S & PRAIRIES` -- while the answer text
# drops it, so it separates rather than contributing letters. 219 rows differed on this
# alone.
_BOARD_SEP = "/-\u2013\u2014.,:;&"
_BOARD_DROP = "'\"!?"


def _board_words(text):
    """The answer or board as a list of WORDS, punctuation folded away.

    Word LENGTHS are the structural fact a board carries -- `??????N ?????` is a 7-letter
    word then a 5-letter one, and no amount of punctuation disagreement changes that.
    """
    t = "".join(_BOARD_FOLD.get(c, c) for c in (text or "").upper())
    t = "".join(" " if c in _BOARD_SEP else "" if c in _BOARD_DROP else c for c in t)
    return t.split()


def board_omits_number(answer, board):
    """The board has a NUMBER cell the answer text does not account for.

    A number puzzle displays `#` per digit rather than the numeral, so `THERE ARE # SIDES
    TO A PENTAGON` is the puzzle AS IT STOOD and the number itself is a separate bonus the
    contestant says afterwards -- "correctly said 40 for the missing number". The `#` cells
    therefore BELONG in the answer, and an answer that has them is complete.

    So this fires only when the board shows a number cell and the answer accounts for it
    NEITHER as `#` NOR as a digit. Before `#` was allowed into a caps run the harvester
    broke the run in two and the joiner glued the halves back together, dropping the cells
    entirely and leaving `THERE ARE SIDES TO A PENTAGON` -- an answer a word short of its
    own board, in 42 rows.
    """
    return (bool(re.search(r"#|\d", board or ""))
            and not re.search(r"#|\d", answer or ""))


def board_contradicts(answer, board):
    """True when the board and the answer genuinely disagree.

    After the two source fixes below, every remaining row differs only in WHERE THE WORD
    BREAKS FALL -- `FOOTLONG HOTDOG` against `_OOT__NG H_T _OG`, `SOMEDAY` against `SOME
    DAY` -- with identical letters. Hence the flag name `board_word_breaks_differ`: it is
    a note that the two sources disagree about segmentation, not a claim that either is
    wrong. It still matters, because `n_letters` and any board reconstruction depend on it.

    Two things count, and punctuation is not one of them:
      1. WORD STRUCTURE -- a different number of words, or different word lengths. This
         is what caught ep 148056's `SOLE BANKRUPT` (4+8) recorded against a board
         reading `??????N ?????` (7+5): a summary phrase harvested as a puzzle answer.
         It also catches a MISSING word, as in a board opening `##` for a number cell
         that the answer omits.
      2. A REVEALED LETTER that differs from the answer's letter in that position.

    One-directional by nature: where the differing letter is BLANK on the board the mask
    cannot choose between two candidates, which is why ep 48422's MARRIED-for-CARRIED
    does not trip it. That class needs the prose, not the board.
    """
    aw, bw = _board_words(answer), _board_words(board)
    if not bw:
        return False
    if [len(w) for w in aw] != [len(w) for w in bw]:
        return True
    return any(x != y for a, b in zip(aw, bw)
               for x, y in zip(a, b) if y not in "_?#")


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
            # A CROSSWORD HAS NO SINGLE ANSWER, so never take one from its board.
            #
            # Its "board" is a GRID -- several rows -- and the Markdown export collapses
            # runs of spaces, so `boards[0]` is just the grid's TOP ROW. `is_complete()`
            # then sees no blanks and accepts it as a finished answer, which is how
            # `answers.csv` came to record `CHICKEN MOO` (ep 31509) and `SILENT`
            # (ep 31746) as round answers. They are fragments of a grid.
            #
            # That is not merely untidy: anything checking a call against it convicts a
            # correct round, because most of the round's letters live in the rows that
            # were thrown away. An extraction agent hit both and flagged them.
            #
            # The word SET is the right representation and `crossword_words` carries it
            # (from the prose, or from the Compendium fill). Emit no answer here.
            if "crossword" in rp.round_format(r.get("label"),
                                              r.get("category")).split("|"):
                stats["crossword_no_single_answer"] += 1
                by_type[r["type"]]["puzzles"] += 1
                continue
            puzzles = group_boards(r["boards"])
            cands = None
            for puzzle_idx, board in enumerate(puzzles):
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
                    # EPISODE_ID and PUZZLE_IDX. Without them this file's key is
                    # (url, round_label), and a multi-puzzle round -- a Triple Toss-Up, a
                    # Puzzler after a wheel puzzle -- emits SEVERAL rows under one key with
                    # nothing to tell them apart. 4,761 rows share a key with another, and
                    # `export_for_extraction` was relying on CSV ROW ORDER to pick among
                    # them, which is how a Puzzler's answer once overwrote a wheel puzzle's.
                    "episode_id": d["id"],
                    "puzzle_idx": puzzle_idx,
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
                             else "answer_omits_number_cell"
                             if board_omits_number(answer, board)
                             else "board_word_breaks_differ"
                             if board_contradicts(answer, board)
                             else ""),
                    "board_at_solve": board,
                    "url": d["url"],
                })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    cols = ["air_date", "season", "episode_id", "puzzle_idx",
            "round_label", "round_type", "category",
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
