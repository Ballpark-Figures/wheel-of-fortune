#!/usr/bin/env python3
"""The money rounds that DO NOT ADD UP, sorted by what is most likely wrong.

`round-coverage` puts ~1.9% of money rounds in "checked and does NOT add up". Each is one of
three things, and only two of them are ours to fix:
  * a RECAP ERROR -- a typo'd total, a misprinted standings line. Nothing to fix.
  * a RULE we price wrong -- these come in CLUSTERS, because one wrong rule fails every round
    containing it (the S43 Multiplier wedge and the `SL Bonus` total were exactly this).
  * a READER MISTAKE -- a dropped call or wrong value. A re-read, named episode by episode.

So this sorts each failing round into the first bucket that fits:
  A  the reader filed a `source_defect` claim on this round -- it says the RECAP is wrong
  B  every gap is small (<= $200): a recap arithmetic slip or one mis-priced cheap call
  C  the rest -- grouped by the WEDGES the round contains, each shown with its FAILURE RATE
     over every money round carrying that wedge. A rule gap reads as a rate far above the
     corpus's own; a wedge that merely appears often does not.

A bucket is a LEAD, not a verdict: a reader's claim can be wrong, and a small gap can be a
real rule. The C table is where to look first, not a list of conclusions.

    python3 math/check.py money-fails
"""
import collections
import glob
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
RUN = BASE / "data" / "local" / "extraction" / "census1"

from reports.round_coverage import money_bucket, MONEY_TYPES  # noqa: E402
from validate_extraction import normalize_wedge  # noqa: E402

FAIL = "checked and does NOT add up"
_OFF = re.compile(r"off by (-?\d+)")
_BANKED = re.compile(r"banked ([+-]?\d+) but the calls say ([+-]?\d+)")


def _gaps(row):
    """Every dollar gap the failing gate printed for this round."""
    out = []
    for f in (row.get("g7_fail"), row.get("g8_fail")):
        for note in (f if isinstance(f, list) else [f] if f else []):
            out += [abs(int(x)) for x in _OFF.findall(str(note))]
            out += [abs(int(a) - int(b)) for a, b in _BANKED.findall(str(note))]
    return out


def _era(s):
    if not s:
        return "undated"
    return "S%d-S%d" % (s - (s - 10) % 5, s - (s - 10) % 5 + 4)


def main():
    res = RUN / "results"
    rows = [json.loads(l) for l in (res / "_round_status.ndjson").read_text().splitlines()
            if l.strip()]
    money = [r for r in rows if (r.get("type") or "") in MONEY_TYPES]
    failing = [r for r in money if money_bucket(r) == FAIL]
    # KNOWN-POSITIVE: the same population round-coverage counts as not adding up.
    print("money rounds %d; NOT adding up %d (%.1f%%) -- must equal round-coverage's count"
          % (len(money), len(failing), 100.0 * len(failing) / len(money)))
    if not failing:
        raise SystemExit("ABORT: no failing rounds found -- the probe is broken")

    # g8 failure text is not in the row; read it from _validation.json, by round.
    v = json.loads((res / "_validation.json").read_text())
    notes = collections.defaultdict(list)
    for f in v.get("failures") or []:
        notes[(f.get("episode"), f.get("round"))] += f.get("notes") or []

    claims = set()
    for p in glob.glob(str(res / "claims_*.ndjson")):
        for line in open(p):
            try:
                c = json.loads(line)
            except ValueError:
                continue
            if c.get("kind") == "source_defect":
                claims.add((int(c.get("episode_id") or 0), str(c.get("round_label") or "")))

    # The wedges in every money round, for the per-wedge failure rate.
    wedges = {}
    for p in glob.glob(str(res / "*_task_*.json")):
        try:
            d = json.load(open(p))
        except ValueError:
            continue
        ep = int(re.search(r"_task_(\d+)", p).group(1))
        for rd in d.get("rounds") or []:
            ws = set()
            for c in rd.get("calls") or []:
                w = (c.get("wedge") or "").strip()
                if w:
                    ws.add(normalize_wedge(w) or "a PRIZE")
                if (c.get("token_used") or "").strip():
                    ws.add("token " + c["token_used"].strip().upper())
            wedges[(ep, rd.get("label"))] = ws or {"(no wedge)"}

    buckets = collections.defaultdict(list)
    for r in failing:
        k = (r["episode"], r["label"])
        gaps = _gaps(r) or [abs(int(x)) for n in notes[k] for x in _OFF.findall(n)] \
            or [abs(int(a) - int(b)) for n in notes[k] for a, b in _BANKED.findall(n)]
        r["_gaps"] = gaps
        if k in claims:
            buckets["A"].append(r)
        elif gaps and max(gaps) <= 200:
            buckets["B"].append(r)
        else:
            buckets["C"].append(r)

    n = len(failing)
    print("\n  A  %4d (%4.1f%% of %d)  reader filed a recap-error claim on the round"
          % (len(buckets["A"]), 100.0 * len(buckets["A"]) / n, n))
    print("  B  %4d (%4.1f%% of %d)  every gap <= $200 -- a slip or one cheap call"
          % (len(buckets["B"]), 100.0 * len(buckets["B"]) / n, n))
    print("  C  %4d (%4.1f%% of %d)  the rest -- by wedge, below"
          % (len(buckets["C"]), 100.0 * len(buckets["C"]) / n, n))

    base = 100.0 * len(failing) / len(money)
    tot, bad = collections.Counter(), collections.Counter()
    for r in money:
        for w in wedges.get((r["episode"], r["label"]), {"(no wedge)"}):
            tot[w] += 1
    for r in buckets["C"]:
        for w in wedges.get((r["episode"], r["label"]), {"(no wedge)"}):
            bad[w] += 1
    print("\nC by wedge: C failures / money rounds carrying it (corpus-wide fail rate %.1f%%)"
          % base)
    print("  %-22s %6s %8s %7s" % ("wedge", "C", "rounds", "rate"))
    for w, k in sorted(bad.items(), key=lambda x: (-x[1] / max(tot[x[0]], 1), -x[1])):
        if k >= 3:
            print("  %-22s %6d %8d %6.1f%%" % (w, k, tot[w], 100.0 * k / tot[w]))

    era_t, era_c = collections.Counter(), collections.Counter()
    for r in money:
        era_t[_era(r.get("season"))] += 1
    for r in buckets["C"]:
        era_c[_era(r.get("season"))] += 1
    print("\nC by era: C failures / money rounds")
    for e in sorted(era_t, key=lambda x: (x == "undated", x)):
        print("  %-9s %4d of %5d  %5.1f%%" % (e, era_c[e], era_t[e],
                                              100.0 * era_c[e] / era_t[e]))

    big = collections.Counter(g for r in buckets["C"] for g in r["_gaps"])
    print("\nC: commonest gap sizes (a repeated exact gap is a candidate rule)")
    print("  " + ", ".join("$%d x%d" % (g, k) for g, k in big.most_common(15)))


if __name__ == "__main__":
    main()
