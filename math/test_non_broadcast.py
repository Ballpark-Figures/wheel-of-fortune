#!/usr/bin/env python3
"""The non-broadcast list must stay equal to what the corpus actually contains.

The source hosts records that are about the SITE rather than the show -- test recaps, fan
games, a worked example -- and they PASS EVERY MONEY GATE, because they were invented to be
internally consistent. So the list in `load.py` is load-bearing, and a hardcoded list that
drifts from the data is worse than no list: it reads as authoritative.

The discriminator is `air_date` AND `season` both null. This test asserts the list equals
that set exactly, in BOTH directions, so adding episodes to the corpus cannot silently
leave a fabricated one in the dataset.

    python3 math/test_non_broadcast.py
"""
import json
import pathlib
import sys

import load

STRUCT = pathlib.Path(__file__).resolve().parent / "data/local/andynwof/structure.ndjson"
OK = []


def ok(what):
    OK.append(what)
    print("  PASS  %s" % what)


def main():
    if not STRUCT.exists():
        sys.exit("SKIP: %s is not on this machine" % STRUCT)

    both_null, rounds, by_id = set(), 0, {}
    for line in STRUCT.open(encoding="utf-8", errors="replace"):
        d = json.loads(line)
        by_id[d["id"]] = d
        if not (d.get("air_date") or "").strip() and not d.get("season"):
            both_null.add(d["id"])
            rounds += len(d["rounds"])

    listed = load.NON_BROADCAST | load.FAN_GAMES | load.UNAIRED

    missing = both_null - listed
    assert not missing, (
        "%d both-null episode(s) are NOT in load.py's list, so a fabricated episode is "
        "in the dataset: %s" % (len(missing), sorted(missing)))
    ok("every both-null episode is listed (%d)" % len(both_null))

    # Listed DELIBERATELY although they carry a season, each on its own text's word (see
    # load.py): another show's recap, and five tapings that never aired. Anything else
    # listed with a season is still a real episode being dropped.
    KNOWN_WITH_SEASON = {152186, 71507, 71556, 71573, 71619, 71654}
    extra = listed - both_null - KNOWN_WITH_SEASON
    assert not extra, (
        "%d listed episode(s) are NOT both-null, so a REAL episode is being dropped: %s"
        % (len(extra), sorted(extra)))
    ok("every listed episode is both-null or a named exception -- no real episode dropped")

    assert len(listed) == 26, "expected 26, got %d" % len(listed)
    ok("the set is 26 episodes (20 both-null + 6 named) carrying %d both-null rounds" % rounds)

    # The two halves must not overlap: the fan games are separable ON PURPOSE, because
    # whether they count as "the show" is the user's content call.
    assert not (load.NON_BROADCAST & load.FAN_GAMES), "the two lists overlap"
    assert not (load.UNAIRED & (load.NON_BROADCAST | load.FAN_GAMES)), "UNAIRED overlaps"
    ok("NON_BROADCAST, FAN_GAMES and UNAIRED are disjoint, so each can be kept separately")

    # A real episode with a season but NO air date must be KEPT -- 188 of those exist and
    # they are ordinary episodes with incomplete metadata.
    no_date_with_season = [i for i, d in by_id.items()
                           if not (d.get("air_date") or "").strip() and d.get("season")]
    assert no_date_with_season, "expected episodes lacking only an air date"
    assert not ((set(no_date_with_season) & listed) - KNOWN_WITH_SEASON), (
        "an episode with a season but no air date is being dropped; those are real")
    ok("the %d episodes missing only an air date are NOT dropped, bar the named exceptions"
       % len(no_date_with_season))

    # --- the test must be able to FAIL -----------------------------------------------
    if both_null == set() or listed == set():
        sys.exit("FAIL: one side is empty, so the comparison proves nothing")
    if load.NON_BROADCAST >= both_null and load.FAN_GAMES >= both_null:
        sys.exit("FAIL: both halves cover everything, so disjointness proves nothing")
    ok("both sides are non-empty and partitioned, so these checks can fail")

    print("\nALL PASS (%d)" % len(OK))


if __name__ == "__main__":
    sys.exit(main())
