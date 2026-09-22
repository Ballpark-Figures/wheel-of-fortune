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
from collections import Counter


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results", type=pathlib.Path)
    ap.add_argument("--field", default=None,
                    help="only calls inferring this field (e.g. letter)")
    args = ap.parse_args()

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


if __name__ == "__main__":
    main()
