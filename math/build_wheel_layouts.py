#!/usr/bin/env python3
"""The wheel's DEFAULT spaces, round by round and season by season, S1 to S44.

Source: the fan-drawn wheel diagrams on Twilight Sparkle's Retro Media Library page
"History of Wheel of Fortune" (retromedialibrary.fandom.com, CC-BY-SA), downloaded by
the user 2026-10-26: 83 distinct images, one per round per era, 1983 to "2015-present".
The images live in data/local/wheel_layouts/images/ (gitignored, 109 MB).

How the values were read (2026-10-26):
  - Every diagram was transcribed TWICE by independent readers (readings/A, readings/B),
    24 spaces each, clockwise from 12 o'clock. They agreed on 1,964 of 1,992 spaces.
  - The 28 disagreements (mostly 6 vs 9 on the upside-down lower half) were settled by
    turning each space upright and reading it again: RULINGS below.
  - A token or tag covering a value's leading digit leaves it unreadable (value null).
    Those are filled from the same space in another round of the same era, matched by
    colour and neighbours (`fill_hidden`), and marked `filled_from`.

Which diagram covers which season: a file named Rn_YYYY-ZZZZ covers syndicated seasons
(YYYY - 1982) to (ZZZZ - 1983); season N runs September (1982+N) to June (1983+N).
Where two diagrams of a round overlap, the NARROWER one wins for the seasons it covers
(e.g. R3_2002-2003, the Mystery-wedge wheel, over R3_1999-2003 for S20).

Seasons no diagram covers are carried from the nearest earlier diagram of that round
and marked `carried`; see GAPS in the printout. After the last diagram ("2015-present",
read as through S38):
  - S39 on: Free Play is replaced by a yellow $850 (the History Wiki's Season 39 page).
  - Every round S39-S44 is the user's S44 wheel, as built in the scene asset
    animations/assets/wheel.py (Round 1's spaces are also in math/RULES.md, "The Round 1
    wheel, S44"). It differs from the 2015 diagrams in one more space besides the $850
    (the yellow $600 is $900). When that changed is NOT
    documented in any source; Round 1 landings show the yellow $900
    arrived in S37 (YELLOW_900_FROM).

Writes data/shared/wheel_layouts/spaces.csv, one row per (season, round, position).

Usage:
    python3 math/build_wheel_layouts.py
"""

import csv
import json
import pathlib
import re

BASE = pathlib.Path(__file__).resolve().parent
DIR = BASE / "data" / "shared" / "wheel_layouts"
READINGS = DIR / "readings"
OUT = DIR / "spaces.csv"

LAST_SEASON = 44
PRESENT_END = 38   # "2015-present": the page stops at S36; S37-S38 list no wheel change

# The 28 spaces the two readers disagreed on, read upright 2026-10-26: (diagram, index).
RULINGS = {
    ("R1_1983-1984", 8): 150, ("R1_1990-1992", 16): 900, ("R1_1995-1996", 16): 900,
    ("R1_1998-1999", 6): 550, ("R1_2012-2013", 9): 600, ("R1_2015-present", 9): 600,
    ("R1_2015-present", 10): 550, ("R2_1988-1989", 16): 900, ("R2_1990-1992", 16): 900,
    ("R2_2012-2013", 2): 900, ("R2_2012-2013", 9): 600, ("R2_2012-2013", 10): 350,
    ("R2_2014-2015", 9): 600, ("R2_2014-2015", 10): 550, ("R3_1984-1986", 15): 550,
    ("R3_1987-1988", 15): 600, ("R3_1990-1994", 16): 900, ("R3_1994-1996", 0): 200,
    ("R3_2013-2014", 10): 350, ("R3_2014-2015", 2): 900, ("R3_2014-2015", 9): 600,
    ("R3_2014-2015", 10): 550, ("R4_1988-1990", 6): 600, ("R4_2013-2014", 10): 350,
    ("R4_2014-2015", 2): 900, ("R4_2014-2015", 9): 600, ("R4_2014-2015", 10): 550,
    ("R4_2015-present", 2): 600,
}

# The user's S44 Round 1 wheel (RULES.md), rotated to start at the $2,500 like the
# diagrams; the Wild Card sits on a $500.
S44_ROUND1 = [2500, 500, 900, 700, 600, 650, 500, 700, "MDW/BANKRUPT", 600, 550, 500, 600,
              "BANKRUPT", 650, 850, 700, "LOSE A TURN", 800, 500, 650, 500, 900, "BANKRUPT"]
# Rounds 2-4 from the same scene asset (animations/assets/wheel.py, ROUNDS): the same base
# wheel, top dollar $3,500 / $3,500 / $5,000, Mystery Wedges in Round 2 (on LOSE A TURN's
# left and directly opposite it) and Express in Round 3 (the red $700 right of the yellow
# $900). Positions here count from the $2,500, one less than wheel.py's, which start at
# the BANKRUPT before it. Like the diagrams, a Mystery or Express space records the $1,000
# printed on its front.
S44_TOP_DOLLAR = {1: 2500, 2: 3500, 3: 3500, 4: 5000}
S44_WEDGES = {(2, 16): "Mystery wedge", (2, 4): "Mystery wedge", (3, 3): "Express wedge"}


def label(space):
    """A space as one value: an int, a word, or the split's thirds joined."""
    if space.get("split"):
        return "/".join(str(x).upper().replace("$", "").replace(",", "") for x in space["split"])
    v = space.get("value")
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return int(v)
    s = str(v).upper().replace("$", "").replace(",", "").strip()
    return int(s) if s.isdigit() else s


def kind(value, overlay):
    """`cash` for an ordinary dollar space (top dollar included); `mystery` / `express`
    for those wedges, whose printed $ value is their front; else `special`. A token
    lying on a cash space (Free Spin, Wild Card, a tag) leaves it `cash`."""
    o = str(overlay or "").upper()
    # Not a bare "?": readers wrote "$?00" for a digit a token hides.
    if "MYSTERY" in o or "MEDALLION" in o:
        return "mystery"
    if "EXPRESS" in o:
        return "express"
    return "cash" if isinstance(value, int) else "special"


def load():
    """{diagram: [24 spaces]} with both readings merged and the rulings applied."""
    out = {}
    for pa in sorted((READINGS / "A").glob("*.json")):
        name = pa.stem
        A = json.load(open(pa))["spaces"]
        B = json.load(open(READINGS / "B" / pa.name))["spaces"]
        assert len(A) == len(B) == 24, name
        spaces = []
        for i, (a, b) in enumerate(zip(A, B)):
            va, vb = label(a), label(b)
            if (name, i) in RULINGS:
                v, how = RULINGS[(name, i)], "ruled"
            elif va == vb:
                v, how = va, "agreed"
            elif va is None or vb is None:   # one reader wrote a word the other left blank
                v, how = va if va is not None else vb, "one_reader"
            else:
                raise SystemExit(f"unruled disagreement: {name} #{i}: {va} vs {vb}")
            overlay = a.get("overlay") or b.get("overlay")
            spaces.append({"value": v, "color": (a.get("color") or "").lower(),
                           "overlay": overlay, "how": how})
        out[name] = spaces
    return out


def parse(name):
    """R3-4_1983-1984 -> ([3, 4], 1, 1); Rn_YYYY-present -> (.., .., PRESENT_END)."""
    m = re.match(r"R([\d-]+)_(\d{4})-(\d{4}|present)$", name)
    rounds = [int(x) for x in m.group(1).split("-")]
    first = int(m.group(2)) - 1982
    last = PRESENT_END if m.group(3) == "present" else int(m.group(3)) - 1983
    return rounds, first, max(first, last)


def fill_hidden(diagrams):
    """Fill a value a token hides from the same space in another diagram of the same era.

    The diagrams of one era share a wheel; their 12 o'clock spaces can differ, so each
    candidate is aligned by the rotation that best matches the two wheels' colours and
    values, and only a candidate whose neighbours agree on both sides is used.
    """
    def key(s):
        return (s["color"], s["value"])

    names = list(diagrams)
    for name in names:
        _, f, l = parse(name)
        for i, s in enumerate(diagrams[name]):
            if s["value"] is not None:
                continue
            # candidates: same era first, then the nearest eras
            cands = sorted((n for n in names if n != name),
                           key=lambda n: (abs(parse(n)[1] - f) + abs(parse(n)[2] - l), n))
            for other in cands:
                o = diagrams[other]
                shift = max(range(24), key=lambda k: sum(key(diagrams[name][j]) == key(o[(j + k) % 24])
                                                         for j in range(24)))
                c = o[(i + shift) % 24]
                left_ok = key(diagrams[name][i - 1]) == key(o[(i - 1 + shift) % 24])
                right_ok = key(diagrams[name][(i + 1) % 24]) == key(o[(i + 1 + shift) % 24])
                if c["value"] is not None and c["color"] == s["color"] and (left_ok or right_ok):
                    s["value"], s["how"] = c["value"], f"filled_from {other}"
                    break
            # The Wild Card covers the same green space in every round of an era, so no
            # other diagram shows it. Published: it moved to the green $500 in S30
            # (RULES.md, "The Round 1 wheel, S44"), as the user's S44 wheel also shows.
            if s["value"] is None and f >= 30 and "WILD" in str(s["overlay"]).upper():
                s["value"], s["how"] = 500, "filled_by_rule wild_card_on_green_500_from_S30"


def is_wedge(s):
    """A wedge laid over an ordinary space: Mystery, Express, Jackpot, Big Money, or the
    Million-Dollar Wedge. (The $10,000 wedge sat on a BANKRUPT, so nothing cash is under
    it; a Free Spin or Free Play SPACE is a space of its own.)"""
    v = s["value"]
    return (kind(v, s["overlay"]) in ("mystery", "express")
            or v in ("JACKPOT", "BIG MONEY") or "ONE MILLION" in str(v))


def fill_base(diagrams):
    """Each space's `base`: the default value underneath it. A cash space's own value; a
    wedge's is the same space in another diagram where nothing covers it, aligned as in
    `fill_hidden` and matched on a neighbour; anything else has none."""
    def plain(s):
        return isinstance(s["value"], int) and not is_wedge(s)

    names = list(diagrams)
    for name in names:
        _, f, l = parse(name)
        d = diagrams[name]
        for i, s in enumerate(d):
            s["base"], s["base_how"] = (s["value"], "") if plain(s) else (None, "")
            if not is_wedge(s):
                continue
            cands = sorted((n for n in names if n != name),
                           key=lambda n: (abs(parse(n)[1] - f) + abs(parse(n)[2] - l), n))
            for other in cands:
                o = diagrams[other]
                shift = max(range(24), key=lambda k: sum(d[j]["value"] == o[(j + k) % 24]["value"]
                                                         for j in range(24) if j != i))
                c = o[(i + shift) % 24]
                left_ok = d[i - 1]["value"] == o[(i - 1 + shift) % 24]["value"]
                right_ok = d[(i + 1) % 24]["value"] == o[(i + 1 + shift) % 24]["value"]
                if plain(c) and (left_ok or right_ok):
                    s["base"], s["base_how"] = c["value"], f"under the wedge: {other}"
                    break


def by_season(diagrams):
    """{(season, round): (diagram, how)}: the narrowest diagram covering each."""
    cover = {}
    for name in diagrams:
        rounds, f, l = parse(name)
        for r in rounds:
            for season in range(f, l + 1):
                cur = cover.get((season, r))
                if cur is None or (l - f) < (parse(cur)[2] - parse(cur)[1]):
                    cover[(season, r)] = name
    return cover


# Decided from LANDING FREQUENCIES (the recaps' stated cash landings, per value relative
# to the single $800 or $550; investigated 2026-10-26), where no drawing covers a season:
#  - S20, Rounds 1-2: the S21-era drawings fit S20's landings clearly better than the S17
#    drawing carried forward (one $800, two $900s). S18-S19 fit NEITHER: the $1,000 is
#    never landed on from S18 and one $900 is gone, but what replaced them cannot be told
#    from frequencies, so S18-S19 stay carried from S17 and are known to be imperfect.
#  - S37-S38: the yellow $600 is already $900 (one $900 landed on as often as the $800
#    through S36, twice as often from S37, in Rounds 1, 3 and 4).
LANDINGS_COVER = {(20, 1): "R1_2003-2006", (20, 2): "R2_2003-2005"}
YELLOW_900_FROM = 37


def main():
    diagrams = load()
    fill_hidden(diagrams)
    fill_base(diagrams)
    cover = by_season(diagrams)
    cover.update(LANDINGS_COVER)
    rounds = sorted({r for (_, r) in cover})
    rows, gaps = [], []
    for r in rounds:
        last = None
        for season in range(1, LAST_SEASON + 1):
            name, how = cover.get((season, r)), "diagram"
            if (season, r) in LANDINGS_COVER:
                how = "landings_fit"
            # S2-S5 have no Round 4 diagram; the 1983 file is "Round 3-4", i.e. the later
            # rounds shared Round 3's wheel, so a season's own Round 3 wheel is used.
            if name is None and r == 4 and (season, 3) in cover:
                name, how = cover[(season, 3)], "round3_wheel"
                gaps.append((season, r, f"round 3's wheel, {name}"))
            if name is None:
                if last is None:
                    gaps.append((season, r, "no earlier diagram"))
                    continue
                name, how = last, "carried"
                if season <= PRESENT_END:
                    gaps.append((season, r, f"carried from {last}"))
            last = name
            for i, s in enumerate(diagrams[name]):
                value, step = s["value"], how
                base, base_how = s["base"], s["base_how"]
                if YELLOW_900_FROM <= season <= PRESENT_END and s["color"] == "yellow" and value == 600:
                    value, base, step = 900, 900, "landings_S37_yellow_900"
                if season > PRESENT_END:
                    value, step = S44_ROUND1[i], "user_S44_wheel"
                    base, base_how = (value, "") if isinstance(value, int) else (None, "")
                    if i == 0:
                        value = base = S44_TOP_DOLLAR[r]
                    if (r, i) in S44_WEDGES:
                        value, s = 1000, dict(s, overlay=S44_WEDGES[(r, i)])
                        base_how = "under the wedge: the S44 wheel"
                    if value == "MDW/BANKRUPT":   # wheel.py UNDER_MDW: a pink $500
                        base, base_how = 500, "under the wedge: the S44 wheel"
                if value == "MDW/BANKRUPT":
                    value = "BANKRUPT/ONE MILLION/BANKRUPT"
                overlay = s["overlay"] or ""
                # The Surprise wedge is a tag over a cash space, which some diagrams draw
                # as the space itself. The Retro Media Library page: from S10 "the first
                # $200 space has a Surprise tag", from S14 it is "on the $400 space";
                # its S14 text layout lists the $400 where the diagram draws SURPRISE.
                if value == "SURPRISE":
                    value, overlay = (200 if season <= 13 else 400), "Surprise tag"
                    base = value
                rows.append({"season": season, "round": r, "position": i, "value": value,
                             "kind": kind(value, overlay), "base_value": base,
                             "base_source": base_how,
                             "color": s["color"], "overlay": overlay,
                             "diagram": name, "coverage": step, "reading": s["how"]})
    DIR.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    hidden = sum(1 for d in diagrams.values() for s in d if s["value"] is None)
    filled = sum(1 for d in diagrams.values() for s in d if s["how"].startswith("filled_from"))
    print(f"{len(diagrams)} diagrams; {filled} hidden values filled, {hidden} still hidden")
    print(f"wrote {len(rows)} rows to {OUT.relative_to(BASE.parent)}")
    print("GAPS (season, round, how):")
    for g in gaps:
        print("  ", g)


if __name__ == "__main__":
    main()
