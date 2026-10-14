#!/usr/bin/env python3
"""Phase 2: deterministic structural parse of the andynwof corpus.

Reads the raw pages pulled by fetch_recaps.py, classifies each post, and for every
syndicated episode recap emits the round scaffolding — labels, round types,
categories, board states, and the penalty-box ledger.

No interpretation of letter calls happens here; that is Phase 3 and needs an LLM.
What this produces is the frame Phase 3 fills in, plus an honest coverage report
saying how much of the corpus is cleanly structured in the first place.

Outputs:
    math/data/local/andynwof/structure.ndjson   one record per recap (regenerable)
    math/data/shared/andynwof_coverage.json     the coverage report (committed)

Usage:
    python3 math/build_structure.py
"""

import argparse
import collections
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import recap_parse as rp  # noqa: E402

BASE = pathlib.Path(__file__).resolve().parent
PAGES = BASE / "data" / "local" / "andynwof" / "pages"
OUT_NDJSON = BASE / "data" / "local" / "andynwof" / "structure.ndjson"
OUT_REPORT = BASE / "data" / "shared" / "andynwof_coverage.json"

SEASON_RE = re.compile(r"^Season (\d+)$")
DAYTIME_SEASON_RE = re.compile(r"^Season #(\d+)$")


def classify(post):
    """Which corpus does this post belong to? Categories first, title as backup."""
    cats = set(post.get("categories") or {})
    title = post.get("title", "")

    for c in cats:
        if c.startswith("Celebrity WoF"):
            # `Celebrity WoF Season 6` -> 6, the PRIMETIME show's own season numbering,
            # which shares nothing with the syndicated seasons.
            m = re.search(r"Season (\d+)", c)
            return "celebrity", int(m.group(1)) if m else None
        if c.startswith("UK WoF") or c.startswith("UK Wheel"):
            return "uk", None
        if c.startswith("Aussie"):
            return "aussie", None
        if c == "Wheel 2000":
            return "wheel2000", None
        if c == "Daytime":
            return "daytime", None
        m = DAYTIME_SEASON_RE.match(c)
        if m:
            return "daytime", int(m.group(1))

    season = None
    for c in cats:
        m = SEASON_RE.match(c)
        if m:
            season = int(m.group(1))
            break

    if not re.search(r"\bRecap\b", title):
        return "non_recap", season
    return "syndicated", season


def structure(post):
    text = rp.plain_text(post["content"])
    grids = rp.tables(post["content"])

    penalty = None
    for g in grids:
        penalty = rp.parse_penalty_box(g)
        if penalty:
            break
    penalty_source = "table" if penalty else None

    rounds = []
    for r in rp.split_rounds(text):
        # Boards are read from the body with any trailing HOME-VIEWER puzzle removed.
        # Those are printed after the round's standings and played by nobody on stage, so
        # their board is not this round's -- and attaching it is worse than having none,
        # since a gridless round then looks grid-verified. The full body is kept as-is on
        # the record, for fidelity and because an agent should see the context.
        boards = rp.find_board_blocks(rp.strip_trailing_filler(r["body"]))
        rounds.append({
            "label": r["label"],
            "type": r["type"],
            # FORMAT, orthogonal to type: Crossword / Jackpot / Mystery / Prize Puzzle /
            # Express rounds are all `type: wheel`, so without this the format survives
            # only inside the label and category strings and every consumer re-detects it
            # by regex. Three such copies existed and disagreed by 17 rounds. Persisted as
            # a pipe-joined SET because the recapper combines formats (`Mystery/Crossword`).
            "format": rp.round_format(r["label"], r["category"]),
            # Deterministic from the label, and it is where 89% of toss-up money lives
            # (`$1K Toss-Up` -> 1000). None when the label names no figure.
            "stake": rp.round_stake(r["label"]),
            "category": r["category"],
            "boards": boards,
            "body": r["body"],
            # Header-shaped lines the slicer could not split on, i.e. the places it
            # ADMITS this body may hold more than one round. Carried all the way to the
            # extractor and the validator so an absorbed round can never be lost in
            # silence -- `recap_parse.suspect_headers`.
            "suspect_headers": r.get("suspect_headers") or [],
        })
    rp.retype_speed_up(rounds)
    # AFTER the retype, so a round retyped to speed_up is still examined for the wheel
    # phase that ran before its handoff.
    rp.mark_mixed_phases(rounds)
    # A recap can label two rounds identically (5 episodes do). Everything downstream
    # keys on (url, label), so the second round silently inherits the first's answer
    # -- an agent caught exactly that, with GOOD MORNING AMERICA attached to a
    # FILL IN THE BLANK puzzle. Disambiguate the repeats.
    seen = {}
    for r in rounds:
        lab = r["label"]
        if lab in seen:
            seen[lab] += 1
            r["label"] = "%s #%d" % (lab, seen[lab])
        else:
            seen[lab] = 1
    # THE INLINE LEDGER, where no table exists. Here rather than in main() because it is
    # parsed PER ROUND and so needs `rounds`, which exist by now.
    #
    # This is the largest single gain in independent checking available to the project.
    # MEASURED over 6,394 episodes: 1,982 (31.0%) have a parsed table and 4,357 (68.1%)
    # print an inline ledger that nothing read, leaving only 55 (0.9%) with no miss ledger
    # at all. The "~70% of rounds have no independent miss check" figure, repeated in these
    # docs for weeks as a property of the SOURCE, was a property of this parser.
    if penalty is None:
        penalty = rp.parse_inline_penalty_box(rounds)
        penalty_source = "inline" if penalty else None
    return rounds, penalty, penalty_source, text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    # CELEBRITY WHEEL OF FORTUNE is the primetime charity show: its own wheel, its own
    # seasons, its own bonus round. It is built as a SEPARATE corpus into its own files, so
    # nothing about the syndicated structure, task hashes or reports can change by accident.
    ap.add_argument("--corpus", choices=("syndicated", "celebrity"), default="syndicated")
    args = ap.parse_args()
    global OUT_NDJSON, OUT_REPORT
    if args.corpus == "celebrity":
        OUT_NDJSON = OUT_NDJSON.with_name("structure_celebrity.ndjson")
        OUT_REPORT = OUT_REPORT.with_name("andynwof_celebrity_coverage.json")

    if not PAGES.exists():
        sys.exit(f"no corpus at {PAGES} — run fetch_recaps.py first")

    OUT_REPORT.parent.mkdir(parents=True, exist_ok=True)

    seen = set()
    kinds = collections.Counter()
    per_season = collections.defaultdict(lambda: collections.Counter())
    round_types = collections.Counter()
    n_recaps = n_with_penalty = n_with_rounds = 0
    n_penalty_by_source = collections.Counter()
    boards_total = rounds_total = 0

    with OUT_NDJSON.open("w", encoding="utf-8") as fh:
        for page in sorted(PAGES.glob("page_*.json")):
            for post in json.loads(page.read_text(encoding="utf-8")).get("posts", []):
                pid = post["ID"]
                if pid in seen:          # pages can overlap on a resumed run
                    continue
                seen.add(pid)

                kind, season = classify(post)
                kinds[kind] += 1
                if kind != args.corpus:
                    continue
                # A celebrity post is categorised by season, not by being a recap, so the
                # schedules, stats and commentary posts are dropped here by title.
                if kind == "celebrity" and not re.search(r"\bRecap\b", post.get("title", "")):
                    continue

                n_recaps += 1
                rounds, penalty, penalty_source, text = structure(post)
                bucket = per_season[season]
                bucket["recaps"] += 1
                if penalty:
                    n_with_penalty += 1
                    bucket["with_penalty_box"] += 1
                    n_penalty_by_source[penalty_source] += 1
                if rounds:
                    n_with_rounds += 1
                    bucket["with_rounds"] += 1
                rounds_total += len(rounds)
                for r in rounds:
                    round_types[r["type"]] += 1
                    boards_total += len(r["boards"])
                    if r["boards"]:
                        bucket["rounds_with_boards"] += 1

                fh.write(json.dumps({
                    "id": pid,
                    "posted": post["date"][:10],
                    "air_date": rp.episode_date(post["title"]),
                    "season": season,
                    "title": post["title"],
                    "url": post["URL"],
                    "rounds": rounds,
                    "penalty_box": penalty,
                    # WHICH parser produced it, because the two are not equally strong: a
                    # table is tabulated per round by the recapper, an inline line is prose.
                    # Anything weighing the oracle should be able to tell them apart.
                    "penalty_box_source": penalty_source,
                    # THE WHOLE RECAP, as one string. Kept because the slicer must stop
                    # being the thing that decides which rounds exist: a reader handed
                    # only the slices can never notice a round the slicer absorbed, which
                    # is how 400 header lines across 357 episodes went missing. It is
                    # already computed above, and the per-round bodies sum to 22.1 MB
                    # against the full text's 22.6 MB -- so an extractor given the whole
                    # episode INSTEAD of the slices costs essentially nothing, and the
                    # duplication here is a few MB in a gitignored local file.
                    "text": text,
                }, ensure_ascii=False) + "\n")

                if args.limit and n_recaps >= args.limit:
                    break
            if args.limit and n_recaps >= args.limit:
                break

    report = {
        "posts_total": len(seen),
        "post_kinds": dict(kinds.most_common()),
        "syndicated_recaps": n_recaps,
        "recaps_with_rounds": n_with_rounds,
        "recaps_with_penalty_box": n_with_penalty,
        "rounds_total": rounds_total,
        "rounds_by_type": dict(round_types.most_common()),
        "board_states_total": boards_total,
        "by_season": {
            str(s): dict(c) for s, c in sorted(
                per_season.items(), key=lambda kv: (kv[0] is None, kv[0])
            )
        },
    }
    OUT_REPORT.write_text(json.dumps(report, indent=2))

    print(f"posts scanned        {len(seen)}")
    for k, v in kinds.most_common():
        print(f"  {k:<14} {v}")
    print(f"\nsyndicated recaps    {n_recaps}")
    print(f"  with rounds        {n_with_rounds} ({100*n_with_rounds//max(n_recaps,1)}%)")
    print(f"  with penalty box   {n_with_penalty} ({100*n_with_penalty//max(n_recaps,1)}%)")
    for _src in ("table", "inline"):
        _n = n_penalty_by_source[_src]
        print(f"    from the {_src:<7} {_n} ({100*_n//max(n_recaps,1)}%)")
    print(f"rounds               {rounds_total}  (avg {rounds_total/max(n_recaps,1):.1f}/recap)")
    for k, v in round_types.most_common():
        print(f"  {k:<14} {v}")
    print(f"board states         {boards_total}")
    print(f"\n-> {OUT_NDJSON}\n-> {OUT_REPORT}")


if __name__ == "__main__":
    sys.exit(main())
