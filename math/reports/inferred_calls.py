#!/usr/bin/env python3
"""List every call an agent marked `inferred`, so the claims can be checked by hand.

The board-coverage self-check (EXTRACTION_SPEC RULE 5) closed the dropped-call hole,
but it opened a matching one: an agent can make coverage pass by CHANGING a letter
rather than by finding the call it missed. Coverage passing is therefore a weaker
claim than it looks, and `inferred: ["letter"]` in particular needs corroboration
that does not come from the board -- the solve total, an occurrence count, a repeat
that would have ended the turn.

This does not judge anything. It pulls the inferred calls together with the prose
the agent worked from so a human can.
"""
import argparse
import json
import pathlib
import re
from collections import Counter


def summary():
    """How much of what the analyses read is the reader's INFERENCE rather than the recap's
    statement, over the game summary (`games.py`), every broadcast game: rounds by `ordering`,
    and calls carrying an `inferred` field, both over ALL wheel and Speed-Up rounds and over the
    rounds `load.load_regular_calls` keeps (`load.regular_round_problem`), which is what every
    call-level analysis reads."""
    import sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
    from games import load_games, keep
    from load import regular_round_problem

    def pct(n, d):
        return "%s of %s (%.1f%%)" % (format(n, ","), format(d, ","), 100 * n / d if d else 0)

    games = [g for g in load_games() if keep(g) and g["label"] == "broadcast"]
    rounds = [r for g in games for r in g["rounds"] if r["type"] in ("wheel", "speed_up")]
    print("%s broadcast games, %s wheel and Speed-Up rounds" % (format(len(games), ","), format(len(rounds), ",")))
    order = Counter(r["ordering"] for r in rounds)
    print("\nROUNDS BY ORDERING (the reader's verdict on whether the recap gives every call in order)")
    for k, n in order.most_common():
        print("  %-10s %s" % (k, pct(n, len(rounds))))
    problems = Counter(regular_round_problem(r) for r in rounds)
    print("\nROUNDS load_regular_calls DROPS, by its first reason")
    for k, n in problems.most_common():
        print("  %-40s %s" % (k or "kept", pct(n, len(rounds))))
    for title, rs in (("ALL wheel and Speed-Up rounds", rounds),
                      ("the rounds load_regular_calls KEEPS", [r for r in rounds if not regular_round_problem(r)])):
        calls = [c for r in rs for c in r["calls"] if c["outcome"] != "gap"]
        fields = Counter(f for c in calls for f in (c.get("inferred") or []))
        print("\nCALLS WITH AN INFERRED FIELD, over %s (gap markers not counted)" % title)
        print("  any field  %s" % pct(sum(bool(c.get("inferred")) for c in calls), len(calls)))
        for f, n in fields.most_common():
            print("  %-10s %s" % (f, pct(n, len(calls))))
        print("  rounds with at least one: %s" % pct(sum(any(c.get("inferred") for c in r["calls"]) for r in rs), len(rs)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results", type=pathlib.Path, nargs="?")
    ap.add_argument("--field", default=None,
                    help="only calls inferring this field (e.g. letter)")
    ap.add_argument("--summary", action="store_true",
                    help="rates over the game summary instead of a listing")
    args = ap.parse_args()
    if args.summary:
        return summary()
    if args.results is None:
        ap.error("results is required without --summary")

    counts = Counter()
    rows = []
    for path in sorted(args.results.glob("*.json")):
        data = json.loads(path.read_text())
        for rnd in data.get("rounds", []):
            for i, call in enumerate(rnd.get("calls", [])):
                inferred = call.get("inferred") or []
                if not isinstance(inferred, list):
                    raise SystemExit("%s: `inferred` must be a list, got %r"
                                     % (path.name, inferred))
                for field in inferred:
                    counts[field] += 1
                if args.field and args.field not in inferred:
                    continue
                if not inferred:
                    continue
                rows.append((path.name, data.get("episode_id"), rnd.get("label"),
                             i, call, rnd.get("note"), call.get("note")))

    # RULE 5 requires corroboration INDEPENDENT of the board for a corrected letter,
    # because "the board reveals X" is equally true of a letter invented to make
    # coverage pass. Nothing checked it, and two agents did write board-only notes.
    # The independent grounds the rule names are a repeat that would have ended the
    # turn, an occurrence count, or a solve total that reconciles.
    weak = 0
    for name, ep, label, i, call, rnote, cnote in rows:
        if "letter" not in (call.get("inferred") or []):
            continue
        note = (cnote or "") + " " + (rnote or "")
        if not re.search(r"board|revealed|lit\b", note, re.I):
            continue
        if not re.search(r"repeat|already called|just called|solve total|occurrence|"
                         r"pair|trio|quartet|absent from|reconcil", note, re.I):
            weak += 1
            print("*** BOARD-ONLY justification for a corrected letter: %s ep %s %s"
                  % (name, ep, label))
            print("    %r" % (cnote or rnote or "(no note)"))

    for name, ep, label, i, call, rnote, cnote in rows:
        print("%s  ep %s  %s  call #%d" % (name, ep, label, i))
        print("    inferred: %s" % ", ".join(call["inferred"]))
        print("    %s" % json.dumps({k: v for k, v in call.items()
                                     if k not in ("note", "inferred")},
                                    ensure_ascii=False))
        if cnote:
            print("    call note:  %s" % cnote)
        if rnote:
            print("    round note: %s" % rnote)
        print()

    print("inferred fields across the batch: %s"
          % (dict(counts.most_common()) or "none"))
    print("%d call(s) listed" % len(rows))
    if weak:
        print("%d corrected letter(s) justified by the BOARD ALONE -- RULE 5 wants "
              "grounds the board cannot give" % weak)


if __name__ == "__main__":
    main()
