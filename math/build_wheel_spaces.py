#!/usr/bin/env python3
"""The cash values that actually appear on the wheel, by era, mined from the prose.

`landed_on` converts a per-call figure into the SPACE the spin showed, and for a
`leading`/`earned` total that means dividing by the letter count. Divisibility alone is
weak evidence that the result is real: on a two-letter call ANY even total divides, so
a wrong reading sails through. Checking the result against the values the wheel
actually carried is the stronger test.

The reference is `on $N` after a letter (`no L on $3,500`), which EXTRACTION_SPEC
RULE 1 defines as the space landed on. It involves no division and needs no
extraction, so it can be mined straight from the corpus -- 1,916 mentions.

**THIS VOCABULARY MUST NOT BE USED TO REJECT A DERIVED SPACE. It is a diagnostic.**
It was built for exactly that job and fails at it, because `on $N` is not how the
recaps describe an ORDINARY space -- it is how they describe a NOTABLE one. In S10-S16
the phrase is dominated by $1,000 (110 sightings), $3,500 (90), $5,000 (72) and $2,500
(67), while every everyday value ($200-$900) appears one to four times. Rejecting on
that sample threw out 112 correct S10-S16 calls, including ordinary $600 and $800
spaces, and the per-era split made it worse by shrinking the sample further.

What the vocabulary CANNOT see, arithmetic can. In S10-S16 the totals $500/2, $750/3,
$1000/4 and $1250/5 all imply the SAME $250 space, and $400/2, $600/3, $800/4 all imply
$200. Four independent totals agreeing on one value is far stronger evidence that the
value is real than a whitelist mined from biased phrasing -- and it confirms RULE 1's
leading-is-a-total convention holds in that era, against the tempting hypothesis that
`leading` is per-letter there. (That hypothesis would make the spaces $750 and $1,250,
which no wheel carries.)

Keep this as a reference for ANALYSIS -- what the wheel carried, and when -- not as a
gate. The threshold below is a judgement, and a different one changes what the
vocabulary contains, so nothing load-bearing should depend on it.

Writes math/data/shared/wheel_spaces.json

Usage:
    python3 math/build_wheel_spaces.py
"""

import collections
import json
import pathlib
import re

BASE = pathlib.Path(__file__).resolve().parent
SRC = BASE / "data" / "local" / "andynwof" / "structure.ndjson"
OUT = BASE / "data" / "shared" / "wheel_spaces.json"

# Seen this many times in an era before it counts as a real space, so a typo in one
# recap cannot widen the vocabulary.
MIN_SIGHTINGS = 5

RX = re.compile(r"\bon \$([\d,]+)(K?)\b", re.I)


def era_of(season):
    s = season or 0
    if s <= 16:
        return "S10-S16"
    if s <= 26:
        return "S17-S26"
    if s <= 38:
        return "S27-S38"
    return "S39-S44"


def main():
    if not SRC.exists():
        raise SystemExit("missing %s - run build_structure.py first" % SRC)
    seen = collections.defaultdict(collections.Counter)
    for line in SRC.open(encoding="utf-8"):
        d = json.loads(line)
        era = era_of(d.get("season"))
        for r in d["rounds"]:
            if r["type"] not in ("wheel", "speed_up"):
                continue
            for m in RX.finditer(r["body"] or ""):
                v = int(m.group(1).replace(",", "")) * (1000 if m.group(2) else 1)
                seen[era][v] += 1

    out = {"_source": "`on $N` in wheel/speed-up prose; RULE 1 calls that the space",
           "_min_sightings": MIN_SIGHTINGS, "eras": {}}
    for era, c in sorted(seen.items()):
        vals = sorted(v for v, n in c.items() if n >= MIN_SIGHTINGS)
        out["eras"][era] = {"spaces": vals, "mentions": sum(c.values()),
                            "counts": {str(v): c[v] for v in vals}}
        print("%-9s %5d mentions -> %2d spaces  %s"
              % (era, sum(c.values()), len(vals), vals))
    OUT.write_text(json.dumps(out, indent=1))
    print("\n-> %s" % OUT)


if __name__ == "__main__":
    main()
