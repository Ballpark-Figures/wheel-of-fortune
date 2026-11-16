"""Regular-play word patterns under every subset of a family of called letters -- for the
regular-play notebook (2026-10-28), after the bonus notebook's pattern tables.

A board depends on the SET of letters called, not their order, and a called letter that is not
in a word still matters: its blanks then rule that letter out. So `T__` with only T called and
`T__` with T and N called are different evidence (the second cannot be TON). For every subset
of `family` (the empty set included), every word of every puzzle shows a pattern: the called
letters where they are, `_` for every other letter, apostrophes and hyphens where they are.
Each pattern is read as a whole word, and as its 2-, 3- and 4-letter starts and endings when the
word has at least `min_affix` letters (`bonus_analysis.segments`), and, for each n in
`ngram_sizes`, as every INTERIOR RUN of n characters touching neither the word's first nor its last
character (`–T_–`). As in the bonus notebook, interior runs are judged second, per called set: an
occurrence wholly inside a word, start or ending that is predictable BY ITS WORD under that called
set (at least `min_count` appearances, the top word over `dominant_share`) is not counted (the TIN
in -TING), while other occurrences of the same run still count.

Per (called set, kind, pattern) with at least `min_count` appearances (`min_apostrophe` for a
pattern with an apostrophe, since those words are rare):
  - the WORDS behind it (the actual whole word, start or ending), most common first;
  - the NEXT LETTERS: for each letter not called, the share of the appearances whose blanks hold
    it, highest first.

The same pattern under different called sets is MERGED into one row when the sets "agree": the
same things over `dominant_share` (the same top word and/or the same top next letter, whatever
the shares; the user's rule, 2026-10-28), or, where neither has anything over it, the same top
word and top next letter each within `same_pts` points. Each row says which called sets it covers,
and the range of the predictable shares across them.

With `predictable_only` (the default, the user's choice), only PREDICTABLE rows are kept: the
top word, OR the top next letter, over `dominant_share` (a pattern whose words vary can still
all but promise one letter: `_____N_` is mostly -ING, so I and G). `predictable by` says which. Otherwise patterns with no blank are left out (nothing is
hidden), and so, unless `all_blank`, are
ALL-BLANK ones (no called letter showing: `___` with T called) that are not predictable; they are
common and split into many rows as each ruled-out letter shifts their shares. A predictable one
(`_'_` is I'M) is kept, which is how every empty-set row gets in. Under the EMPTY set a pattern is only
kept when its top word is over `dominant_share` (the user's rule: no letter called says little,
except in shapes like `_'_`).
"""
import itertools
from collections import Counter, defaultdict

import pandas as pd

from bonus_analysis import DASH, answer_words, letter_count, segments_with_containers, table_name

KINDS = [('whole', 0)] + [('end', n) for n in (2, 3, 4)] + [('start', n) for n in (2, 3, 4)]


def board_pattern(word, called):
    return ''.join(ch if (not ch.isalpha() or ch in called) else '_' for ch in word)


def subsets(family):
    return [frozenset(c) for r in range(len(family) + 1) for c in itertools.combinations(family, r)]


def _hidden(key, actual):
    return tuple({w for p, w in zip(key.strip(DASH), actual) if p == '_'})


def _add(cell, actual, hidden, n_word):
    cell[0] += n_word
    cell[1][actual] += n_word
    nxt = cell[2]
    for letter in hidden:
        nxt[letter] += n_word


def _min_for(key, min_count, min_apostrophe):
    return min_apostrophe if min_apostrophe is not None and "'" in key else min_count


def count_patterns(answers, family, min_affix, ngram_sizes=(), min_count=0, min_apostrophe=None,
                   dominant_share=1.0, called_sets=None):
    """{(called, kind, n, key): [appearances, Counter(actual), Counter(next letter)]}, interior
    runs included, less their occurrences inside a predictable word, start or ending (module doc).
    `called_sets` (an iterable of letter sets) replaces every subset of `family` when given
    (letter_patterns.py: one called letter at a time)."""
    words = Counter(w for a in answers for w in answer_words(a) or [] if any(ch.isalpha() for ch in w))
    sets = subsets(family) if called_sets is None else [frozenset(c) for c in called_sets]
    out = defaultdict(lambda: [0, Counter(), Counter()])
    inner = defaultdict(int)          # (called, kind, n, key, actual, inside, hidden) -> appearances
    for word, n_word in words.items():
        letters = set(word)
        segs_by = {}                  # the board only depends on the called letters IN the word
        for called in sets:
            seen = called & letters
            segs = segs_by.get(seen)
            if segs is None:
                segs = segs_by[seen] = [
                    (kind, n, key, actual, inside, _hidden(key, actual))
                    for kind, n, key, actual, _, inside in segments_with_containers(
                        board_pattern(word, called), word, min_affix, ngram_sizes)
                    if '_' in key]
            for kind, n, key, actual, inside, hidden in segs:
                if kind == 'interior':
                    inner[called, kind, n, key, actual, inside, hidden] += n_word
                else:
                    _add(out[called, kind, n, key], actual, hidden, n_word)
    predictable = set()
    for (called, kind, n, key), (total, actual, _) in out.items():
        if total >= _min_for(key, min_count, min_apostrophe) and max(actual.values()) > dominant_share * total:
            predictable.add((called, (kind, n), key))
    for (called, kind, n, key, actual, inside, hidden), n_word in inner.items():
        if inside and any((called, kn, k) in predictable for kn, k in inside):
            continue
        _add(out[called, kind, n, key], actual, hidden, n_word)
    return out


def pattern_counts(answers, called, kind, n, key, min_affix=6, not_first=False):
    """Counter(actual) of EVERY appearance of one pattern under one called set: what the
    whole word, start or ending (`kind`, `n`, as in KINDS) behind `key` actually was, with no
    threshold and no cut to the top few, for a full pie of the cases. Counted exactly as
    `count_patterns` counts a whole word, start or ending (same words, same `min_affix`).
    `not_first` leaves out each puzzle's first word (the first with a letter in it)."""
    called = frozenset(called)
    words = Counter()
    for a in answers:
        ws = [w for w in answer_words(a) or [] if any(ch.isalpha() for ch in w)]
        words.update(ws[1:] if not_first else ws)
    out = Counter()
    for word, n_word in words.items():
        for k, m, kk, actual, _, _ in segments_with_containers(board_pattern(word, called), word,
                                                               min_affix):
            if (k, m, kk) == (kind, n, key):
                out[actual] += n_word
    return out


def _top(counter, total):
    if not counter:
        return None, 0.0
    value, n = min(counter.items(), key=lambda kv: (-kv[1], kv[0]))
    return value, 100 * n / total


def _agree(a, b, same_pts, dominant_pct):
    (va, pa), (vb, pb) = a, b
    return va == vb and (abs(pa - pb) <= same_pts or (pa >= dominant_pct and pb >= dominant_pct))


def _over(cell, dominant_pct):
    """What is over the threshold in a cell: the top word and/or the top next letter."""
    word, nxt = cell[4], cell[5]
    return frozenset([('word', word[0])] * (word[1] > dominant_pct) + [('next', nxt[0])] * (nxt[1] > dominant_pct))


def _same(a, b, same_pts, dominant_pct):
    """Two called sets read the same for a pattern when the same things are over the threshold
    (the same top word, and/or the same top next letter; the user's rule, 2026-10-28). Where
    neither has anything over it, the same top word and top next letter, each within
    `same_pts` points."""
    oa, ob = _over(a, dominant_pct), _over(b, dominant_pct)
    if oa or ob:
        return oa == ob
    return _agree(a[4], b[4], same_pts, dominant_pct) and _agree(a[5], b[5], same_pts, dominant_pct)


def _describe(called_sets, shown, family):
    """The family letters beyond the shown ones that DON'T MATTER (calling them or not never
    leaves the group); and for the rest, which combinations of them the group covers, e.g.
    'none; L; S' = none of them called, or only L, or only S."""
    others = [l for l in family if l not in shown]
    group = set(called_sets)
    free = [l for l in others if all((s ^ {l}) in group for s in group)]
    fixed = [l for l in others if l not in free]
    combos = sorted({''.join(sorted(s & set(fixed), key=family.index)) for s in group},
                    key=lambda c: (len(c), c))
    return ''.join(free), '; '.join(c or 'none' for c in combos), fixed


def build_tables(answers, family, min_affix=6, min_count=300, max_words=5, n_next=3,
                 same_pts=5, dominant_share=0.75, all_blank=False, min_apostrophe=None,
                 predictable_only=True, ngram_sizes=()):
    """{table name: DataFrame}, one row per merged group of called sets per pattern; and how
    many rows were hidden as ALL-BLANK (no called letter in the pattern) unless `all_blank`.
    A pattern with an apostrophe needs `min_apostrophe` appearances instead of `min_count`
    (apostrophe words are rare); None uses `min_count` for them too. With `predictable_only`
    (the user's choice, 2026-10-28), only PREDICTABLE rows are kept -- the top word OR the top
    next letter over `dominant_share` -- and how many others were dropped is counted too."""
    family = list(family)
    dominant_pct = 100 * dominant_share
    counts = count_patterns(answers, family, min_affix, ngram_sizes, min_count, min_apostrophe,
                            dominant_share)
    by_pattern = defaultdict(list)
    for (called, kind, n, key), (total, actual, nxt) in counts.items():
        if total < _min_for(key, min_count, min_apostrophe):
            continue
        word = _top(actual, total)
        if not called and word[1] <= dominant_pct:
            continue
        by_pattern[kind, n, key].append((called, total, actual, nxt, word, _top(nxt, total)))

    tables, hidden, unpredictable = {}, Counter(), Counter()
    for kind, n in KINDS + [('interior', n) for n in ngram_sizes]:
        rows = []
        for (k2, n2, key), cells in by_pattern.items():
            if (k2, n2) != (kind, n):
                continue
            shown = {ch for ch in key if ch.isalpha()}
            cells.sort(key=lambda c: (len(c[0]), [family.index(l) for l in sorted(c[0], key=family.index)]))
            groups = []
            for c in cells:
                for g in groups:
                    if _same(g[0], c, same_pts, dominant_pct):
                        g.append(c)
                        break
                else:
                    groups.append([c])
            if not all_blank and not any(ch.isalpha() for ch in key):
                kept = [g for g in groups if g[0][4][1] > dominant_pct or g[0][5][1] > dominant_pct]
                hidden[table_name(kind, n, min_affix)] += len(groups) - len(kept)
                groups = kept
            if predictable_only:
                kept = [g for g in groups if g[0][4][1] > dominant_pct or g[0][5][1] > dominant_pct]
                unpredictable[table_name(kind, n, min_affix)] += len(groups) - len(kept)
                groups = kept
            for g in groups:
                called, total, actual, nxt, word, _ = g[0]
                free, combos, fixed = _describe([c[0] for c in g], shown, family)
                row = {'pattern': key, 'letters': letter_count(key) if kind == 'whole' else None,
                       'shown': ''.join(sorted(shown, key=lambda l: family.index(l) if l in family else 99)),
                       "doesn't matter": free,
                       'other letters that matter': ''.join(fixed),
                       'of those, called': combos if fixed else '',
                       'called sets': len(g), 'appearances': total,
                       'predictable': word[1] > dominant_pct or g[0][5][1] > dominant_pct,
                       'predictable by': ' & '.join(x for x, ok in (('word', word[1] > dominant_pct),
                                                                    ('next letter', g[0][5][1] > dominant_pct)) if ok)}
                for what, i in (('word', 4), ('next letter', 5)):
                    shares = [c[i][1] for c in g if c[i][1] > dominant_pct]
                    row[f'{what} % range'] = (f'{min(shares):.1f}-{max(shares):.1f}' if len(g) > 1 else f'{shares[0]:.1f}') if shares else ''
                letters = sorted(nxt.items(), key=lambda kv: (-kv[1], kv[0]))[:n_next]
                for i in range(n_next):
                    row[f'next{i + 1}'] = letters[i][0] if i < len(letters) else ''
                    row[f'next{i + 1} %'] = round(100 * letters[i][1] / total, 1) if i < len(letters) else None
                ranked = sorted(actual.items(), key=lambda kv: (-kv[1], kv[0]))[:max_words]
                for i in range(max_words):
                    row[f'word{i + 1}'] = ranked[i][0] if i < len(ranked) else ''
                    row[f'pct{i + 1}'] = round(100 * ranked[i][1] / total, 1) if i < len(ranked) else None
                rows.append(row)
        t = pd.DataFrame(rows)
        if not t.empty:
            t = t.sort_values(['appearances', 'pattern'], ascending=[False, True]).reset_index(drop=True)
            if kind != 'whole':
                t = t.drop(columns='letters')
        tables[table_name(kind, n, min_affix)] = t
    return tables, hidden, unpredictable
