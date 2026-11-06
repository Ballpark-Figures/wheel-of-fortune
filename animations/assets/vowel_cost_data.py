"""Scene 07's numbers: the 1983 Round 1 wheel, Season 1's histogram, and the vowel's cost.

  the wheel      -- math/data/shared/wheel_layouts/spaces.csv, Season 1 Round 1: each
                    space's (value, kind, colour), in position order
  the histogram  -- assets/wheel_values_cache.json (assets/wheel_values_data.py), Season 1:
                    each bar's count over Rounds 1-4, and the same over Round 1 alone (the
                    part the pie's wedges become), by the same bucketing
  VOWEL_COST     -- $250, the script's "At the time, a vowel cost $250" (also
                    math/express_decision.py's VOWEL_COST)

Run it to refresh the committed cache:  python3 animations/assets/vowel_cost_data.py
"""
import csv
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wheel_values_data as wv

SPACES = HERE.parent.parent / "math" / "data" / "shared" / "wheel_layouts" / "spaces.csv"
CACHE = HERE / "vowel_cost_cache.json"
SEASON, ROUND = 1, 1
VOWEL_COST = 250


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
    return {"season": SEASON, "years": season["years"], "round": ROUND, "spaces": spaces,
            "labels": labels, "counts": season["counts"], "round1_counts": r1,
            "vowel_cost": VOWEL_COST}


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
