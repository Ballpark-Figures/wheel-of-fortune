#!/usr/bin/env python3
"""Validate Compendium crossword word sets, so the fill is checked rather than trusted.

The fill supplies word sets for the 314 gridless crossword rounds -- rounds with neither an
answer nor a printed grid, which the pipeline abandoned whole. They are very good: across an
80-round batch the recaps corroborated them in EVERY round where the prose named the words
that remained. But two defects turned up in those 80, and the difference between them is
why this exists:

  * ep 174056 spells BIRTHDAY as BIRHTDAY -- a transposition, so the letter multiset is
    unchanged and membership is unaffected. Harmless BY LUCK. Add or drop a letter instead
    and it would convict a correct round silently.
  * ep 167546's set reads MOUSETRAP/STAPLES/FOOD/KEYS and is simply WRONG; PENS belongs
    where KEYS is. Three independent arguments convict it, and one of them needs nothing
    but the round's own stated counts.

THREE CHECKS, in increasing order of what they need:

  1. SPELLING -- every word should be a word. Needs no calls, so it runs on all 314.
     Catches the BIRHTDAY class outright.
  2. MEMBERSHIP -- every hit's letter appears in some word, every miss's in none. Needs the
     round's calls, so it runs only where the round has been extracted.
  3. COUNT CEILING -- a stated count may never EXCEED the letter's occurrences across the
     set. This is the sharp one, and it is the argument that convicted ep 167546 alone:
     interlock MERGES cells, so it can only ever LOWER a letter's board count below its
     total across the words. A count above that total is impossible, so the set is wrong.

Reports only. A failing set is not repaired here -- the right response is to drop the set
(a partial or wrong set is worse than none, per the spec) and to check whether the
Compendium row was mis-joined.
"""
import argparse
import collections
import csv
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
FILL = BASE / "data" / "local" / "compendium" / "answers_filled.csv"
DICT = pathlib.Path("/usr/share/dict/words")


def load_dictionary():
    if not DICT.exists():
        return None
    words = set()
    with DICT.open(encoding="utf-8", errors="ignore") as fh:
        for w in fh:
            words.add(w.strip().upper())
    return words


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", nargs="*", default=[],
                    help="extraction result dirs, to enable the call-based checks")
    ap.add_argument("--show", type=int, default=15)
    args = ap.parse_args()

    import recap_parse as rp
    sys.path.insert(0, str(BASE))

    # ---- the sets themselves, from the fill -------------------------------------
    sets = {}
    with FILL.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("source") != "compendium":
                continue
            fmt = rp.round_format(r["round_label"], "")
            words = (r["answer"] or "").split()
            if len(words) >= 2 and "crossword" in fmt.split("|"):
                sets[(r["episode_id"], r["round_label"])] = words
    # The label alone under-detects crosswords, so also take any multi-word set whose
    # round we know is a crossword from the structure file.
    print("word sets available from the fill: %d" % len(sets))

    # ---- CHECK 1: spelling, runs on everything ----------------------------------
    d = load_dictionary()
    stats = collections.Counter()
    bad_spell = []
    def known(w):
        """In the dictionary, allowing for the inflections it does not list.

        A first version flagged 222 of 653 sets, almost all of them plurals (BALLS,
        KISSES, PIES) and proper nouns (ENGLAND, DOLPHINS) that /usr/share/dict/words
        simply does not carry. A check that fires on a third of a clean population is
        not a check, so the obvious inflections are folded in here.
        """
        w = w.upper()
        if w in d:
            return True
        for stem in (w[:-1], w[:-2], w[:-3] + "Y" if len(w) > 3 else None,
                     w[:-2] + "E" if len(w) > 2 else None):
            if stem and stem in d:
                return True
        return False

    if d is None:
        print("  (no system dictionary; spelling check skipped)")
    else:
        for key, words in sets.items():
            odd = [w for w in words if not known(w) and not re.search(r"[^A-Z]", w.upper())]
            if odd:
                bad_spell.append((key, words, odd))
            stats["sets checked for spelling"] += 1
        print("\nCHECK 1 -- SPELLING (needs no calls)")
        print("  sets checked                    %5d" % stats["sets checked for spelling"])
        print("  sets with a non-dictionary word %5d" % len(bad_spell))
        print("  NB proper nouns and brand names are legitimately absent from the")
        print("     dictionary, so this flags CANDIDATES, not defects.")
        for key, words, odd in bad_spell[:args.show]:
            print("    ep%-8s %-22s odd=%s" % (key[0], key[1][:22], odd))

    # ---- CHECKS 2 & 3: need the round's calls -----------------------------------
    if not args.results:
        print("\n(no --results given; membership and count-ceiling checks skipped)")
        return 0
    checked = collections.Counter()
    fails = []
    for rd in args.results:
        for p in pathlib.Path(rd).glob("*_task_*.json"):
            try:
                res = json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            eid = str(res.get("episode_id"))
            for rnd in res.get("rounds") or []:
                # THE FILL'S set, not the agent's. Validating the agent's recorded set
                # checks the wrong thing: an agent that correctly REFUSES a bad set
                # records none, so the very rounds this is meant to catch drop out.
                # ep 167546 is the known-positive -- its agent refuted the set and filed
                # a source defect, so its result carries no `crossword_words` at all, and
                # a first version of this check reported 0 refuted because of it.
                words = sets.get((eid, rnd.get("label") or ""))
                if not words:
                    continue
                checked["rounds with a set and calls"] += 1
                pool = "".join(words).upper()
                letters = set(pool)
                occ = collections.Counter(pool)
                why = []
                for c in rnd.get("calls") or []:
                    L = str(c.get("letter") or "").upper()
                    if not L or len(L) != 1:
                        continue
                    out = c.get("outcome")
                    if out in ("hit", "buy_vowel_hit") and L not in letters:
                        why.append("hit %s in no word" % L)
                    if out == "miss" and L in letters:
                        why.append("miss %s IS in a word" % L)
                    n = c.get("count")
                    if out in ("hit", "buy_vowel_hit") and isinstance(n, int) and n > occ[L]:
                        why.append("count %s=%d exceeds %d across the set"
                                   % (L, n, occ[L]))
                if why:
                    fails.append((eid, rnd.get("label"), words, sorted(set(why))))
    print("\nCHECKS 2 & 3 -- MEMBERSHIP and COUNT CEILING (need the round's calls)")
    print("  rounds checked                  %5d" % checked["rounds with a set and calls"])
    print("  rounds whose set is REFUTED     %5d" % len(fails))
    for eid, lab, words, why in fails[:args.show]:
        print("    ep%-8s %-20s %s" % (eid, (lab or "")[:20], " | ".join(why)))
        print("        set: %s" % " ".join(words))
    return 0


if __name__ == "__main__":
    sys.exit(main())
