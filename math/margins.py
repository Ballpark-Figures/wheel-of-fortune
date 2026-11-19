"""Win rate by score margin -- shared by the regular-play and final-spin notebooks.

A player's MARGIN at some point in a game is their score minus an opponent's: the
HIGHER-ranked opponent (the one of the two with more money) and the LOWER-ranked one.
Margins are put in $1,000 bands centred on 0 (-$500 to $500, $500 to $1,500, ...; a margin
exactly on a boundary goes in the band above), pooled beyond +/-`limit`.

WON is the highest main-game total at the end, the prize-round notebook's definition; a
tie at the top splits the win among the tied players.

Every score here is read from the game summary (`games.py`): a player's score before a round
is what they banked in the rounds before it (cash plus the prize worths the round records),
toss-ups included.
"""

import pandas as pd


def final_total(t):
    """A player's main-game total, a worth backed out of the final line included."""
    if t is None:
        return None
    return t['total'] if t.get('total') is not None else t.get('total_derived')


def banked(r, p):
    """What player `p` banked in round `r`: cash plus the prize worths it records."""
    b = (r['banked'] or {}).get(p)
    return ((b['cash'] or 0) + (b['prizes'] or 0)) if b else 0


def scores_before(g, index):
    """{player: score} entering round `index` of game `g`."""
    score = {p: 0 for p in g['players']}
    for r in g['rounds'][:index]:
        if r['type'] != 'bonus':
            for p in score:
                score[p] += banked(r, p)
    return score


def winners(g):
    """{player: share of the win} for a game whose three totals are all known, else None."""
    tot = {p: final_total(g['totals'].get(p)) for p in g['players']}
    if len(tot) != 3 or any(v is None for v in tot.values()):
        return None
    best = max(tot.values())
    leaders = [p for p, v in tot.items() if v == best]
    return {p: (1 / len(leaders) if p in leaders else 0) for p in tot}


def band(m, limit):
    lim = limit // 1000
    return max(-lim, min(lim, int((m + 500) // 1000)))


def band_label(k, limit):
    lim = limit // 1000
    lo, hi = 1000 * k - 500, 1000 * k + 500
    if k == lim:
        return f'{lo:+,} or more'
    if k == -lim:
        return f'below {hi:+,}'
    return f'{lo:+,} to {hi:+,}'


def raw_observations(score, share):
    """[(margin to the higher-ranked, margin to the lower-ranked, won share)] in dollars, unbanded,
    for each of the three players at one point."""
    out = []
    for p in score:
        a, b = sorted((score[q] for q in score if q != p), reverse=True)
        out.append((score[p] - a, score[p] - b, share[p]))
    return out


POINTS = ['Round 1', 'Round 2', 'Round 3', 'Triple Toss-Up', 'Round 4']


def checkpoints(g):
    """{point: index of the round it comes before} for the points this game reaches.
    regular.ipynb's cell 16 `checkpoints`, moved here unchanged 2026-11-18 for the bonus
    video's cards."""
    out, n = {}, 0
    for i, r in enumerate(g['rounds']):
        point = None
        if r['type'] == 'wheel' or (r['type'] == 'speed_up' and not r.get('continues_fragment')):
            n += 1
            point = f'Round {n}' if n <= 4 else None
        elif r['type'] == 'toss_up' and r.get('puzzles') and 'FRENZY' not in r['label'].upper():
            point = 'Triple Toss-Up'
        if point and point not in out:
            out[point] = i
    return out


def margin_logits(games, points=POINTS, min_band=30, band_range=10):
    """{point: {'players', 'a', 'b', 'bands': [(band k, won rate, players)]}}: regular.ipynb
    cell 18's logistic fit of winning the game on the margin to the higher-ranked opponent
    (in $1,000s, unpooled), and the measured win rate of each $1,000 band within
    +/-`band_range` holding at least `min_band` players, as its chart draws them. Moved here
    unchanged 2026-11-18 for the bonus video's cards."""
    import statsmodels.api as sm
    raw = {pt: [] for pt in points}
    for g in games:
        share = winners(g)
        if share is None:
            continue
        for pt, i in checkpoints(g).items():
            if pt in raw:
                raw[pt] += raw_observations(scores_before(g, i), share)
    out = {}
    for pt in points:
        d = pd.DataFrame(raw[pt], columns=['higher', 'lower', 'won'])
        X = sm.add_constant(d['higher'] / 1000)
        fit = sm.GLM(d['won'], X, family=sm.families.Binomial()).fit()
        a, b = fit.params
        bands = d.assign(band=((d['higher'] + 500) // 1000).astype(int))
        bands = bands[bands['band'].abs() <= band_range].groupby('band')['won'].agg(['mean', 'size'])
        bands = bands[bands['size'] >= min_band]
        out[pt] = {'players': len(d), 'a': float(a), 'b': float(b),
                   'bands': [(int(k), float(r['mean']), int(r['size'])) for k, r in bands.iterrows()]}
    return out


def observations(score, share, limit):
    """[(higher band, lower band, won share)] for each of the three players at one point."""
    return [(band(hi, limit), band(lo, limit), s) for hi, lo, s in raw_observations(score, share)]


def _shade(pct):
    return (pct.style.background_gradient(cmap='Reds', vmin=0, vmax=100, axis=None)
            .format('{:.1f}', na_rep='').highlight_null(color='white'))


def show_margin_table(obs, title, limit):
    """The 2D table: rows the margin to the higher-ranked opponent, columns to the lower-ranked
    one, each cell the % who won, shaded white to red; and a count table under it."""
    from IPython.display import display
    d = pd.DataFrame(obs, columns=['higher', 'lower', 'won'])
    if d.empty:
        print(f'{title}: no games')
        return
    pct = 100 * d.pivot_table(index='higher', columns='lower', values='won', aggfunc='mean')
    n = d.pivot_table(index='higher', columns='lower', values='won', aggfunc='size').astype('Int64')
    pct = pct.sort_index(ascending=False)
    n = n.reindex(index=pct.index, columns=pct.columns)
    for t in (pct, n):
        t.index = [band_label(k, limit) for k in t.index]
        t.columns = [band_label(k, limit) for k in t.columns]
        t.index.name = 'margin to the higher-ranked opponent'
        t.columns.name = 'margin to the lower-ranked opponent'
    print(f'\n{title}: {len(d) // 3:,} games, {len(d):,} players -- % who won the game')
    display(_shade(pct))
    print('Players')
    display(n.astype(object).fillna(''))


def show_margin_columns(obs_by_point, limit, title, column=lambda pt: pt):
    """One table: a row per band of the margin to the HIGHER-ranked opponent alone, a column
    per point (`obs_by_point` is {point: observations}, in column order)."""
    from IPython.display import display
    d = pd.DataFrame([(pt, h, w) for pt, obs in obs_by_point.items() for h, _, w in obs],
                     columns=['point', 'higher', 'won'])
    if d.empty:
        print(f'{title}: no games')
        return
    pct = 100 * d.pivot_table(index='higher', columns='point', values='won', aggfunc='mean')
    n = d.pivot_table(index='higher', columns='point', values='won', aggfunc='size').astype('Int64')
    cols = [pt for pt in obs_by_point if pt in pct.columns]
    pct = pct.reindex(columns=cols).sort_index(ascending=False)
    n = n.reindex(index=pct.index, columns=cols)
    for t in (pct, n):
        t.index = [band_label(k, limit) for k in t.index]
        t.columns = [column(pt) for pt in cols]
        t.index.name = 'margin to the higher-ranked opponent'
    print(f'\n{title} -- % who won the game')
    display(_shade(pct))
    print('Players')
    display(n.astype(object).fillna(''))
