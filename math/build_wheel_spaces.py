#!/usr/bin/env python3
"""The cash values on the wheel, by era: the DOCUMENTED table, plus what we observe.

`landed_on` turns a per-call TOTAL into the space by dividing by the letter count, and
"does the result exist on that era's wheel" is the natural check on it. Doing that needs
a real layout, and this file holds two things that must not be confused:

  `documented`  the WoF History Wiki `Cash wedges` table, transcribed into
                `math/RULES.md`. AUTHORITATIVE.
  `observed`    values the recaps state directly as `on $N`, with sighting counts.
                A SAMPLE, and a biased one -- see below.

**The observed set must never gate anything.** It was built for that and fails, because
`on $N` is not how the recaps describe an ORDINARY space but a NOTABLE one: in S10-S16
the phrase is dominated by $1,000 (110 sightings), $3,500 (90), $5,000 (72) and $2,500
(67), while every everyday value from $200 to $900 appears one to four times. Gating on
it threw out 112 correct early-season calls, including ordinary $600 and $800 spaces.

The documented table settles what the sample could not. Twenty-one early-season calls
divide to **$250**, which looked impossible because $250 is the vowel price -- but $250
was the MINIMUM VALUE ON THE WHEEL from 1996 to 1999, with $200 and $150 before it,
exactly the seasons those calls come from. The arithmetic had already said as much:
$500/2, $750/3, $1000/4 and $1250/5 all imply the same $250, and $400/2, $600/3, $800/4
all imply $200. Documentation and arithmetic agree, so the division stands and RULE 1's
leading-is-a-total convention holds in every era.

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


# From `math/RULES.md`, which transcribes the WoF History Wiki `Cash wedges` page.
# Syndicated season N spans September (1982+N) to June (1983+N), so S13 = 1995-96.
# Boundaries are the documented MINIMUM-value changes, which are what the source dates
# most precisely; a value list is the ordinary cash spaces, excluding the top-dollar
# spaces and the wedges, which `RULES.md` covers separately.
DOCUMENTED = [
    # (first season, last season, label, ordinary cash spaces)
    (1, 13, "through S13 (to 16 Sep 1996)",
     [150, 200, 250, 300, 350, 400, 450, 500, 550, 600, 700, 750, 800, 900, 1000,
      1500]),
    (14, 16, "S14-S16 (16 Sep 1996 - 4 Oct 1999)",
     [250, 300, 350, 400, 450, 500, 550, 600, 700, 800, 900, 1000]),
    # S29-S31 are split out one season at a time because the source dates three
    # changes to them individually, and a single S17-S31 block silently got all
    # three wrong: it kept $700 through S29, missed $650 in S30-S31, and kept $550
    # through S31.
    # $1,000 WAS RESTORED TO THIS ERA (2026-10-01) after a round priced itself on it and
    # this table rejected the value. ep112065 (S17) states a $1,000 space, says it is
    # visible, and its solve closes exactly on it -- and the WoF History Wiki's own Season
    # 17 layout, which this table claims to transcribe, lists it outright: "Lose a Turn,
    # $300, $400, $600, Bankrupt, $900, ... $300, $1000, $600, ...", with the note that
    # "the Bankrupt between the orange $900 and purple $500 was replaced by the sparkly
    # green $1,000". The recaps call it green too.
    #
    # WHY THE TRANSCRIPTION LOST IT, which is the part worth remembering: the era
    # boundaries in this table are the documented MINIMUM-value changes, because those are
    # what the source dates precisely. The $1,000 is not a minimum, so nothing in the
    # bucket structure records its arrival, and it fell out between S16 and S17 unnoticed.
    # Any space that is neither the minimum nor a top value is exposed to the same gap.
    #
    # SCOPED TO THE EVIDENCE: its END is NOT established. S32 retired $300/$350/$400/$450
    # and no source found says the $1,000 went with them, so it may well survive past S28
    # -- but that would be inference, and this table gates every derivation, so it is left
    # out of the later buckets until someone dates its removal. A round in S29+ priced on
    # $1,000 will still be refused, and that refusal is now a KNOWN gap rather than a
    # silent one.
    (17, 28, "S17-S28 (4 Oct 1999 - 2011)",
     [300, 350, 400, 450, 500, 550, 600, 700, 800, 900, 1000]),
    (29, 29, "S29 ($700 retired for one season)",
     [300, 350, 400, 450, 500, 550, 600, 800, 900]),
    (30, 30, "S30 ($650 returns; $700 back)",
     [300, 350, 400, 450, 500, 550, 600, 650, 700, 800, 900]),
    (31, 31, "S31 ($550 retired for one season)",
     [300, 350, 400, 450, 500, 600, 650, 700, 800, 900]),
    (32, 38, "S32-S38 (2014 retires $300/$350/$400/$450; $550 returns)",
     [500, 550, 600, 650, 700, 800, 900]),
    (39, 99, "S39- ($850 returns in Free Play's slot)",
     [500, 550, 600, 650, 700, 800, 850, 900]),
]
# Present in every era above, so listed once rather than repeated.
TOP_VALUES = [2500, 3500, 5000]


def documented_for(season):
    s = season or 0
    for lo, hi, label, vals in DOCUMENTED:
        if lo <= s <= hi:
            return label, sorted(set(vals) | set(TOP_VALUES))
    return None, []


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

    out = {
        "_documented_source": "WoF History Wiki 'Cash wedges', via math/RULES.md",
        "_observed_source": "`on $N` in wheel/speed-up prose; RULE 1 calls that the space",
        "_warning": "`observed` is a BIASED SAMPLE and must not gate anything. Use "
                    "`documented`.",
        "_min_sightings": MIN_SIGHTINGS,
        "documented": [
            {"seasons": [lo, hi], "label": label,
             "spaces": sorted(set(vals) | set(TOP_VALUES))}
            for lo, hi, label, vals in DOCUMENTED],
        "observed": {},
    }
    for era, c in sorted(seen.items()):
        vals = sorted(v for v, n in c.items() if n >= MIN_SIGHTINGS)
        out["observed"][era] = {"spaces": vals, "mentions": sum(c.values()),
                                "counts": {str(v): c[v] for v in vals}}
        print("observed %-9s %5d mentions -> %2d spaces  %s"
              % (era, sum(c.values()), len(vals), vals))

    print()
    for lo, hi, label, vals in DOCUMENTED:
        print("documented %-38s %s" % (label, sorted(set(vals) | set(TOP_VALUES))))

    # Every observed value should appear in the documented table for some overlapping
    # era. Where it does not, either the transcription is incomplete or the phrase was
    # not describing a cash space -- worth seeing, never worth silently discarding.
    doc_all = set(TOP_VALUES)
    for _, _, _, vals in DOCUMENTED:
        doc_all |= set(vals)
    obs_all = {v for c in seen.values() for v, n in c.items() if n >= MIN_SIGHTINGS}
    extra = sorted(obs_all - doc_all)
    if extra:
        print("\nobserved but NOT in the documented table: %s" % extra)
        print("  Expected, and both classes are explained rather than missing:")
        print("  $10,000 is the $10,000 WEDGE and the Mystery Wedge's back, not an")
        print("    ordinary cash space -- RULES.md covers it in the wedge table.")
        print("  $1,600/$1,650/$1,700 are SPEED-UP per-consonant rates (the final")
        print("    spin plus $1,000), not spaces. They only appear in S39-S44.")
        print("  A value here that fits NEITHER description means the documented")
        print("  table is incomplete and should be re-checked against the source.")

    OUT.write_text(json.dumps(out, indent=1))
    print("\n-> %s" % OUT)


if __name__ == "__main__":
    main()
