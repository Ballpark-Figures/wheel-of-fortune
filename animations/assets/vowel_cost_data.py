"""Scene 07's numbers: the 1983 Round 1 wheel, Season 1's histogram, and the vowel's cost.

  the wheel      -- math/data/shared/wheel_layouts/spaces.csv, Season 1 Round 1: each
                    space's (value, kind, colour), in position order
  the histogram  -- assets/wheel_values_cache.json (assets/wheel_values_data.py), Season 1:
                    each bar's count over Rounds 1-4, and the same over Round 1 alone (the
                    part the pie's wedges become), by the same bucketing
  VOWEL_COST     -- $250, the script's "At the time, a vowel cost $250" (also
                    math/express_decision.py's VOWEL_COST)
  every season   -- for the chart's evolution (e-h): each season's bars (the same cache),
                    and the two vowel lines:
                    real:  VOWEL_COST * CPI(October of the season's first year) / CPI(Oct
                           1983), from math/data/shared/cpi/CUUR0000SA0.csv (CPI-U, all
                           items, not seasonally adjusted; math/fetch_cpi.py). October is
                           the user's choice (2026-11-06). A season whose October is not
                           published yet takes the LATEST month, recorded in `cpi_month`
                           and flagged when this runs.
                    wheel: VOWEL_COST * the season's average wheel value / Season 1's, the
                           average being the mean `base_value` over every cash space in
                           Rounds 1-4, Top Dollar included: the histogram's spaces (the
                           user's definition, 2026-11-06)

Run it to refresh the committed cache:  python3 animations/assets/vowel_cost_data.py
"""
import collections
import csv
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wheel_values_data as wv

SPACES = HERE.parent.parent / "math" / "data" / "shared" / "wheel_layouts" / "spaces.csv"
CACHE = HERE / "vowel_cost_cache.json"
CPI = HERE.parent.parent / "math" / "data" / "shared" / "cpi" / "CUUR0000SA0.csv"
SEASON, ROUND = 1, 1
VOWEL_COST = 250
CPI_MONTH = 10                  # October, each season's first year


def _cpi(year):
    """(value, (year, month)): October of `year`'s CPI, or, where BLS has no October
    (not published yet, as 2026; never published, as 2025), the latest month of `year`
    before it. A FLAGGED stand-in: the user chose October."""
    months = {(int(r["year"]), int(r["month"])): float(r["value"])
              for r in csv.DictReader(open(CPI)) if r["value"]}
    before = [k for k in months if k[0] == year and k[1] <= CPI_MONTH]
    if not before:
        raise ValueError(f"no CPI for {year} by October: run math/fetch_cpi.py")
    return months[max(before)], max(before)


def _averages(rows):
    """Each season's mean base_value over its cash spaces, Rounds 1-4."""
    sums = {}
    for r in rows:
        if r["base_value"]:
            t = sums.setdefault(int(r["season"]), [0, 0])
            t[0] += int(r["base_value"])
            t[1] += 1
    return {s: total / n for s, (total, n) in sums.items()}


def build():
    rows = [r for r in csv.DictReader(open(SPACES))
            if int(r["season"]) == SEASON and int(r["round"]) == ROUND]
    rows.sort(key=lambda r: int(r["position"]))
    assert len(rows) == 24
    spaces = [(r["value"], r["kind"], r["color"]) for r in rows]
    hist = wv.load()
    labels = hist["labels"]
    season = next(s for s in hist["seasons"] if s["season"] == SEASON)
    # Round 1's part of each bar: its cash spaces, bucketed as the histogram is
    r1 = [0] * len(labels)
    for r in rows:
        if r["base_value"]:
            v = int(r["base_value"])
            r1[labels.index(wv.TOP_LABEL if v >= wv.TOP_BIN else wv.bucket_label(v))] += 1
    assert all(a <= b for a, b in zip(r1, season["counts"]))
    # each Round 1 cash space's weight: the rounds (1-4) whose wheel has it too, by value
    # with multiplicity -- the j-th Round 1 space of a value counts in round k if round k
    # has at least j spaces of that value (the user, 2026-11-06: "If a wedge appears in
    # all 4 rounds, it should count 4 times"). What no Round 1 space accounts for (a value
    # Round 1 lacks, or more of it than Round 1 has) is `rest_counts`, per bar.
    season_rows = [r for r in csv.DictReader(open(SPACES))
                   if int(r["season"]) == SEASON and r["base_value"]]
    per_round = {k: collections.Counter(int(r["base_value"]) for r in season_rows
                                        if int(r["round"]) == k) for k in range(1, 5)}
    seen, weights = collections.Counter(), []
    for r in rows:
        if not r["base_value"]:
            weights.append(0)
            continue
        v = int(r["base_value"])
        seen[v] += 1
        weights.append(sum(per_round[k][v] >= seen[v] for k in range(1, 5)))
    covered = [0] * len(labels)
    for r, w in zip(rows, weights):
        if w:
            v = int(r["base_value"])
            covered[labels.index(wv.TOP_LABEL if v >= wv.TOP_BIN else wv.bucket_label(v))] += w
    rest = [c - w for c, w in zip(season["counts"], covered)]
    assert all(x >= 0 for x in rest)
    # every season: its bars, CPI and average wheel value, and the two vowel lines
    avg = _averages(list(csv.DictReader(open(SPACES))))
    cpi0, _ = _cpi(1982 + SEASON)
    seasons = []
    for h in hist["seasons"]:
        s = h["season"]
        cpi, month = _cpi(1982 + s)
        seasons.append({"season": s, "years": h["years"], "first_year": 1982 + s,
                        "counts": h["counts"], "cpi": cpi, "cpi_month": list(month),
                        "average_value": avg[s],
                        "real": VOWEL_COST * cpi / cpi0,
                        "wheel": VOWEL_COST * avg[s] / avg[SEASON]})
    return {"season": SEASON, "years": season["years"], "round": ROUND, "spaces": spaces,
            "labels": labels, "counts": season["counts"], "round1_counts": r1,
            "round1_weights": weights, "rest_counts": rest,
            "vowel_cost": VOWEL_COST, "seasons": seasons}


def load():
    return json.load(open(CACHE))


def season_title(v):
    """The title's season and years, `1 (1983-84)`, after "Season ". Here, in an
    importable module, so the counter holding it pickles."""
    s = int(round(v))
    return f"{s} ({1982 + s}-{(1983 + s) % 100:02d})"


if __name__ == "__main__":
    data = build()
    CACHE.write_text(json.dumps(data, indent=1) + "\n")
    print(f"-> {CACHE.name}: Season {data['season']} ({data['years']}) Round {data['round']}")
    print("  spaces:", [s[0] for s in data["spaces"]])
    for l, c, r in zip(data["labels"], data["counts"], data["round1_counts"]):
        print(f"  {l:>8}  all rounds {c:2d}  round 1 {r:2d}")
    print("  weights:", data["round1_weights"])
    print("  rest:   ", dict(zip(data["labels"], data["rest_counts"])))
    rows = list(csv.DictReader(open(SPACES)))
    print("  season  first year  CPI (month)        avg value   real   wheel  min value")
    for s in data["seasons"]:
        y, m = s["cpi_month"]
        low = min(int(r["base_value"]) for r in rows
                  if r["base_value"] and int(r["season"]) == s["season"])
        flag = "" if (y, m) == (s["first_year"], CPI_MONTH) else "   <-- NOT October"
        print(f"  {s['season']:6d}  {s['first_year']:10d}  {s['cpi']:7.3f} ({y}-{m:02d})"
              f"  {s['average_value']:9.2f}  {s['real']:6.1f}  {s['wheel']:6.1f}"
              f"  {low:9d}{flag}")
