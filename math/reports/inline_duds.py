#!/usr/bin/env python3
"""Parse the INLINE dud lines, so the miss oracle reaches the eras that print no table.

NOT WIRED TO ANY GATE. This is the measured half of TODO.md's top item: a parser plus the
numbers that say whether it can be trusted. Wiring it into G3/G4 changes gate behaviour
across ~4,400 episodes and is a separate, deliberate step.

THE ORACLE FOR THE PARSER ITSELF: 1,980 episodes carry BOTH a structured `PENALTY BOX`
table and inline dud lines. Where both exist, the inline reading can be compared against
the table that `parse_penalty_box` already trusts -- so this is validated against the
existing pipeline rather than against my own reading of the prose.
"""
import collections
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

# `<qualifier> DUD(S)[ #N]: L (Player), L (Player)` -- the qualifier is free text because the
# recapper invents one per round (SOLE, QUICK, AIRED, INSTA-, CRITICAL, NON-BANKRUPT, ALL,
# and compounds of those). What matters is that the line's SUBJECT is duds.
LINE = re.compile(r"^[^\n:]{0,40}\bDUDS?\b[^\n:]{0,20}:\s*(.+)$", re.M | re.I)
# `L (Player)`, where the player field may carry a trailing aside after a dash.
ENTRY = re.compile(r"\b([A-Z])\s*\(([^)]+)\)")
# The other shape: a call line ending `(DUD)`, e.g. `Lee: T (DUD)`.
CALLDUD = re.compile(r"^\s*([A-Z][A-Za-z'’&. \-]{0,24}?)\s*:\s*([A-Z])\s*\(DUDS?\)", re.M)


def _player(raw):
    """The name, with the recapper's parenthetical asides cut off."""
    return re.split(r"\s+[—–-]\s+", raw.strip())[0].strip()


def inline_duds(body):
    """[(letter, player)] from one round's prose. Deliberately order-preserving."""
    out = []
    for m in LINE.finditer(body or ""):
        for letter, who in ENTRY.findall(m.group(1)):
            out.append((letter.upper(), _player(who)))
    for who, letter in CALLDUD.findall(body or ""):
        out.append((letter.upper(), _player(who)))
    return out


def main():
    # KNOWN-POSITIVE TEST FIRST, one per format, because a parser that silently matches
    # nothing is the exact failure this project keeps relearning.
    cases = [
        ("DUDS: N (Steve), I (Tammy)", [("N", "Steve"), ("I", "Tammy")]),
        ("SOLE DUD: L (Tammy)", [("L", "Tammy")]),
        ("QUICK DUDS: R (Jaime), N (Phil)", [("R", "Jaime"), ("N", "Phil")]),
        ("AIRED DUDS: M (Greg), K (Tammy)", [("M", "Greg"), ("K", "Tammy")]),
        ("INSTA-DUDS: R (Nancy), T (Stacy)", [("R", "Nancy"), ("T", "Stacy")]),
        ("CRITICAL DUD #2: I (Lacy)", [("I", "Lacy")]),
        ("NON-BANKRUPT DUDS: I (Andre) & M (Frank)", [("I", "Andre"), ("M", "Frank")]),
        ("SOLE CRITICAL DUD: M (Autumn — I dunno where she thought that would go)",
         [("M", "Autumn")]),
        ("Lee: T (DUD)", [("T", "Lee")]),
    ]
    bad = 0
    for text, want in cases:
        got = inline_duds(text)
        if got != want:
            bad += 1
            print("  FORMAT TEST FAILED: %r -> %r, wanted %r" % (text, got, want))
    print("format tests: %d of %d pass" % (len(cases) - bad, len(cases)))
    # A NEGATIVE case: a line that mentions duds but names nobody must yield nothing,
    # not a spurious pair.
    assert inline_duds("NO DUDS") == [], inline_duds("NO DUDS")
    print("negative test: a dud line naming nobody yields nothing")

    # AGREEMENT against the structured table, where both exist.
    agree = collections.Counter()
    disagree = []
    for line in (pathlib.Path(__file__).resolve().parent.parent / "data" / "local" / "andynwof" / "structure.ndjson").open(encoding="utf-8"):
        if not line.strip():
            continue
        d = json.loads(line)
        pb = d.get("penalty_box") or {}
        if not pb:
            continue
        for r in (d.get("rounds") or []):
            lab = r.get("label") or ""
            rec = pb.get(lab)
            if not isinstance(rec, dict):
                continue
            table = [(l.upper(), _player(w)) for l, w in (rec.get("duds") or [])]
            mine = inline_duds(r.get("body"))
            if not table and not mine:
                continue
            ts, ms = set(table), set(mine)
            if ts == ms:
                agree["exact agreement"] += 1
            elif ts and ms and (ts <= ms or ms <= ts):
                agree["one is a subset of the other"] += 1
            elif not ms:
                agree["table has duds, inline finds none"] += 1
            elif not ts:
                agree["inline finds duds, table has none"] += 1
            else:
                agree["CONFLICT"] += 1
                if len(disagree) < 6:
                    disagree.append("ep%s %r table=%s inline=%s"
                                    % (d["id"], lab[:22], sorted(ts), sorted(ms)))
    tot = sum(agree.values())
    print("\nAGREEMENT WITH THE STRUCTURED TABLE, over %d rounds where either has duds:" % tot)
    for k, v in agree.most_common():
        print("   %-34s %6d  (%4.1f%%)" % (k, v, 100.0 * v / max(tot, 1)))
    for x in disagree:
        print("   " + x)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
