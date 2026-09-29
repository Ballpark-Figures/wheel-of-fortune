#!/usr/bin/env python3
"""Checked field access, because a mistyped field name returns 0 and 0 looks like a finding.

THE FAILURE THIS EXISTS TO STOP, which happened FOUR TIMES IN ONE DAY (2026-09-29):

  * a merged-round detector read `known_answers` on `structure.ndjson` rounds, which never
    carry it, and reported **0 merged rounds** -- on a corpus containing an episode an agent
    had already proven had one.
  * a probe called `continues_fragment()`, which does not exist, and reported that a gate
    flag **never fires**. It fires on 7 rounds.
  * a probe read `body` on TASK rounds, where the field is spelled `prose`, and reported
    **all 32 rounds empty**. All 32 were populated and stated the value in question.
  * a gap audit looked for `board_before` on extracted rounds and reported **0 of 813 have
    board state** -- contradicting a 71.3% figure from an hour earlier.

Every one printed a clean zero. A zero is indistinguishable from a real absence, reads as
substantive news ("no defects!", "we have none of this"), and survives review because
nothing about it looks wrong.

A written rule did not fix this -- one was added to the shared conventions the day before
and broken four times the next day. Remembering to check is not a control. **So the data
access itself refuses.**

    from fields import get, keys

    get(rnd, "prose")           # fine -- task rounds carry it
    get(rnd, "body")            # LookupError, and it tells you `prose` exists instead

The vocabulary is LEARNED FROM THE FILES rather than written down here, so it cannot go
stale: `keys()` scans real records and reports what is actually present. A field that
appears in the data is legal; one that does not is a typo until proven otherwise.
"""
import collections
import difflib
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent

# Where to learn each record shape from. Each entry yields dicts to sample.
_SOURCES = {
    "structure_episode": ("data/local/andynwof/structure.ndjson", "ndjson", None),
    "structure_round": ("data/local/andynwof/structure.ndjson", "ndjson", "rounds"),
    "task_episode": ("data/local/extraction/*/tasks/task_*.json", "json", None),
    "task_round": ("data/local/extraction/*/tasks/task_*.json", "json", "rounds"),
    "result_episode": ("data/local/extraction/*/results/*_task_*.json", "json", None),
    "result_round": ("data/local/extraction/*/results/*_task_*.json", "json", "rounds"),
}
_LIMIT = 400        # records sampled per shape; enough to see every optional field


def _sample(kind):
    pat, mode, child = _SOURCES[kind]
    seen = collections.Counter()
    n = 0
    paths = sorted(BASE.glob(pat)) if "*" in pat else [BASE / pat]
    for p in paths:
        if not p.exists():
            continue
        if mode == "ndjson":
            with p.open(encoding="utf-8") as fh:
                for line in fh:
                    if n >= _LIMIT:
                        break
                    try:
                        d = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    for rec in ([d] if child is None else (d.get(child) or [])):
                        if isinstance(rec, dict):
                            seen.update(rec.keys())
                    n += 1
        else:
            if n >= _LIMIT:
                break
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            for rec in ([d] if child is None else (d.get(child) or [])):
                if isinstance(rec, dict):
                    seen.update(rec.keys())
            n += 1
        if n >= _LIMIT:
            break
    return seen


_CACHE = {}


def keys(kind):
    """Field names actually present in records of this shape, most common first."""
    if kind not in _SOURCES:
        raise LookupError("unknown record shape %r; known: %s"
                          % (kind, ", ".join(sorted(_SOURCES))))
    if kind not in _CACHE:
        _CACHE[kind] = _sample(kind)
    return _CACHE[kind]


def get(rec, name, kind, default=None):
    """`rec[name]`, but RAISE if `name` is not a field of THIS record shape.

    `kind` is REQUIRED, deliberately. An earlier version let it default to "any known
    shape", which reintroduced the exact bug: `known_answers` is a real field -- of
    TASK rounds -- so reading it from a STRUCTURE round found it legal somewhere and
    returned the default silently. That is failure #1 verbatim. The shape you are reading
    has to be named, so that a field belonging to a DIFFERENT shape is an error rather
    than a shrug.

    Absent-but-legal for this shape returns `default` (an optional field). Anything else
    raises.
    """
    if name in rec:
        return rec[name]
    kinds = [kind]
    legal, where = set(), []
    for k in kinds:
        try:
            ks = keys(k)
        except LookupError:
            continue
        if name in ks:
            legal.add(name)
        else:
            where.append(k)
    if legal:
        return default                      # a real field, just not on this record
    hint = ""
    for k in kinds:
        try:
            near = difflib.get_close_matches(name, list(keys(k)), n=3, cutoff=0.6)
        except LookupError:
            continue
        if near:
            hint = "  Did you mean %s (in %s)?" % (", ".join(repr(x) for x in near), k)
            break
    raise LookupError(
        "%r is not a field of %s. A typo here returns nothing, and nothing reads as a "
        "finding -- this has produced four false zeros.%s"
        % (name, " or ".join(where) or "any known record", hint))


def main():
    print("FIELD VOCABULARY, learned from the files themselves\n")
    for kind in sorted(_SOURCES):
        try:
            ks = keys(kind)
        except LookupError:
            continue
        if not ks:
            print("  %-18s (no records found)" % kind)
            continue
        top = ks.most_common()
        print("  %s  (%d fields)" % (kind, len(top)))
        print("     %s" % ", ".join(k for k, _ in top))
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
