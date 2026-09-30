"""Round headers the slicer does NOT recognise -- silently lost rounds.

A header the slicer misses does not fail loudly. Its text stays glued inside the
PRECEDING round's body, so the task file has no slot for it, and when an agent
correctly extracts the round anyway the validator finds no matching label and
DISCARDS every call in it. That is the priority output of this pipeline vanishing
without a single gate firing, which is why this audit exists as a standing check.

Found by the first such case to surface: 'Crossword/Mystery Round' (ep 21949), which
ROUND_PATTERNS covers only in the other slash order, 'Mystery/Crossword Round'.
"""
import collections
import json
import re
import sys

import recap_parse as RP

# A line that LOOKS like a round header: short, ends in 'Round'/'Up'/'Puzzle', or is
# 'Something Round: CATEGORY'. Deliberately loose -- this is a candidate generator,
# and every candidate is then tested against the real slicer.
CANDIDATE = re.compile(
    r"^\s*([A-Z][A-Za-z0-9'’&.\-/ ]{2,44}?"
    r"(?:Round|Up|Puzzle|Frenzy|Puzzler))\s*(?::\s*.*)?$")


def main(path="data/local/andynwof/structure.ndjson"):
    missed = collections.Counter()
    eps = collections.defaultdict(set)
    scanned = 0
    for raw in open(path):
        ep = json.loads(raw)
        scanned += 1
        for rnd in ep.get("rounds", []):
            body = rnd.get("body") or ""
            # Skip the round's OWN header; we only want headers buried in a body.
            for line in body.split("\n"):
                m = CANDIDATE.match(line.strip())
                if not m:
                    continue
                label = m.group(1).strip()
                # Does the real slicer recognise it? If yes, it was a false candidate
                # (the slicer would have split there and this line would not be here).
                if RP._ROUND_RE.match(label) or RP._ROUND_RE.match(line.strip()):
                    continue
                # NB round_type() returns the truthy string "unknown" for a label it
                # cannot classify, so testing it for truth skips everything.
                if RP.round_type(label) != "unknown":
                    continue
                missed[label] += 1
                eps[label].add(ep.get("id"))
    print("episodes scanned: %d" % scanned)
    print("distinct UNRECOGNISED header-shaped labels: %d" % len(missed))
    print("total occurrences: %d\n" % sum(missed.values()))
    print("%-46s %6s  %s" % ("label", "count", "example episodes"))
    for label, c in missed.most_common():
        print("%-46s %6d  %s" % (label[:46], c, sorted(eps[label])[:3]))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
