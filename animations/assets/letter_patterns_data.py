"""Scene 04's numbers: common letter patterns.

Every value comes from math/regular_patterns.py `pattern_counts` (the counting behind
regular.ipynb's pattern tables, with no threshold and no cut to the top few) over the
notebook's puzzles: load.load_regular_calls(), final-spin puzzles set aside, no date filter,
the same set as scene 03. Starts and endings are of words of MIN_AFFIX+ letters, as in the
notebook (the user's call, 2026-11-05). Written to the committed letter_patterns_cache.json
so the render never reads math/.

  table   -- per row (a-e): the pattern, the letters called, the top word and its %, and
             how many words; "_ not first" leaves out each puzzle's first word
  pies    -- per pie (g, h, j-k, l-n): its stages (one per set of called letters), each
             with every case's count ("counts", so nothing hidden in Other is lost) and
             the wedges' % ("values", in "wedges" order, Other last). A case gets its own
             wedge when it is over PIE_MIN at ANY stage (the user's call, 2026-11-05), so
             one pushed over it by a removal is a wedge from the start; "promoted" names
             those. A removed case is 0 in the later stages, for resize_sectors.

The called letters are the user's (2026-11-05): each pattern's shown letters only, then
O + N for O_, and N, N + S, N + S + T for -_N_.

Run it to refresh the cache (needs math/'s local data):
    .venv/bin/python animations/assets/letter_patterns_data.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATH = HERE.parent.parent / "math"
CACHE = HERE / "letter_patterns_cache.json"

MIN_AFFIX = 6                # starts and endings: words of 6+ letters (the notebook's)
PIE_MIN = 5.0                # a case gets its own wedge above this % (as scene 03)
DASH = "–"

# (row name, pattern, called letters, not_first) -- 04a-e, in table order
TABLE = [
    ("T__", "T__", "T", False),
    ("__E", "__E", "E", False),
    ("T_", "T_", "T", False),
    ("_N_", "_N_", "N", False),
    ("__R", "__R", "R", False),
    ("_", "_", "", False),
    ("_ not first", "_", "", True),
]

# (pie name, kind, n, key, [called letters per stage]) -- 04g, h, j-k, l-n
PIES = [
    ("before_r", "end", 2, DASH + "_R", ["R"]),
    ("second_t", "start", 2, "_T" + DASH, ["T"]),
    ("o_", "whole", 0, "O_", ["O", "ON"]),
    ("ing", "end", 3, DASH + "_N_", ["N", "NS", "NST"]),
]


def _ranked(counts):
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))


def build():
    sys.path.insert(0, str(MATH))
    import first_guess as fg
    import regular_patterns as rp
    from load import load_regular_calls

    calls = load_regular_calls()
    regular = calls[~calls["final_spin"]]
    answers = fg.puzzle_answers(regular).reset_index(drop=True)

    table = []
    for name, key, called, not_first in TABLE:
        c = rp.pattern_counts(answers, called, "whole", 0, key, MIN_AFFIX, not_first)
        total = sum(c.values())
        word, k = _ranked(c)[0]
        table.append({"row": name, "pattern": key, "called": called, "not_first": not_first,
                      "words": total, "top": word, "pct": 100 * k / total})

    pies = {}
    for name, kind, n, key, stages in PIES:
        counts = [rp.pattern_counts(answers, called, kind, n, key, MIN_AFFIX) for called in stages]
        totals = [sum(c.values()) for c in counts]
        big = {case for c, t in zip(counts, totals) for case, k in c.items() if 100 * k / t > PIE_MIN}
        wedges = [case for case, _ in _ranked(counts[0]) if case in big]
        wedges += [case for case in sorted(big) if case not in wedges]     # none at stage 0
        out = []
        for called, c, t in zip(stages, counts, totals):
            values = [100 * c.get(w, 0) / t for w in wedges]
            out.append({"called": called, "words": t, "values": values + [100 - sum(values)],
                        "counts": dict(_ranked(c))})
        promoted = [w for w in wedges if 100 * counts[0].get(w, 0) / totals[0] <= PIE_MIN]
        pies[name] = {"pattern": key, "kind": kind, "n": n, "wedges": wedges + ["Other"],
                      "promoted": promoted, "stages": out}

    return {"n_puzzles": len(answers), "min_affix": MIN_AFFIX, "pie_min": PIE_MIN,
            "table": table, "pies": pies}


def load():
    return json.loads(CACHE.read_text())


def provenance(data):
    """Print every number the scene shows, and where it comes from."""
    print(f"{data['n_puzzles']:,} puzzles (load_regular_calls, final spin set aside); "
          f"starts/endings of {data['min_affix']}+ letter words; regular_patterns.pattern_counts")
    for r in data["table"]:
        print(f"  {r['row']:12} called {r['called'] or '-':4} {r['top']:5} {r['pct']:5.1f}% "
              f"of {r['words']:,}")
    for name, p in data["pies"].items():
        print(f"  pie {name} ({p['pattern']}): wedges {p['wedges']}, promoted {p['promoted']}")
        for s in p["stages"]:
            vals = ", ".join(f"{w} {v:.1f}" for w, v in zip(p["wedges"], s["values"]))
            print(f"    called {s['called']:4} of {s['words']:,}: {vals}")


if __name__ == "__main__":
    data = build()
    CACHE.write_text(json.dumps(data, indent=1) + "\n")
    provenance(data)
