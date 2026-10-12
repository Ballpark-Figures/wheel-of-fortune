#!/usr/bin/env python3
"""HOW BAD IS IT, over ALL money rounds -- money and letters, nothing excluded.

Written 2026-10-10 after the money check was reported as "96%" for weeks when it meant 96% of
the 44% of rounds the check could examine. The user's question, in their words: "What
percentage of money rounds are complete, and of the ones that aren't, how many seem fixable,
and how much is missing otherwise? And how are we on letters (again over all money rounds,
not just the ones we like)?"

So the denominator here is EVERY money round (wheel + speed-up) the run read. Toss-ups and
bonus rounds are excluded only because they carry no running money -- never because a gate
could not examine them. Every round lands in exactly one row of each table, and the rows
sum to the denominator, which the report asserts.

Reads `results/_round_status.ndjson`, which `validate_extraction.py` writes (one row per
round, the same verdicts its summary counts). KNOWN-POSITIVE: the G1/G7/G8 totals over ALL
rows must equal the validator's own `_validation.json` counts, or nothing is printed.

THE FIXABILITY COLUMN IS A SCREEN, NOT A RESULT. It sorts each unchecked round by what the
data on disk could support -- a printed standings line, a single unpriced unknown against a
stated total -- and says which kind of work would recover it. Nothing is recovered here.

    python3 math/check.py round-coverage
    python3 math/check.py round-coverage -- --run data/local/extraction/census1
"""
import argparse
import collections
import json
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_RUN = BASE / "data" / "local" / "extraction" / "census1"
MONEY_TYPES = ("wheel", "speed_up")


def pct(n, d):
    return "%6d  (%5.1f%% of %d)" % (n, 100.0 * n / d if d else 0.0, d)


def money_bucket(r):
    """One money verdict per round. CONFIRMED needs a printed figure that agrees and no
    worked-out value; a round that agrees only because a reader solved a value from the
    same total is WORKED OUT, since it adds up by construction."""
    if r["g7"] is True or r["g8"] is True:
        # Worked out by EITHER path: a bonus or prize worth solved from the standings makes
        # G8 agree by construction just as a value solved from the round total does for G7.
        if r.get("derived_calls"):
            return "worked out (agrees, but a value was solved from the same total)"
        return "CONFIRMED by a printed figure (round total or standings)"
    if r["g7"] is False or r["g8"] is False:
        return "checked and does NOT add up"
    return "UNCHECKED"


def fixability(r):
    """For an UNCHECKED money round: what the data on disk could support."""
    reason = r.get("g7_na") or ""
    if r.get("standings_here") and r.get("standings_before"):
        return ("A  standings printed before AND after -- the standings check (G8) "
                "could confirm it; free (checker work)")
    if r.get("standings_here"):
        return ("B  standings printed after the round only -- usable for the solver's "
                "total if earlier money is known; free, needs work")
    unknowns = r.get("unpriced_calls", 0) + (1 if r.get("gap_markers") or
                                             r.get("null_player_hits") else 0)
    if r.get("stated_totals") and unknowns == 1:
        return ("C  one unknown against a stated total -- can be WORKED OUT "
                "(derived, not confirmed); reader or arithmetic")
    if r.get("stated_totals"):
        return ("D  a total is stated but %s unknowns sit under it -- needs a reader "
                "to split it" % ("several" if unknowns > 1 else "unexplained"))
    if "no total" in reason:
        return ("E  no total and no standings printed for this round -- nothing on the "
                "page to check against")
    return "F  other: %s" % (reason[:70] or "(no reason recorded)")


def letters_bucket(r):
    if r["g1"] is True:
        return "board CONFIRMS every letter (the printed board reproduces)"
    if r["g1"] is False:
        return "board CONTRADICTS the letters"
    if r.get("g6_fail"):
        return "no board check; a hit count CONTRADICTS the answer"
    if r.get("has_answer") and r.get("g6_pass"):
        return "no board check; every hit count matches the answer (completeness unchecked)"
    if r.get("has_answer"):
        return "no board check; no hits to count against the answer"
    return "no board and no answer -- letters unchecked"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=pathlib.Path, default=DEFAULT_RUN)
    a = ap.parse_args(argv)
    res = a.run / "results"
    rows = [json.loads(l) for l in (res / "_round_status.ndjson").read_text().splitlines()
            if l.strip()]
    if not rows:
        sys.exit("no round rows -- run validate_extraction.py on %s first" % res)

    # KNOWN-POSITIVE: the rows must reproduce the validator's own pooled counts.
    v = json.loads((res / "_validation.json").read_text())["counts"]
    for gate in ("g1", "g7", "g8"):
        G = gate.upper()
        got = (sum(r[gate] is True for r in rows), sum(r[gate] is False for r in rows))
        want = (v.get(G + "_pass", 0), v.get(G + "_FAIL", 0))
        if got != want:
            sys.exit("ABORT: %s pass/fail from the round rows %r != the validator's %r -- "
                     "the rows describe a different population" % (G, got, want))
    print("known-positive OK: G1, G7 and G8 pass/fail over all %d rounds match "
          "_validation.json" % len(rows))

    money = [r for r in rows if (r.get("type") or "") in MONEY_TYPES]
    n = len(money)
    print("\nDENOMINATOR: %d money rounds (wheel + speed-up) in %s; %d toss-up/bonus "
          "rounds excluded as carrying no running money" % (n, a.run.name, len(rows) - n))

    print("\nMONEY -- every money round, one verdict each")
    mb = collections.Counter(money_bucket(r) for r in money)
    for k in ("CONFIRMED by a printed figure (round total or standings)",
              "worked out (agrees, but a value was solved from the same total)",
              "checked and does NOT add up", "UNCHECKED"):
        print("  %s  %s" % (pct(mb[k], n), k))
    assert sum(mb.values()) == n

    un = [r for r in money if money_bucket(r) == "UNCHECKED"]
    print("\n  the %d UNCHECKED money rounds, by what the data on disk could support:"
          % len(un))
    fx = collections.Counter(fixability(r) for r in un)
    for k, c in sorted(fx.items()):
        print("    %s  %s" % (pct(c, n), k))
    gapped = sum(1 for r in un if r.get("ordering") == "gapped")
    print("    (of the unchecked, %d are rounds where the recap skipped play)" % gapped)

    # UNCHECKED IS NOT THE SAME AS INCOMPLETE. A round whose every scoring call carries a
    # money value, with no skipped play and no unattributed letter, has all its money --
    # it just has no printed figure to confirm it against. (The user, 2026-10-10.)
    def complete(r):
        return (not r.get("unpriced_calls") and not r.get("gap_markers")
                and not r.get("null_player_hits") and r.get("ordering") != "gapped")
    full = [r for r in un if complete(r)]
    print("\n  of the %d UNCHECKED, how complete is the money we hold?" % len(un))
    print("    %s  every call has a value, no skipped play -- complete, just unconfirmed"
          % pct(len(full), n))
    part = collections.Counter()
    for r in un:
        if complete(r):
            continue
        if r.get("ordering") == "gapped" or r.get("gap_markers"):
            part["the recap skipped play, so calls are missing"] += 1
        elif r.get("null_player_hits"):
            part["a letter the board shows has no caller, so its money has no owner"] += 1
        else:
            part["every call is present but at least one has no money value"] += 1
    for k, c in part.most_common():
        print("    %s  %s" % (pct(c, n), k))

    # THE HEADLINE THE USER CHOSE (2026-10-10): a money value for every call, over every
    # money round -- always printed WITH its three parts, so "confirmed" cannot be lost
    # inside it the way "96%" lost its denominator.
    conf = mb["CONFIRMED by a printed figure (round total or standings)"]
    work = mb["worked out (agrees, but a value was solved from the same total)"]
    have = conf + work + len(full)
    print("\nHEADLINE  money value for every call: %d of %d money rounds (%.1f%%) = "
          "%.1f%% confirmed + %.1f%% worked out + %.1f%% complete-but-unconfirmed; "
          "%.1f%% do not add up, %.1f%% incomplete"
          % (have, n, 100.0 * have / n, 100.0 * conf / n, 100.0 * work / n,
             100.0 * len(full) / n, 100.0 * mb["checked and does NOT add up"] / n,
             100.0 * (len(un) - len(full)) / n))

    print("\nLETTERS -- every money round, one verdict each")
    lb = collections.Counter(letters_bucket(r) for r in money)
    for k, c in lb.most_common():
        print("  %s  %s" % (pct(c, n), k))
    assert sum(lb.values()) == n
    na = collections.Counter(r.get("g1_na") or "(no reason)" for r in money if r["g1"] is None)
    print("\n  why the board could not check the other %d:" % sum(na.values()))
    for k, c in na.most_common(6):
        print("    %s  %s" % (pct(c, n), k[:90]))


if __name__ == "__main__":
    main()
