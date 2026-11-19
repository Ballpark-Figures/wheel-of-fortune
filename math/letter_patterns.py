"""Letter patterns that depend on little: for `letter_patterns.ipynb` (2026-11-16).

Two things, both over every word of every puzzle (a word counted once per time it appears):

1. LETTERS BY WORD LENGTH (`letters_by_length`): for each word length (letters only, so an
   apostrophe or hyphen is not counted), the share of words of that length that hold each
   letter at least once (the user's choice: EVENT counts E once).

2. ONE LETTER CALLED (`one_letter_tables`): for each letter in `letters`, the board every word
   shows with ONLY that letter called (it shows wherever it is, so E on EVEN is E_E_; the
   user's choice), read as in `regular_patterns`: the whole word; its 2-, 3- and 4-letter
   starts and endings when it has at least `min_affix` letters; and its interior runs of each
   length in `ngram_sizes`, less a run inside a word, start or ending whose top word is over
   `dominant_share` under that letter (the TIN in -TING; the user kept the rule). The counting
   is `regular_patterns.count_patterns`, with one called set per letter. Only patterns that
   SHOW the called letter and have a blank are kept.

   Each pattern's options are ranked two ways:
     - WORD: what is behind it (the whole word, the start, the ending or the run);
     - NEXT LETTER: a letter's count is the appearances whose blanks hold it.
   A table's rows are sorted by the COUNT of its options: appearances of the pattern times
   the share for its option(s), i.e. how often the pattern turns up AND gives that answer.
     - top 1: the top option's count;
     - top 2: the top two options together. Two words cannot both be behind one
       appearance, so theirs add. For next letters it is the appearances whose blanks hold
       EITHER of the two (the user's choice), so a word holding both counts once. The two
       letters are the top two by their own counts, not the pair that would hold the most
       appearances together.
"""
from collections import Counter

import pandas as pd

import regular_patterns as rpat
from bonus_analysis import DASH, answer_words, letter_count, segments, table_name

KINDS = rpat.KINDS


def puzzle_words(answers):
    """Every word with a letter in it, of every answer (as count_patterns reads them)."""
    return [w for a in answers for w in answer_words(a) or [] if any(ch.isalpha() for ch in w)]


def letters_by_length(words, n_letters=10):
    """(ranked, matrix): per word length, its word count and the `n_letters` letters held by the
    most words of that length, with their %; and every letter's % as a length x letter table."""
    words_at, holding = Counter(), Counter()
    for w in words:
        n = letter_count(w)
        words_at[n] += 1
        for ch in {c for c in w if c.isalpha()}:
            holding[n, ch] += 1
    letters = sorted({ch for _, ch in holding})
    matrix = pd.DataFrame({ch: {n: 100 * holding[n, ch] / words_at[n] for n in words_at}
                           for ch in letters}).sort_index()
    matrix.index.name = 'letters in word'
    rows = []
    for n in sorted(words_at):
        row = {'letters in word': n, 'words': words_at[n]}
        ranked = sorted(((ch, holding[n, ch]) for ch in letters if holding[n, ch]),
                        key=lambda kv: (-kv[1], kv[0]))[:n_letters]
        for i in range(n_letters):
            row[f'letter{i + 1}'] = ranked[i][0] if i < len(ranked) else ''
            row[f'pct{i + 1}'] = round(100 * ranked[i][1] / words_at[n], 1) if i < len(ranked) else None
        rows.append(row)
    return pd.DataFrame(rows).set_index('letters in word'), matrix.round(1)


def words_by_length(answers, lengths=range(1, 11), top=5, min_pct=1.0):
    """{length: [(word, %)]}: the `top` most common words of each length, by their share of
    all the words of that length, highest first, ties alphabetical; a word under `min_pct`%
    is left out (the user's, 2026-11-18, for the bonus video). The words are scene 03e's
    (`first_guess.word_groups`): every word of every answer, once per time it appears,
    words with an apostrophe left out, length counted in letters."""
    from first_guess import letter_set, n_letters, word_groups
    all_words, _, _ = word_groups(answers)
    counts = {}
    for w in all_words:
        if "'" in w or not letter_set(w):
            continue
        counts.setdefault(n_letters(w), Counter())[w] += 1
    out = {}
    for n in lengths:
        c = counts.get(n, Counter())
        total = sum(c.values())
        ranked = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:top]
        out[n] = [(w, 100 * k / total) for w, k in ranked if 100 * k / total >= min_pct]
    return out


def _hidden(key, actual):
    """The letters in a pattern's blanks, for one thing behind it."""
    return {w for p, w in zip(key.strip(DASH), actual) if p == '_'}


def _ranked(counter):
    return sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))


def _rows(cells, kind, top):
    """One row per pattern of a kind, for words and for next letters; see the module doc."""
    word_rows, next_rows = [], []
    for (called, k, n, key), (total, actual, nxt) in cells:
        letter = next(iter(called))
        base = {'pattern': key, 'called': letter}
        if kind == 'whole':
            base['letters'] = letter_count(key)
        base['appearances'] = total
        for what, ranked, out in (('word', _ranked(actual), word_rows),
                                  ('next', _ranked(nxt), next_rows)):
            if not ranked:
                continue
            row = dict(base)
            picks = ranked[:top]
            for i, (value, c) in enumerate(picks, 1):
                row[f'{what}{i}'] = value
                row[f'{what}{i} %'] = round(100 * c / total, 1)
            if what == 'word':
                count = sum(c for _, c in picks)
            else:
                chosen = {v for v, _ in picks}
                count = sum(c for a, c in actual.items() if _hidden(key, a) & chosen)
            if top > 1:
                row['together %'] = round(100 * count / total, 1)
            row['count'] = count
            out.append(row)
    def frame(rows):
        t = pd.DataFrame(rows)
        if t.empty:
            return t
        return t.sort_values(['count', 'pattern', 'called'], ascending=[False, True, True]).reset_index(drop=True)
    return frame(word_rows), frame(next_rows)


def count_one_letter(answers, letters, min_affix=6, ngram_sizes=(2, 3), min_count=300,
                     min_apostrophe=100, dominant_share=0.8):
    """`count_patterns` with one called set per letter, kept to the patterns that show it."""
    counts = rpat.count_patterns(answers, list(letters), min_affix, ngram_sizes, min_count,
                                 min_apostrophe, dominant_share,
                                 called_sets=[{l} for l in letters])
    return {k: v for k, v in counts.items() if next(iter(k[0])) in k[3]}


def _keep(t, min_pct, min_count):
    """Rows whose option(s) hold at least `min_pct`% of the pattern's appearances (the top
    option's share for top 1; the two together for top 2) and whose count is at least
    `min_count`. Compared unrounded."""
    if t.empty:
        return t
    ok = (100 * t['count'] >= min_pct * t['appearances']) & (t['count'] >= min_count)
    return t[ok].reset_index(drop=True)


def _passing(counts, kinds, top, min_pct, min_count):
    """{(kind, n): (word table, next-letter table)}, each cut to the rows passing the thresholds."""
    out = {}
    for kind, n in kinds:
        cells = [(k, v) for k, v in counts.items() if (k[1], k[2]) == (kind, n)]
        out[kind, n] = tuple(_keep(t, min_pct, min_count) for t in _rows(cells, kind, top)) + (len(cells),)
    return out


def _keys(t):
    return set(zip(t['pattern'], t['called'])) if not t.empty else set()


def _drop(t, keys):
    if t.empty:
        return t
    return t[[k not in keys for k in zip(t['pattern'], t['called'])]].reset_index(drop=True)


def _parts(pattern, min_affix, ngram_sizes):
    """The (kind, n, key) starts, endings and interior runs a whole-word pattern carries,
    cut exactly as count_patterns cuts them (`bonus_analysis.segments`)."""
    return [(k, n, key) for k, n, key, _, _ in segments(pattern, pattern, min_affix, ngram_sizes)
            if k != 'whole']


def one_letter_tables(counts, ngram_sizes=(2, 3), min_affix=6, top=1, min_pct=0, min_count=0,
                      top1_pct=None, top1_count=None):
    """{table name: (word table, next-letter table, info)} from `count_one_letter`, ranked by
    the top `top` options' count (module doc). The rules, in order, each per kind and for word
    and next-letter tables apart (the user's, 2026-11-16):
      1. a row passes `min_pct` and `min_count` (`_keep`; 0 keeps every row);
      2. top 2 only, given `top1_pct`/`top1_count`: a pattern whose TOP option passes those on
         its own is dropped (it belongs to the top-1 table);
      3. a WHOLE-WORD row is dropped when one of its own starts, endings or interior runs, with
         the same called letter, passes rule 1 in the same table (word or next letter, at this
         `top`);
      4. a NEXT-LETTER row is dropped when the same pattern and called letter is in the word
         table left after rules 1-3.
    `info` counts the patterns and what each rule removed."""
    kinds = KINDS + [('interior', m) for m in ngram_sizes]
    passed = _passing(counts, kinds, top, min_pct, min_count)
    alone = (_passing(counts, kinds, 1, top1_pct, top1_count)
             if top > 1 and top1_pct is not None else None)
    out = {}
    for kind, n in kinds:
        word, nxt, n_patterns = passed[kind, n]
        info = {'patterns': n_patterns, 'pass word': len(word), 'pass next': len(nxt)}
        if alone is not None:
            w1, x1, _ = alone[kind, n]
            word, nxt = _drop(word, _keys(w1)), _drop(nxt, _keys(x1))
            info['word: top 1 passes'] = info['pass word'] - len(word)
            info['next: top 1 passes'] = info['pass next'] - len(nxt)
        if kind == 'whole':
            for i, name in ((0, 'word'), (1, 'next')):
                t = word if i == 0 else nxt
                qualify = {kn: _keys(passed[kn][i]) for kn in kinds if kn != ('whole', 0)}
                bad = {(p, c) for p, c in _keys(t)
                       if any((key, c) in qualify[k, m] for k, m, key in _parts(p, min_affix, ngram_sizes))}
                before = len(t)
                t = _drop(t, bad)
                info[f'{name}: a part passes'] = before - len(t)
                if i == 0:
                    word = t
                else:
                    nxt = t
        before = len(nxt)
        nxt = _drop(nxt, _keys(word))
        info['next: in word table'] = before - len(nxt)
        out[table_name(kind, n, min_affix)] = (word, nxt, info)
    return out
