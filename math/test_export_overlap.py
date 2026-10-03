#!/usr/bin/env python3
"""Arm B must never read two episodes together that arm A already read together.

A shared shard is shared context, so a pair kept together in both arms gives two
correlated reads of the same material -- which is the one thing a double read is
supposed to avoid. The property is a GUARANTEE of the grid transpose, not a tendency,
so it gets a test: the first implementation strided over a differently-ordered list,
usually separated the pairs, and left 2 of 9 intact. "Usually" is not a check.

    python3 math/test_export_overlap.py
"""
import itertools
import sys

from export_for_extraction import transpose_shards


def pairs(shards):
    """Every unordered pair of episodes that share a shard."""
    out = set()
    for s in shards:
        for a, b in itertools.combinations(sorted(s), 2):
            out.add((a, b))
    return out


def blocks(items, n_shards):
    """Arm A: contiguous blocks, exactly as the exporter cuts them."""
    per = (len(items) + n_shards - 1) // n_shards
    return [c for c in (items[i * per:(i + 1) * per] for i in range(n_shards)) if c]


def check(n_items, n_shards):
    items = [f"task_{i}.json" for i in range(n_items)]
    arm_a = blocks(items, n_shards)
    arm_b = transpose_shards(arm_a)

    flat_a = [x for s in arm_a for x in s]
    flat_b = [x for s in arm_b for x in s]
    assert sorted(flat_b) == sorted(items), (
        "arm B lost or duplicated episodes: %d vs %d" % (len(flat_b), len(items)))
    assert len(set(flat_b)) == len(flat_b), "arm B reads an episode twice"
    assert sorted(flat_a) == sorted(items), "arm A does not cover the export"

    repeat = pairs(arm_a) & pairs(arm_b)
    assert not repeat, (
        "%d pair(s) read together in BOTH arms at n=%d shards=%d, e.g. %s"
        % (len(repeat), n_items, n_shards, sorted(repeat)[:3]))
    return len(arm_a), len(arm_b)


def main():
    # The 9/3 shape is the one that caught the strided version.
    shapes = [(9, 3), (10, 3), (6377, 200), (6377, 64), (100, 7), (5, 5), (7, 1), (1, 1)]
    for n, s in shapes:
        rows, cols = check(n, s)
        print("n=%-5d shards=%-4d -> arm A %d x arm B %d, no pair repeats" % (n, s, rows, cols))

    assert transpose_shards([]) == [], "empty grid should give no arm B"

    # The test must be able to FAIL: a grid transposed against a DIFFERENT ordering is
    # the bug that shipped, so confirm this check actually catches it.
    items = [f"task_{i}.json" for i in range(9)]
    arm_a = blocks(items, 3)
    shuffled = [items[i] for i in (2, 4, 0, 8, 5, 1, 6, 3, 7)]
    bad = [shuffled[i::3] for i in range(3)]
    if not (pairs(arm_a) & pairs(bad)):
        sys.exit("FAIL: the known-bad striding was not caught -- the test proves nothing")
    print("known-bad striding is caught (%d repeated pair(s))"
          % len(pairs(arm_a) & pairs(bad)))

    print("\nOK")


if __name__ == "__main__":
    sys.exit(main())
