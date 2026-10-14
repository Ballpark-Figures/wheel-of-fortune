#!/usr/bin/env python3
"""What a PAID category bonus was worth, by season -- printed figures separated from worked-out ones.

RULES.md's era table put the bonus at $3,000 for S16-S23 on thin evidence ("previously
recorded", plus S17, S20 and S22 cases). census1 batch n22 (2026-10-14) had eight shards
report $2,000 at S16, several with the recap printing "$2K bonus" outright, in the same
episodes where the Puzzler pays $3,000. This counts every paid attempt the readers recorded.

A PRINTED amount (no `amount_source`, or anything but "derived") is the stronger witness: a
worked-out amount is solved from the standings ASSUMING the rest of the round, so it can
inherit a wrong assumption. Both are shown, never pooled into one figure.

    python3 math/check.py category-bonus-era
"""
import collections
import json
import pathlib
import re

BASE = pathlib.Path(__file__).resolve().parent.parent
RUN = BASE / "data" / "local" / "extraction" / "census1"


def _num(x):
    try:
        return int(float(str(x).replace("$", "").replace(",", "")))
    except (TypeError, ValueError):
        return None


def main():
    seen = 0
    tab = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    examples = collections.defaultdict(list)
    dated = collections.defaultdict(list)   # season -> [(air date, amount, kind)]
    red_letter = collections.Counter()
    for res in sorted((RUN / "results").glob("*_task_*.json")):
        ep = re.search(r"_task_(\d+)", res.name).group(1)
        try:
            task = json.load(open(RUN / "tasks" / f"task_{ep}.json"))
            result = json.load(open(res))
        except (OSError, ValueError):
            continue
        season = task.get("season")
        for rnd in result.get("rounds") or []:
            cb = rnd.get("category_bonus")
            if not isinstance(cb, dict):
                continue
            # A RED-LETTER bonus is a different mechanic ($1,000, S10-S12) recorded in the same
            # field; counted apart so it cannot skew the era series (spec, Red-Letter Puzzle).
            if cb.get("kind") == "red_letter" or re.search(r"red.?letter", json.dumps(cb), re.I):
                red_letter[season] += 1
                continue
            for att in cb.get("attempts") or []:
                if not isinstance(att, dict):
                    continue
                seen += 1
                took = att.get("paid") if att.get("paid") is not None else att.get("won")
                amt = _num(att.get("amount"))
                if not took or not amt:
                    continue
                kind = "worked out" if att.get("amount_source") == "derived" else "printed"
                tab[season][kind][amt] += 1
                if task.get("air_date"):
                    dated[season].append((task["air_date"], amt, kind))
                if len(examples[(season, amt, kind)]) < 3:
                    examples[(season, amt, kind)].append("%s %s" % (ep, rnd.get("label")))
    print("category-bonus attempts read: %d (known-positive: must be > 0)" % seen)
    if not seen:
        raise SystemExit("ABORT: no category_bonus attempts found -- the probe is broken")
    print("\nPAID category bonuses by season: amount x count, printed vs worked out")
    print("%-6s %-40s %s" % ("season", "printed", "worked out"))
    for s in sorted(tab, key=lambda x: (x is None, x)):
        p = ", ".join("$%d x%d" % (a, n) for a, n in sorted(tab[s]["printed"].items()))
        w = ", ".join("$%d x%d" % (a, n) for a, n in sorted(tab[s]["worked out"].items()))
        print("S%-5s %-40s %s" % (s, p or "-", w or "-"))
    # A SEASON WITH TWO AMOUNTS: is it a date boundary or a genuine mix? Print each amount's
    # air-date range, so a clean split (no overlap) reads as a boundary at a glance.
    print("\nRED-LETTER bonuses, counted apart (rounds): %s"
          % (", ".join("S%s x%d" % (k, v) for k, v in sorted(red_letter.items(), key=lambda x: (x[0] is None, x[0]))) or "none"))
    print("\nseasons paying more than one amount: each amount's air-date range")
    for s in sorted(dated, key=lambda x: (x is None, x)):
        amts = sorted({a for _, a, _ in dated[s]})
        if len(amts) < 2:
            continue
        for a in amts:
            ds = sorted(d for d, x, _ in dated[s] if x == a)
            print("  S%s $%-5d x%-3d %s to %s" % (s, a, len(ds), ds[0], ds[-1]))
    print("\nexamples (up to 3 per season x amount x kind):")
    for (s, a, k), eps in sorted(examples.items(), key=lambda x: (x[0][0] is None, x[0])):
        print("  S%s $%d %-10s %s" % (s, a, k, "; ".join(eps)))


if __name__ == "__main__":
    main()
