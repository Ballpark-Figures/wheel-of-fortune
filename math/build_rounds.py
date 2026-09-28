#!/usr/bin/env python3
"""One row per ROUND, for all 48,675 -- written from Phase 2, no LLM, no tokens.

WHY THIS TABLE EXISTS. Coverage was unmeasurable. `calls.csv` holds one row per CALL, so a
round nobody extracted appears nowhere at all -- and for most of this project that meant 43%
of the corpus was not merely unextracted but INVISIBLE, indistinguishable from a round that
does not exist. The validator could not see it either, because it walks the agent's output.

So the row exists whether or not anything was extracted, carrying `extraction_status` which
starts at `not_attempted`. Coverage then falls out of a GROUP BY instead of needing a
hand-written diff of structure against results, and "every round is represented" becomes a
checkable claim rather than an aspiration.

WHAT IT DOES NOT DO. It does not judge a round. `extraction_status` here records only what
Phase 2 can know: whether a deterministic extractor produced anything for it. The LLM tiers
(`verified_exact` and the rest) are `build_calls.classify`'s business and are joined in later
-- putting them here would mean this file could not be built without an extraction run, which
defeats the point.

Writes math/data/shared/rounds.csv

Usage:
    python3 math/build_rounds.py
"""

import collections
import csv
import json
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import recap_parse as rp  # noqa: E402
# group_boards lives in extract_answers -- reuse it rather than re-derive the
# puzzle grouping, which is the one place two copies would silently disagree.
import extract_answers as EA  # noqa: E402

SRC = BASE / "data" / "local" / "andynwof" / "structure.ndjson"
OUT = BASE / "data" / "shared" / "rounds.csv"
TOSSUPS = BASE / "data" / "shared" / "tossups_andynwof.csv"
PICKS = BASE / "data" / "shared" / "bonus_picks_andynwof.csv"
BONUS = BASE / "data" / "shared" / "bonus_rounds_andynwof.csv"
ANSWERS = BASE / "data" / "shared" / "answers.csv"

COLS = ("episode_id", "air_date", "season", "url", "round_seq", "round_label", "round_type",
        "round_format", "stake", "category", "n_puzzles", "n_boards", "n_answers",
        "holds_both_phases", "has_penalty_box", "extraction_status", "extraction_source")


def main():
    # What the deterministic extractors have produced, keyed the way they key themselves.
    tossup_rounds, pick_eps = set(), set()
    if TOSSUPS.exists():
        for r in csv.DictReader(TOSSUPS.open(encoding="utf-8")):
            tossup_rounds.add((int(r["episode_id"]), r["round_label"]))
    if PICKS.exists():
        for r in csv.DictReader(PICKS.open(encoding="utf-8")):
            # bonus_picks is keyed by URL only -- it has no round_label, which is a known
            # gap. `extract_bonus_rounds.py` is keyed per ROUND and supersedes it here.
            pick_eps.add(r.get("url"))
    # Per-ROUND bonus coverage, which also catches the second bonus round of an episode that
    # the episode-level picks file drops.
    bonus_rounds = {}
    if BONUS.exists():
        for r in csv.DictReader(BONUS.open(encoding="utf-8")):
            bonus_rounds[(int(r["episode_id"]), r["round_label"])] = bool(r.get("outcome"))
    answers = collections.Counter()
    if ANSWERS.exists():
        for r in csv.DictReader(ANSWERS.open(encoding="utf-8")):
            if not r["flag"]:
                answers[(r["url"], r["round_label"])] += 1

    rows, stat = [], collections.Counter()
    for raw in SRC.open(encoding="utf-8"):
        d = json.loads(raw)
        for seq, r in enumerate(d.get("rounds") or []):
            rtype = r.get("type")
            key = (d["id"], r.get("label"))
            if rtype == "toss_up" and key in tossup_rounds:
                status, source = "deterministic", "extract_tossups.py"
            elif rtype == "bonus" and key in bonus_rounds:
                status = "deterministic" if bonus_rounds[key] else "deterministic_partial"
                source = "extract_bonus_rounds.py"
            elif rtype == "bonus" and d.get("url") in pick_eps:
                status, source = "deterministic_partial", "extract_bonus_picks.py"
            else:
                status, source = "not_attempted", ""
            stat[status] += 1
            stat["%s:%s" % (rtype, status)] += 1
            boards = r.get("boards") or []
            rows.append({
                "episode_id": d["id"], "air_date": d.get("air_date") or "",
                "season": d.get("season") or "", "url": d["url"], "round_seq": seq,
                "round_label": r.get("label"), "round_type": rtype,
                "round_format": r.get("format") or "", "stake": r.get("stake") or "",
                "category": r.get("category") or "",
                "n_puzzles": len(EA.group_boards(boards)) if boards else 0,
                "n_boards": len(boards),
                "n_answers": answers.get((d["url"], r.get("label")), 0),
                "holds_both_phases": bool(r.get("wheel_phase") and r.get("speed_up_phase")),
                "has_penalty_box": bool(d.get("penalty_box")),
                "extraction_status": status, "extraction_source": source,
            })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)

    print("rounds written  %d -> %s\n" % (len(rows), OUT.relative_to(BASE)))
    print("by type and status (the coverage question, answerable by GROUP BY):")
    for rtype in ("wheel", "speed_up", "toss_up", "bonus", "puzzler"):
        tot = sum(v for k, v in stat.items() if k.startswith(rtype + ":"))
        if not tot:
            continue
        parts = ["%s=%d" % (k.split(":")[1], v) for k, v in sorted(stat.items())
                 if k.startswith(rtype + ":")]
        print("   %-10s %6d   %s" % (rtype, tot, "  ".join(parts)))
    done = stat["deterministic"] + stat["deterministic_partial"]
    print("\n   %d of %d rounds have deterministic output today (%.1f%%); the rest await "
          "either the LLM pass (wheel/speed_up) or a pipeline that does not exist yet."
          % (done, len(rows), 100.0 * done / max(len(rows), 1)))


if __name__ == "__main__":
    sys.exit(main())
