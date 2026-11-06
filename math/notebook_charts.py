"""Charts shared by the notebooks in `math/notebooks/`.

`success_by_share_shown` is the bonus notebook's "success rate by share of the puzzle
showing" bar graph, lifted out so the regular-play notebook draws the same chart. Its bars
are `success_by_band`, and the regular-play notebook's length split is
`length_quantile_groups`; both are also read by scene 06's data module.
"""

import matplotlib.pyplot as plt

SERIES_COLORS = ['#2a78d6', '#eb6834', '#1baf7a', '#4a3aa7',   # the bonus notebook's line colours
                 '#d6a32a', '#c94f8a', '#7a7a7a', '#8c5a2b']


def success_by_band(stats, bin_pct=5):
    """Success by `bin_pct`-wide band of filled / total (a fully revealed puzzle falls in the
    last band): a DataFrame indexed by band number, with `mean` (the success rate) and `size`."""
    share = 100 * stats['filled'] / stats['total']
    b = (share // bin_pct).clip(upper=100 // bin_pct - 1).astype(int)
    return stats.groupby(b)['success'].agg(['mean', 'size'])


def length_quantile_groups(stats, n):
    """`stats` split into the n-quantiles of puzzle length, the cuts taken over PUZZLES (one
    row per episode_id and round_label) and a puzzle on a cut going below it. Returns the cuts
    and a list of (k, part, n_puzzles), k from 0, one per quantile; a part is empty when two
    cuts fall on the same length."""
    puzzles = stats.drop_duplicates(['episode_id', 'round_label'])
    cuts = list(puzzles['total'].quantile([k / n for k in range(1, n)]))
    group = lambda t: sum((t > c).astype(int) for c in cuts)
    g_stats, g_puzzles = group(stats['total']), group(puzzles['total'])
    out = []
    for k in range(n):
        part = stats[g_stats == k]
        out.append((k, part, int((g_puzzles == k).sum())))
    return cuts, out


def success_by_share_shown(groups, title, xlabel, ylabel='% solved', unit='rounds', bin_pct=5,
                           show_counts=True, colors=None):
    """`groups` is a list of (label, stats), each `stats` a DataFrame with columns `filled`,
    `total` and `success` (bool). Each bar is a `bin_pct`-wide bin of filled / total (a fully
    revealed puzzle falls in the last bin); its height is the % of `success`, and the number
    above it is how many `unit` are in the bin (left off with `show_counts=False`). Several
    groups are drawn side by side. `colors` is one colour per group (default `SERIES_COLORS`,
    which holds eight; pass your own, e.g. from a colour map, for more or for ordered groups)."""
    fig, ax = plt.subplots(figsize=(12, 4.5))
    slot = bin_pct * 0.85 / len(groups)
    for g, (label, stats) in enumerate(groups):
        by_bin = success_by_band(stats, bin_pct)
        x = (by_bin.index * bin_pct + bin_pct / 2
             + (g - (len(groups) - 1) / 2) * slot)
        ax.bar(x, 100 * by_bin['mean'], width=slot * 0.92, color=(colors or SERIES_COLORS)[g],
               label=f'{label} ({len(stats):,} {unit})')
        for xi, m, n in zip(x, by_bin['mean'], by_bin['size']) if show_counts else ():
            ax.text(xi, 100 * m + 1.5, f'{n:,}', ha='center', va='bottom', fontsize=7,
                    color='#555', rotation=90 if len(groups) > 1 or bin_pct < 5 else 0)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 115)
    ax.set_xticks(range(0, 101, 10))
    ax.set_xticklabels([f'{t}%' for t in range(0, 101, 10)])
    ax.set_yticks(range(0, 101, 20))
    ax.set_yticklabels([f'{t}%' for t in range(0, 101, 20)])
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(f'{title} (numbers are {unit} per bar)' if show_counts else title)
    if len(groups) > 1:
        ax.legend(loc='upper left', frameon=False)
    ax.grid(axis='y', color='#ddd', linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    plt.show()
