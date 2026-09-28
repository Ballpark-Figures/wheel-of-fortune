#!/usr/bin/env python3
"""Tests for the toss-up extractor, anchored on an episode checked BY HAND.

The fixture is ep174156 (S44), whose three toss-up rounds were worked through manually
before the extractor existed -- which is how three separate defects were caught: a wrong
buzz whose actor is named INSIDE its segment, an invariant that wrongly required a wrong
guess to fit the board, and an actor search that read a trailing vocative ("BORING WIND,
Wanda?!") as the PREVIOUS segment's player.
"""
import csv
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import recap_parse as rp  # noqa: E402

OUT = BASE / "data" / "shared" / "tossups_andynwof.csv"
fails = []


def check(name, cond, extra=""):
    print("  %s  %s%s" % ("PASS" if cond else "FAIL", name, ("  " + extra) if extra else ""))
    if not cond:
        fails.append(name)


def main():
    if not OUT.exists():
        print("run extract_tossups.py first"); return 1
    rows = [r for r in csv.DictReader(OUT.open(encoding="utf-8"))]
    print("ep174156 -- the hand-checked fixture")
    ep = [r for r in rows if r["episode_id"] == "174156"]
    got = {(r["round_label"], r["player"], r["outcome"], r["said"],
            int(r["reveal_n"]), int(r["reveal_total"])) for r in ep}

    # Each of these was read off the recap by hand.
    check("Tony solves ENTERTAIN YOUR BRAIN at 12/18",
          ("$1K Toss-Up", "Tony", "correct_buzz", "ENTERTAIN YOUR BRAIN", 12, 18) in got)
    check("Wanda buzzes WRONG at 7/14 with `said` unrecoverable",
          ("$2K Toss-Up", "Wanda", "wrong_buzz", "", 7, 14) in got,
          "the recap describes the error, never restates the guess")
    check("Lucy then solves LEMONS AND LIMES at 10/14",
          ("$2K Toss-Up", "Lucy", "correct_buzz", "LEMONS AND LIMES", 10, 14) in got)
    check("Wanda buzzes BORING WIND at 4/11 -- trailing vocative attribution",
          ("Triple Toss-Up", "Wanda", "wrong_buzz", "BORING WIND", 4, 11) in got,
          "`BORING WIND, Wanda?!` names the actor AFTER the guess")
    check("Tony buzzes ROARING WIND at 6/11",
          ("Triple Toss-Up", "Tony", "wrong_buzz", "ROARING WIND", 6, 11) in got)
    check("Lucy solves ROARING FIRE at 10/11",
          ("Triple Toss-Up", "Lucy", "correct_buzz", "ROARING FIRE", 10, 11) in got)

    print("\ninvariants that must hold across the whole file")
    check("every correct_buzz matches its answer letter-for-letter",
          all(rp.letters_only(r["said"]) == rp.letters_only(r["answer"])
              for r in rows if r["outcome"] == "correct_buzz"))
    check("a correct_buzz always has basis=answer_match",
          all(r["basis"] == "answer_match" for r in rows if r["outcome"] == "correct_buzz"))
    check("reveal_n never exceeds reveal_total",
          all(int(r["reveal_n"]) <= int(r["reveal_total"]) for r in rows))
    check("reveal_total is the answer's letter count",
          all(int(r["reveal_total"]) == len(rp.letters_only(r["answer"])) for r in rows))
    check("no event has an empty player",
          all((r["player"] or "").strip() for r in rows))
    # A wrong buzz that EQUALS the answer would be a contradiction in terms.
    check("no wrong_buzz `said` equals its answer",
          not any(r["said"] and rp.letters_only(r["said"]) == rp.letters_only(r["answer"])
                  for r in rows if r["outcome"] == "wrong_buzz"))
    # Within a puzzle, the reveal level must not go BACKWARDS: boards are reveal states in
    # ascending order, so a later event cannot sit on a less-revealed board.
    seqs = {}
    for r in rows:
        seqs.setdefault((r["episode_id"], r["round_label"], r["puzzle_idx"]), []).append(
            (int(r["seq"]), int(r["reveal_n"])))
    bad = [k for k, v in seqs.items()
           if [n for _s, n in sorted(v)] != sorted(n for _s, n in v)]
    check("reveal level never decreases within a puzzle", not bad,
          "%d puzzle(s) out of order" % len(bad) if bad else "")

    print("\n%s" % ("ALL PASS" if not fails else "FAILED: %s" % ", ".join(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
