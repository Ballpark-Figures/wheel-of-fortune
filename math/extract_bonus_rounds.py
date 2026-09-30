#!/usr/bin/env python3
"""One row per BONUS ROUND: the pick, the wheel landing, the outcome, the prize.

WHY A SIBLING OF `extract_bonus_picks.py` RATHER THAN AN EDIT. That script answers a
different question -- what letters did the contestant pick -- and it is keyed per EPISODE,
takes `bonus[0]` only, and `continue`s on failure, so a round whose pick cannot be resolved
produces no row at all. This one is keyed per ROUND and always emits, because the outcome and
the landing are recoverable even when the pick is not. It REUSES that script's candidate
logic rather than restating it, so the pick can never disagree between the two files.

WHAT IS AND IS NOT RECOVERABLE, measured rather than assumed:

  * the PICK -- already solved there, 94% recovery, validated against an independent source.
  * the LANDING -- stated in 64% of rounds and wildly varied (`lands on the E in GAME`,
    `His stopping point is the ***`, `what's under the third zero`). Stored VERBATIM and
    deliberately not normalised; normalising a string this irregular invents structure.
  * the OUTCOME -- the hard one. The obvious structural test FAILS: only 25 of 6,149 rounds
    end on a completed board, so the recaps do not print a solved puzzle. Word-matching is
    little better on its own, with 49% carrying a win word, 31% a lose word and 11% BOTH.

    So the patterns were mined from labelled data and then MEASURED against it. The
    independent label is the Angelfire compendium's `win` column, usable on 1,352 rounds
    (its values are contaminated by comment text elsewhere, and it stops in 2016).

        all mined patterns     42% coverage, 95.0% precision, 28 wrong
        the two that measured 100%    24% coverage, 99.7% precision, 1 wrong

    This ships the SECOND. A bonus outcome is secondary to the call data and a 1-in-20 error
    rate is not worth 18 points of coverage on a field that could reach a published number.
    The broader set is recorded here so the choice is visible and reversible.

Writes math/data/shared/bonus_rounds_andynwof.csv
       math/data/shared/bonus_rounds_coverage.json

Usage:
    python3 math/extract_bonus_rounds.py
"""

import collections
import csv
import datetime
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import extract_bonus_picks as EBP  # noqa: E402  -- reuse, never restate, the pick logic

SRC = BASE / "data" / "local" / "andynwof" / "structure.ndjson"
COMP = BASE / "data" / "shared" / "bonus_rounds.csv"
OUT = BASE / "data" / "shared" / "bonus_rounds_andynwof.csv"
COV = BASE / "data" / "shared" / "bonus_rounds_coverage.json"

COLS = ("episode_id", "air_date", "season", "url", "round_label", "stake", "category",
        "pick", "landed_on", "outcome", "outcome_basis", "prize_figure", "prize_basis",
        "board_start", "board_final", "answer", "note")

# Only the two patterns that measured 100% precision against the compendium. `to win $N`
# scored 31% and is deliberately absent; `$NK. MY RATING` scored 98% and `not solved` 95%,
# and both are left out for the same reason.
WIN = re.compile(r"final total of", re.I)
LOSE = re.compile(r"\b(?:he|she|they|and) loses?\b", re.I)
LANDING = re.compile(r"((?:lands?|landed) on [^.;!?]{1,60}"
                     r"|stopping point is [^.;!?]{1,60}"
                     r"|clicked to [^.;!?]{1,60})", re.I)
PRIZE = re.compile(r"\$([\d,]+K?)")

# A BONUS ENVELOPE IS A ROUND FIGURE; A DAY TOTAL ALMOST NEVER IS.
#
# `prize_figure` used to be `figs[-1]` -- the LAST dollar amount in the body -- and in a
# bonus recap the last amount is usually the player's running total, not the envelope:
# "here's $25K for your efforts, giving you a 1-day total of $31,700" yielded $31,700, and
# "the 1995 Ford Windstar LX worth $25,160, giving him $29,708 cash & prizes" yielded
# $29,708. MEASURED over all 6,154 rounds: of the 5,250 values that parsed, 2,231 (42.5%)
# were NOT round thousands, i.e. were totals rather than prizes. The column read 85% full
# and was a coin flip.
#
# So a figure is emitted only when it COULD be an envelope, and `prize_basis` says how it
# was chosen. Where nothing qualifies the field is left EMPTY: honestly missing beats
# confidently wrong, and the prize is one of the two bonus fields that belongs in the LLM
# pass anyway (the other is the outcome), because the real prize is often not a cash figure
# at all -- a Ford Windstar, a Porsche 911, a shopping spree.
def _envelope(figs, body):
    """(figure, basis). Only a round-thousand candidate is eligible."""
    def val(f):
        t = f.replace(",", "").upper()
        if t.endswith("K") and t[:-1].isdigit():
            return int(t[:-1]) * 1000
        return int(t) if t.isdigit() else None
    cands = [(f, val(f)) for f in figs]
    rounds = [(f, v) for f, v in cands if v is not None and v >= 1000 and v % 1000 == 0]
    if not rounds:
        return "", ("no envelope-shaped figure" if figs else "no figure at all")
    if len(rounds) == 1:
        return rounds[0][0], "sole round-thousand figure"
    # Several qualify: take the one the OUTCOME clause mentions, since that is the sentence
    # that says what was won or lost. Falling back to the largest would pick a grand total.
    m = WIN.search(body) or LOSE.search(body)
    if m:
        near = body[max(0, m.start() - 120):m.end() + 120]
        inside = [f for f, _v in rounds if ("$" + f) in near]
        if len(inside) == 1:
            return inside[0], "round-thousand figure in the outcome clause"
    return "", "several round-thousand figures and none decides"


def compendium():
    """{air_date: 'Yes'|'No'} -- the independent outcome label, where it is clean."""
    out = {}
    if not COMP.exists():
        return out
    seen = collections.defaultdict(list)
    for r in csv.DictReader(COMP.open(encoding="utf-8")):
        w = (r.get("win") or "").strip()
        if w not in ("Yes", "No"):
            continue                       # the column carries leaked comment text elsewhere
        try:
            d = datetime.datetime.strptime(r["date"].strip(), "%d %B %Y").date().isoformat()
        except Exception:
            continue
        seen[d].append(w)
    return {k: v[0] for k, v in seen.items() if len(v) == 1}


def main():
    answers = EBP.load_answers()
    truth = compendium()
    rows, stat, check = [], collections.Counter(), collections.Counter()

    for line in SRC.open(encoding="utf-8"):
        d = json.loads(line)
        for r in d.get("rounds") or []:
            if r.get("type") != "bonus":
                continue
            stat["bonus rounds"] += 1
            body = r.get("body") or ""
            boards = r.get("boards") or []

            # PICK -- reuse, do not restate.
            pick = ""
            shown = EBP.board_letters(boards)
            if shown:
                cands = EBP.candidates(body, boards) or []
                uniq = sorted({c for c in cands if not (set(c) & EBP.FREE)})
                ans = answers.get((d["url"], r.get("label")))
                if len(uniq) > 1 and ans and boards:
                    narrowed = sorted({c for c in uniq
                                       if EBP.pick_explains_answer(c, ans, boards[-1])})
                    if len(narrowed) == 1:
                        uniq = narrowed
                if len(uniq) == 1:
                    pick = uniq[0]
            stat["pick recovered" if pick else "pick NOT recovered"] += 1

            w, l = bool(WIN.search(body)), bool(LOSE.search(body))
            if w and not l:
                outcome, basis = "solved", "final_total_stated"
            elif l and not w:
                outcome, basis = "not_solved", "loss_stated"
            else:
                outcome, basis = "", ""
            stat["outcome decided" if outcome else "outcome ABSTAINED"] += 1

            # measured against the independent label, in-flight
            t = truth.get((d.get("air_date") or "")[:10])
            if t and outcome:
                want = "solved" if t == "Yes" else "not_solved"
                check["agrees" if outcome == want else "DISAGREES"] += 1

            m = LANDING.search(body)
            landed = re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
            if landed:
                stat["landing recovered"] += 1
            figs = PRIZE.findall(body)
            _prize, _prize_basis = _envelope(figs, body)
            stat["prize " + _prize_basis] += 1
            rows.append({
                "episode_id": d["id"], "air_date": d.get("air_date") or "",
                "season": d.get("season") or "", "url": d["url"],
                "round_label": r.get("label"), "stake": r.get("stake") or "",
                "category": r.get("category") or "", "pick": pick, "landed_on": landed,
                "outcome": outcome, "outcome_basis": basis,
                "prize_figure": _prize, "prize_basis": _prize_basis,
                "board_start": boards[0] if boards else "",
                "board_final": boards[-1] if boards else "",
                "answer": answers.get((d["url"], r.get("label"))) or "", "note": "",
            })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        wtr = csv.DictWriter(fh, fieldnames=COLS)
        wtr.writeheader()
        wtr.writerows(rows)

    n = len(rows)
    agree, dis = check["agrees"], check["DISAGREES"]
    cov = {
        "bonus_rounds": n,
        "pick_recovered": stat["pick recovered"],
        "outcome_decided": stat["outcome decided"],
        "outcome_coverage_pct": round(100.0 * stat["outcome decided"] / max(n, 1), 1),
        "landing_recovered": stat["landing recovered"],
        "outcome_checked_against_compendium": agree + dis,
        "outcome_precision_pct": round(100.0 * agree / max(agree + dis, 1), 1),
        "_note": "Outcome patterns were MINED from compendium-labelled data and then measured "
                 "against it. A broader set reaches 42% coverage at 95.0% precision; this "
                 "ships the 100%-measured subset instead, because a 1-in-20 error rate is not "
                 "worth 18 points of coverage on a field that could reach a published number. "
                 "`landed_on` is VERBATIM and deliberately unnormalised.",
    }
    COV.write_text(json.dumps(cov, indent=2))
    print("bonus rounds        %d  (was %d episode-level rows before -- now one per ROUND)"
          % (n, stat["pick recovered"] + stat["pick NOT recovered"]))
    print("pick recovered      %d  (%.1f%%)" % (stat["pick recovered"], 100.0*stat["pick recovered"]/n))
    print("outcome decided     %d  (%.1f%%)" % (stat["outcome decided"], cov["outcome_coverage_pct"]))
    print("landing recovered   %d  (%.1f%%)" % (stat["landing recovered"], 100.0*stat["landing recovered"]/n))
    print("\noutcome checked against the compendium: %d, precision %.1f%% (%d disagree)"
          % (agree + dis, cov["outcome_precision_pct"], dis))
    print("\n-> %s\n-> %s" % (OUT.relative_to(BASE), COV.relative_to(BASE)))


if __name__ == "__main__":
    sys.exit(main())
