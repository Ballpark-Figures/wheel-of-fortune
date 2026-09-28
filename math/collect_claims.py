#!/usr/bin/env python3
"""Aggregate the claims extraction agents file, so a finding survives its transcript.

THE LEAK THIS CLOSES. Three agents on one 11-episode batch produced roughly fifty distinct
findings -- spec contradictions, rules with no coverage, source defects. They arrived as
PROSE in a handback report, about a dozen were acted on, and the rest died with the session.
That is why "the agents are our source of rule discovery" had not actually worked: there was
no channel, only whoever happened to read the report carefully.

WHAT AGENTS FILE, AND WHAT THEY DO NOT. An agent reports an OBSERVATION and what it
contradicts. It never proposes a rule. The failure that motivates the split is concrete: an
agent found two rounds where a prize wedge needed $500 over one letter and concluded "prize
wedges pay $500 per letter" -- while 14 other prize tags derive exactly $0, eight of them on
multi-occurrence calls. Its arithmetic was right and its rule was wrong. Filed as two
contradictions, both observations would have survived and neither would have misled.

WHAT THIS SCRIPT ADDS. Grouping. A claim seen ONCE is an anecdote; the same claim filed by
two agents, or against two episodes, is evidence -- and repetition is the only signal
available here that does not require reading the whole corpus. So claims are bucketed by
normalised text and ranked by how many INDEPENDENT observations back them, with the agents
and episodes named so a reviewer can go look.

Usage:
    python3 math/collect_claims.py data/local/extraction/regress2
    python3 math/collect_claims.py data/local/extraction/*            # pooled
"""

import argparse
import collections
import json
import pathlib
import re
import sys

KINDS = ("contradiction", "gap", "source_defect")

BASE = pathlib.Path(__file__).resolve().parent
# Agents write claims beside their results, which live under `data/local/` and are GITIGNORED
# as regenerable. Claims are NOT regenerable -- they are observations someone made once, and
# leaving them there moves the leak rather than closing it (they would not survive a machine
# switch). So the aggregate is promoted into committed storage.
SHARED = BASE / "data" / "shared" / "claims.ndjson"


# Field names, doc names and snake_case terms -- the stable part of a citation. Two agents
# describing the same contradiction word it differently but cite the SAME identifiers.
# Backticked terms and snake_case field names only. A bare DOC NAME is deliberately not a
# key: `RULES.md` appears in almost every contradiction, and keying on it merged a claim
# about prize FOLDING with two about prize WEDGE cash -- the opposite failure to the one
# below, and just as bad. So the key must be a distinctive identifier or nothing.
_IDENT = re.compile(r"`([^`]+)`|\b([a-z][a-z0-9]*_[a-z0-9_]+)\b")
_STOP = frozenset(("the", "and", "a", "an", "is", "it", "its", "that", "this", "of", "to",
                   "in", "for", "on", "with", "not", "but", "so", "as", "which", "while",
                   "round", "rounds", "call", "calls", "says", "say", "only", "then"))


def tokens(text):
    """The distinguishing words of a claim: identifiers plus content words."""
    t = text or ""
    out = set()
    for m in _IDENT.finditer(t):
        tok = (m.group(1) or m.group(2)).strip().lower()
        if not tok.endswith(".md"):
            out.add(tok)
    s = re.sub(r"\$[\d,]+k?", "", t.lower())
    s = re.sub(r"\b\d+\b", "", s)
    out |= {w for w in re.findall(r"[a-z]{4,}", s) if w not in _STOP}
    return out


def cluster(claims, thresh=0.45):
    """Group claims by TOKEN OVERLAP, not by an exact key.

    Third attempt at this, and the two earlier ones each failed in an instructive way. Keyed
    on a normalised text PREFIX it split one `at_risk` contradiction filed by two agents into
    two buckets -- losing the two-independent-agents signal that is the whole point. Keyed on
    any identifier INCLUDING doc names it merged a prize-folding claim with two prize-wedge
    ones, because `RULES.md` appears in nearly every contradiction. Keyed on identifiers alone
    it then UNDER-merged: a rule cited in prose ("RULES.md house minimum: S23-present $1,000
    per round") carries no backticked or snake_case term at all, so three agents' filings of
    the SAME house-minimum contradiction landed in three buckets.

    Overlap handles all three, because two people describing one rule share most of their
    content words without sharing a key. Greedy single-link clustering is enough here: the
    populations are small and a reviewer reads the members anyway.
    """
    groups = []
    for c in claims:
        tk = tokens(c.get("rule") or c.get("observed"))
        best, bi = 0.0, None
        for gi, (gt, members) in enumerate(groups):
            if members[0]["kind"] != c["kind"]:
                continue
            inter, union = len(tk & gt), len(tk | gt)
            j = inter / union if union else 0.0
            if j > best:
                best, bi = j, gi
        if bi is not None and best >= thresh:
            groups[bi][0].update(tk)
            groups[bi][1].append(c)
        else:
            groups.append([set(tk), [c]])
    return [(m[0]["kind"], m) for _t, m in groups]


def load(runs):
    claims, bad = [], []
    for run in runs:
        rd = pathlib.Path(run) / "results"
        if not rd.is_dir():
            continue
        for p in sorted(rd.glob("claims_*.ndjson")):
            agent = p.stem.replace("claims_", "")
            for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    c = json.loads(line)
                except Exception as e:
                    bad.append("%s:%d invalid JSON (%s)" % (p.name, i, e))
                    continue
                if c.get("kind") not in KINDS:
                    bad.append("%s:%d unknown kind %r" % (p.name, i, c.get("kind")))
                    continue
                # A proposed rule is exactly what agents must NOT file. Surface it rather
                # than silently accepting it, because accepting one is how a two-case
                # generalisation becomes a rule.
                for banned in ("proposed_rule", "proposed_value", "rule_should_be", "value"):
                    if banned in c:
                        bad.append("%s:%d files %r -- agents report OBSERVATIONS, not rules"
                                   % (p.name, i, banned))
                c["_agent"], c["_run"] = agent, pathlib.Path(run).name
                claims.append(c)
    return claims, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--kind", choices=KINDS, default=None)
    ap.add_argument("--min-votes", type=int, default=1,
                    help="only show claims with at least this many independent observations")
    ap.add_argument("--no-promote", action="store_true",
                    help="do NOT write the committed aggregate (data/shared/claims.ndjson)")
    args = ap.parse_args()

    claims, bad = load(args.runs)
    if bad:
        print("!! %d malformed claim line(s):" % len(bad))
        for b in bad[:12]:
            print("   %s" % b)
        print()
    if not claims:
        print("no claims filed in: %s" % ", ".join(args.runs))
        print("(agents write results/claims_<agent>.ndjson -- see EXTRACTION_SPEC.md)")
        return 0

    # PROMOTE to committed storage, merging with whatever is already there and keyed so a
    # re-run cannot duplicate a claim.
    if not args.no_promote and claims:
        SHARED.parent.mkdir(parents=True, exist_ok=True)
        existing = {}
        if SHARED.exists():
            for line in SHARED.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    try:
                        c = json.loads(line)
                    except Exception:
                        continue
                    existing[(c.get("_run"), c.get("_agent"), c.get("episode_id"),
                              c.get("round_label"), c.get("kind"))] = c
        added = 0
        for c in claims:
            k = (c.get("_run"), c.get("_agent"), c.get("episode_id"),
                 c.get("round_label"), c.get("kind"))
            if k not in existing:
                existing[k] = c
                added += 1
        SHARED.write_text("\n".join(json.dumps(v, ensure_ascii=False)
                                    for v in existing.values()) + "\n", encoding="utf-8")
        print("promoted -> %s  (%d total, %d new)\n"
              % (SHARED.relative_to(BASE), len(existing), added))

    pool = [c for c in claims if not args.kind or c["kind"] == args.kind]
    groups = {}
    for n, (kind, members) in enumerate(cluster(pool)):
        groups[(kind, n)] = members

    print("%d claims filed, %d distinct after grouping\n" % (len(claims), len(groups)))
    order = sorted(groups.items(),
                   key=lambda kv: (-len({(c["_agent"], c.get("episode_id")) for c in kv[1]}),
                                   kv[0][0]))
    for (kind, _n), cs in order:
        votes = {(c["_agent"], c.get("episode_id")) for c in cs}
        agents = sorted({c["_agent"] for c in cs})
        if len(votes) < args.min_votes:
            continue
        conf = collections.Counter(c.get("confidence") or "?" for c in cs)
        head = cs[0]
        print("[%s] x%d independent (%d agent%s: %s)  confidence=%s"
              % (kind.upper(), len(votes), len(agents), "" if len(agents) == 1 else "s",
                 ",".join(agents), dict(conf)))
        if head.get("rule"):
            print("    contradicts: %s" % head["rule"])
        print("    observed   : %s" % (head.get("observed") or "(none given)"))
        for c in cs[:4]:
            where = "ep%s %s" % (c.get("episode_id"), c.get("round_label") or "")
            print("      %-9s %-26s %s"
                  % (c["_agent"], where.strip(), (c.get("arithmetic") or "")[:72]))
        print()

    multi = sum(1 for _k, cs in groups.items()
                if len({(c["_agent"], c.get("episode_id")) for c in cs}) > 1)
    print("%d claim(s) backed by MORE THAN ONE independent observation -- those first."
          % multi)
    print("A single-observation claim is an anecdote; adjudicate it against the corpus "
          "before it changes a rule.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
