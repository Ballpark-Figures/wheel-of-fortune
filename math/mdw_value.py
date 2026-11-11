"""The Million Dollar Wedge's pickups and what a pickup is worth -- the special-wedges notebook's
cells "One row per pickup", "Kept to the end ... by the round", "Picked up on the first spin" and
"What a pickup is worth: the wedge's EV" (moved here from those cells 2026-11-10, unchanged, so
scene 18's data module reads the same numbers; the notebook cells now call this).

`value_steps` is the EV cell's computation: the million's present value as an annuity, less the
$100,000 envelope it replaces, times 1 in `envelopes`, times the bonus round win rate over the
last `bonus_years` years, times the chance the picker wins the game. `ev_table` is its per-round
table (the EV of a pickup = the value of reaching the bonus round with it x % kept and won).

`first_spin_ev` (added 2026-11-10, the user's go-ahead for scene 18): the same EV for a pickup on
the FIRST SPIN of the game, from the first-spin split's `kept and won` over its `pickups`.

`notebook_pickups()` rebuilds the notebook's pickups at its default settings, for a caller outside
the notebook.
"""
import pandas as pd

from bonus_analysis import board_matches_answer
from load import load_bonus_rounds

# the notebook's defaults (wedges.ipynb, cells 2 and mdw11)
MDW_PRIZE = 1_000_000
ANNUITY_YEARS = 20          # unconfirmed (one forum post); see the notebook's text
DISCOUNT_RATE = 0.05
FIRST_PAYMENT_NOW = True
REPLACED_ENVELOPE = 100_000
ENVELOPES = 24
BONUS_YEARS = 5


def mdw_table(games):
    """One row per Million Dollar Wedge pickup (`games.mdw_pickups`), with its game."""
    rows = [dict(episode_id=g['episode_id'], air_date=g['air_date'], winner=g['winner'],
                 round=p['wheel_round'], **{k: v for k, v in p.items() if k != 'wheel_round'})
            for g in games for p in g['mdw']]
    df = pd.DataFrame(rows)
    df['air_date'] = pd.to_datetime(df['air_date'])
    df['kept'] = df['end'] == 'kept'
    df['kept_and_won'] = df['kept'] & (df['holder'] == df['winner'])
    return df


def in_dates(df, start=None, end=None):
    if start is None and end is None:
        return df
    keep = df['air_date'].notna()
    if start is not None:
        keep &= df['air_date'] >= pd.Timestamp(start)
    if end is not None:
        keep &= df['air_date'] <= pd.Timestamp(end)
    print(f"{df.loc[df['air_date'].isna(), 'episode_id'].nunique():,} episode(s) with no air date left out by the date filter")
    return df[keep]


def wedge_table(df):
    g = df.groupby('round')
    t = pd.DataFrame({'pickups': g.size(), 'kept': g['kept'].sum(), 'kept and won': g['kept_and_won'].sum()})
    t.loc['all'] = t.sum()
    t['% kept'] = (100 * t['kept'] / t['pickups']).round(1)
    t['% kept and won'] = (100 * t['kept and won'] / t['pickups']).round(1)
    t['% won if kept'] = (100 * t['kept and won'] / t['kept']).round(1)
    t.index.name = 'wheel round picked up'
    return t


def first_spin_table(pickups):
    """`wedge_table` for round 1 split in two, first spin of the game and the rest of round 1;
    pickups where it is unknown whether they were the first spin are left out. Returns (table,
    round 1 pickups, unknown)."""
    r1 = pickups[pickups['round'] == 1]
    unknown = int(r1['first_spin'].isna().sum())
    known = r1[r1['first_spin'].notna()]
    split = wedge_table(known.assign(round=known['first_spin'].map({True: 'first spin', False: 'rest of round 1'})))
    split.index.name = 'round 1 pickup'
    return split, len(r1), unknown


def value_steps(pickups, prize=MDW_PRIZE, years=ANNUITY_YEARS, rate=DISCOUNT_RATE,
                first_now=FIRST_PAYMENT_NOW, replaced=REPLACED_ENVELOPE, envelopes=ENVELOPES,
                bonus_years=BONUS_YEARS):
    """The EV cell's steps: a dict of payment, pv, gain, per_spin, the bonus rounds (`recent`,
    `latest`), p_bonus, if_held (the worth of reaching the bonus round with it), p_game, and the
    steps table."""
    # 1. the million's present value
    payment = prize / years
    pv = payment * (1 - (1 + rate) ** -years) / rate
    if first_now:
        pv *= 1 + rate
    # 2.-3. the gain over the envelope it replaces, on the chance of landing on it
    gain = pv - replaced
    per_spin = gain / envelopes
    # 4. the chance of winning the bonus round, over the last bonus_years years of air dates
    br = load_bonus_rounds()
    br = br[[board_matches_answer(b, a) for b, a in zip(br['board_before'], br['answer'])]]
    br = br[br['outcome'].notna() & br['air_date'].notna()]
    latest = br['air_date'].max()
    recent = br[br['air_date'] > latest - pd.DateOffset(years=bonus_years)]
    p_bonus = (recent['outcome'] == 'bonus_win').mean()
    if_held = per_spin * p_bonus
    # 5. the chance the player who picks it up wins the game, wedge kept or not (all pickups)
    p_game = (pickups['holder'] == pickups['winner']).mean()

    steps = pd.DataFrame([
        ('$1,000,000 prize', prize),
        (f"present value: {years} payments of ${payment:,.0f} at {rate:.0%}, first "
         + ('now' if first_now else 'in a year'), pv),
        (f'less the ${replaced:,} envelope it replaces', gain),
        (f'times 1 in {envelopes} (lands on the envelope)', per_spin),
        (f"times the bonus round win rate, {p_bonus:.1%} ({int((recent['outcome'] == 'bonus_win').sum()):,} of "
         f"{len(recent):,}, {recent['air_date'].min():%Y-%m-%d} to {latest:%Y-%m-%d}): worth of reaching the bonus round with it",
         if_held),
        (f"times the chance the player who picks it up wins the game, {p_game:.1%} of {len(pickups):,} pickups, "
         f"wedge kept or not", if_held * p_game),
    ], columns=['step', '$']).set_index('step')
    return dict(payment=payment, pv=pv, gain=gain, per_spin=per_spin, recent=recent, latest=latest,
                p_bonus=p_bonus, if_held=if_held, p_game=p_game, steps=steps)


def ev_table(pickups, if_held, p_game):
    """6. adjusted to the chance the holder keeps it AND wins the game, by the round it was picked
    up in."""
    ev = wedge_table(pickups)[['pickups', 'kept and won', '% kept and won']]
    won_game = pickups.assign(w=pickups['holder'] == pickups['winner']).groupby('round')['w'].mean()
    won_game = pd.concat([won_game, pd.Series({'all': p_game})])
    ev.insert(1, '% won the game', (100 * won_game).round(1))
    ev['EV if it only had to be won $'] = (if_held * won_game).round(0)
    ev['EV of a pickup $'] = (if_held * ev['kept and won'] / ev['pickups']).round(0)
    return ev


def first_spin_ev(split, if_held):
    """The EV of a pickup on the first spin of the game: the worth of reaching the bonus round
    with it x the first-spin row's kept and won over its pickups (`first_spin_table`)."""
    row = split.loc['first spin']
    return if_held * row['kept and won'] / row['pickups']


def notebook_pickups(certain_only=False, start=None, end=None):
    """The notebook's pickups at its default settings (wedges.ipynb cells 1-3)."""
    from games import load_games, keep
    games = [g for g in load_games() if keep(g)]
    pickups = in_dates(mdw_table(games), start, end)
    if certain_only:
        pickups = pickups[~pickups['uncertain']]
    return pickups
