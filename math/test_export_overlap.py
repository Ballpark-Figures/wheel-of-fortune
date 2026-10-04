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

from export_for_extraction import independent_shards, sample_plan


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
    per = (n_items + n_shards - 1) // n_shards
    arm_b = independent_shards(items, per, len(arm_a))

    # BOTH ARMS MUST BE RUNNABLE, which the earlier transpose did not guarantee: it made
    # arm B's shard size equal arm A's shard COUNT, so 638 shards of 10 became 10 shards
    # of 638. Cost per episode rises with shard size (measured: +16,493 tokens of context
    # per accumulated episode), so a lopsided arm B is unaffordable, not just untidy.
    biggest_a = max(len(x) for x in arm_a)
    biggest_b = max(len(x) for x in arm_b)
    # Equal sizes are only ACHIEVABLE when per <= the shard count; the exporter refuses
    # the rest outright. The no-pair-repeat assertion below holds either way.
    if per <= len(arm_a):
        assert biggest_b <= biggest_a, (
        "arm B shard of %d against arm A's %d at n=%d shards=%d -- the arms are not the "
            "same size" % (biggest_b, biggest_a, n_items, n_shards))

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
    # 6377/638 is the real census shape: 638 shards of 10, BOTH arms.
    shapes = [(9, 3), (10, 3), (6377, 638), (6377, 319), (6377, 1276), (6377, 200),
              (100, 7), (5, 5), (7, 1), (1, 1)]
    for n, s in shapes:
        rows, cols = check(n, s)
        print("n=%-5d shards=%-4d -> arm A %d x arm B %d, no pair repeats" % (n, s, rows, cols))

    assert independent_shards([], 1, 1) == [], "no items should give no arm B"
    assert independent_shards(["a"], 0, 1) == [], "a zero shard size is refused"

    # The test must be able to FAIL: a grid transposed against a DIFFERENT ordering is
    # the bug that shipped, so confirm this check actually catches it.
    items = [f"task_{i}.json" for i in range(9)]
    arm_a = blocks(items, 3)
    shuffled = [items[i] for i in (2, 4, 0, 8, 5, 1, 6, 3, 7)]
    bad = [shuffled[i::3] for i in range(3)]      # a stride over a RE-ORDERED list
    if not (pairs(arm_a) & pairs(bad)):
        sys.exit("FAIL: the known-bad striding was not caught -- the test proves nothing")
    print("known-bad striding is caught (%d repeated pair(s))"
          % len(pairs(arm_a) & pairs(bad)))

    # SAMPLE PLAN: a resume group joins episodes from different rows, which the grid
    # cannot see. Items 0 and 19 sit at (0,0) and (1,9), both arm B key 0, so the bare
    # grid pairs them -- confirm that first, or the case would not exercise the repair.
    items = [f"task_{i}.json" for i in range(60)]
    rows = blocks(items, 6)
    resume = [items[0], items[19]]
    read = set(items[1:10]) | set(resume)
    if (items[0], items[19]) not in pairs(independent_shards(items[:40], 10, 4)):
        sys.exit("FAIL: the resume case does not collide on the bare grid -- it proves nothing")
    todo, arm_b = sample_plan(items, rows, [resume], read, {items[55]}, 60, 40, 10)
    assert (items[0], items[19]) not in pairs(arm_b), "the resume pair repeats in arm B"
    planned = [x for g in todo for x in g]
    assert sorted(planned) == sorted(set(items) - read - {items[55]}), "arm A todo is wrong"
    assert items[55] not in {x for g in arm_b for x in g} | set(planned), "excluded was planned"
    print("sample plan: resume pair repaired out of arm B, todo covers the prefix")

    print("\nOK")


if __name__ == "__main__":
    sys.exit(main())
