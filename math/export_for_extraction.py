#!/usr/bin/env python3
"""Export recaps as self-contained extraction tasks for the LLM pass (Phase 3).

One task = one episode. The episode is the right unit because the penalty box, our
independent miss ledger, is per-episode; splitting finer would throw that check away.

Each task carries everything needed to extract AND to check the extraction:
round labels, types, categories, the board states, the already-recovered answer, and
the prose. The answers are included deliberately -- the extractor should not be
re-deriving what we already know deterministically, it should be reading CALLS.

Usage:
    python3 math/export_for_extraction.py --n 40 --out <dir>
    python3 math/export_for_extraction.py --n 40 --out <dir> --require-penalty-box
"""

import argparse
import collections
import csv
import json
import pathlib
import random
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent
SRC = BASE / "data" / "local" / "andynwof" / "structure.ndjson"
ANSWERS = BASE / "data" / "shared" / "answers.csv"


NULLC = re.compile(r"NULL\s*CYCLE|NULL\s*CUT", re.I)
CROSS = re.compile(r"crossword", re.I)
PUZ = re.compile(r"puzzler", re.I)


def has_complication(d):
    """The four structural cases that need special handling. 30% of episodes."""
    rounds = d["rounds"]
    for i, r in enumerate(rounds):
        if r["type"] not in ("wheel", "speed_up"):
            continue
        if NULLC.search(r["body"] or ""):
            return True
        if CROSS.search((r["label"] or "") + (r["category"] or "")):
            return True
        if PUZ.search(r["category"] or ""):
            return True
        # Board heuristic is adequate HERE: this function only decides whether an
        # episode counts as "regular", and has no answers in scope. The precise test
        # lives in rounds_for(), which does.
        if (r["type"] == "wheel" and not r["boards"] and i + 1 < len(rounds)
                and rounds[i + 1]["type"] == "speed_up"):
            return True
    return False


def rounds_for(d, answers):
    """Round records, with multi-puzzle answers and speed-up carry-over resolved."""
    out = []
    rounds = d["rounds"]
    for i, r in enumerate(rounds):
        got = answers.get((d["url"], r["label"]), [])
        rec = {
            "label": r["label"],
            "type": r["type"],
            "category": r["category"],
            "known_answer": got[0] if got else None,
            "known_answers": got,
            "board_states": r["boards"],
            "prose": r["body"],
        }
        # A final spin called MID-ROUND splits one puzzle across two records: a wheel
        # fragment with no answer and no board, then a speed_up whose OPENING board is
        # already lit with exactly that fragment's hits. 545 rounds corpus-wide. Hand
        # the continuation answer over rather than losing the calls.
        # The test is "this round has NO answer of its own", not "it has no board":
        # a timed-out fragment often DOES keep a partial board, and requiring an empty
        # one missed 45 of the 593 genuine fragments.
        if (r["type"] == "wheel" and not got and i + 1 < len(rounds)
                and rounds[i + 1]["type"] == "speed_up"):
            nxt = answers.get((d["url"], rounds[i + 1]["label"]), [])
            if nxt:
                rec["carried_answer"] = nxt[0]
                rec["carried_from"] = rounds[i + 1]["label"]
        out.append(rec)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--out", required=True)
    ap.add_argument("--require-penalty-box", action="store_true",
                    help="only episodes with the independent miss ledger")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--regular", action="store_true",
                    help="only episodes with NO known complication -- no null cycle, "
                         "crossword, torn round or Puzzler. 69%% of the corpus.")
    ap.add_argument("--complicated", action="store_true",
                    help="ONLY episodes with a complication -- the 30%% of the corpus "
                         "--regular excludes, and the part never measured for call "
                         "quality. Every Tier C figure so far describes the easy 70%%.")
    ap.add_argument("--prose-matches", default=None,
                    help="only episodes whose wheel/speed-up prose matches this regex "
                         "(e.g. 'NULL CYCLE' to target the gapped-ordering case)")
    ap.add_argument("--shard", type=int, default=0, help="split output into N shards")
    args = ap.parse_args()

    # A round can legitimately hold SEVERAL puzzles -- a Puzzler bonus after the main
    # solve (306 rounds in S16-S17), a Triple Toss-Up, a Fortune Frenzy. Keying one
    # answer per (url, label) silently let the LAST one overwrite the first, so a
    # Puzzler's answer replaced the wheel puzzle's and the round looked mismatched.
    # Carry them all and let the extractor match calls to the right one.
    answers = collections.defaultdict(list)
    for r in csv.DictReader(ANSWERS.open(encoding="utf-8")):
        if not r["flag"]:
            answers[(r["url"], r["round_label"])].append(r["answer"])

    pool = []
    for line in SRC.open(encoding="utf-8"):
        d = json.loads(line)
        if args.require_penalty_box and not d["penalty_box"]:
            continue
        if not any(r["type"] == "wheel" for r in d["rounds"]):
            continue
        if args.regular and has_complication(d):
            continue
        if args.complicated and not has_complication(d):
            continue
        if args.prose_matches:
            rx = re.compile(args.prose_matches, re.I)
            if not any(rx.search(r["body"] or "") for r in d["rounds"]
                       if r["type"] in ("wheel", "speed_up")):
                continue
        pool.append(d)

    random.seed(args.seed)
    random.shuffle(pool)
    picked = pool[: args.n]

    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for d in picked:
        task = {
            "episode_id": d["id"],
            "air_date": d.get("air_date"),
            "season": d["season"],
            "url": d["url"],
            "rounds": rounds_for(d, answers),
        }
        p = out / f"task_{d['id']}.json"
        p.write_text(json.dumps(task, indent=2, ensure_ascii=False))
        written.append(p.name)

    if args.shard:
        per = (len(written) + args.shard - 1) // args.shard
        for i in range(args.shard):
            chunk = written[i * per:(i + 1) * per]
            if chunk:
                (out / f"shard_{i+1}.txt").write_text("\n".join(chunk))
    (out / "manifest.json").write_text(json.dumps(
        {"count": len(written), "files": written,
         "require_penalty_box": args.require_penalty_box}, indent=2))
    print(f"wrote {len(written)} tasks -> {out}")
    if args.shard:
        print(f"sharded into {args.shard} lists (shard_N.txt)")


if __name__ == "__main__":
    sys.exit(main())
