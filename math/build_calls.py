#!/usr/bin/env python3
# Consolidate extraction output into ONE analysable dataset, with a verification
# status stamped on each round BY THE GATES rather than taken from the agent.
#
# This exists because `ordering` is the extractor's self-assessment, and self-assessment
# was optimistic: rounds claiming "exact" while the board contradicted them were
# indistinguishable from sound ones. The status below is computed, never claimed.
#
#   verified_exact    complete sequence, and applying the calls to the answer
#                     reproduces the printed board exactly. Independently confirmed.
#   unverified_exact  claimed complete and nothing contradicts it, but the recap
#                     printed no usable board, so there is nothing to confirm it with.
#   verified_gapped   correctly ordered, with a KNOWN hole marked in place.
#   contradicted      claims complete and the board disagrees. Do not use for
#                     sequence analysis; kept so the rate stays visible.
#   abandoned         the extractor declined (crossword word-set, no answer).
#
# Analysis that needs exact ordering should filter to verified_exact, optionally
# plus unverified_exact. Miss-rate work can additionally use verified_gapped, since
# a marked hole does not bias which letters were recorded either side of it.
#
# Usage:
#     python3 math/build_calls.py --runs <dir> [<dir> ...] --out <csv>

import argparse
import collections
import csv
import glob
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validate_extraction as V  # noqa: E402

COLS = ["air_date", "season", "episode_id", "round_label", "round_type",
        "ordering", "verification", "seq", "player", "letter", "value",
        "value_form", "count", "outcome", "wedge", "wedge_type", "token_used",
        "spun", "landed_on", "speed_up_rate", "penalty_waived", "inferred",
        "answer", "url"]

# Calls that involve NO spin of the wheel.
#   a vowel is bought out of money already won
#   a solve attempt is not a spin
#   a speed-up round has ONE final spin for the whole round, not one per call
#   an Express run continues without spinning after the first landing
NO_SPIN_OUTCOMES = {"buy_vowel_hit", "solve", "wrong_solve", "gap"}

# Agents transcribe the wedge verbatim, which is right -- it keeps WHICH trip was on
# the wheel, and you cannot value a prize you did not record. But verbatim does not
# GROUP: "DICK'S GIFT TAG" and "GIFT TAG" are the same kind of thing, and one agent
# normalised gift tags while keeping trips verbatim, then flagged its own
# inconsistency. So canonicalise into a TYPE here and keep the verbatim alongside.
WEDGE_TYPES = [
    ("TOP_DOLLAR",           (r"^TD\b", r"TOP DOLLAR")),
    ("MILLION_DOLLAR_WEDGE", (r"^MDW\b", r"MILLION",)),
    ("MYSTERY_WEDGE",        (r"^MW\b", r"MYSTERY")),
    ("WILD_CARD",            (r"^WC\b", r"WILD CARD")),
    ("FREE_PLAY",            (r"FREE PLAY",)),
    ("FREE_SPIN",            (r"^FS\b", r"FREE SPIN")),
    ("JACKPOT",              (r"JACKPOT",)),
    ("EXPRESS",              (r"EXPRESS",)),
    ("DOUBLE_PLAY",          (r"DOUBLE PLAY", r"^DP\b")),
    ("SAME_LETTER_BONUS",    (r"^SL\b",)),
    ("XL",                   (r"^XL\b",)),
    ("GIFT_TAG",             (r"GIFT TAG",)),
    ("SURPRISE",             (r"SURPRISE",)),
]


def wedge_type(w):
    """Canonical category for a transcribed wedge; anything unmatched is a PRIZE."""
    w = (w or "").strip().upper()
    if not w:
        return ""
    for name, pats in WEDGE_TYPES:
        for pat in pats:
            if re.search(pat, w):
                return name
    return "PRIZE"


def spin_info(call, round_type):
    """(spun, landed_on) -- what the wheel showed for this call.

    `landed_on` is the single uniform answer to "what was on that spin": a cash
    amount, a wedge name, or a penalty. It is DERIVED from the transcribed fields
    rather than separately recorded, so it needs no re-extraction; `value` and
    `wedge` remain the raw transcription underneath it.
    """
    out = call.get("outcome")
    if out in NO_SPIN_OUTCOMES:
        return False, ""
    if (call.get("token_used") or "").strip():
        return False, ""          # a token spend uses no spin
    if round_type == "speed_up":
        return False, ""          # one final spin for the round, not per call
    if out == "bankrupt":
        return True, "BANKRUPT"
    if out == "lose_a_turn":
        return True, "LOSE A TURN"
    wedge = (call.get("wedge") or "").strip().upper()
    if wedge:
        return True, wedge_type(wedge)   # group by TYPE; verbatim kept in `wedge`
    v = call.get("value")
    if v is not None:
        # A trailing figure is the space landed on; a leading/earned figure is money
        # for the call, which on an ordinary cash space is the same space.
        return True, "$%s" % v
    return True, "UNKNOWN"


def classify(rnd, er):
    if er.get("unclear"):
        return "abandoned", None, None
    g1, g2, _ = V.validate_round(rnd, er)
    if (g1 is False) or (g2 is False):
        return "contradicted", g1, g2
    if (er.get("ordering") or "exact") == "gapped":
        return "verified_gapped", g1, g2
    if g1 is None:
        return "unverified_exact", g1, g2
    return "verified_exact", g1, g2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    rows = []
    stat = collections.Counter()
    seen = set()

    for run in args.runs:
        run = pathlib.Path(run)
        tasks = {}
        for f in glob.glob(str(run / "tasks" / "task_*.json")):
            t = json.loads(pathlib.Path(f).read_text(encoding="utf-8"))
            tasks[t["episode_id"]] = t
        for f in sorted(glob.glob(str(run / "results" / "*_task_*.json"))):
            r = json.loads(pathlib.Path(f).read_text(encoding="utf-8"))
            eid = r.get("episode_id")
            t = tasks.get(eid)
            if not t:
                continue
            by_label = {x["label"]: x for x in t["rounds"]}
            for er in r.get("rounds", []):
                rnd = by_label.get(er.get("label"))
                if not rnd:
                    continue
                key = (eid, er.get("label"))
                if key in seen:          # a duplicated shard; keep the first
                    continue
                seen.add(key)
                status, _, _ = classify(rnd, er)
                stat[status] += 1
                answer = rnd.get("known_answer") or rnd.get("carried_answer") or ""
                rtype = rnd.get("type")
                for i, c in enumerate(er.get("calls") or []):
                    spun, landed = spin_info(c, rtype)
                    inf = c.get("inferred") or []
                    if not isinstance(inf, list):
                        inf = [inf]
                    rows.append({
                        "air_date": t.get("air_date") or "",
                        "season": t.get("season") or "",
                        "episode_id": eid,
                        "round_label": er.get("label"),
                        "round_type": rnd.get("type"),
                        "ordering": er.get("ordering") or "",
                        "verification": status,
                        "seq": i,
                        "player": c.get("player") or "",
                        "letter": c.get("letter") or "",
                        "value": "" if c.get("value") is None else c["value"],
                        "value_form": c.get("value_form") or "",
                        "count": c.get("count", ""),
                        "outcome": c.get("outcome"),
                        "wedge": (c.get("wedge") or "").upper(),
                        "wedge_type": wedge_type(c.get("wedge")),
                        "token_used": (c.get("token_used") or "").upper(),
                        "spun": spun,
                        "landed_on": landed,
                        # round-level: the per-consonant rate a speed-up states once
                        "speed_up_rate": er.get("speed_up_rate") or "",
                        "penalty_waived": bool(c.get("penalty_waived")),
                        "inferred": "|".join(inf),
                        "answer": answer,
                        "url": t.get("url") or "",
                    })

    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)

    spun_rows = [r for r in rows if r["spun"]]
    known = [r for r in spun_rows if r["landed_on"] != "UNKNOWN"]
    print("spin coverage: %d calls involved a spin, %d of them have a known"
          " landed_on (%.1f%%)\n"
          % (len(spun_rows), len(known),
             100 * len(known) / max(len(spun_rows), 1)))
    n = sum(stat.values())
    print("rounds consolidated  %d" % n)
    for k in ("verified_exact", "unverified_exact", "verified_gapped",
              "contradicted", "abandoned"):
        print("  %-18s %4d  %5.1f%%" % (k, stat[k], 100 * stat[k] / max(n, 1)))
    usable = stat["verified_exact"] + stat["unverified_exact"]
    print("\n  exact ordering (verified + unverified)  %.1f%%" % (100 * usable / max(n, 1)))
    print("  usable incl. gapped                     %.1f%%"
          % (100 * (usable + stat["verified_gapped"]) / max(n, 1)))
    print("\ncalls written %d -> %s" % (len(rows), out))


if __name__ == "__main__":
    sys.exit(main())
