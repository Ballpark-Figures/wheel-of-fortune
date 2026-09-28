#!/usr/bin/env python3
"""Extract the bonus-round letter pick from every andynwof recap, and validate it.

Andy writes the pick as a bare uppercase token -- CDMO, HCMO, DPCA -- inside the
prose. That is ambiguous on its own, because an all-caps puzzle word in the same
sentence ("GIFT OF GAB") can have the same shape. So the token is not trusted; it is
CHECKED against an invariant that needs no answer text and no board pairing:

    every letter revealed on any bonus board must come from RSTLNE plus the pick

A candidate that satisfies it is accepted. Where several candidates satisfy it, or
none does, the recap is reported and dropped rather than guessed at.

This extends the recovered Angelfire bonus data (which stops in 2016) across the
whole S12-S44 range, and overlaps it for cross-validation.

Outputs:
    math/data/shared/bonus_picks_andynwof.csv

Usage:
    python3 math/extract_bonus_picks.py
"""

import collections
import csv
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent
SRC = BASE / "data" / "local" / "andynwof" / "structure.ndjson"
ANSWERS = BASE / "data" / "shared" / "answers.csv"
OUT = BASE / "data" / "shared" / "bonus_picks_andynwof.csv"

FREE = set("RSTLNE")
VOWELS = set("AEIOU")

# A pick token: 4 letters (modern: 3 consonants + 1 vowel) or 6 (pre-freebie era).
# FIVE-letter picks are real and were being missed entirely: a WILD CARD buys an EXTRA
# consonant in the bonus round, so the pick becomes 4 consonants + 1 vowel -- `HCMAD`,
# `CDMAF`, `MDBOH`. The pattern allowed only 4 or 6, so those recaps reported no candidate
# at all even though the token sits plainly in the prose.
CAND_RE = re.compile(r"(?<![A-Z])([A-Z]{4,6})(?![A-Z])")
BOARD_CHARS = re.compile(r"[A-Z]")


def candidates(body, boards):
    """Pick tokens in the prose, with board lines removed so puzzles don't match."""
    prose = body
    for b in boards:
        for word in b.split():
            # A ONE-CHARACTER board word is catastrophic here. `" ".join("A")` is just
            # `"A"`, so `prose.replace("A", " ")` strips EVERY A in the whole recap --
            # which destroys the pick token itself. Boards carrying `A` or `I` as a word
            # are ordinary (`A __MAN D_NAM_`, `_S_NG A PR_M_ C__E`), and in those recaps
            # `PGCAM` and `MPDA` were being erased before the pattern ever ran, so the
            # recap reported no candidate at all. A one-character replacement cannot
            # usefully match a spaced-out board word anyway.
            if len(word) < 2:
                continue
            prose = prose.replace(" ".join(word), " ")
    # drop spaced-out board lines outright
    prose = "\n".join(
        ln for ln in prose.split("\n")
        if not (ln.strip() and sum(len(t) == 1 for t in ln.split()) / max(len(ln.split()), 1) >= 0.8)
    )
    out = []
    for m in CAND_RE.finditer(prose):
        tok = m.group(1)
        # One vowel at 4 and 5 letters. A 6-letter token is left at one vowel too, which
        # is what the previous version required; the handful of genuine 6-letter picks in
        # the corpus fit that, and loosening it here would let ordinary words back in.
        vows = [c for c in tok if c in VOWELS]
        if len(vows) != 1:
            continue
        if len(set(tok)) != len(tok):
            continue
        # A PICK CANNOT CONTAIN A FREE LETTER. R, S, T, L, N and E are given before the
        # contestant chooses, so picking one would waste the choice and the show does not
        # allow it. Without this the generator accepted ordinary all-caps words from the
        # prose as picks -- MATH, COLD, TOWN, TING, GLITCH -- each of which contains a
        # free letter and none of which is a pick. Those bogus candidates then failed the
        # board invariant and the recap was dropped, or competed with the real pick and
        # made it ambiguous.
        if set(tok) & FREE:
            continue
        out.append(tok)
    return out


def board_letters(boards):
    s = set()
    for b in boards:
        s |= set(BOARD_CHARS.findall(b))
    return s


def load_answers():
    """(url, round_label) -> answer, for bonus rounds we already recovered."""
    out = {}
    if not ANSWERS.exists():
        return out
    for r in csv.DictReader(ANSWERS.open(encoding="utf-8")):
        if r["round_type"] == "bonus" and not r["flag"]:
            out[(r["url"], r["round_label"])] = r["answer"]
    return out


def pick_explains_answer(pick, answer, final_board):
    """Exact test: the pick letters that occur in the answer are exactly the
    non-free letters standing revealed on the final board.

    Subset-style checks accept several candidates; this equality does not, which is
    what makes it usable to break a tie rather than merely to confirm one.
    """
    ans = set(re.sub(r"[^A-Z]", "", answer.upper()))
    revealed = set(re.findall(r"[A-Z]", final_board.upper()))
    return (set(pick) & ans) == (revealed - FREE)


def main():
    if not SRC.exists():
        sys.exit(f"missing {SRC} — run build_structure.py first")

    answers = load_answers()
    rows, stats = [], collections.Counter()
    per_season = collections.defaultdict(collections.Counter)

    for line in SRC.open(encoding="utf-8"):
        d = json.loads(line)
        bonus = [r for r in d["rounds"] if r["type"] == "bonus"]
        if not bonus:
            stats["no_bonus_round"] += 1
            continue
        r = bonus[0]
        season = d["season"]
        per_season[season]["episodes"] += 1

        boards = r["boards"]
        shown = board_letters(boards)
        if not shown:
            stats["no_board_letters"] += 1
            per_season[season]["no_boards"] += 1
            continue

        cands = candidates(r["body"], boards)
        if not cands:
            stats["no_candidate_token"] += 1
            per_season[season]["no_candidate"] += 1
            continue

        # the invariant: revealed letters must be explained by RSTLNE + the pick
        ok = [c for c in cands if shown <= (FREE | set(c))]
        uniq = sorted(set(ok))
        how = "board_invariant"
        if len(uniq) > 1:
            # Several picks satisfy the board. If we know the answer, the exact
            # equality test above usually singles one out.
            ans = answers.get((d["url"], r["label"]))
            if ans and boards:
                narrowed = sorted({c for c in uniq
                                   if pick_explains_answer(c, ans, boards[-1])})
                if len(narrowed) == 1:
                    uniq, how = narrowed, "answer_disambiguated"
        if len(uniq) != 1:
            stats["ambiguous" if uniq else "no_candidate_explains_board"] += 1
            per_season[season]["rejected"] += 1
            continue

        pick = uniq[0]
        extras = sorted(shown - FREE - set(pick))   # should be empty by construction
        rows.append({
            # EPISODE_ID and ROUND_LABEL. This file was keyed by URL alone, so a pick could
            # only ever join to an EPISODE -- and `bonus[0]` below means a second bonus round
            # in one episode was silently dropped rather than ambiguous. Both values are in
            # scope here and cost nothing.
            "episode_id": d["id"],
            "round_label": r["label"],
            "air_date": d.get("air_date") or "",
            "posted": d.get("posted") or "",
            "season": season,
            "category": r["category"] or "",
            "pick": pick,
            "pick_len": len(pick),
            "method": how,
            "board_final": boards[-1] if boards else "",
            "extra_letters": "".join(extras),
            "url": d["url"],
        })
        stats["accepted"] += 1
        per_season[season]["accepted"] += 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else
                           ["episode_id", "round_label", "air_date", "posted", "season",
                            "category", "pick", "pick_len", "method", "board_final",
                            "extra_letters", "url"])
        w.writeheader()
        w.writerows(rows)

    total = sum(stats.values())
    print(f"recaps examined     {total}")
    for k, v in stats.most_common():
        print(f"  {k:<28} {v:>6}  ({100*v//max(total,1)}%)")
    print(f"\naccepted picks      {len(rows)}")
    if rows:
        ms = collections.Counter(r["method"] for r in rows)
        print(f"  by method         {dict(ms)}")
    if rows:
        lens = collections.Counter(r["pick_len"] for r in rows)
        print(f"  pick lengths      {dict(sorted(lens.items()))}")
        yrs = collections.Counter(r["air_date"][:4] for r in rows if r["air_date"])
        print(f"  year range        {min(yrs)}-{max(yrs)}")
    print("\nby season (accepted / episodes with a bonus round):")
    for s in sorted(per_season, key=lambda x: (x is None, x)):
        c = per_season[s]
        if c["episodes"] < 5:
            continue
        print(f"  S{str(s):<4} {c['accepted']:>4} / {c['episodes']:<4}"
              f"  rejected={c['rejected']:<4} no_cand={c['no_candidate']:<4}")
    print(f"\n-> {OUT}")


if __name__ == "__main__":
    sys.exit(main())
