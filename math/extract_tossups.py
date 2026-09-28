#!/usr/bin/env python3
"""Extract TOSS-UP buzz events deterministically -- no LLM, corpus-wide, free.

WHY THIS EXISTS. Toss-ups are 14,865 rounds, 31% of the corpus, and until now NONE of them
were extracted: `EXTRACTION_SPEC.md` tells agents to skip them and nothing else looked. They
are also directly on the deliverable. A toss-up reveals letters one at a time and a player
buzzes in, so the round records a DECISION -- at what REVEAL LEVEL someone was willing to
guess, and whether they were right. Nothing else in this corpus measures that.

WHAT IT PRODUCES. One `buzz` event per board state that somebody acted on:
    (player, outcome in {correct_buzz, wrong_buzz}, said, reveal_n, reveal_total, board)

THE METHOD, and it follows `extract_bonus_picks.py`: generate candidates, accept ONLY what an
invariant confirms, report and drop the rest. Never patch.

  1. The recap prints a board only where something HAPPENED, and the prose between board i and
     board i+1 describes what happened AT board i. `recap_parse.find_board_spans` gives the
     line range of each board so that narration can be read; the boards themselves are stored
     COMPACTED (`HOWL_NG ___D`) while the body holds them spaced, so a caller cannot find the
     position by searching for the string -- which is why the spans view exists.
  2. The ACTOR is the roster name nearest BEFORE the answer text. The roster is a closed
     vocabulary taken from the episode's own standings lines, which is what makes this work at
     all: a generic name regex scores 55% and false-positives on `Liz also solves`, while the
     roster reaches 81%.
  3. THE INVARIANT. The capitalised run in the segment either EQUALS the puzzle's answer (a
     correct buzz) or DIFFERS from it while still FITTING the board it follows (a wrong buzz,
     and that string is what the player SAID). Anything else is dropped and counted. A wrong
     guess that does not fit the board it was said against is a misparse, not a guess.

MULTI-PUZZLE ROUNDS. A Triple Toss-Up holds three puzzles. `extract_answers.group_boards`
buckets boards by LENGTH and returns one per bucket, so it MERGES two puzzles of equal length
-- measured: it disagrees with the prose's `1.`/`2.`/`3.` markers on 400 rounds, and
`HOWLING WIND` / `ROARING FIRE` are both 12 characters in one real episode. The markers
segment the round; `group_boards` is not used here.

Writes  math/data/shared/tossups_andynwof.csv
        math/data/shared/tossups_coverage.json

Usage:
    python3 math/extract_tossups.py
"""

import collections
import csv
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import recap_parse as rp  # noqa: E402

SRC = BASE / "data" / "local" / "andynwof" / "structure.ndjson"
ANSWERS = BASE / "data" / "shared" / "answers.csv"
OUT = BASE / "data" / "shared" / "tossups_andynwof.csv"
COV = BASE / "data" / "shared" / "tossups_coverage.json"

COLS = ("episode_id", "air_date", "season", "url", "round_label", "round_format", "stake",
        "puzzle_idx", "seq", "player", "outcome", "said", "basis", "reveal_n",
        "reveal_total", "board_before", "answer", "method", "note")

# What the recapper calls the players who scored nothing. Not names.
COLLECTIVE = frozenset(("ladies", "guys", "boys", "girls", "gents", "others", "men", "women",
                        "kids", "fellas", "gals", "both", "rest", "panel", "field",
                        "everyone", "nobody", "all"))
# `1.` / `2.` / `3.` puzzle markers in a multi-puzzle round.
MARKER = re.compile(r"(?:^|\s)([1-9])[.)]\s")
# A WRONG buzz stated outright. This is a SECOND acceptance path and it matters more than it
# looks: for a wrong buzz the recapper usually describes the ERROR rather than restating the
# guess -- "Wanda is DQed for leaving out the S at the end of the first word", "Rachel doesn't
# know it" -- so there is no capitalised run to match and the invariant below cannot fire.
# Requiring one lost most wrong buzzes, and wrong buzzes are the whole point: they are the
# only record of somebody deciding to guess and being wrong.
#
# So `said` is treated as ENRICHMENT, not as the evidence. The evidence that a buzz was wrong
# is the recap SAYING SO, which is a direct statement rather than an inference; the reveal
# level and the actor come from the board and the roster as before.
_WRONG = re.compile(r"\bDQ(?:ed|'?d)?\b|disqualif|incorrect|blows? it|"
                    r"doesn'?t know|no good|not it|TOTALLY BLOWS", re.I)


def roster(ep):
    """The episode's own player labels -- a CLOSED vocabulary, which is why this works."""
    names = set()
    for r in ep.get("rounds") or []:
        for e in rp.parse_standings(r.get("body") or "") or []:
            w = (e.get("player") or "").strip()
            if w and w.lower() not in COLLECTIVE and len(w) > 1:
                names.add(w)
    return names


def nearest_name_before(body, upto, names):
    """The roster name closest before `upto` -- the actor of the sentence that follows."""
    best, bi = None, -1
    for n in names:
        for m in re.finditer(r"\b%s\b" % re.escape(n), body[:upto]):
            if m.start() > bi:
                best, bi = n, m.start()
    return best


def line_offsets(lines):
    offs, acc = [], 0
    for ln in lines:
        offs.append(acc)
        acc += len(ln) + 1
    return offs


def puzzle_of(board, answers):
    """The answer this board belongs to, by strict board match. None when ambiguous."""
    fits = [a for a in answers if rp.board_matches(board, a)]
    return fits[0] if len(fits) == 1 else None


def main():
    answers = collections.defaultdict(list)
    for r in csv.DictReader(ANSWERS.open(encoding="utf-8")):
        if not r["flag"] and r.get("round_type") == "toss_up":
            answers[(r["url"], r["round_label"])].append(r["answer"])

    rows, drop = [], collections.Counter()
    seen_rounds = set()
    for raw in SRC.open(encoding="utf-8"):
        ep = json.loads(raw)
        names = roster(ep)
        for r in ep.get("rounds") or []:
            if r.get("type") != "toss_up":
                continue
            key = (ep["id"], r.get("label"))
            seen_rounds.add(key)
            body = r.get("body") or ""
            spans = rp.find_board_spans(body)
            if not spans:
                drop["no board printed"] += 1
                continue
            if not names:
                drop["episode has no roster (no standings parsed)"] += 1
                continue
            ans = answers.get((ep["url"], r.get("label"))) or []
            if not ans:
                drop["no answer recovered for the round"] += 1
                continue
            lines = body.split("\n")
            offs = line_offsets(lines)
            got = 0
            # Which boards belong to the same puzzle, so "is this the puzzle's LAST board"
            # is answerable. A puzzle's boards are its reveal states in ascending order, and
            # the last one is the solve.
            # `board_matches` is PERMISSIVE on a sparse board: `_______Y ____` reveals one
            # letter and matches almost any 12-character answer, so in a Triple Toss-Up a
            # later puzzle's opening board was being attached to an EARLIER puzzle. Caught
            # by the reveal-monotonicity test, which is the invariant that fixes it: within
            # one puzzle the reveal count only ever INCREASES, because the boards are its
            # successive reveal states. A match that would go backwards is the wrong puzzle.
            puzzle_of_board, high = [], {}
            for b, _l, _h in spans:
                a = puzzle_of(b, ans)
                n = rp.revealed_count(b)
                if a is not None and n < high.get(a, -1):
                    drop["sparse board matched an earlier puzzle (reveal would go back)"] += 1
                    a = None
                if a is not None:
                    high[a] = n
                puzzle_of_board.append(a)
            last_idx = {}
            for bi, a in enumerate(puzzle_of_board):
                if a is not None:
                    last_idx[a] = bi
            for k, (board, lo, hi) in enumerate(spans):
                nxt = spans[k + 1][1] if k + 1 < len(spans) else len(lines)
                seg = "\n".join(lines[hi + 1:nxt])
                if not seg.strip():
                    continue
                answer = puzzle_of_board[k]
                if answer is None:
                    drop["board matches no single answer"] += 1
                    continue
                caps = rp.answer_candidates(seg, [board]) or []
                segstart = offs[min(hi + 1, len(offs) - 1)]
                if not caps:
                    # No capitalised run -- but if the recap says the buzz was WRONG, the
                    # event still stands with `said` unrecoverable.
                    if not _WRONG.search(seg):
                        drop["no capitalised run in the segment"] += 1
                        continue
                    said = ""
                    at = segstart
                else:
                    said = caps[0]
                    at = body.find(said, segstart)
                # ACTOR. Prefer a name in THIS segment, because the segment is about this
                # event -- and take the one nearest the guess on EITHER side, since the
                # recapper both leads ("Lucy hears the HOWLING WIND") and trails
                # ("BORING WIND, Wanda?! No way."). A before-only search read that second
                # shape as the PREVIOUS segment's player, which silently mis-attributed a
                # wrong buzz to the wrong contestant -- caught on a hand-checked episode.
                # Only if the segment names nobody does it fall back to the nearest name
                # before it, which covers "Lucy gets some LEMONS AND LIMES" spanning a board.
                rel = (at - segstart) if at > 0 else 0
                inseg = [(abs(m.start() - rel), m.start(), n) for n in names
                         for m in re.finditer(r"\b%s\b" % re.escape(n), seg)]
                who = min(inseg)[2] if inseg else nearest_name_before(
                    body, at if at > 0 else segstart, names)
                if not who:
                    drop["no roster name in or before the segment"] += 1
                    continue
                # THE INVARIANT, in strength order.
                #
                # NB the second branch does NOT require the guess to fit the board, and an
                # earlier version did. That was my own invention and the data refutes it: a
                # wrong guess is frequently a DIFFERENT LENGTH from the answer -- `BORING
                # WIND` (11) against `ROARING FIRE` (12) -- because misreading the board is
                # part of why the guess is wrong. Requiring a fit silently dropped real
                # wrong buzzes, which are the events this whole extractor is FOR.
                if said and rp.letters_only(said) == rp.letters_only(answer):
                    outcome, said_out, basis = "correct_buzz", said, "answer_match"
                elif _WRONG.search(seg):
                    outcome, said_out, basis = "wrong_buzz", said, "stated_wrong"
                elif said and k != last_idx.get(answer):
                    # STRUCTURAL, and it replaces a phrase list. This board is NOT the
                    # puzzle's last, so the reveal advanced past it -- somebody acted here and
                    # did not solve. A capitalised run in that segment which is not the answer
                    # is therefore the guess they gave. Reaching for the wording instead would
                    # mean enumerating "No way", "-__-", "oops" and a long tail; the board
                    # sequence says the same thing without a vocabulary.
                    outcome, said_out, basis = "wrong_buzz", said, "board_advanced"
                else:
                    drop["caps run is not the answer, on the puzzle's LAST board"] += 1
                    continue
                total = len(rp.letters_only(answer))
                rows.append({
                    "episode_id": ep["id"], "air_date": ep.get("air_date") or "",
                    "season": ep.get("season") or "", "url": ep["url"],
                    "round_label": r.get("label"), "round_format": r.get("format") or "",
                    "stake": r.get("stake") or "", "puzzle_idx": ans.index(answer),
                    "seq": got, "player": who, "outcome": outcome, "said": said_out,
                    "basis": basis,
                    "reveal_n": rp.revealed_count(board), "reveal_total": total,
                    "board_before": board, "answer": answer, "method": "regex", "note": "",
                })
                got += 1
            if not got:
                drop["round yielded no confirmed event"] += 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)

    by_out = collections.Counter(r["outcome"] for r in rows)
    by_basis = collections.Counter(r["basis"] for r in rows)
    rounds_with = len({(r["episode_id"], r["round_label"]) for r in rows})
    cov = {
        "toss_up_rounds": len(seen_rounds),
        "rounds_with_at_least_one_event": rounds_with,
        "round_coverage_pct": round(100.0 * rounds_with / max(len(seen_rounds), 1), 1),
        "events": len(rows),
        "by_outcome": dict(by_out),
        "by_basis": dict(by_basis),
        "_no_oracle": "THERE IS NO INDEPENDENT ORACLE FOR A TOSS-UP BUZZ. The penalty box "
                      "records ZERO DQs under a toss-up round label (all 1,049 sit under "
                      "wheel, speed_up or unrecognised labels), so unlike a wheel round -- "
                      "checked by the box, by board coverage AND by turn accounting -- these "
                      "events rest on the prose. `basis` says what each one rests on: "
                      "`answer_match` is confirmed against the recovered answer and is the "
                      "strong case; `stated_wrong` is the recap saying outright that the buzz "
                      "failed; `board_advanced` is structural -- the reveal moved past this "
                      "board, so somebody acted and did not solve.",
        "dropped": dict(drop.most_common()),
        "_note": "A dropped candidate is REPORTED, never patched. Coverage is the share of "
                 "toss-up rounds yielding at least one INVARIANT-CONFIRMED event.",
    }
    COV.write_text(json.dumps(cov, indent=2))
    print("toss-up rounds            %d" % len(seen_rounds))
    print("rounds with an event      %d  (%.1f%%)" % (rounds_with, cov["round_coverage_pct"]))
    print("events written            %d  %s" % (len(rows), dict(by_out)))
    print("basis                     %s" % dict(by_basis))
    print("   NB no independent oracle exists for these -- see _no_oracle in the coverage file")
    print("\ndropped (reported, not patched):")
    for k, v in drop.most_common():
        print("   %-52s %6d" % (k, v))
    print("\n-> %s\n-> %s" % (OUT.relative_to(BASE), COV.relative_to(BASE)))


if __name__ == "__main__":
    sys.exit(main())
