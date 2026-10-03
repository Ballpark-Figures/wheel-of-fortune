#!/usr/bin/env python3
"""Do our puzzle ANSWERS agree with the Compendium's puzzle text?

THE FIRST EXTERNAL CHECK OUR ANSWERS HAVE EVER HAD. `answer-vs-board` compares an answer
against the board the same recap printed, which is internal consistency: it catches an
answer that cannot have produced the board, and cannot catch a recap that printed a wrong
puzzle consistently. The Compendium is a second, independent transcription of the same
puzzles, so where the two disagree exactly one of them is wrong.

HOW THE ROUNDS ARE PAIRED, and why it is not a guess: the Nth wheel-or-speed-up round of
an episode against the Compendium's `R<N>` on the same air date, accepted ONLY where the
round counts match. Alignment is then confirmed by the puzzles themselves -- 98% of pairs
agree character-for-character once punctuation is set aside, which a wrong alignment could
not produce.

WHAT A DISAGREEMENT DOES AND DOES NOT MEAN. It convicts neither source. Our answers carry
one guarantee the Compendium's do not: an answer is only accepted if the letters called,
applied to it, reproduce the board the recap printed. So a wording difference is a worklist
item, NOT a 1.9% error rate in our answers -- and a hand read of ten showed at least two
Compendium typos (`FIDDLESTCKS`, `CHCOLATES`) and several dropped articles. Ten cases price
the problem; they do not settle the rate.

Usage:
    python3 math/check.py answer-vs-compendium
    python3 math/check.py answer-vs-compendium --list 25
"""
import argparse
import collections
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import categories as C  # noqa: E402


def alnum(s):
    """Letters and digits only. Punctuation, ampersands and the three dash characters are
    transcription style, not puzzle content, and comparing with them in makes one puzzle
    look like two."""
    return re.sub(r"[^A-Z0-9]", "", (s or "").upper())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", type=int, default=12,
                    help="how many genuine word differences to print")
    args = ap.parse_args()

    if not C.COMPENDIUM.exists():
        print("  no Compendium CSV on this machine (%s), so our answers have no external"
              % C.COMPENDIUM)
        print("  check at all. This is a fact about THIS MACHINE, not about the answers.")
        return

    comp = C.load_compendium()
    ans = C.our_answers()
    cnt = collections.Counter()
    ep = collections.Counter()
    diffs = []

    for line in C.STRUCT.open(encoding="utf-8", errors="replace"):
        d = json.loads(line)
        eid, date = d["id"], (d.get("air_date") or "")[:10]
        rows = comp.get(date, [])
        ours = [r for r in d["rounds"] if (r.get("type") or "") in ("wheel", "speed_up")]
        cr = sorted([r for r in rows if re.fullmatch(r"R\d+", r["rd"])],
                    key=lambda r: int(r["rd"][1:]))
        if not cr:
            ep["no Compendium rows for the air date"] += 1
            continue
        if len(ours) != len(cr):
            ep["round count differs, so no alignment"] += 1
            continue
        ep["aligned"] += 1
        for mine, theirs in zip(ours, cr):
            got = ans.get((eid, mine.get("label") or ""))
            a = C.norm_puzzle(got[0][1]) if got else ""
            if not a:
                cnt["we have no answer for the round"] += 1
                continue
            b = theirs["puzzle"]
            if a == b:
                cnt["identical, character for character"] += 1
            elif alnum(a) == alnum(b):
                cnt["identical once punctuation is set aside"] += 1
            elif alnum(a.replace("&", "")) == alnum(b.replace("&", "")):
                cnt["an AMPERSAND one side carries and the other does not"] += 1
            elif alnum(a) == alnum(b.replace("&", "AND")) or \
                    alnum(a.replace("&", "AND")) == alnum(b):
                cnt["one spells & as the word AND"] += 1
            else:
                cnt["DIFFERENT WORDS -- one source has the puzzle wrong"] += 1
                diffs.append((eid, date, mine.get("label"), a, b))

    print("=" * 78)
    print("OUR ANSWERS vs THE COMPENDIUM'S PUZZLE TEXT")
    print("=" * 78)
    tot_ep = sum(ep.values())
    print("  episodes: %s" % "  ".join("%s=%d" % kv for kv in ep.most_common()))
    print("  (%.1f%% of %d episodes aligned)" % (100.0 * ep["aligned"] / tot_ep, tot_ep))

    compared = sum(v for k, v in cnt.items() if k != "we have no answer for the round")
    if not compared:
        print("\n  nothing comparable -- no round has an answer on both sides.")
        return
    print("\n  %d round pairs compared (plus %d where we hold no answer):"
          % (compared, cnt["we have no answer for the round"]))
    for k, v in cnt.most_common():
        if k == "we have no answer for the round":
            continue
        print("    %6d  %5.2f%% of %d   %s" % (v, 100.0 * v / compared, compared, k))

    agree = compared - cnt["DIFFERENT WORDS -- one source has the puzzle wrong"]
    print("\n  SAME PUZZLE on %d of %d pairs (%.2f%%), ignoring transcription style."
          % (agree, compared, 100.0 * agree / compared))
    print("  The %d that differ in WORDS are a worklist, not an error rate for either"
          % len(diffs))
    print("  source. Ours alone carry the board-reproduction guarantee: an answer is only")
    print("  accepted if the recap's own printed board rebuilds from the calls. A hand")
    print("  read of ten found at least two Compendium typos and several dropped")
    print("  articles -- which prices the problem and does not settle the rate.")

    if diffs:
        print("\n  first %d:" % min(args.list, len(diffs)))
        for eid, date, label, a, b in diffs[:args.list]:
            print("    ep%-8s %s  %s" % (eid, date, label))
            print("        ours %s" % a)
            print("        comp %s" % b)

    print("\n  SOURCE: the WoF Puzzle Compendium, read from a CSV already on this machine.")
    print("  Nothing is fetched. Credit it in anything published.")


if __name__ == "__main__":
    sys.exit(main())
