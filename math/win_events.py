"""Win rates for things that happen in a game -- the prize-round notebook's table, and scene
11's numbers.

Everything comes from the game summary (`games.py`). Moved here unchanged from
`notebooks/prize_round.ipynb` on 2026-11-09, so that scene 11's data module can call it; the
notebook's table is unchanged, plus one row the user asked for that day, `Won a Triple
Toss-Up puzzle` (every Triple Toss-Up puzzle win one event, all three puzzles pooled).

- `select_games`: the games the table is over (seasons, USABLE, the theme filter).
- `events`: [(row, player, money)] for one game.
- `share`: a player's share of the win from the three totals.
- `tally`: the table's counts over the kept games; `table` makes the DataFrame.
"""
import collections
import re

import pandas as pd

from validate_extraction import TRIPLE_PER_PUZZLE
from reports.games import usable_ids

PRIZE_ROUND = re.compile(r'\bPP\b|PRIZE PUZZLE', re.I)
FRENZY = re.compile(r'FORTUNE FRENZY', re.I)
STAKE = re.compile(r'\$\s*(\d+)\s*K|\$\s*(\d),?000', re.I)

ORDER = ['Won the $1K toss-up', 'Won the $2K toss-up', 'Won Round 1', 'Won Round 2',
         'Won the Prize Puzzle round', 'Won Triple Toss-Up puzzle 1', 'Won Triple Toss-Up puzzle 2',
         'Won Triple Toss-Up puzzle 3', 'Won a Triple Toss-Up puzzle', 'Won a Fortune Frenzy puzzle',
         'Swept the Triple Toss-Up', 'Won the $3K toss-up',
         'Won Round 4', 'Won the Speed-Up', 'Picked up a prize wedge', 'Kept a prize wedge',
         'Picked up the Express', 'Declined the Express', 'Won the round on the Express']


def select_games(all_games, seasons, usable_only, theme_filter):
    """The broadcast games in `seasons` ((first, last), None open-ended), less those not
    USABLE (if `usable_only`) and theme weeks with unusual rules (if `theme_filter`). Returns
    (kept, games in the seasons, Counter of why the rest were left out)."""
    lo, hi = seasons
    in_seasons = [g for g in all_games if g['season'] is not None
                  and (lo is None or g['season'] >= lo) and (hi is None or g['season'] <= hi)]
    usable = usable_ids(all_games) if usable_only else None
    kept, dropped = [], collections.Counter()
    for g in in_seasons:
        if usable_only and g['episode_id'] not in usable:
            dropped['not USABLE'] += 1
        elif theme_filter and g['theme']['weird_rules']:
            dropped['theme week with unusual rules'] += 1
        else:
            kept.append(g)
    return kept, in_seasons, dropped


def total(t):
    if t is None:
        return 0
    return t['total'] if t.get('total') is not None else t.get('total_derived')


def round_money(r, who):
    b = (r['banked'] or {}).get(who)
    return ((b['cash'] or 0) + (b['prizes'] or 0)) if b else 0


def events(g):
    """[(row, player, money)] for one game. money: an amount moved whole to whoever gets the
    thing; (amount, keepers) when only the players in `keepers` would have banked it; None =
    no amount to move."""
    out, rounds = [], g['rounds']
    for r in rounds:
        if r['type'] in ('wheel', 'speed_up'):
            src = rounds[r['continued_by']] if r.get('continued_by') is not None else r
            who = src['solver']
            if not who:
                continue
            m = round_money(src, who)
            if PRIZE_ROUND.search(r['label']):
                out.append(('Won the Prize Puzzle round', who, m))
            elif r['type'] == 'wheel' and r['wheel_round'] in (1, 2, 4):
                out.append((f"Won Round {r['wheel_round']}", who, m))
            elif r['type'] == 'speed_up' and not r.get('continues_fragment'):
                out.append(('Won the Speed-Up', who, m))
        elif r['type'] == 'toss_up':
            if r.get('puzzles'):
                frenzy = FRENZY.search(r['label'])
                winners = []
                for i, pz in enumerate(r['puzzles'], 1):
                    w = [b.get('player') or b.get('team') for b in pz['buzzes'] if b.get('outcome') == 'correct_buzz']
                    if len(w) == 1 and w[0] in g['players']:
                        winners.append(w[0])
                if frenzy:
                    # a Fortune Frenzy puzzle's money: what the round banked them over the puzzles they won
                    for who in winners:
                        out.append(('Won a Fortune Frenzy puzzle', who, round_money(r, who) // winners.count(who)))
                    continue
                for i, who in enumerate(winners, 1):
                    out.append((f'Won Triple Toss-Up puzzle {i}', who, TRIPLE_PER_PUZZLE))
                    # the three puzzles pooled: every puzzle win one event (the user, 2026-11-09)
                    out.append(('Won a Triple Toss-Up puzzle', who, TRIPLE_PER_PUZZLE))
                if len(winners) == 3 and len(set(winners)) == 1:
                    out.append(('Swept the Triple Toss-Up', winners[0], round_money(r, winners[0])))
            elif r['banked'] and len(r['banked']) == 1 and 'tiebreak' not in r['label'].lower():
                (who, b), = r['banked'].items()
                m = STAKE.search(r['label'])
                stake = f"${m.group(1) or m.group(2)}K" if m else 'unlabelled'
                out.append((f'Won the {stake} toss-up', who, (b['cash'] or 0) + (b['prizes'] or 0)))
    for p in g['prize_wedges']:
        if p['uncertain']:
            continue
        # moved to another player: they get the prize only if THEY would have kept it --
        # they solved that round with no Bankrupt of theirs after the pickup
        calls = g['rounds'][p['round_index']]['calls']
        solves = [c['player'] for c in calls if c['outcome'] == 'solve']
        later = [c for c in calls if c['seq'] > p['call_seq'] and c['phase'] != 'speed_up']
        keeps = {s for s in solves[-1:] if not any(c['player'] == s and c['outcome'] == 'bankrupt' for c in later)}
        out.append(('Picked up a prize wedge', p['holder'], (p['worth'], keeps) if p['worth'] is not None else None))
        if p['end'] == 'kept':
            # moved to another player: the kept prize's worth; None when it cannot be told
            # apart from another prize won in the same round
            out.append(('Kept a prize wedge', p['holder'], p['worth']))
    for e in g['express']:
        if e['choice'] is None:
            continue
        out.append(('Picked up the Express', e['holder'], None))
        if e['choice'] == 'declined':
            out.append(('Declined the Express', e['holder'], None))
        elif e['ride'] == 'solved':
            out.append(('Won the round on the Express', e['holder'],
                        round_money(g['rounds'][e['round_index']], e['holder'])))
    return out


def share(tot, p):
    """p's share of the win: 1 if alone at the top, 1/k when k players tie for it, else 0."""
    best = max(tot.values())
    leaders = [q for q, v in tot.items() if v == best]
    return 1 / len(leaders) if p in leaders else 0


def totals(g):
    """{player: main-game total} for one game; None for a player with no total."""
    return {p: total(g['totals'].get(p)) for p in g['players']}


def moved_totals(tot, who, p, money):
    """The three totals with `money` (as `events` gives it) moved from `who` to `p`."""
    amount, keepers = money if isinstance(money, tuple) else (money, None)
    moved = dict(tot)
    if keepers is None or who in keepers:
        moved[who] -= amount
    if keepers is None or p in keepers:
        moved[p] += amount
    return moved


def tally(kept):
    """The table's counts over `kept`: (rows, agree, disagree, ties). rows[row] has n (times
    it happened), won (share of the win who did it got), cf_n / cf_won (the (event, player)
    reassignments and their wins) and unmoved (events with no amount to move)."""
    rows = collections.defaultdict(lambda: {'n': 0, 'won': 0, 'cf_n': 0, 'cf_won': 0, 'unmoved': 0})
    agree = disagree = ties = 0
    for g in kept:
        tot = totals(g)
        if any(v is None for v in tot.values()):
            continue
        best = max(tot.values())
        leaders = [p for p, v in tot.items() if v == best]
        if len(leaders) > 1:
            ties += 1
        elif g['winner'] is not None:
            agree += leaders[0] == g['winner']
            disagree += leaders[0] != g['winner']
        for row, who, money in events(g):
            if who not in tot:
                continue
            x = rows[row]
            x['n'] += 1
            x['won'] += share(tot, who)
            if money is None:
                x['unmoved'] += 1
                continue
            for p in g['players']:
                x['cf_n'] += 1
                x['cf_won'] += share(moved_totals(tot, who, p, money), p)
    return rows, agree, disagree, ties


def table(rows):
    """The table: one row per event, in ORDER, then any others alphabetically."""
    order = [r for r in ORDER if r in rows] + sorted(r for r in rows if r not in ORDER)
    return pd.DataFrame({
        'times': [rows[r]['n'] for r in order],
        '% who did it won the game': [round(100 * rows[r]['won'] / rows[r]['n'], 1) for r in order],
        '% win if given to each player': [round(100 * rows[r]['cf_won'] / rows[r]['cf_n'], 1) if rows[r]['cf_n'] else None for r in order],
    }, index=pd.Index(order, name='event'))
