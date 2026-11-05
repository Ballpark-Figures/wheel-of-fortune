#!/usr/bin/env python3
"""In which rounds is the Wild Card on the wheel? Every landing on it, by money round.

Published (Wikipedia, RULES.md "THE WILD CARD, AS THIS MODEL USES IT"): it sits over a space
in the first three rounds. A SPEND in Round 4 cannot test that, since a card collected earlier
can be spent then; a LANDING on its space can, because nothing can land on a card that is not
on the wheel. So this counts calls whose wedge is the Wild Card (`wedge == 'WC'`), hit (a
pickup, the first in its game) or miss, by the game's money-round number (wheel and Speed-Up
rounds, in order, as wild_card_decision.money_rounds), over broadcast games from S24, when the
card first appears. Each landing past Round 3 is listed, to be read against its recap.

    python3 math/check.py wild-card-rounds
"""
import collections
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import games as G  # noqa: E402
import load as L  # noqa: E402

MONEY_TYPES = ('wheel', 'speed_up')   # as wild_card_decision.py
FIRST_SEASON = 24                       # RULES.md: the Wild Card is an S24-onward mechanic


def main():
    drop = L.NON_BROADCAST | L.FAN_GAMES | L.UNAIRED
    games = [g for g in G.load_games()
             if g['episode_id'] not in drop and (g.get('season') or 0) >= FIRST_SEASON]
    landings = collections.Counter()        # (round n, kind)
    rounds_seen = collections.Counter()     # round n: games that have it
    by_era = collections.Counter()          # (era, round 1-3 or 4+, 'rounds' or 'landings')
    late = []
    for g in games:
        picked = False
        mr = [r for r in g['rounds'] if r['type'] in MONEY_TYPES]
        era = f"S{g['season']}" if g['season'] < 30 else "S30+"
        for n, r in enumerate(mr, 1):
            rounds_seen[n] += 1
            part = "1-3" if n <= 3 else "4+"
            by_era[era, part, 'rounds'] += 1
            for c in sorted(r['calls'], key=lambda c: c['seq']):
                if c.get('wedge') != 'WC':
                    continue
                if c['outcome'] == 'hit':
                    kind = 'repeat hit' if picked else 'pickup'
                    picked = True
                else:
                    kind = 'miss' if c['outcome'] == 'miss' else str(c['outcome'])
                landings[n, kind] += 1
                by_era[era, part, 'landings'] += 1
                if n > 3:
                    late.append((g['air_date'], g['season'], g['episode_id'], n, r['type'],
                                 r['label'], c['player'], c.get('letter'), kind))
    kinds = sorted({k for _, k in landings})
    print(f"Landings on the Wild Card's space, by money round, over {len(games):,} broadcast "
          f"games from S{FIRST_SEASON} (game summary)\n")
    print(f"{'round':>5}  {'games with it':>13}  " + "  ".join(f"{k:>10}" for k in kinds))
    for n in sorted(rounds_seen):
        print(f"{n:>5}  {rounds_seen[n]:>13,}  "
              + "  ".join(f"{landings[n, k]:>10,}" for k in kinds))
    print("\nBy season: landings on it / money rounds, in Rounds 1-3 and in Round 4 on")
    for era in sorted({e for e, _, _ in by_era}, key=lambda e: (len(e), e)):
        print(f"  {era:>5}  Rounds 1-3: {by_era[era, '1-3', 'landings']:>4,} / "
              f"{by_era[era, '1-3', 'rounds']:>6,}   Round 4 on: "
              f"{by_era[era, '4+', 'landings']:>3,} / {by_era[era, '4+', 'rounds']:>5,}")
    print(f"\nEvery landing past Round 3 ({len(late)}):")
    for row in sorted(late, key=lambda r: str(r[0])):
        print("  %s  S%s  ep%s  round %d (%s, %r)  %s %s  %s" % row)


if __name__ == "__main__":
    main()
