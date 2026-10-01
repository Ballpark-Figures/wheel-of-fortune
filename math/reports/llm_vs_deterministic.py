#!/usr/bin/env python3
"""The LLM's toss-up and bonus extraction against the deterministic extractor's, per round.

WHY THIS IS THE POINT, not a nicety. `tossups_coverage.json` says it outright: "THERE IS NO
INDEPENDENT ORACLE FOR A TOSS-UP BUZZ ... these events rest on the prose." A wheel round is
checked three ways -- the board reproduces from the calls, the penalty box agrees, the money
sums -- and a toss-up buzz had none of that. Whoever extracted it, regex or LLM, was
believed.

Two extractions of the same round from the same prose, by methods that share NO code, give
that oracle. Neither is trusted; AGREEMENT is the evidence, and a disagreement is a round to
read rather than a number to average. That is how the bonus picks reached 93.2% confidence
against the Angelfire compendium, and it is the only reason to keep the pattern-based
extractors at all now that the LLM does the reading: they stop being the answer and become
the second opinion.

THE ASYMMETRY MATTERS. The deterministic extractor ABSTAINS a great deal -- 2,788 toss-up
rounds yield no confirmed event, and its bonus outcome fires on 24.6% -- and every abstention
is a reason it gave (no roster name in the segment, no capitalised run, caps run is not the
answer). Where it abstains there is nothing to agree WITH, so those rounds are reported
separately: they are the LLM's alone, and they are precisely the rounds regex could never
do. Counting them as agreement would flatter both sides.

    python3 math/check.py llm-vs-deterministic
"""
import argparse
import collections
import csv
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
TOSSUPS = BASE / "data" / "shared" / "tossups_andynwof.csv"
BONUS = BASE / "data" / "shared" / "bonus_rounds_andynwof.csv"


def norm_text(s):
    return re.sub(r"[^A-Z0-9]", "", (s or "").upper())


def first(s):
    return (str(s or "").strip().split() or [""])[0].upper()


def money(s):
    t = re.sub(r"[^0-9K]", "", (s or "").upper())
    if not t:
        return None
    if t.endswith("K") and t[:-1].isdigit():
        return int(t[:-1]) * 1000
    return int(t) if t.isdigit() else None


def load_det_tossups():
    """(episode_id, round_label, puzzle_idx, ORDINAL within that puzzle) -> row.

    THE KEY IS AN ORDINAL, NOT THE RECORDED `seq`, AND THAT DISTINCTION COST A FALSE
    RESULT. The pattern extractor numbers `seq` GLOBALLY across a round -- a Triple
    Toss-Up runs 0,1,2,3,4,5 across its three puzzles -- while the LLM numbers it PER
    PUZZLE, 0,1,2. Keying on the recorded value therefore compared puzzle 1's first buzz
    against its second, and reported 25 disagreements on 151 events that were almost all
    the same reading seen through a misaligned key. ep119880 is the proof: the two sides
    agree player-for-player and word-for-word on TELEPHONE and CELLPHONE, and the join
    said they disagreed.

    Ordering within a puzzle is what both sides really assert, so that is what is compared.
    """
    rows = collections.defaultdict(list)
    if not TOSSUPS.exists():
        return {}
    for r in csv.DictReader(TOSSUPS.open(encoding="utf-8")):
        rows[(str(r["episode_id"]), r["round_label"], r.get("puzzle_idx") or "0")].append(r)
    out = {}
    for k, rs in rows.items():
        rs.sort(key=lambda r: int(r.get("seq") or 0))
        for i, r in enumerate(rs):
            out[k + (str(i),)] = r
    return out


def load_det_bonus():
    out = {}
    if not BONUS.exists():
        return out
    for r in csv.DictReader(BONUS.open(encoding="utf-8")):
        out[(str(r["episode_id"]), r["round_label"])] = r
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", type=pathlib.Path, required=True)
    ap.add_argument("--show", type=int, default=10)
    args = ap.parse_args()

    dt, db = load_det_tossups(), load_det_bonus()
    t = collections.Counter()
    b = collections.Counter()
    diffs = collections.defaultdict(list)
    llm_only_reasons = collections.Counter()

    for run in args.runs:
        for p in sorted((run / "results").glob("*_task_*.json")):
            try:
                res = json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            ep = str(res.get("episode_id"))
            for rnd in (res.get("rounds") or []):
                lab = rnd.get("label") or ""
                # ---- TOSS-UPS -------------------------------------------------------
                groups = []
                if rnd.get("puzzles"):
                    for i, pz in enumerate(rnd["puzzles"]):
                        groups.append((str(i), pz.get("buzzes") or [], pz.get("answer")))
                elif rnd.get("buzzes") is not None:
                    groups.append(("0", rnd.get("buzzes") or [], rnd.get("answer")))
                for pidx, buzzes, ans in groups:
                    buzzes = sorted(buzzes, key=lambda z: z.get("seq") or 0)
                    for i, z in enumerate(buzzes):
                        t["llm buzz events"] += 1
                        key = (ep, lab, pidx, str(i))      # ordinal, see load_det_tossups
                        d = dt.get(key)
                        if d is None:
                            t["the LLM's alone (regex abstained)"] += 1
                            continue
                        t["both extracted"] += 1
                        ok = True
                        if first(z.get("player")) != first(d.get("player")):
                            ok = False
                            diffs["buzz PLAYER"].append(
                                "ep%s %s #%s: llm %r vs regex %r"
                                % (ep, lab, i, z.get("player"), d.get("player")))
                        if (z.get("outcome") or "") != (d.get("outcome") or ""):
                            ok = False
                            diffs["buzz OUTCOME"].append(
                                "ep%s %s #%s: llm %r vs regex %r"
                                % (ep, lab, i, z.get("outcome"), d.get("outcome")))
                        if (norm_text(z.get("said")) and norm_text(d.get("said"))
                                and norm_text(z.get("said")) != norm_text(d.get("said"))):
                            ok = False
                            diffs["buzz SAID"].append(
                                "ep%s %s #%s: llm %r vs regex %r"
                                % (ep, lab, i, z.get("said"), d.get("said")))
                        t["AGREE" if ok else "DISAGREE"] += 1
                # ---- BONUS ----------------------------------------------------------
                if rnd.get("picks") is not None or rnd.get("prize_won") is not None:
                    b["llm bonus rounds"] += 1
                    d = db.get((ep, lab))
                    if d is None:
                        b["the LLM's alone"] += 1
                        continue
                    for field, lv, dv in (
                            ("PICK", "".join(sorted(rnd.get("picks") or [])),
                             "".join(sorted(d.get("pick") or ""))),
                            ("OUTCOME",
                             "solved" if rnd.get("prize_won") else "not_solved",
                             d.get("outcome") or ""),
                            ("ANSWER", norm_text(rnd.get("answer")),
                             norm_text(d.get("answer"))),
                            ("PRIZE", money(rnd.get("prize")),
                             money(d.get("prize_figure")))):
                        if not lv or dv in (None, ""):
                            b["%s: regex abstained" % field] += 1
                            if field == "OUTCOME" and not dv:
                                llm_only_reasons[d.get("outcome_basis") or "no basis"] += 1
                            continue
                        if lv == dv:
                            b["%s: AGREE" % field] += 1
                        else:
                            b["%s: DISAGREE" % field] += 1
                            diffs["bonus " + field].append(
                                "ep%s %s: llm %r vs regex %r" % (ep, lab, lv, dv))

    print("=" * 78)
    print("TOSS-UP BUZZES -- the LLM against the pattern extractor")
    print("=" * 78)
    tot = t["both extracted"]
    for k in ("llm buzz events", "both extracted", "the LLM's alone (regex abstained)"):
        print("  %-38s %5d" % (k, t[k]))
    if tot:
        print("  %-38s %5d  (%.1f%% of the %d both did)"
              % ("AGREE", t["AGREE"], 100.0 * t["AGREE"] / tot, tot))
        print("  %-38s %5d" % ("DISAGREE", t["DISAGREE"]))
    print()
    print("=" * 78)
    print("BONUS ROUNDS -- field by field")
    print("=" * 78)
    print("  llm bonus rounds: %d  (of which the regex had no row for %d)"
          % (b["llm bonus rounds"], b["the LLM's alone"]))
    for field in ("PICK", "OUTCOME", "ANSWER", "PRIZE"):
        a, dd, ab = (b["%s: AGREE" % field], b["%s: DISAGREE" % field],
                     b["%s: regex abstained" % field])
        both = a + dd
        print("  %-9s agree %3d  disagree %3d  regex abstained %3d   %s"
              % (field, a, dd, ab,
                 ("%.0f%% of the %d comparable" % (100.0 * a / both, both)) if both else "--"))
    if llm_only_reasons:
        print("\n  where the regex had no OUTCOME, what it had instead:")
        for k, n in llm_only_reasons.most_common(5):
            print("     %-34s %4d" % (k or "(blank)", n))
    for k, rows in diffs.items():
        print("\n" + "-" * 78)
        print("%s  (%d)" % (k, len(rows)))
        for r in rows[:args.show]:
            print("   " + r)
        if len(rows) > args.show:
            print("   ... and %d more" % (len(rows) - args.show))
    if not diffs:
        print("\nNo disagreement anywhere the two methods both committed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
