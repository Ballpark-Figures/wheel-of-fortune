"""The Wild Card: spend it now, or hold it? -- and what a pickup is worth, round by round, for
the special-wedges notebook (2026-11-03).

THE RULES used here (math/RULES.md, "THE WILD CARD, AS THIS MODEL USES IT"):
  - a correct letter on its space collects it; a wrong one leaves it on the wheel;
  - once collected it is gone from the wheel for the game, and a Bankrupt at any later point
    takes it (a lost Mystery flip and a wrong Express letter are recorded as Bankrupts);
  - it is spent straight after its holder's correct consonant on a cash space (Top Dollar
    included), in wheel play: one more consonant at that space's value, with no spin;
  - held into the bonus round, it buys a fourth consonant, worth `bonus_value` there (a fixed
    amount, the bonus notebook's, `bonus_analysis.wild_card_bonus_ev`).

ROUNDS are the game's money rounds in order (wheel and Speed-Up rounds), as in the
regular-play notebook, so Round 4 is usually the Speed-Up round, whose wheel play before the
final spin counts. Every game must have the Mystery round as Round 2, as on the S44 wheel
(`mystery_second`). Rounds after 4 (no S44 wheel) give no chances to spend.

MEASURED (`round_cells`), for each round: the six ends of the round from every wheel-play
call, by band and seat, as `mystery_decision.measure` measures the Mystery round.

A CHANCE is each correct consonant on a cash space (or the Wild Card's own space, the pickup)
by the holder, in wheel play, from the pickup until a Bankrupt of theirs, in Rounds 1-4. At a
chance on a space worth V (`chance_gain`):
  - SPEND: the next consonant (the letter walk's likeliest, `best_letter`) at V, no spin. Not
    in the puzzle, the turn passes.
  - HOLD: the same letter after a spin on the round's S44 wheel (`spin_or_solve.wheel_thirds`):
    a cash third pays its value a copy (a Mystery or Express landing its $1,000 face, declined;
    the Million Dollar Wedge's third $0); a BANKRUPT takes the round money; a LOSE A TURN
    passes the turn.
  Each branch is valued over the six ends of the round: the holder's expected bank from the
  round, plus `knock_on` x their chance of winning the game (the logistic after the round),
  `knock_on` being the bonus win rate x the average bonus prize (`bonus_win_and_prize`). The
  spend's gain over holding, card aside, is split by where the hold's spin lands: the cash
  thirds ("a larger value") and the Bankrupt and Lose a Turn thirds ("saving the turn"), each
  in money and knock-on.

THE CARD'S WORTH (`worth`) under a THRESHOLD RULE, T[round]: spend at the first chance on a
space worth at least T (at the pickup itself, if $500 >= T). Along each pickup's real path, a
chance other than the pickup lands on each S44 cash value of its round with that value's share
of the round's cash thirds, so
    worth = sum over chances of P(not yet spent) x P(V >= T) x the mean gain over V >= T
            + P(never spent, and no Bankrupt to the end) x the holder's share of the win x bonus_value.
The rule for each round is chosen by coordinate ascent on the average worth of a pickup
(`best_thresholds`). The real path stays what happened, so a later chance still counts after
the holder really spent the card.

The gains for the rule use the next letter's REAL copies in the puzzle, which the rule never
sees, so its worth is what the puzzles really held. A single chance's verdict (`should_spend`)
instead uses the gain AS THE PLAYER SEES THE BOARD (`player_view_gain`, averaged over the
copies the letter walk gives the board), since a verdict on the real copies would know whether
the letter is there.
"""
import collections

import numpy as np
import pandas as pd

import mystery_decision as md
from bonus_analysis import answer_words
from letter_walk import CONSONANTS, LETTERS
from margins import scores_before, winners
from spin_or_solve import wheel_thirds

MONEY_TYPES = ('wheel', 'speed_up')
LAST_ROUND = 4             # the S44 wheel has Rounds 1-4
PICKUP_VALUE = 500         # the Wild Card sits on a $500 (RULES.md, "The Round 1 wheel, S44")
SPENDABLE = (None, 'TD')   # the wedge on a call the card can follow: a cash space or Top Dollar
LOSE = ('bankrupt', 'lose a turn')
PARTS = ('larger value money', 'larger value knock-on', 'saving the turn money', 'saving the turn knock-on')


def money_rounds(g):
    """The indexes in g['rounds'] of the game's money rounds (wheel and Speed-Up), in order."""
    return [i for i, r in enumerate(g['rounds']) if r['type'] in MONEY_TYPES]


def mystery_second(g):
    """True when the game's second money round is its Mystery round, as on the S44 wheel."""
    mr = money_rounds(g)
    return len(mr) >= 2 and md.mystery_index(g) == mr[1]


def loaded_rounds(calls, games):
    """{(episode_id, round index): the round's calls from the loader, in order, index reset} for
    the money rounds 1-4 of `games`, and {episode_id: seat order or None}."""
    by_ep = {g['episode_id']: g for g in games}
    turns, out = {}, {}
    for (eid, label), r in calls.groupby(['episode_id', 'round_label'], sort=False):
        g = by_ep.get(eid)
        if g is None:
            continue
        r = r.sort_values('seq').reset_index(drop=True)
        turns.setdefault(eid, []).append(r['player'].tolist())
        for i in money_rounds(g)[:LAST_ROUND]:
            if g['rounds'][i]['label'] == label and (eid, i) not in out:
                out[(eid, i)] = r
                break
    return out, {eid: md.seat_order(g, turns.get(eid, ())) for eid, g in by_ep.items()}


def round_cells(loaded, seats, games, n, width):
    """The measured ends of Round `n` (`mystery_decision.cell_table`), wheel-play calls only,
    and how many rounds they were measured over."""
    rounds = []
    for g in games:
        mr = money_rounds(g)
        key = (g['episode_id'], mr[n - 1]) if len(mr) >= n else None
        if key in loaded and seats.get(g['episode_id']):
            rounds.append((g, key[1], seats[g['episode_id']], loaded[key]))
    return md.cell_table(md.measure(rounds, width, wheel_only=True)), len(rounds)


def round_fit(games, n):
    """The logistic of winning the game on the margin right after Round `n`, and its players."""
    return md.after_round_fit([(g, money_rounds(g)[n - 1], None) for g in games if len(money_rounds(g)) >= n])


def pickups(games):
    """One row per Wild Card pickup, with its real end and its CHANCES.

    `end` is what really happened: `spent in Round N`, `lost: bankrupt`, or `held to the end`;
    `won` the holder's share of the win (None when the game's totals are not all known);
    `bonus_pick` the bonus round's recorded Wild Card letter. `chances` lists (round index,
    round number, seq) for every chance to spend, as defined above, until a Bankrupt of the
    holder's, whether or not they really spent it first; `alive` is True when no such
    Bankrupt came, and `bk_round` is the round of the one that did. `uncertain` when a
    Bankrupt could be missing: a round from the pickup on is not in exact order or holds a gap."""
    out = []
    for g in games:
        p = None
        share = winners(g)
        bonus = next((r for r in g['rounds'] if r['type'] == 'bonus'), None)
        for n, i in enumerate(money_rounds(g), 1):
            r = g['rounds'][i]
            calls = sorted(r['calls'], key=lambda c: c['seq'])
            incomplete = r['ordering'] != 'exact' or any(c['outcome'] == 'gap' for c in calls)
            if p is not None and p['alive']:
                p['uncertain'] |= incomplete
            for j, c in enumerate(calls):
                me = c['player']
                if p is None:
                    if c.get('wedge') == 'WC' and c['outcome'] == 'hit':
                        p = {'episode_id': g['episode_id'], 'air_date': g['air_date'], 'season': g['season'],
                             'round': n, 'holder': me, 'winner': g['winner'],
                             'won': None if share is None else share.get(me),
                             'bonus_pick': bonus.get('wild_card_pick') if bonus else None,
                             'first_spin': (None if n == 1 and (incomplete or calls[0]['outcome'] == 'gap')
                                            else n == 1 and j == 0),
                             'end': 'held to the end', 'alive': True, 'bk_round': None,
                             'uncertain': incomplete,
                             'chances': [(i, n, c['seq'])] if n <= LAST_ROUND else []}
                        out.append(p)
                    continue
                if me != p['holder'] or not p['alive']:
                    continue
                if c['outcome'] == 'bankrupt' and c['phase'] != 'speed_up':
                    p['alive'], p['bk_round'] = False, n
                    if p['end'] == 'held to the end':
                        p['end'] = 'lost: bankrupt'
                elif c.get('token_used') == 'WC':
                    if p['end'] == 'held to the end':
                        p['end'] = f'spent in Round {n}'
                elif (c['outcome'] == 'hit' and c['phase'] == 'wheel' and n <= LAST_ROUND
                      and c.get('letter') in CONSONANTS and c.get('wedge') in SPENDABLE):
                    p['chances'].append((i, n, c['seq']))
    return out


def chance_state(g, i, n, rows, seq, seats, best_letter, width):
    """What a chance needs, from the loader's calls of its round; None if it cannot be read
    (the call is not there, or the board does not hold its letter)."""
    hits = rows.index[rows['seq'] == seq]
    if len(hits) != 1 or seats is None:
        return None
    j = hits[0]
    c = rows.loc[j]
    me = c['player']
    words = [w for w in answer_words(c['answer']) or [] if any(ch in LETTERS for ch in w)]
    spaces = [ch for w in words for ch in w if ch in LETTERS]
    if me not in seats or c['letter'] not in spaces:
        return None
    called = {l for l, o in zip(rows['letter'].iloc[:j], rows['outcome'].iloc[:j])
              if isinstance(l, str) and o in ('hit', 'buy_vowel_hit')} | {c['letter']}
    left = {l for l in CONSONANTS if l not in called}
    if not left:
        return None
    nxt, _, _ = best_letter(words, frozenset(called), left)
    k = spaces.count(nxt)
    filled = sum(ch in called for ch in spaces)
    count = spaces.count(c['letter'])
    mine = rows.iloc[j + 1:]
    mine = mine[mine['player'] == me]
    return {'episode_id': g['episode_id'], 'round': n, 'seq': seq, 'me': me, 'next': seats[me],
            'seats': seats, 'before': scores_before(g, i), 'held': md.round_money(rows)[j],
            'count': count, 'letter': nxt, 'k': k, 'words': words, 'called': frozenset(called),
            'filled': filled, 'total': len(spaces), 'width': width,
            'band1': md.band_of(filled, len(spaces), width),
            'band2': md.band_of(filled + k, len(spaces), width),
            'pickup': c['wedge'] == 'WC',
            'real value': c['value_applied'] / count if pd.notna(c['value_applied']) else None,
            'spent': bool(len(mine)) and mine.iloc[0]['token_used'] == 'WC'}


def round_value(s, mine, current, band, cells, fit):
    """At chance `s`, with the holder's round money `mine`, `current` in control and the board
    in `band`: (the holder's expected bank from the round, their chance of winning the game),
    over the six ends of the round. None if a measured cell is missing."""
    found = md.ends(cells, dict(s['held'], **{s['me']: mine}), current, s['seats'], band)
    if found is None:
        return None
    bank = pwin = 0.0
    for chance, solver, amount in found:
        end = dict(s['before'])
        end[solver] += amount
        bank += chance * amount * (solver == s['me'])
        pwin += chance * md.p_win_game(fit, end, s['me'])
    return bank, pwin


def chance_gain(s, value, cells, fit, knock_on, thirds):
    """The spend's gain over holding at chance `s` on a space worth `value`, the card aside, in
    dollars, in the four `PARTS`; None if a measured cell is missing."""
    me, nxt, before = s['me'], s['next'], s['before']
    after = s['held'].get(me, 0) + value * s['count']
    seen = {}

    def value_of(mine, current, band):
        key = (mine, current, band)
        if key not in seen:
            found = round_value(s, mine, current, band, cells, fit)
            seen[key] = None if found is None else (found[0], knock_on * found[1])
        return seen[key]

    def call(per_copy):
        """The next letter at `per_copy`: in the puzzle, the holder keeps control; else the turn passes."""
        return value_of(after + per_copy * s['k'], me, s['band2']) if s['k'] else value_of(after, nxt, s['band1'])

    spend = call(value)
    if spend is None:
        return None
    out = dict.fromkeys(PARTS, 0.0)
    for t, w, _, kind in thirds:
        if kind == 'bankrupt':
            hold = value_of(0, nxt, s['band1'])
        elif kind == 'lose a turn':
            hold = value_of(after, nxt, s['band1'])
        else:
            hold = call(w)
        if hold is None:
            return None
        part = 'saving the turn' if kind in LOSE else 'larger value'
        out[f'{part} money'] += t / 72 * (spend[0] - hold[0])
        out[f'{part} knock-on'] += t / 72 * (spend[1] - hold[1])
    return out


def player_view_gain(s, value, cells, fit, knock_on, thirds, dist, cut=1e-4):
    """`chance_gain` as the player sees the board: averaged over `dist`, the chance the next
    letter fills 0, 1, 2, ... spaces (`LetterWalk.spaces_dist`), in place of its real copies.
    Copies below `cut` are left out and the rest rescaled. None if a measured cell is missing."""
    out, mass = dict.fromkeys(PARTS, 0.0), 0.0
    for j, pj in enumerate(dist):
        if pj < cut:
            continue
        g = chance_gain(dict(s, k=j, band2=md.band_of(s['filled'] + j, s['total'], s['width'])),
                        value, cells, fit, knock_on, thirds)
        if g is None:
            return None
        for part in PARTS:
            out[part] += pj * g[part]
        mass += pj
    return {part: x / mass for part, x in out.items()}


def cash_values(n):
    """{value: share} of the S44 Round `n` wheel's cash thirds a card can be spent on (Mystery,
    Express and the Million Dollar Wedge's third left out)."""
    w = collections.Counter()
    for t, v, _, kind in wheel_thirds(n, split_lose=True):
        if kind == 'cash' and v > 0:
            w[v] += t
    total = sum(w.values())
    return {v: w[v] / total for v in sorted(w)}


def score_chances(picks, loaded, seats, games_by_id, cells, fits, knock_on, walk, width):
    """(rows, scored, why): one row per chance of every scored pickup, with its gain at each S44
    cash value of its round (the pickup only at PICKUP_VALUE), on the puzzle's real copies of the
    next letter, and its `player view` gain at its real value (`player_view_gain`); the indexes
    of the scored pickups (those with no chances included); and why the others were left out.
    A pickup is scored only when every chance of it is. `walk` is a `letter_walk.LetterWalk`."""
    thirds = {n: wheel_thirds(n, split_lose=True) for n in cells}
    values = {n: cash_values(n) for n in cells}
    rows, scored, why = [], [], collections.Counter()
    for pid, p in enumerate(picks):
        if p['won'] is None:
            why['the game totals are not all known'] += 1
            continue
        g = games_by_id[p['episode_id']]
        got, problem = [], None
        for i, n, seq in p['chances']:
            key = (p['episode_id'], i)
            if key not in loaded:
                problem = 'a chance in a round the loader dropped'
                break
            s = chance_state(g, i, n, loaded[key], seq, seats.get(p['episode_id']), walk.best_letter, width)
            if s is None:
                problem = 'a chance the loaded calls cannot place, or no seat order'
                break
            vs = [PICKUP_VALUE] if s['pickup'] else list(values[n])
            gains = {v: chance_gain(s, v, cells[n], fits[n], knock_on, thirds[n]) for v in vs}
            if any(x is None for x in gains.values()):
                problem = 'a band and seat with no measurement'
                break
            view = None
            if s['real value'] is not None:
                view = player_view_gain(s, s['real value'], cells[n], fits[n], knock_on, thirds[n],
                                        walk.spaces_dist(s['words'], s['called'], s['letter']))
            got.append(dict(s, pick=pid, gains=gains, view=view))
        if problem:
            why[problem] += 1
        else:
            rows += got
            scored.append(pid)
    return rows, scored, why


def thresholds(values, n):
    """Round `n`'s thresholds: its cash values, then None for never."""
    return list(values[n]) + [None]


def threshold_parts(rows, values, part=None):
    """For each chance and each threshold of its round (`thresholds`): P(V >= T) and P(V >= T) x
    the mean gain over V >= T (only the gain's `part` of `PARTS`, if given). Arrays indexed
    [chance, threshold]; "never" is 0 in both."""
    gain = (lambda x: sum(x.values())) if part is None else (lambda x: x[part])
    width = max(len(v) for v in values.values()) + 1
    q, qg = np.zeros((len(rows), width)), np.zeros((len(rows), width))
    for a, r in enumerate(rows):
        for b, t in enumerate(thresholds(values, r['round'])[:-1]):
            if r['pickup']:
                if PICKUP_VALUE >= t:
                    q[a, b], qg[a, b] = 1.0, gain(r['gains'][PICKUP_VALUE])
            else:
                over = [(sh, gain(r['gains'][v])) for v, sh in values[r['round']].items() if v >= t]
                q[a, b] = sum(sh for sh, _ in over)
                qg[a, b] = sum(sh * x for sh, x in over)
    return q, qg


def worth(rows, picks, scored, values, rule, bonus_value, parts=None):
    """{pickup index: {worth, P(spent), main game, P(bonus), bonus}} for the `scored` pickups,
    under `rule` {round: index into `thresholds`}: the expected gain from spending it in the
    main game, the chance it is held to the end by the player who plays the bonus round (their
    share of the win), and that chance x `bonus_value`. Only the chances in `rows` count.
    `parts` is `threshold_parts`'s (q, qg); with a part's qg, `main game` is that part's share."""
    q, qg = parts if parts is not None else threshold_parts(rows, values)
    by_pick = collections.defaultdict(list)
    for a, r in enumerate(rows):
        by_pick[r['pick']].append((a, rule[r['round']]))
    out = {}
    for pid in scored:
        unspent, main, p_spent = 1.0, 0.0, 0.0
        for a, b in by_pick.get(pid, ()):
            main += unspent * qg[a, b]
            p_spent += unspent * q[a, b]
            unspent *= 1 - q[a, b]
        p_bonus = unspent * picks[pid]['alive'] * picks[pid]['won']
        out[pid] = {'worth': main + p_bonus * bonus_value, 'P(spent)': p_spent, 'main game': main,
                    'P(bonus)': p_bonus, 'bonus': p_bonus * bonus_value}
    return out


def best_thresholds(rows, picks, scored, values, bonus_value, sweeps=10):
    """The threshold rule with the highest average worth of a pickup, by coordinate ascent from
    never in every round, one round at a time (Round 4 first), until a sweep changes nothing;
    and that average."""
    parts = threshold_parts(rows, values)
    mean = lambda rule: np.mean([w['worth'] for w in worth(rows, picks, scored, values, rule, bonus_value, parts).values()])
    rule = {n: len(values[n]) for n in values}
    best = mean(rule)
    for _ in range(sweeps):
        changed = False
        for n in sorted(values, reverse=True):
            for b in range(len(values[n]) + 1):
                trial = {**rule, n: b}
                m = mean(trial)
                if m > best + 1e-9:
                    best, rule, changed = m, trial, True
        if not changed:
            break
    return rule, best


def rule_label(values, rule):
    """{round: 'at least $X' or 'never'}."""
    out = {}
    for n in values:
        t = thresholds(values, n)[rule[n]]
        out[n] = 'never' if t is None else f'${t:,.0f} or more'
    return out


def held_at(picks, scored, n):
    """The scored pickups whose card is held at the start of Round `n`: picked up before it, with
    no Bankrupt of the holder's before it."""
    return [pid for pid in scored if picks[pid]['round'] < n
            and (picks[pid]['alive'] or picks[pid]['bk_round'] >= n)]


def worth_from(rows, picks, scored, values, rule, bonus_value, n):
    """`worth` for a card held at the start of Round `n` (`held_at`), counting only the chances
    from Round `n` on: its worth from there, given it was not spent before."""
    held = held_at(picks, scored, n)
    later = [r for r in rows if r['round'] >= n and r['pick'] in set(held)]
    return worth(later, picks, held, values, rule, bonus_value)


def should_spend(rows, picks, values, rule, bonus_value, cells=None, fits=None):
    """One row per chance where the holder really still had the card (picked up, not yet spent,
    no Bankrupt) and a gain as they see the board at its real value (`view`): that gain, in
    money and knock-on, against the card's worth from the NEXT chance on under `rule` (and that
    worth's bonus part), and whether they spent it. With `cells` and `fits`, also the holder's
    chance of winning the game holding control after the letter (`P(win) holding control`)."""
    by_pick = collections.defaultdict(list)
    for a, r in enumerate(rows):
        by_pick[r['pick']].append(a)
    out = []
    for pid, idx in by_pick.items():
        for pos, a in enumerate(idx):
            r = rows[a]
            if r['view'] is None:
                if r['spent']:
                    break
                continue
            rest = [rows[b] for b in idx[pos + 1:]]
            held = worth(rest, picks, [pid], values, rule, bonus_value)[pid]
            keep = held['worth']
            g = sum(r['view'].values())
            money = r['held'].get(r['me'], 0) + r['real value'] * r['count']
            row = {'episode_id': r['episode_id'], 'round': r['round'], 'pickup': r['pickup'],
                   'value': r['real value'], 'k': r['k'], 'round money': money,
                   'gain from spending': g,
                   'gain: money': r['view']['larger value money'] + r['view']['saving the turn money'],
                   'gain: knock-on': r['view']['larger value knock-on'] + r['view']['saving the turn knock-on'],
                   'worth if held': keep, 'worth if held: bonus part': held['bonus'],
                   'should spend': g > keep, 'spent': r['spent']}
            if cells is not None:
                row['P(win) holding control'] = round_value(r, money, r['me'], r['band1'],
                                                            cells[r['round']], fits[r['round']])[1]
            out.append(row)
            if r['spent']:
                break
    return pd.DataFrame(out)


def turn_parts(rows, value, cells, fits, knock_on, thirds_of=None):
    """Why saving the turn is worth what it is: for every chance but a pickup, at a space worth
    `value`, the "saving the turn" part of `chance_gain` split three ways, each in money and
    knock-on (the bonus round):
      - `letter`: the next letter's own worth, which the losing spins never get to call;
      - `control`: keeping the turn, against handing it to the next player with the money kept;
      - `round money`: what a Bankrupt takes beyond the turn.
    The three add up to the part. Also each piece per lost turn (`per lost turn: control`, `per
    Bankrupt: round money`), the chances of a Bankrupt and a Lose a Turn on the round's S44
    wheel, the holder's round money after the letter and their chance of winning the game
    holding control (`P(win) holding control`)."""
    out = []
    for r in rows:
        if r['pickup']:
            continue
        n, me, nxt = r['round'], r['me'], r['next']
        thirds = (thirds_of or {}).get(n) or wheel_thirds(n, split_lose=True)
        p_bk = sum(t for t, _, _, kind in thirds if kind == 'bankrupt') / 72
        p_lat = sum(t for t, _, _, kind in thirds if kind == 'lose a turn') / 72
        after = r['held'].get(me, 0) + value * r['count']
        at = lambda mine, current, band: round_value(r, mine, current, band, cells[n], fits[n])
        spend = at(after + value * r['k'], me, r['band2']) if r['k'] else at(after, nxt, r['band1'])
        keep, passed, broke = at(after, me, r['band1']), at(after, nxt, r['band1']), at(0, nxt, r['band1'])
        row = {'round': n, 'P(bankrupt)': p_bk, 'P(lose a turn)': p_lat, 'round money': after,
               'P(win) holding control': keep[1]}
        for i, unit in ((0, 'money'), (1, 'knock-on')):
            scale = 1 if i == 0 else knock_on
            row[f'letter {unit}'] = (p_bk + p_lat) * (spend[i] - keep[i]) * scale
            row[f'control {unit}'] = (p_bk + p_lat) * (keep[i] - passed[i]) * scale
            row[f'round money {unit}'] = p_bk * (passed[i] - broke[i]) * scale
            row[f'per lost turn: control {unit}'] = (keep[i] - passed[i]) * scale
            row[f'per Bankrupt: round money {unit}'] = (passed[i] - broke[i]) * scale
        out.append(row)
    return pd.DataFrame(out)
