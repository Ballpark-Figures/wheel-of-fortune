"""Success by how much of the board is vowels and how much consonants -- shared by the
regular-play and final-spin notebooks.

Every function takes `stats`: one row per unit of success (a regular-play ATTEMPT, a final-spin
TURN), with
  filled, total     letters filled in on the board then, and the puzzle's letters
  success           True / False
  vowels_shown      different vowels showing then (from `vowel_state`)
  vowels_guessed    different vowels called in the round before then
  vowel_filled      letter spaces filled with vowels then
and `unit`, the plural noun printed for a row ('attempts', 'turns').

Moved here from the regular-play notebook on 2026-10-22, when the final-spin notebook needed
the same analysis; the regular-play output is unchanged.
"""
import numpy as np
import pandas as pd

VOWEL_SET = set('AEIOU')
FOUND = ('hit', 'buy_vowel_hit')


def pct_label(k):
    return f'{5 * k}-{5 * k + 5}%'


def band5(share):
    return (share // 5).clip(upper=19).astype(int)


def vowel_state(df):
    """Per call (indexed as `df`): vowels_shown, vowels_guessed, vowel_filled BEFORE it in its round.

    `df` holds every call of each round it covers, in any order (sorted here by `seq`), with
    `letter`, `outcome` and `answer`. A vowel is SHOWING once a call found it (a correct vowel or
    a bought vowel that was there); GUESSED once any call named it."""
    shown_n, guessed_n, spaces = {}, {}, {}
    for _, r in df.sort_values('seq').groupby(['episode_id', 'round_label'], sort=False):
        answer = str(r['answer'].iat[0]).upper()
        shown, guessed = set(), set()
        for idx, letter, outcome in zip(r.index, r['letter'], r['outcome']):
            shown_n[idx], guessed_n[idx] = len(shown), len(guessed)
            spaces[idx] = sum(answer.count(v) for v in shown)
            v = str(letter).upper() if isinstance(letter, str) else ''
            if v in VOWEL_SET:
                guessed.add(v)
                if outcome in FOUND:
                    shown.add(v)
    return pd.DataFrame({'vowels_shown': pd.Series(shown_n), 'vowels_guessed': pd.Series(guessed_n),
                         'vowel_filled': pd.Series(spaces)})


def show_vowel_counts(stats, xlabel, unit):
    """Success by share filled in, one series per number of unique vowels filled in, then
    guessed; with a table of the 0-vowel series' bars."""
    from IPython.display import display
    from notebook_charts import success_by_share_shown
    for col, name in (('vowels_shown', 'unique vowels filled in'), ('vowels_guessed', 'unique vowels guessed')):
        groups = []
        for k in range(6):
            part = stats[stats[col] == k]
            if not part.empty:
                groups.append((f'{k} {name}', part))
        print(f'{name}: ' + ', '.join(f'{lbl.split()[0]}: {len(g):,} {unit}' for lbl, g in groups))
        success_by_share_shown(groups, f'By {name}', xlabel, ylabel='% success', unit=unit, show_counts=False)
        zero = stats[stats[col] == 0]
        if not zero.empty:
            b = band5(100 * zero['filled'] / zero['total'])
            bars = zero.groupby(b)['success'].agg(**{unit: 'size', 'pct_success': 'mean'})
            bars['pct_success'] = (100 * bars['pct_success']).round(1)
            bars.index = [pct_label(k) for k in bars.index]
            bars.index.name = 'share filled in'
            print(f'0 {name}: {unit} in each bar')
            display(bars)


def with_consonants(stats):
    """`stats` with `consonant_filled`: the letter spaces filled with consonants."""
    return stats.assign(consonant_filled=stats['filled'] - stats['vowel_filled'])


def show_mix_charts(stats, xlabel, unit):
    """Success by share filled in, one bar per band of the share filled in with vowels, then
    consonants; each with a table of how many are in every cell. Returns `stats` with
    `consonant_filled` added."""
    import matplotlib.pyplot as plt
    from IPython.display import display
    from notebook_charts import success_by_share_shown
    vs = with_consonants(stats)
    tband = band5(100 * vs['filled'] / vs['total'])
    cmap = plt.get_cmap('viridis_r')
    for col, kind in (('vowel_filled', 'vowels'), ('consonant_filled', 'consonants')):
        band = band5(100 * vs[col] / vs['total'])
        bands = sorted(band.unique())
        colors = [cmap(0.1 + 0.85 * i / max(1, len(bands) - 1)) for i in range(len(bands))]
        groups = [(f'{pct_label(k)} {kind}', vs[band == k]) for k in bands]
        print(f'\nshare filled in with {kind}: ' + ', '.join(f'{lbl}: {len(g):,}' for lbl, g in groups))
        success_by_share_shown(groups, f'By share filled in, split by share filled in with {kind} ({len(vs):,} {unit})',
                               xlabel, ylabel='% success', unit=unit, show_counts=False, colors=colors)
        n = pd.crosstab(tband, band)
        n.index = [pct_label(k) for k in n.index]
        n.columns = [pct_label(k) for k in n.columns]
        n.index.name = 'share filled in'
        n.columns.name = f'share filled in with {kind}'
        print(unit.capitalize())
        with pd.option_context('display.width', 250, 'display.max_columns', None):
            display(n.replace(0, ''))
    return vs


def _shade(pct, cmap):
    return (pct.style.background_gradient(cmap=cmap, vmin=0, vmax=100, axis=None)
            .format('{:.1f}', na_rep='').highlight_null(color='white'))


def cv_frame(vs):
    """`vs` with the 5% bands of the share filled in with consonants and with vowels (`cband`,
    `vband`) and the shares themselves (`consonant_pct`, `vowel_pct`) added."""
    return vs.assign(cband=band5(100 * vs['consonant_filled'] / vs['total']),
                     vband=band5(100 * vs['vowel_filled'] / vs['total']),
                     vowel_pct=100 * vs['vowel_filled'] / vs['total'],
                     consonant_pct=100 * vs['consonant_filled'] / vs['total'])


def cv_cells(cv):
    """Per (cband, vband) cell of `cv_frame`: the success rate (0-1, `mean`) and the count
    (`size`), cells with no rows left out."""
    return cv.groupby(['cband', 'vband'])['success'].agg(['mean', 'size'])


def joint_fits(cv):
    """The two logistic regressions of success over every row of `cv_frame`: `main` on the
    shares filled in with vowels and consonants (`v`, `c`, percentage points), and `total` on
    their sum alone (`t`), which is `main` with the two slopes forced equal."""
    import statsmodels.api as sm
    X = pd.DataFrame({'v': cv['vowel_pct'], 'c': cv['consonant_pct']})
    y = cv['success'].astype(int)
    main = sm.Logit(y, sm.add_constant(X)).fit(disp=False)
    total = sm.Logit(y, sm.add_constant((X['v'] + X['c']).rename('t'))).fit(disp=False)
    return main, total


def show_cv_table(vs, unit, cmap):
    """The table: rows the share filled in with consonants, columns with vowels (5% bands),
    each cell the % success, shaded; and a count table. Returns `cv`, `vs` with the bands
    (`cband`, `vband`) and the shares (`vowel_pct`, `consonant_pct`) added."""
    from IPython.display import display
    cv = cv_frame(vs)
    pct = (100 * cv.pivot_table(index='cband', columns='vband', values='success', aggfunc='mean')).round(1)
    n = cv.pivot_table(index='cband', columns='vband', values='success', aggfunc='size').astype('Int64')
    n = n.reindex(index=pct.index, columns=pct.columns)
    for t in (pct, n):
        t.index = [pct_label(k) for k in t.index]
        t.columns = [pct_label(k) for k in t.columns]
        t.index.name = 'share filled in with consonants'
        t.columns.name = 'share filled in with vowels'
    print(f'\n% success by share filled in with consonants and with vowels ({len(cv):,} {unit})')
    with pd.option_context('display.width', 250, 'display.max_columns', None):
        display(_shade(pct, cmap))
        print(unit.capitalize())
        display(n.astype(object).fillna(''))
    return cv


def fifty_points(cv, group_col, x_col, group_name, unit, min_n=50):
    """One logistic regression of success on `x_col` per band of `group_col`, and its 50% point."""
    import statsmodels.api as sm
    rows = []
    for k, d in cv.groupby(group_col):
        row = {group_name: pct_label(k), unit: len(d), 'success %': round(100 * d['success'].mean(), 1),
               'x range': f"{d[x_col].min():.0f}-{d[x_col].max():.0f}%"}
        y = d['success'].astype(int)
        if len(d) < min_n or y.nunique() < 2:
            row['note'] = f'not fitted (too few {unit})' if len(d) < min_n else 'not fitted (all one outcome)'
            rows.append(row)
            continue
        try:
            fit = sm.Logit(y, sm.add_constant(d[x_col])).fit(disp=False)
        except Exception as e:
            row['note'] = f'fit failed: {type(e).__name__}'
            rows.append(row)
            continue
        b0, b1 = fit.params['const'], fit.params[x_col]
        x50 = -b0 / b1 if b1 else np.nan
        row.update({'slope per pt': round(b1, 4), 'slope p': float(f'{fit.pvalues[x_col]:.2g}'),
                    '50% point': round(x50, 1)})
        if not (d[x_col].min() <= x50 <= d[x_col].max()):
            row['note'] = 'extrapolated: outside the range this band spans'
        rows.append(row)
    out = pd.DataFrame(rows).set_index(group_name)
    return out.reindex(columns=[unit, 'success %', 'x range', 'slope per pt', 'slope p', '50% point', 'note'])


def show_fifty_points(cv, unit, min_n=50):
    from IPython.display import display
    with pd.option_context('display.width', 250, 'display.max_columns', None):
        print('Each ROW (share filled in with consonants): 50% point in the share filled in with VOWELS')
        display(fifty_points(cv, 'cband', 'vowel_pct', 'share filled in with consonants', unit, min_n).fillna(''))
        print('Each COLUMN (share filled in with vowels): 50% point in the share filled in with CONSONANTS')
        display(fifty_points(cv, 'vband', 'consonant_pct', 'share filled in with vowels', unit, min_n).fillna(''))


def show_joint(cv, unit, cmap, min_n=50):
    """1. one logistic regression over every row on both shares, without and with their
    interaction; the exchange rate and the model's 50% line. 2. success at equal totals by how
    vowel-heavy the filled-in letters are."""
    import statsmodels.api as sm
    from IPython.display import display
    X = pd.DataFrame({'v': cv['vowel_pct'], 'c': cv['consonant_pct']})
    y = cv['success'].astype(int)
    main, total = joint_fits(cv)
    inter = sm.Logit(y, sm.add_constant(X.assign(vc=X['v'] * X['c']))).fit(disp=False)

    bv, bc = main.params['v'], main.params['c']
    cov = main.cov_params()
    rate = bc / bv
    grad = np.array([-bc / bv ** 2, 1 / bv])            # d(rate)/d(b_v, b_c)
    se = float(np.sqrt(grad @ cov.loc[['v', 'c'], ['v', 'c']].to_numpy() @ grad))
    print(f'{len(cv):,} {unit}.')
    print(f'Without the interaction: b_v = {bv:.4f}, b_c = {bc:.4f} per point; one point of consonants is worth '
          f'{rate:.2f} points of vowels (95% interval {rate - 1.96 * se:.2f} to {rate + 1.96 * se:.2f}).')
    a, iv, ic, ivc = (inter.params[k] for k in ('const', 'v', 'c', 'vc'))
    print(f"With it: b_vc = {ivc:.5f} (p = {inter.pvalues['vc']:.2g}); likelihood-ratio test of the interaction: "
          f"chi2 = {2 * (inter.llf - main.llf):.1f} on 1 df.")

    # Without the split: the share filled in, t = v + c, alone. It is the model above with b_v = b_c,
    # so the likelihood-ratio test of the split is a test of the two slopes being equal.
    ta, tb = total.params['const'], total.params['t']
    t50 = -ta / tb
    grad = np.array([-1 / tb, ta / tb ** 2])            # d(t50)/d(a, b)
    t50_se = float(np.sqrt(grad @ total.cov_params().to_numpy() @ grad))
    split_chi2 = 2 * (main.llf - total.llf)
    from scipy.stats import chi2
    print(f"Without the split (t = share filled in, v + c): a = {ta:.4f}, b = {tb:.4f} per point "
          f"(p = {total.pvalues['t']:.2g}); 50% at {t50:.1f}% filled in (95% interval "
          f"{t50 - 1.96 * t50_se:.1f} to {t50 + 1.96 * t50_se:.1f}). Likelihood-ratio test of the split "
          f"(b_v = b_c): chi2 = {split_chi2:.1f} on 1 df, p = {chi2.sf(split_chi2, 1):.2g}.")

    rows = []
    for k in sorted(cv['cband'].unique()):
        c_mid = 5 * k + 2.5
        v50 = -(a + ic * c_mid) / (iv + ivc * c_mid) if (iv + ivc * c_mid) else np.nan
        local = (ic + ivc * v50) / (iv + ivc * c_mid) if np.isfinite(v50) else np.nan
        d = cv[cv['cband'] == k]
        rows.append({'share filled in with consonants': pct_label(k), unit: len(d),
                     'model 50% point (vowels)': round(v50, 1),
                     'exchange rate there': round(local, 2),
                     'vowel range in this band': f"{d['vowel_pct'].min():.0f}-{d['vowel_pct'].max():.0f}%"})
    line = pd.DataFrame(rows).set_index('share filled in with consonants')
    per_row = fifty_points(cv, 'cband', 'vowel_pct', 'share filled in with consonants', unit, min_n)['50% point']
    line['per-row fit 50% point'] = per_row.reindex(line.index)
    print('\nThe interaction model\'s 50% line (vowel share where success is 50%, at the middle of each consonant band);'
          ' the exchange rate is the line\'s local slope, consonant points to vowel points')
    with pd.option_context('display.width', 250, 'display.max_columns', None):
        display(line.fillna(''))

    eq = cv[cv['filled'] > 0].copy()
    eq['tband'] = band5(100 * eq['filled'] / eq['total'])
    eq['vmix'] = (100 * eq['vowel_filled'] / eq['filled'] // 20).clip(upper=4).astype(int)
    mix_label = lambda k: f'{20 * k}-{20 * k + 20}%'
    pct = (100 * eq.pivot_table(index='tband', columns='vmix', values='success', aggfunc='mean')).round(1)
    n = eq.pivot_table(index='tband', columns='vmix', values='success', aggfunc='size').astype('Int64')
    n = n.reindex(index=pct.index, columns=pct.columns)
    for t in (pct, n):
        t.index = [pct_label(k) for k in t.index]
        t.columns = [mix_label(k) for k in t.columns]
        t.index.name = 'share filled in (total)'
        t.columns.name = 'vowels as a share of what is filled in'
    print(f"\n% success at equal totals, by how vowel-heavy the filled-in letters are ({len(eq):,} {unit}; "
          f"{len(cv) - len(eq):,} with nothing filled in left out)")
    with pd.option_context('display.width', 250, 'display.max_columns', None):
        display(_shade(pct, cmap))
        print(unit.capitalize())
        display(n.astype(object).fillna(''))
