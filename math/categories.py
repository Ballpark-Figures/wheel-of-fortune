#!/usr/bin/env python3
"""Best available CATEGORY for every round -- the recap's own first, the Compendium only
to FILL GAPS, and never silently.

WHY THIS IS A SIDECAR AND NOT A COLUMN. The recaps carry a category for 100% of wheel
rounds and 100% of toss-ups, but 0% of the 6,368 BONUS rounds -- the bonus body prints a
prize, a wheel landing, boards, letters and an answer, and no category. The WoF Puzzle
Compendium has one for all 7,316 of its bonus rows, S1-S44.

Three hard constraints shape this file, and none of them are style:

  1. **The fill is LOCAL AND UNCOMMITTED.** The user's decision, 2026-10-03: use the names
     on this machine, hold off on committing the results. So output goes to
     `data/local/categories.json` (gitignored) and NOT into `data/shared/answers.csv`
     (committed) and NOT into `structure.ndjson`.
  2. **It must not reach the extractor.** `export_for_extraction.py:121` copies a round's
     `category` into the task file, so filling the structure would change every task hash
     AND hand the LLM an unverifiable value to reason from. Writing a sidecar keeps the
     extraction input byte-identical.
  3. **The Compendium must not be scraped and must not be redistributed** without the
     user's say-so -- `buyavowel.boards.net/robots.txt` names this agent by name with
     `Disallow: /`. This file READS a CSV already on disk; it fetches nothing. Credit the
     Compendium in anything published.

THE RECAP ALWAYS WINS, and the reason is in the data. For a crossword round the Compendium's
CATEGORY is the FORMAT -- `CROSSWORD` -- where the recap's heading gives the topical
`GRADUATION DAY`. Overwriting would have thrown away the better value. So a Compendium
category is used ONLY where we have none, and where both exist they are COMPARED and any
disagreement is recorded rather than resolved: two sources disagreeing convicts neither.

Usage:
    python3 math/categories.py            # build the sidecar, print coverage
    python3 math/check.py categories      # the coverage number, from a registered report

    from categories import load_categories
    cats = load_categories()
    cats[(174156, "$100K Bonus Round", 0)]   -> {"category": "PERSON", "source": "compendium_br"}
"""
import collections
import csv
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent
STRUCT = BASE / "data/local/andynwof/structure.ndjson"
ANSWERS = BASE / "data/shared/answers.csv"
COMPENDIUM = BASE / "data/local/compendium/compendium_syndicated.csv"
OUT = BASE / "data/local/categories.json"

# Our answers carry sentence punctuation the Compendium omits -- `LEMONS AND LIMES.` against
# `LEMONS AND LIMES`, `SQUEAKY WHEEL!` against `SQUEAKY WHEEL`. Internal apostrophes are
# KEPT (`LET'S GET TO KNOW EACH OTHER` matches exactly), so only the ends are trimmed.
_EDGE = " \t.!?,\""


def norm_puzzle(s):
    return re.sub(r"\s+", " ", (s or "").upper()).strip(_EDGE)


# ---------------------------------------------------------------------------------------
# NOTATION, NOT DISAGREEMENT. Measured over 6,148 recap-vs-Compendium category conflicts:
# 5,426 (88%) are the same category spelled differently, and the recap is the one using
# SHORTHAND -- `WAYD?` for `WHAT ARE YOU DOING?`, `BEFORE AND AFTER` for `BEFORE & AFTER`,
# `THE 80's` for `THE 80'S`. The recap also appends the round FORMAT in parentheses
# (`PHRASE (PRIZE PUZZLE)`, `EVENT (PUZZLER)`), which is not part of the category name and
# is already carried by the round's `format`.
#
# So where both sources name the same category, the COMPENDIUM's spelling is the canonical
# one and is what gets used -- the user's ask, 2026-10-03: "I want this mac to use those
# category names whenever possible". The recap's raw string is kept alongside, never lost.
#
# The 722 (1.4%) that survive normalisation are NOT resolved. Many are Puzzler rounds where
# the two sources describe different puzzles, i.e. a join artifact rather than a conflict.
# They keep the RECAP's value and are recorded, because two sources disagreeing convicts
# neither.
_ABBREV = {
    "WAYD": "WHAT ARE YOU DOING", "WAYW": "WHAT ARE YOU WEARING",
    "WAYS": "WHAT ARE YOU SAYING", "WAYR": "WHAT ARE YOU READING",
    "WAYDO": "WHAT ARE YOU DOING",
}
# Singular/plural drift runs BOTH ways between the sources (`THING` vs `THINGS` 23 times
# each way), so neither is the error; collapse the pair rather than picking a winner.
_PLURAL_PAIR = ("THING", "LIVING THING", "PERSON", "PLACE", "EVENT")


def norm_category(s):
    """A category reduced to its IDENTITY, for comparison only -- never for display."""
    s = (s or "").upper()
    s = re.sub(r"\([^)]*\)", "", s)           # the recap's format annotation
    s = s.replace("&", " AND ")
    s = re.sub(r"'S\b", "S", s)
    s = re.sub(r"[^A-Z0-9 ]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = _ABBREV.get(s, s)
    if s.endswith("S") and s[:-1] in _PLURAL_PAIR:
        s = s[:-1]
    return s


def load_compendium(path=COMPENDIUM):
    """{air_date: [{rd, puzzle, category}]} -- or {} if the CSV is not on this machine."""
    if not path.exists():
        return {}
    by_date = collections.defaultdict(list)
    with path.open(encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f):
            cat = (row.get("CATEGORY") or "").strip()
            if not cat:
                continue
            by_date[(row.get("DATE") or "").strip()].append({
                "rd": (row.get("RD") or "").strip().upper(),
                "puzzle": norm_puzzle(row.get("PUZZLE")),
                "category": cat,
            })
    return dict(by_date)


def our_answers(path=ANSWERS):
    """{(episode_id, round_label): [(puzzle_idx, answer, category)]}, in puzzle order."""
    out = collections.defaultdict(list)
    if not path.exists():
        return out
    with path.open(encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f):
            try:
                eid = int(row["episode_id"])
                idx = int(row["puzzle_idx"] or 0)
            except (KeyError, ValueError):
                continue
            out[(eid, row.get("round_label") or "")].append(
                (idx, row.get("answer") or "", (row.get("category") or "").strip()))
    for k in out:
        out[k].sort()
    return out


def build(struct=STRUCT, answers=ANSWERS, compendium=COMPENDIUM):
    """(entries, conflicts, coverage) -- the category for every round we can name one for.

    Preference, highest first:
      recap            the round's own heading. Always wins; see the CROSSWORD note above.
      compendium_answer  our ANSWER matches a Compendium puzzle on the same air date. Exact
                         string match, so it pins the row rather than guessing at it.
      compendium_br      a BONUS round, and the date has exactly ONE `BR` row. The bonus
                         body prints no answer often enough that the answer join alone
                         leaves most of them empty.
    """
    comp = load_compendium(compendium)
    ans = our_answers(answers)
    entries, conflicts = {}, []
    cov = collections.defaultdict(collections.Counter)

    for line in struct.open(encoding="utf-8", errors="replace"):
        d = json.loads(line)
        eid = d["id"]
        date = (d.get("air_date") or "")[:10]
        rows = comp.get(date, [])
        for rnd in d["rounds"]:
            label = rnd.get("label") or ""
            rtype = rnd.get("type") or "unknown"
            recap_cat = (rnd.get("category") or "").strip()
            puzzles = ans.get((eid, label)) or [(0, "", "")]

            for idx, answer, _ac in puzzles:
                key = (eid, label, idx)
                hit = None
                na = norm_puzzle(answer)
                if na:
                    matches = [r for r in rows if r["puzzle"] == na]
                    if len(matches) == 1:
                        hit = matches[0]
                if hit is None and rtype == "bonus":
                    br = [r for r in rows if r["rd"].startswith("BR")]
                    if len(br) == 1:
                        hit = br[0]

                if recap_cat:
                    same = hit and norm_category(hit["category"]) == norm_category(recap_cat)
                    if same and hit["category"] != recap_cat:
                        # ONE category, two spellings. Take the canonical one, keep ours.
                        entries[key] = {"category": hit["category"],
                                        "source": "compendium_canonical",
                                        "recap_raw": recap_cat}
                        cov[rtype]["canonical"] += 1
                    else:
                        entries[key] = {"category": recap_cat, "source": "recap"}
                        cov[rtype]["recap"] += 1
                    if hit and not same:
                        conflicts.append({
                            "episode_id": eid, "round_label": label, "puzzle_idx": idx,
                            "round_type": rtype, "recap": recap_cat,
                            "compendium": hit["category"], "answer": answer})
                        cov[rtype]["_conflict"] += 1
                    elif hit:
                        cov[rtype]["_agree"] += 1
                elif hit:
                    src = ("compendium_br" if hit["rd"].startswith("BR")
                           and not na else "compendium_answer")
                    entries[key] = {"category": hit["category"], "source": src}
                    cov[rtype][src] += 1
                else:
                    cov[rtype]["none"] += 1
    return entries, conflicts, cov


def load_categories(path=OUT):
    """{(episode_id, round_label, puzzle_idx): {category, source}} from the sidecar.

    Raises if the sidecar is absent, rather than returning {} -- an empty mapping would
    look exactly like "no categories exist", which is the failure this project keeps
    relearning. Run `python3 math/categories.py` first.
    """
    p = pathlib.Path(path)
    if not p.exists():
        raise FileNotFoundError(
            "%s is missing -- run `python3 math/categories.py` to build it. It is "
            "gitignored and local to this machine by design." % p)
    blob = json.loads(p.read_text())
    return {(e["episode_id"], e["round_label"], e["puzzle_idx"]):
            {"category": e["category"], "source": e["source"]}
            for e in blob["entries"]}


def main():
    if not COMPENDIUM.exists():
        print("!! %s not on this machine -- recap categories only." % COMPENDIUM)
    entries, conflicts, cov = build()
    rows = [dict({"episode_id": k[0], "round_label": k[1], "puzzle_idx": k[2]}, **v)
            for k, v in sorted(entries.items(), key=lambda kv: (kv[0][0], kv[0][2], kv[0][1]))]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "note": ("LOCAL AND UNCOMMITTED by the user's decision 2026-10-03. Compendium-"
                 "sourced values are marked; credit the WoF Puzzle Compendium in anything "
                 "published, and do not redistribute its puzzle text."),
        "entries": rows, "conflicts": conflicts}, indent=1))

    # EXPLICIT keys, because summing every counter folded `_agree`/`_conflict` into the
    # denominator and printed 56.4% for a 99.6% fill.
    NAMED = ("recap", "canonical", "compendium_answer", "compendium_br")
    named = sum(sum(c[k] for k in NAMED) for c in cov.values())
    tot = named + sum(c["none"] for c in cov.values())
    print("CATEGORY COVERAGE -- %d of %d puzzle-rounds named (%.1f%%)"
          % (named, tot, 100.0 * named / tot))
    print("  %-9s %7s %9s %8s %7s %6s   %s"
          % ("type", "recap", "canonical", "comp_ans", "comp_BR", "none", "both present"))
    for rtype, c in sorted(cov.items(), key=lambda kv: -sum(kv[1][k] for k in NAMED)):
        agree, conf = c["_agree"] + c["canonical"], c["_conflict"]
        both = agree + conf
        xc = ("%d/%d same category (%.1f%%)"
              % (agree, both, 100.0 * agree / both)) if both else "--"
        print("  %-9s %7d %9d %8d %7d %6d   %s"
              % (rtype, c["recap"], c["canonical"], c["compendium_answer"],
                 c["compendium_br"], c["none"], xc))
    print("\n  %d conflict(s) recorded, never resolved -- two sources disagreeing convicts"
          % len(conflicts))
    print("  neither. See `conflicts` in the sidecar.")
    print("\n-> %s" % OUT)


if __name__ == "__main__":
    sys.exit(main())
