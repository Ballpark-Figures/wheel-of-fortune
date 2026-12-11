"""Thumbnail 99c's puzzles: the newest regular wheel-round answers, newest first.

From math/data/shared/answers.csv, nothing computed: rows with round_type "wheel" (the
user's: regular wheel rounds only), episodes in load.py's NON_BROADCAST, FAN_GAMES and
UNAIRED dropped (load.py's default filter), newest air date first and, within an
episode, its later rounds first. An answer that Board's layout cannot place (a crossword
round's word set, a puzzle too long for the board) is skipped and counted.

Run it to refresh the committed cache:
    .venv/bin/python animations/assets/thumb_boards_data.py
"""
import csv
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "thumb_boards_cache.json"
COUNT = 1692    # at least what 99c's rings take (99d's RING_SCALES_D takes all 1,692, c's 1,440)


def build():
    sys.path.insert(0, str(MATH))
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, str(HERE.parent))
    from load import NON_BROADCAST, FAN_GAMES, UNAIRED
    from assets.board import layout
    drop = NON_BROADCAST | FAN_GAMES | UNAIRED
    with open(MATH / "data/shared/answers.csv", newline="") as f:
        rows = [(i, r) for i, r in enumerate(csv.DictReader(f))
                if r["round_type"] == "wheel" and r["air_date"]
                and int(r["episode_id"]) not in drop and r["answer"].strip()]
    rows.sort(key=lambda ir: (ir[1]["air_date"], ir[0]), reverse=True)
    out, skipped = [], []
    for _, r in rows:
        try:
            layout(r["answer"])
        except ValueError:
            skipped.append(r["answer"])
            continue
        out.append({"answer": r["answer"], "air_date": r["air_date"],
                    "category": r["category"]})
        if len(out) == COUNT:
            break
    return out, skipped


if __name__ == "__main__":
    puzzles, skipped = build()
    CACHE.write_text(json.dumps(puzzles, indent=1) + "\n")
    print(f"{len(puzzles)} puzzles, {puzzles[0]['air_date']} back to {puzzles[-1]['air_date']}")
    print(f"skipped {len(skipped)} that do not fit the board: {skipped[:10]}")
