#!/usr/bin/env python3
"""What did an extraction batch actually COST, and what would the full run cost?

The full pass over 6,377 episodes has been forecast at "roughly 240M tokens" for weeks,
and that number came from an estimate, not a measurement. This measures it: it reads the
subagent transcripts a batch produced, sums the token usage they record, and scales by
episodes.

**It reports TOKENS, not dollars, unless you supply rates.** Prices change and are not a
property of this repo, so a hardcoded rate would be a stale number wearing the authority
of a computed one. Pass --rate-in / --rate-out / --rate-cache-read (dollars per million)
to get a dollar figure, and the rates you used are printed beside it.

**THE AUTHORITATIVE FIGURE IS THE HARNESS'S OWN `subagent_tokens`, NOT ANYTHING HERE.**
Measured on census1 shard r04, 8 episodes: this tool summed 14,333,518 tokens while the
harness reported **358,564** for the same shard -- a **40x** overstatement, because the sum
folds in `cache_read_input_tokens`, which is the SAME fixed context re-read on all 61 turns.
A per-turn context size of 855,638 does not mean 855,638 tokens were spent that turn.

So: read the completion notification's `<usage><subagent_tokens>` for cost, and use this
tool for the SHAPE -- how context grows across a shard, which is what decides whether a
shard can finish at all. The two questions are different and only the second one lives here.

**THE AUTHORITATIVE COST IS THE HARNESS'S OWN `subagent_tokens`, NOT ANYTHING HERE.**
Measured on census1 shard r04, 8 episodes: this tool's sum came to 14,333,518 tokens while
the task notification reported **358,564** for the same shard -- a **40x** overstatement,
all of it `cache_read_input_tokens`, the same fixed context re-read across 61 turns. A
per-turn context of 855,638 does NOT mean 855,638 tokens were spent that turn.

Read the completion notification for cost. Use this tool for the SHAPE -- how context grows
as a shard works, which is what decides whether a shard can finish at all. Those are two
different questions and only the second one lives here.

Cache reads are counted and reported SEPARATELY rather than folded into input, because
they dominate: every agent re-reads EXTRACTION_SPEC.md and RULES.md, which is most of its
input, and those tokens are billed at a fraction of the input rate. Folding them together
would overstate the run's cost several times over.

Usage:
    python3 math/measure_agent_cost.py --transcripts <dir> --episodes 34 --project 6377
    python3 math/measure_agent_cost.py --transcripts <dir> --episodes 34 --project 6377 \\
        --rate-in 3 --rate-out 15 --rate-cache-read 0.3
"""
import argparse
import collections
import json
import pathlib
import sys

FIELDS = ("input_tokens", "output_tokens",
          "cache_creation_input_tokens", "cache_read_input_tokens")


def first_usage(obj):
    """The SHALLOWEST dict carrying output_tokens, by breadth-first walk.

    Deliberately schema-agnostic: the transcript format is the harness's, not ours, and
    pinning a path into it would break silently on a harness change. Breadth-first and
    first-match means a nested copy of the same usage cannot double-count.
    """
    queue = collections.deque([obj])
    while queue:
        cur = queue.popleft()
        if isinstance(cur, dict):
            if "output_tokens" in cur:
                return cur
            queue.extend(cur.values())
        elif isinstance(cur, list):
            queue.extend(cur)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--transcripts", required=True,
                    help="directory of agent transcripts (*.output JSONL)")
    ap.add_argument("--only", nargs="*", default=None,
                    help="restrict to these transcript basenames (without .output)")
    ap.add_argument("--episodes", type=int, required=True,
                    help="episodes extracted in this batch, INCLUDING overlap re-reads")
    ap.add_argument("--project", type=int, default=0,
                    help="project to a run of this many episodes")
    ap.add_argument("--rate-in", type=float, default=None)
    ap.add_argument("--rate-out", type=float, default=None)
    ap.add_argument("--rate-cache-read", type=float, default=None)
    ap.add_argument("--rate-cache-write", type=float, default=None)
    ap.add_argument("--shard-sizes", nargs="*", type=int, default=None,
                    help="project the project-wide cost for these EPISODES-PER-SHARD "
                         "values. Context is re-read every turn and GROWS as a shard "
                         "works, so cost is roughly quadratic in shard size and the "
                         "size is the single biggest lever on the bill. Measured on "
                         "census1 shard c01: 113,446 tokens on turn 1, 855,638 on turn "
                         "152, 7.5x over 45 episodes.")
    ap.add_argument("--per-turn", action="store_true",
                    help="print each turn's context size instead of a total. This is what "
                         "identifies WHERE the money goes: a flat profile means the fixed "
                         "documents dominate, a rising one means accumulated context does, "
                         "and the two have completely different fixes.")
    args = ap.parse_args()

    d = pathlib.Path(args.transcripts)
    files = sorted(p for p in d.iterdir() if p.suffix in (".output", ".jsonl"))
    if args.only:
        want = set(args.only)
        files = [f for f in files if f.stem in want]
    if not files:
        sys.exit("no transcripts matched under %s" % d)

    totals = collections.Counter()
    per_file = {}
    for f in files:
        sub = collections.Counter()
        with f.open(encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                u = first_usage(obj)
                if not u:
                    continue
                for k in FIELDS:
                    v = u.get(k)
                    if isinstance(v, int):
                        sub[k] += v
        per_file[f.stem] = sub
        totals.update(sub)

    if args.per_turn:
        print("CONTEXT SIZE PER TURN (cache_read + cache_creation, i.e. what was re-read)\n")
        for f in files:
            turns = []
            with f.open(encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        u = first_usage(json.loads(line))
                    except json.JSONDecodeError:
                        continue
                    if not u:
                        continue
                    ctx = ((u.get("cache_read_input_tokens") or 0)
                           + (u.get("cache_creation_input_tokens") or 0)
                           + (u.get("input_tokens") or 0))
                    if ctx:
                        turns.append(ctx)
            if not turns:
                continue
            print("%s  %d turns" % (f.stem[:20], len(turns)))
            print("   first %s   last %s   growth x%.1f" % (
                "{:,}".format(turns[0]), "{:,}".format(turns[-1]),
                turns[-1] / max(turns[0], 1)))
            print("   profile: %s" % ", ".join("{:,}".format(t) for t in turns))
            if args.shard_sizes:
                fit = project_shard_sizes(turns, args.episodes, args.project,
                                          args.shard_sizes)
                if fit:
                    base, slope, tpe, rows = fit
                    print("\n   FITTED from this shard: %s tokens of fixed context on turn"
                          % "{:,}".format(int(base)))
                    print("   one, +%s per episode accumulated, %.1f turns per episode."
                          % ("{:,}".format(int(slope)), tpe))
                    print("   Context is re-read EVERY turn, so cost is QUADRATIC in shard"
                          " size.\n")
                    print("   %10s %16s %18s %9s"
                          % ("eps/shard", "tokens/episode", "total for %d eps" % args.project,
                             "shards"))
                    for n, per_ep, total, nshards in rows:
                        print("   %10d %16s %18s %9d"
                              % (n, "{:,}".format(int(per_ep)),
                                 "{:,}".format(int(total)), nshards))
                    print("\n   Fitted from ONE shard of %d episodes, so the coefficients"
                          % args.episodes)
                    print("   are a single sample. The RISING shape is the robust part.")
            print()
        return 0

    print("MEASURED over %d transcript(s), %d episode(s)\n" % (len(files), args.episodes))
    for k in FIELDS:
        print("  %-30s %12s" % (k, "{:,}".format(totals[k])))
    grand = sum(totals[k] for k in FIELDS)
    print("  %-30s %12s   <- NOT A COST" % ("(sum of the above)", "{:,}".format(grand)))
    print("\n  THE SUM ABOVE IS NOT WHAT THE RUN COST. It folds in cache reads, which are")
    print("  the SAME fixed context re-read on every turn. Measured on census1 shard r04,")
    print("  8 episodes: this sum came to 14,333,518 while the harness reported 358,564")
    print("  for the same shard -- 40x. **The authoritative figure is `subagent_tokens` in")
    print("  the task completion notification.** Use this tool for the context-growth")
    print("  SHAPE, which decides whether a shard can finish; not for the bill.")

    print("\nper transcript:")
    for name, sub in sorted(per_file.items(), key=lambda kv: -sum(kv[1].values())):
        print("  %-20s in %10s  out %8s  cache_r %11s" % (
            name[:20], "{:,}".format(sub["input_tokens"]),
            "{:,}".format(sub["output_tokens"]),
            "{:,}".format(sub["cache_read_input_tokens"])))

    if args.project:
        scale = args.project / max(args.episodes, 1)
        print("\nPROJECTED to %s episodes (x%.1f)\n"
              % ("{:,}".format(args.project), scale))
        proj = {k: totals[k] * scale for k in FIELDS}
        for k in FIELDS:
            print("  %-30s %12s" % (k, "{:,.0f}".format(proj[k])))
        print("  %-30s %12s   <- NOT A COST, see above"
              % ("(sum of the above)", "{:,.0f}".format(sum(proj.values()))))
        rates = {"input_tokens": args.rate_in, "output_tokens": args.rate_out,
                 "cache_read_input_tokens": args.rate_cache_read,
                 "cache_creation_input_tokens": args.rate_cache_write}
        if any(v is not None for v in rates.values()):
            missing = [k for k, v in rates.items() if v is None and proj[k]]
            if missing:
                print("\n  NO RATE GIVEN for %s -- the dollar figure below EXCLUDES them "
                      "and is therefore a LOWER BOUND." % ", ".join(missing))
            total = sum(proj[k] * (rates[k] or 0) / 1e6 for k in FIELDS)
            print("\n  at the rates supplied (%s): $%s" % (
                ", ".join("%s=$%g/M" % (k.split("_")[0], v)
                          for k, v in rates.items() if v is not None),
                "{:,.2f}".format(total)))
        else:
            print("\n  no rates supplied, so no dollar figure -- pass --rate-in, "
                  "--rate-out and --rate-cache-read to price it.")
    return 0


def project_shard_sizes(turns, episodes, project, sizes):
    """Fit context = base + slope*episode from a measured turn profile, then integrate.

    THE MODEL, stated so it can be argued with: context is re-read in full every turn, it
    grows linearly as the shard accumulates task files and its own results, and a shard
    takes a roughly constant number of turns per episode. So the cost of an N-episode
    shard is sum over its turns of (base + slope * episodes_so_far), which is linear in
    the base and QUADRATIC in N.

    Fitted from ONE shard of 45 episodes, so the two rates are a single sample. The shape
    -- rising, not flat -- is the robust part; the exact coefficients are not.
    """
    if len(turns) < 2 or not episodes:
        return None
    base = turns[0]
    slope = (turns[-1] - turns[0]) / float(episodes)      # tokens of context per episode
    tpe = len(turns) / float(episodes)                    # turns per episode
    out = []
    for n in sizes:
        if n < 1:
            continue
        # per-episode cost in an n-episode shard: tpe * (base + slope * mean position)
        per_ep = tpe * (base + slope * (n + 1) / 2.0)
        out.append((n, per_ep, per_ep * project, int(round(project / float(n)))))
    return base, slope, tpe, out


if __name__ == "__main__":
    sys.exit(main())
