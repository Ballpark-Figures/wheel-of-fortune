"""What a wedge pays per letter, read DIRECTLY off the recapper's own notation.

This replaces a much harder derivation. `math/check.py wedge-cash` solves for a wedge's value
from a round that reconciles, which needs a stated total and exactly one unknown, and
therefore yielded fewer than 30 usable rounds and ZERO for the MDW. But the recapper
writes a compact per-call notation that states every call's value outright:

    Nicey: N×2 ($1,000), I×3 (-$250; NMV), L×1 ($700), Y×1 ($2,500), G×1 (MDW), M×1 ($700)
    Aditya: T×1 ($900), L×1 ($2,500), A×3 (-$250), Z×2 (WC + $1,000)

So a wedge listed with NO figure among neighbours that all have one is positive evidence
it paid nothing, and `WEDGE + $N` over a known letter count gives the per-letter rate
directly. No round has to reconcile and nothing is derived.

THE TRAP, and it is the whole reason a naive count says MIXED: most figures next to a
wedge name are LOSS statements -- `($7,100 and MDW at risk)`, `(lost $5,500 and WC)`,
`(goodbye $6,750 and WC)`. That money is the player's round total in jeopardy, not the
wedge's payment, and counting it as payment makes a wedge that pays nothing look like it
pays thousands. Only the additive form `WEDGE + $N` is a payment.

THE CONTROL, which decides what this can and cannot conclude: **the compact notation
exists ONLY in S43** -- 315 cells there, ZERO in every other season. So this method says
nothing whatever about S24-S42. A wedge not shown paying in a season that never used the
notation is not a wedge that paid nothing; it is a season that did not itemise. An
earlier version of this script matched a looser form without the letter count, reported
80 "bare" Wild Card cells across S24-S42, and would have supported a confident and
unfounded claim that the wedge paid nothing for twenty seasons.

WHAT IT DOES ESTABLISH, for S43 only:
  * the WILD CARD pays $500 per letter -- 7 cells, unanimous, no bare cell
  * the MDW pays nothing -- 2 cells, thin
  * the MYSTERY wedge and EXPRESS pay nothing -- 3 and 2 cells, thin
  * TOP DOLLAR, JACKPOT and FREE PLAY never appear in the notation, so no evidence
The Wild Card figures interleave with bare ones by air date through S43, so the recapper
itemises it about half the time rather than the wedge changing mid-season.
"""
import argparse
import collections
import json
import pathlib
import re
import sys

SRC = pathlib.Path(__file__).resolve().parent.parent / "data/local/andynwof/structure.ndjson"

# "Z×2 (WC + $1,000)" / "G×1 (MDW)" -- letter, count, contents of the parenthesis
CELL = re.compile(r"([A-Z])\s*(?:×|x)\s*(\d+)\s*\(([^)]*)\)")
# NOT USED, and deliberately so. A looser "G (MDW)" form without the count matches
# ordinary prose all over the corpus, and counting those as notation cells reported 80
# "bare" Wild Card cells spread over S24-S42 -- which read as strong evidence the wedge
# paid nothing for twenty seasons. It is not evidence of anything: see the CONTROL below.
WEDGES = {"MDW": r"MDW|MILLION DOLLAR", "WC": r"\bWC\b|WILD CARD",
          "MW": r"\bMW\b|MYSTERY", "TD": r"\bTD\b|TOP DOLLAR",
          "JACKPOT": r"JACKPOT", "EXPRESS": r"EXPRESS",
          "FREE PLAY": r"FREE PLAY|\bFP\b"}
# The ADDITIVE form -- the only one that is a payment.
PAYS = re.compile(r"(?:%s)\s*\+\s*\$([\d,]+)" % "|".join(WEDGES.values()), re.I)
# A loss or risk statement: the figure is the player's pot, not the wedge's payment.
LOSS = re.compile(r"\b(?:lost|lose[sn]?|losing|goodbye|gone|blew|blow[sn]?|risk|"
                  r"jeopardy|at risk|there goes|give[sn]? back|take[sn]? away)\b", re.I)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wedge", default=None, help="show every matching cell for one wedge")
    args = ap.parse_args()

    bare = collections.Counter()
    pays = collections.defaultdict(list)          # wedge -> [(season, per_letter)]
    loss_only = collections.Counter()
    shown = []
    for raw in SRC.open(encoding="utf-8"):
        ep = json.loads(raw)
        season = ep.get("season")
        for r in ep.get("rounds") or []:
            if r["type"] not in ("wheel", "speed_up"):
                continue
            for m in CELL.finditer(r.get("body") or ""):
                letter, count, inner = m.group(1), int(m.group(2)), m.group(3)
                U = inner.upper()
                for w, pat in WEDGES.items():
                    if not re.search(pat, U):
                        continue
                    pay = PAYS.search(inner)
                    if pay and count:
                        total = int(pay.group(1).replace(",", ""))
                        if total % count == 0:
                            pays[w].append((season, total // count))
                            if args.wedge == w:
                                shown.append("S%-3s %s x%d (%s) -> $%d/letter"
                                             % (season, letter, count, inner[:44],
                                                total // count))
                    elif LOSS.search(inner):
                        loss_only[w] += 1
                    elif not re.search(r"\$", inner):
                        bare[w] += 1
                        if args.wedge == w:
                            shown.append("S%-3s %s x%d (%s) -> no figure"
                                         % (season, letter, count, inner[:44]))
    print("%-10s %8s %10s %10s   %s"
          % ("wedge", "bare", "payments", "loss-only", "per-letter payment"))
    for w in sorted(WEDGES, key=lambda k: -(bare[k] + len(pays[k]))):
        vals = collections.Counter(v for _, v in pays[w])
        verdict = ("pays NOTHING" if not vals else
                   ", ".join("$%d (x%d)" % (v, c) for v, c in sorted(vals.items())))
        print("%-10s %8d %10d %10d   %s"
              % (w, bare[w], len(pays[w]), loss_only[w], verdict))
    print("\nper-letter payments by season:")
    for w in sorted(pays, key=lambda k: -len(pays[k])):
        per = collections.defaultdict(list)
        for s, v in pays[w]:
            per[s].append(v)
        print("  %-8s %s" % (w, "  ".join(
            "S%s %s" % (s, sorted(per[s])) for s in sorted(per, key=lambda x: int(x)))))
    if shown:
        print("\nevery cell for %s:" % args.wedge)
        for line in shown:
            print("  " + line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
