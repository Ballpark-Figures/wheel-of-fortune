#!/usr/bin/env python3
"""Do we have a CATEGORY for every round, and where did each one come from?

The user needs categories for essentially every round (2026-10-03). The recaps carry one
for 100% of wheel rounds and 100% of toss-ups but **0% of the 6,368 bonus rounds**, and the
WoF Puzzle Compendium fills that gap plus the canonical spelling of the recap's shorthand.

READ-ONLY. It reports the sidecar `categories.py` builds; it fetches nothing and rebuilds
nothing, so the number here is always the number on disk. The sidecar is LOCAL AND
UNCOMMITTED by the user's decision -- so on a machine without it, this report says so
rather than printing a zero that reads like an absence of categories.

Usage:
    python3 math/check.py categories
"""
import argparse
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import categories as C  # noqa: E402

SOURCES = ("recap", "compendium_canonical", "compendium_answer", "compendium_br")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--conflicts", type=int, default=10,
                    help="how many conflicting categories to list")
    args = ap.parse_args()

    if not C.OUT.exists():
        print("  no category sidecar on this machine (%s)." % C.OUT)
        print("  Run `python3 math/categories.py` to build it. It is gitignored on")
        print("  purpose, so its absence is a fact about THIS MACHINE and not about the")
        print("  data -- which is why this report refuses to print 0%% here.")
        return

    blob = json.loads(C.OUT.read_text())
    by_src = collections.Counter(e["source"] for e in blob["entries"])
    named = sum(by_src[s] for s in SOURCES)
    conflicts = blob.get("conflicts", [])

    print("=" * 78)
    print("CATEGORY COVERAGE")
    print("=" * 78)
    print("  %d puzzle-rounds carry a category" % named)
    for s in SOURCES:
        if by_src[s]:
            print("    %-22s %6d  (%4.1f%% of %d named)"
                  % (s, by_src[s], 100.0 * by_src[s] / named, named))
    extra = set(by_src) - set(SOURCES)
    for s in sorted(extra):
        print("    %-22s %6d  <- UNKNOWN SOURCE, not in this report's list" % (s, by_src[s]))

    comp = sum(by_src[s] for s in SOURCES if s.startswith("compendium"))
    print("\n  %d (%.1f%%) come from the Compendium rather than the recaps."
          % (comp, 100.0 * comp / named))
    print("  Of those, %d are a canonical SPELLING of a category the recap also had"
          % by_src["compendium_canonical"])
    print("  (`WAYD?` -> `WHAT ARE YOU DOING?`), and %d are rounds the recaps name no"
          % (comp - by_src["compendium_canonical"]))
    print("  category for at all -- almost entirely the bonus round.")

    print("\n  %d conflict(s): both sources name a category and they are NOT the same"
          % len(conflicts))
    print("  one. The RECAP's value is kept in every case and none are resolved here;")
    print("  a disagreement between two sources convicts neither.")
    if conflicts:
        pat = collections.Counter((c["recap"], c["compendium"]) for c in conflicts)
        for (r, cm), n in pat.most_common(args.conflicts):
            print("    %4d  recap=%-28s compendium=%s" % (n, r, cm))
        types = collections.Counter(c["round_type"] for c in conflicts)
        print("    by round type: %s" % dict(types.most_common()))

    print("\n  SOURCE: the WoF Puzzle Compendium, read from a CSV already on this machine.")
    print("  Nothing is fetched. Credit it in anything published, and do not redistribute")
    print("  its puzzle text -- see the data-sources section of wheel-of-fortune/CLAUDE.md.")


if __name__ == "__main__":
    sys.exit(main())
