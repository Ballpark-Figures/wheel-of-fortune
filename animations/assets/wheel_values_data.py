"""The wheel's default values, season by season: the data behind scene 93's histogram.

Source: math/data/shared/wheel_layouts/spaces.csv (built by math/build_wheel_layouts.py
from the Retro Media Library's wheel drawings, the user's S44 wheel and the recaps'
landing frequencies; its README lists every source and gap). For each season the count
is the number of spaces whose `base_value` -- the default value, underneath any special
wedge -- is each amount, over Rounds 1-4 together (24 spaces each). Spaces with no
value underneath (BANKRUPT, LOSE A TURN, a Free Spin or Free Play space, the $10,000
wedge's BANKRUPT) are not counted. Below $1,000 the bars are evenly spaced $50 buckets
(empty ones included); every amount of $1,000 or more is one bar.

Run it to refresh the committed cache:  python3 animations/assets/wheel_values_data.py
"""
import collections
import csv
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE.parent.parent / "math" / "data" / "shared" / "wheel_layouts" / "spaces.csv"
CACHE = HERE / "wheel_values_cache.json"

TOP_BIN = 1000          # every value at or above this is one bar
TOP_LABEL = "$1,000+"
BUCKET = 50             # every bar below TOP_BIN is $50 wide, empty ones included


def bucket_label(v):
    """The bar a value falls in: buckets start at multiples of BUCKET and are labelled by
    their lower end, so $175 counts in the $150 bar ($150 to $199)."""
    return f"${v // BUCKET * BUCKET:,}"


def build():
    rows = list(csv.DictReader(open(SRC)))
    seasons = sorted({int(r["season"]) for r in rows})
    counts = {s: collections.Counter() for s in seasons}
    for r in rows:
        if r["base_value"]:
            v = int(r["base_value"])
            counts[int(r["season"])][TOP_LABEL if v >= TOP_BIN else bucket_label(v)] += 1
    low = min(int(r["base_value"]) for r in rows if r["base_value"])
    labels = [f"${b:,}" for b in range(low // BUCKET * BUCKET, TOP_BIN, BUCKET)] + [TOP_LABEL]
    return {"source": str(SRC.relative_to(HERE.parent.parent)),
            "labels": labels,
            "seasons": [{"season": s, "years": f"{1982 + s}-{str(1983 + s)[2:]}",
                         "counts": [counts[s][l] for l in labels]} for s in seasons]}


def load():
    return json.load(open(CACHE))


def season_text(v):
    """A season number and its years, `44  (2026-27)`: the format scene 93's counter
    shows. Lives here, in an importable module, so the counter holding it pickles."""
    s = int(round(v))
    return f"{s}  ({1982 + s}-{(1983 + s) % 100:02d})"


if __name__ == "__main__":
    data = build()
    CACHE.write_text(json.dumps(data, indent=1) + "\n")
    print(f"{len(data['seasons'])} seasons, {len(data['labels'])} bars -> {CACHE.name}")
    for s in (data["seasons"][0], data["seasons"][-1]):
        print(s["season"], dict(zip(data["labels"], s["counts"])))
