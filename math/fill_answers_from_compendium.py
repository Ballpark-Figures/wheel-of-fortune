#!/usr/bin/env python3
"""Fill answers we lack from the Compendium -- into a SEPARATE, GITIGNORED file.

**IT DOES NOT TOUCH `answers.csv`, AND THAT IS DELIBERATE.** `answers.csv` is committed,
and `wheel-of-fortune` goes public at release, so writing the Compendium's puzzle text into
it would republish their data. The maintainer gave the user an export on request; that is
permission to USE, and nobody has asked about redistribution. Until someone does, their
text lives only under `data/local/`, which is gitignored.

So this writes `data/local/compendium/answers_filled.csv`, same shape as `answers.csv` plus
a `source` column, carrying BOTH our rows and the filled ones. A consumer that wants the
filled set reads this file; everything else keeps reading `answers.csv` and is unaffected.

WHAT IT UNLOCKS, measured:
  * **314 of the 326 GRIDLESS CROSSWORD rounds** -- rounds with neither an answer nor a
    board, which the pipeline abandons outright today. This is the single largest category
    of rounds we throw away, and the Compendium covers 96% of it.
  * **169 Triple Toss-Up puzzles** still missing after the board-grouping fix.
  * 3,376 rounds in total across wheel, bonus, toss-up and speed-up.

EVERY FILLED ROW IS LABELLED `source=compendium`, because a filled answer is a different
grade of evidence from one parsed out of the recap itself: it agrees with the recap 98.91%
of the time where both exist, which is high but not 100%, and the rows being filled here are
by definition ones the recap did not yield. Nothing downstream should be unable to tell
them apart.
"""
import collections
import csv
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import compendium as C  # noqa: E402
import recap_parse as rp  # noqa: E402

BASE = pathlib.Path(__file__).resolve().parent
OURS = BASE / "data" / "shared" / "answers.csv"
OUT = BASE / "data" / "local" / "compendium" / "answers_filled.csv"


def main():
    comp, ours = C.load_compendium(), C.load_ours()
    rows = list(csv.DictReader(OURS.open(encoding="utf-8")))
    cols = list(rows[0].keys()) if rows else []
    have = {(r["episode_id"], r["round_label"], r["puzzle_idx"]): r for r in rows}
    answers = {k: v["answer"] for k, v in have.items()}

    stats = collections.Counter()
    filled = []
    for d, ep in ours.items():
        their_rows = comp.get(d)
        if not their_rows:
            continue
        for rnd, idx, their in C.join_episode(ep, their_rows, answers=answers,
                                              letters_only=rp.letters_only):
            if their is None:
                continue
            key = (str(ep["id"]), rnd.get("label") or "", str(idx))
            if rp.letters_only(answers.get(key) or ""):
                continue                       # we already have it -- never overwrite
            text = (their.get("PUZZLE") or "").strip()
            if not rp.letters_only(text):
                continue
            row = {c: "" for c in cols}
            row.update({
                "episode_id": str(ep["id"]),
                "url": ep.get("url") or "",
                "round_label": rnd.get("label") or "",
                "puzzle_idx": str(idx),
                "answer": text,
                "round_type": rnd.get("type") or "",
                "flag": "",
            })
            filled.append(row)
            stats["filled %s" % (rnd.get("type") or "?")] += 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    out_cols = cols + ["source"]
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=out_cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            r = dict(r)
            r["source"] = "recap"
            w.writerow(r)
        for r in filled:
            r["source"] = "compendium"
            w.writerow(r)

    print("ours (source=recap)          %6d" % len(rows))
    print("filled (source=compendium)   %6d" % len(filled))
    for k, v in stats.most_common():
        print("  %-28s %6d" % (k, v))
    print("total rows                   %6d  -> %s" % (len(rows) + len(filled), OUT))
    print("\nanswers.csv is UNCHANGED -- this file is gitignored; see the module docstring.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
