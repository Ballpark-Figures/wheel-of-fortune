#!/usr/bin/env python3
"""ONE GAME SUMMARY PER EPISODE, built once from an extraction run and saved.

Every notebook and loader used to walk the extraction results itself, and each walk made
its own choices: which rounds to drop, how to number rounds, how to match a player's name,
how to price money. A number could be right in one notebook and wrong in the next -- the
final-spin winnings first left every solve below the house minimum at $0, because that
cell read the reader's `floor_topup` and never applied the floor the validator applies.

So the walk happens HERE, once, and everything else reads the result:

    python3 math/games.py                     # build data/local/extraction/census1/games.ndjson
    python3 math/games.py --run <run dir>     # another run

    from games import load_games, calls_table, rounds_table
    games = load_games()                      # one dict per game, nested
    calls = calls_table(games)                # one row per call, pandas
    rounds = rounds_table(games)              # one row per round

THREE RULES, and they are why this file is trustworthy rather than a fifth walk:

1. NO NEW MATH. Every money rule is the validator's (`round_money`, `house_floor`,
   `banked_extras`, `tossup_money`, `_call_money` via `build_calls.applied_value`), and every
   verdict is read from the validator's own `_round_status.ndjson`. If a rule changes there,
   rebuild this file and it changes here.
2. LABEL, DON'T DROP. Every round the LLM read is in the file with its quality flags --
   `ordering`, `g1` (the printed board reproduces), `g7`/`g8` (money), `money_status`,
   `round_source`. Each analysis picks its own filter. `load.load_regular_calls` is one
   such filter, and the Million Dollar Wedge question needs the whole game.
3. THE NUMBERS ARE THE LLM's. The summary is the LLM's calls, buzzes and bonus rounds,
   with rules applied. ONE labelled exception: a prize worth the recap never stated can be
   backed out of its final standings figure (`derive_prize_worths`), into separate
   `*_derived` fields that never overwrite the LLM's `total`. Two more labels say where a
   number came from: `cash_source` is `calls`, `stake` (a toss-up) or `stated` (the
   reader's transcribed solve figure, used when the calls cannot be priced).

STALENESS IS REFUSED, NOT WARNED. The first line of the file records the extraction it was
built from; `load_games` raises if the results or the validator's status file have changed
since, because a stale summary reads exactly like a current one.
"""
import argparse
import collections
import hashlib
import json
import pathlib
import re
import sys
import time

BASE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

import validate_extraction as V  # noqa: E402
import recap_parse as rp  # noqa: E402
from build_calls import canonical_players, applied_value, round_multipliers  # noqa: E402
from load import NON_BROADCAST, FAN_GAMES, UNAIRED  # noqa: E402

RUN = BASE / "data" / "local" / "extraction" / "census1"
STRUCT = BASE / "data" / "local" / "andynwof" / "structure.ndjson"
FILENAME = "games.ndjson"
# Bump when the summary's shape or a rule in it changes, so an old file is refused.
VERSION = 13

MONEY_TYPES = ("wheel", "speed_up")


# ---------------------------------------------------------------------------------------
# staleness

def _fingerprint(run):
    """What the summary was built from: the result files (name, size, mtime) and the
    validator's status file (sha256). Any change to either is a different extraction."""
    res = pathlib.Path(run) / "results"
    h = hashlib.sha256()
    files = sorted(res.glob("*_task_*.json"))
    for p in files:
        st = p.stat()
        h.update(("%s %d %d\n" % (p.name, st.st_size, int(st.st_mtime))).encode())
    status = res / "_round_status.ndjson"
    return {
        "results": len(files),
        "results_sha": h.hexdigest(),
        "status_sha": hashlib.sha256(status.read_bytes()).hexdigest() if status.exists() else None,
    }


# ---------------------------------------------------------------------------------------
# small pieces

def _label(eid):
    if eid in NON_BROADCAST:
        return "non_broadcast"
    if eid in FAN_GAMES:
        return "fan_game"
    if eid in UNAIRED:
        return "unaired"
    return "broadcast"


def money_status(status_row, rnd):
    """One money verdict per round, from the validator's own G7/G8 verdicts.

    The same buckets as `check.py round-coverage` (the money headline) and the same names
    as `build_calls.money_status`: `exact` confirmed by a printed figure, `derived` agrees
    only because a value was worked out from the same total, `unreconciled` checked and does
    not add up, `not_checked` nothing printed to check against, `known_wrong` a letter
    multiplier the money path does not apply.
    """
    if round_multipliers(rnd.get("prose")):
        return "known_wrong"
    if status_row is None:
        return None
    if status_row.get("g7") is True or status_row.get("g8") is True:
        return "derived" if status_row.get("derived_calls") else "exact"
    if status_row.get("g7") is False or status_row.get("g8") is False:
        return "unreconciled"
    return "not_checked"


def _answer(rnd, er):
    """The answer every gate checks against (see `load.load_regular_calls`)."""
    return rnd.get("known_answer") or rnd.get("carried_answer") or er.get("prose_answer") or ""


class _Names:
    """One spelling per player in an episode, and a way back from the validator's keys.

    `canonical_players` merges a recap's spelling variants (Mark/Marc). The money functions
    key players by `first_name`, so this maps those keys back to the canonical spelling."""

    def __init__(self, result):
        self.canon = canonical_players([result])
        self.by_key = {}
        for raw, c in self.canon.items():
            self.by_key.setdefault(V.first_name(raw), c)
            self.by_key.setdefault(V.first_name(c), c)

    def __call__(self, raw):
        raw = (raw or "").strip()
        return self.canon.get(raw, raw) or None

    def from_key(self, key, fallback=None):
        return self.by_key.get(key) or fallback


def _tokens(name):
    t = re.sub(r"[^a-z& ]", "", (name or "").lower())
    return {w for w in t.replace("&", " & ").split() if w not in ("&", "the", "and")}


def _match(name, cands):
    """The one candidate a name refers to, or None. The validator's `resolve_name` first
    (spelling variants, a team's initials) over first-name keys; then a WORD of the name
    against a word of exactly one candidate (`Katherine` for `Mary Katherine`, `Nests` for
    `Van Nests`); then initials (`J.P.` for `JP`). Ambiguity returns None."""
    cands = [c for c in cands if c]
    keys = {}
    for c in cands:
        keys.setdefault(V.first_name(c), c)
    k = V.resolve_name(V.first_name(name), list(keys))
    if k in keys:
        return keys[k]
    mine = _tokens(name)
    hits = {c for c in cands if mine & _tokens(c)}
    if len(hits) == 1:
        return hits.pop()
    ini = re.sub(r"[^a-z]", "", (name or "").lower())
    hits = {c for c in cands if re.sub(r"[^a-z]", "", c.lower()) == ini}
    return hits.pop() if len(hits) == 1 else None


def _names_in(result):
    """Counter of every contestant name the reader wrote, and {partner: team} pairs."""
    counts = collections.Counter()
    partner = {}

    def see(who, team=None, w=1):
        who, team = (who or "").strip(), (team or "").strip()
        if team:
            counts[team] += w
            if who and who != team:
                partner[who] = team
        elif who:
            counts[who] += w

    for rnd in result.get("rounds") or []:
        for c in rnd.get("calls") or []:
            see(c.get("player"), c.get("team"))
        for b in rnd.get("buzzes") or []:
            see(b.get("player"), b.get("team"))
        for pz in rnd.get("puzzles") or []:
            for b in pz.get("buzzes") or []:
                see(b.get("player"), b.get("team"))
        if rnd.get("type") == "bonus":
            see(rnd.get("player"), rnd.get("team"))
    return counts, partner


class _Roster(_Names):
    """EXACTLY THREE contestants per game -- three teams on a team week -- with every name
    the reader wrote mapped to one of them.

    There is no contestant list in the task or the spec; a reader writes whatever name the
    recap uses at that moment. So the roster is built from what is on the page:
      1. every name the reader wrote (calls, buzzes, Triple Toss-Up puzzles, the bonus
         round), spelling variants merged as `canonical_players` merges them;
      2. a partner the reader named beside a team (`player: Mark, team: K & M`) is the team;
      3. still not three: the recap's FINAL STANDINGS, which list the three contestants, are
         the roster, and each name is matched to one of them (`_match`).
    `status` says which step settled it; `unresolved` lists any name that matches no
    contestant, which is a defect to read, never a fourth player."""

    def __init__(self, result, final_standings=None):
        counts, partner = _names_in(result)
        # spelling variants, most frequent first (as canonical_players)
        canon = {}
        for name in sorted(counts, key=lambda n: (-counts[n], n)):
            for chosen in dict.fromkeys(canon.values()):
                if V._spelling_variant(V.first_name(name), V.first_name(chosen)):
                    canon[name] = chosen
                    break
            else:
                canon[name] = name
        for p, t in partner.items():
            canon[p] = canon.get(t, t)
        ident = collections.Counter()
        for raw, c in canon.items():
            ident[c] += counts.get(raw, 0)
        self.status, self.unresolved = "three names", []
        labels = [e["player"] for e in final_standings or [] if e.get("player")]
        if len(ident) != 3 and len(labels) == 3:
            # Map each identity to a standings label; the label's member is its most
            # frequent identity, or the label itself if the reader never named them.
            to_label = {i: _match(i, labels) for i in ident}
            member = {}
            for lab in labels:
                mine = [i for i in ident if to_label[i] == lab]
                member[lab] = max(mine, key=lambda i: (ident[i], i)) if mine else lab
            self.unresolved = sorted(i for i in ident if to_label[i] is None)
            for raw, c in list(canon.items()):
                if to_label.get(c):
                    canon[raw] = member[to_label[c]]
            for lab in labels:
                canon.setdefault(lab, member[lab])
            self.status = ("via the final standings" if not self.unresolved else
                           "unresolved: %d name(s) match no contestant" % len(self.unresolved))
            self.roster = sorted(set(member.values()))
        else:
            self.roster = sorted(ident)
            if len(ident) != 3:
                self.status = "unresolved: %d names, no 3-entry standings line" % len(ident)
        self.canon = canon
        self.by_key = {}
        for raw, c in canon.items():
            self.by_key.setdefault(V.first_name(raw), c)
            self.by_key.setdefault(V.first_name(c), c)


# ---------------------------------------------------------------------------------------
# money

def _round_cash(er, rnd, season):
    """({first_name: cash after the last BANKRUPT}, None) or (None, why it can't be priced)."""
    if (er.get("ordering") or "exact") == "gapped" or any(
            c.get("outcome") == "gap" for c in er.get("calls") or []):
        return None, "gapped: calls are missing"
    if any(not c.get("player") for c in er.get("calls") or []):
        return None, "a call names no player"
    money = V.round_money(er, season, rnd.get("prose"))
    if money is None:
        return None, "a call that cannot be priced"
    return money, None


_HALF_CAR_ITEM = re.compile(r"(1/2|\bhalf\b|½).*\b(car|kia|chevy|chevrolet|ford|smart|mazda|hyundai|"
                            r"nissan|fiesta|spark|sonic|soul|fiat|versa|plates?)\b"
                            r"|\b(car|kia|plates?)\b.*(1/2|\bhalf\b|½)", re.I)
_BOTH_HALVES = re.compile(r"\bboth\b|x ?2\b|\btwo\b|\bcomplet\w*|\bpair\b|2 halves|\bfull car\b", re.I)


def mark_held_halves(seq):
    """Mark each ½ CAR entry that is a HELD TOKEN rather than a won car (`held_half: True`).

    THE RULE (fan sources, 2026-10-20; no official rulebook found): a car is won by SOLVING
    while holding BOTH halves; a BANKRUPT loses what is held. Readers record a half kept to
    the end of a round as `state: won`, so a lone half, or one later lost, read as a won
    prize of unknown worth and left 600+ rounds' totals unknown.

    `seq` is the game's [(task round, extracted round)] in order. Per player: halves held
    from earlier rounds are cleared by a `bankrupted`/`forfeited` entry or a BANKRUPT call of
    theirs this round; this round's `won` halves are then added (an entry naming both halves
    counts two). At a round the player SOLVES holding two or more, the car is won: ONE entry
    of that round stands as the prize (one with a worth recorded, else the last), the rest
    stay tokens, and the count resets. A Speed-Up that continues a wheel fragment is one
    puzzle with it, so the fragment's halves are judged at the Speed-Up's solve. An entry
    the reader gave a WORTH is never marked: the reader said it was a prize.
    Returns the number of cars whose completing round has no half entry to stand for it."""
    held = collections.Counter()
    unit = collections.defaultdict(list)       # this puzzle's won half entries, per player
    orphans = 0
    for i, (rnd, er) in enumerate(seq):
        nxt = seq[i + 1] if i + 1 < len(seq) else None
        continued = nxt is not None and V.torn_continuation(rnd, nxt[0], er)
        ents = [pz for pz in er.get("prizes") or [] if isinstance(pz, dict)
                and _HALF_CAR_ITEM.search(str(pz.get("item") or ""))]
        bust = {V.first_name(str(c.get("player") or "")) for c in er.get("calls") or []
                if str(c.get("outcome") or "").lower() == "bankrupt"}
        bust |= {V.first_name(str(pz.get("player") or "")) for pz in ents
                 if pz.get("state") in ("bankrupted", "forfeited")}
        for who in bust:
            held[who] = 0
            unit[who] = [pz for pz in unit[who] if pz in ents]
        for pz in ents:
            if pz.get("state") != "won":
                continue
            who = V.first_name(str(pz.get("player") or ""))
            held[who] += 2 if _BOTH_HALVES.search(str(pz.get("item") or "")) else 1
            unit[who].append(pz)
            if V._num(pz.get("figure")) is None:
                pz["held_half"] = True
        if continued:
            continue
        solver = V.solver_of(er)
        if solver and held[solver] >= 2:
            mine = unit[solver]
            if mine:
                car = next((pz for pz in mine if V._num(pz.get("figure")) is not None), mine[-1])
                car.pop("held_half", None)
            else:
                orphans += 1
            held[solver] = 0
        unit = collections.defaultdict(list)
    return orphans


_TOKEN_ITEM = re.compile(r"^\s*(the\s+)?(wild\s*card|wc|million\s+dollar\s+wedge|mdw)(\s+card)?"
                         r"\s*(\([^)]*\))?\s*$", re.I)


def _solver_prizes(er, solver_key):
    """(worth of the prizes the solver won in this round, how many have no worth recorded).

    A gift tag is left out: its value is already in the cash (`wedge_cash` prices the
    plate). So are the Wild Card and the Million Dollar Wedge: readers record a kept token
    as `state: won`, but neither is a prize in the main game (the Wild Card is spent on a
    letter or taken to the bonus round; the MDW's outcome is `mdw_pickups`'), so counting
    either as a prize of unknown worth left 246 rounds' totals unknown (2026-10-20)."""
    total = unknown = 0
    for pz in er.get("prizes") or []:
        if not isinstance(pz, dict) or pz.get("state") != "won":
            continue
        if V.first_name(str(pz.get("player") or "")) != solver_key:
            continue
        if (pz.get("held_half") or V._GIFT_TAG_ITEM.search(str(pz.get("item") or ""))
                or _TOKEN_ITEM.search(str(pz.get("item") or ""))):
            continue
        fig = V._num(pz.get("figure"))
        if fig is None:
            unknown += 1
        else:
            total += int(fig)
    return total, unknown


def _stated_solve(er, solver_key):
    """The solve figure the reader transcribed for the solver, or None."""
    figs = [V._num(s.get("amount")) for s in er.get("stated_totals") or []
            if s.get("kind") == "solve" and V._num(s.get("amount")) is not None
            and V.first_name(str(s.get("player") or "")) == solver_key]
    return int(figs[-1]) if figs else None


def banked(parts, season, team, prose, air_date=None):
    """What the SOLVER banked from one puzzle, in parts, or why the cash is unknown.

    `parts` is [(extracted round, task round)] -- one round, or the Speed-Up round plus the
    wheel fragment it continues, since the solver banks both halves. Returns
    (solver key, {calls, floor_lift, extras, cash, prizes, prizes_unknown, total}, why not):

    - calls: the solver's calls after their last BANKRUPT (`round_money`), over the parts.
    - floor_lift: what the house minimum added. ONLY WITH EVIDENCE that it applied, exactly
      as G7 and G8 accept it: the top-up the reader recorded (`floor_topup`); else, when the
      recap says the minimum applied, up to `house_floor` (its stated figure, or the era's);
      else, when the reader's transcribed solve figure is exactly an era floor above the
      calls, up to that figure. The recaps show solves below the floor with no lift (team
      weeks banking $1,500-$1,700 against a $2,000 team floor), so it is never assumed.
    - extras: the bonus money the reader recorded on top of the calls (`banked_extras`,
      `unstated_jackpot_pot`): a paid category bonus, a Puzzler, a Jackpot pot.
    - cash = calls + floor_lift + extras.
    - prizes: the worth of each prize the reader recorded the solver winning;
      prizes_unknown counts won prizes with no worth recorded. total = cash + prizes, or
      None when any prize's worth is unknown.
    Only the solver banks anything from a round, so nobody else appears.
    """
    main = parts[0][0]
    solver_key = V.solver_of(main)
    if not solver_key:
        return None, None, "nobody solved"
    calls = extras = prizes = unknown = topup = bonus_unpriced = 0
    any_topup = False
    for er, rnd in parts:
        money, why = _round_cash(er, rnd, season)
        if why:
            # The calls cannot be priced, but the reader may have transcribed the recap's
            # own figure for the solve. Take it as the cash, labelled `cash_source: stated`,
            # for a one-part round whose solver won no prize there (a printed figure may fold
            # a prize's worth in). `check.py games` section 2 measures how often a stated
            # figure agrees with the calls where both exist.
            stated = _stated_solve(main, solver_key)
            pz, unk = _solver_prizes(main, solver_key)
            if len(parts) == 1 and stated is not None and not pz and not unk:
                # A printed solve figure leaves a Puzzler or category bonus OUT in 693 of 770
                # rounds that have both (2026-10-15), so the bonus the reader recorded is
                # added on top.
                ex = V.banked_extras(main, season, air_date).get(solver_key, 0)
                return solver_key, {"calls": None, "floor_lift": 0, "extras": ex,
                                    "cash": stated + ex, "prizes": 0, "prizes_unknown": 0,
                                    "total": stated + ex, "cash_source": "stated",
                                    "why_calls_not": why}, None
            return solver_key, None, why
        calls += money.get(solver_key, 0)
        extras += V.banked_extras(er, season, air_date).get(solver_key, 0) + V.unstated_jackpot_pot(er, rnd)
        bonus_unpriced += V.unpriced_bonuses(er, season, air_date).get(solver_key, 0)
        pz, unk = _solver_prizes(er, solver_key)
        prizes, unknown = prizes + pz, unknown + unk
        if V._num(er.get("floor_topup")) is not None:
            any_topup = True
            topup += int(V._num(er.get("floor_topup")))
    lift = 0
    if any_topup:
        lift = topup
    elif V.house_minimum_applied(prose):
        floor = V.house_floor(season, prose, team=team)
        if floor and calls < floor:
            lift = floor - calls
    else:
        stated = _stated_solve(main, solver_key)
        eras = {V.house_floor(season, None, team=t) for t in (False, team)} - {None}
        if stated is not None and stated in eras and calls < stated:
            lift = stated - calls
    cash = calls + lift + extras
    out = {"calls": calls, "floor_lift": lift, "extras": extras, "cash": cash,
           "prizes": prizes, "prizes_unknown": unknown,
           "total": None if unknown else cash + prizes, "cash_source": "calls",
           "bonus_unpriced": bonus_unpriced,
           "stated_solve": _stated_solve(main, solver_key) if len(parts) == 1 else None}
    # ONE PRIZE WITH NO WORTH, AND THE READER'S ROUND FIGURE ABOVE THE CASH: the recapper
    # folded the prize into the figure (`a $5,500 round` = $500 + a $5,000 shopping spree),
    # so the worth is the difference. 212 census1 rounds, 2026-10-15. The final standings
    # still check it independently.
    stated = _stated_solve(main, solver_key) if len(parts) == 1 else None
    if unknown == 1 and stated is not None and stated > cash + prizes:
        w = stated - cash - prizes
        out.update(prizes=prizes + w, prizes_unknown=0, total=cash + prizes + w,
                   worth_source="stated round figure", worth_from_round_figure=w)
    return solver_key, out, None


# ---------------------------------------------------------------------------------------
# the Million Dollar Wedge

def mdw_pickups(rounds):
    """Every Million Dollar Wedge pickup in the game and how it ended.

    A PICKUP is a correct letter on a spin that landed on the wedge (`wedge == "MDW"`,
    outcome `hit`); a wrong or repeated letter there is not one. It ends:
      - `lost: did not solve` -- someone else solved the round it was picked up in (a
        wedge is kept only by solving that round);
      - `lost: bankrupt` -- its holder hit a BANKRUPT later in that round or in a later one
        (a lost Mystery Wedge flip and a wrong Express letter are recorded as BANKRUPTs);
      - `kept` -- neither, so the holder had it at the end of the game.
    `uncertain` when a BANKRUPT or the solve could be missing: a later round, or the pickup
    round, is not recorded in full order (`ordering` not exact, or a `gap`), the pickup
    round has no solve, or a wedge is picked up while one is held (real in an XL week, which
    puts two on the wheel; any other week it means a loss the reader never recorded).
    """
    out, held = [], []
    for r in rounds:
        if r["type"] not in MONEY_TYPES:
            continue
        calls = r["calls"]
        incomplete = r["ordering"] != "exact" or any(c["outcome"] == "gap" for c in calls)
        for h in held:
            h["uncertain"] |= incomplete
        picked = []
        for i, c in enumerate(calls):
            if c["wedge"] == "MDW" and c["outcome"] == "hit":
                for h in held:
                    h["uncertain"] = True
                p = {"round_index": r["index"], "wheel_round": r["wheel_round"],
                     "round_label": r["label"], "call_seq": c["seq"], "holder": c["player"],
                     "first_spin": (None if r["wheel_round"] == 1 and (
                         r["ordering"] != "exact" or calls[0]["outcome"] == "gap")
                         else r["wheel_round"] == 1 and i == 0),
                     "end": "kept", "uncertain": incomplete or bool(held)}
                out.append(p)
                held.append(p)
                picked.append(p)
            # A round typed `speed_up` can open with wheel play, so only a call marked as
            # in the Speed-Up phase is skipped.
            elif c["outcome"] == "bankrupt" and c["phase"] != "speed_up":
                for h in [h for h in held if h["holder"] == c["player"]]:
                    h["end"] = "lost: bankrupt"
                    held.remove(h)
        if picked:
            solvers = [c["player"] for c in calls if c["outcome"] == "solve"]
            for h in [h for h in picked if h in held]:
                if not solvers:
                    h["uncertain"] = True
                elif solvers[-1] != h["holder"]:
                    h["end"] = "lost: did not solve"
                    held.remove(h)
    return out


def is_prize_wedge(wedge):
    """A PRIZE WEDGE -- a named trip, car, certificate or spree -- as the validator defines
    it (`wedge_cash`): a wedge `normalize_wedge` does not recognise as cash or a token, and
    not a 1/2 CAR plate."""
    w = (wedge or "").strip()
    return bool(w) and V.normalize_wedge(w) is None and not re.search(r"1/2|½|HALF", w.upper())


def prize_wedge_pickups(rounds, extracted):
    """Every prize-wedge pickup in the game and how it ended (2026-10-21, for the prize-round
    notebook). A PICKUP is a correct letter on a spin that landed on a wedge `is_prize_wedge`
    accepts. Unlike the Million Dollar Wedge, a prize wedge pays off at the end of ITS OWN
    ROUND.

    THE READER'S PRIZE RECORD DECIDES (the user, 2026-10-21). `is_prize_wedge` is only a test
    of the wedge's NAME, and it also accepts gift tags (LAURA GELLER), the XL wedge and the
    S43 Year of Fun wedge, which are not prize wedges. So a pickup counts only when the
    reader recorded a PRIZE for its holder in that round (any state; gift tags, tokens and
    half-car tags do not count), and it is `kept` only when that prize's state is `won` --
    never from the solve alone, which once called a prize the reader recorded as missed
    "kept". `lost: bankrupt` / `lost: did not solve` say how a pickup that was not kept ended.

    `worth`: the prize's value, for moving it to another player -- kept or not, since the
    prize-round notebook also asks what a pickup would have been worth to someone else. The
    reader's own figure for it; else, for a kept prize that is the holder's only won prize in
    the round, the round's banked prize total. None otherwise (`worth_why` says why). `uncertain`: the round is not in full order
    or has no solve."""
    out = []
    for r, er in zip(rounds, extracted):
        if r["type"] not in MONEY_TYPES:
            continue
        calls = r["calls"]
        incomplete = r["ordering"] != "exact" or any(c["outcome"] == "gap" for c in calls)
        solvers = [c["player"] for c in calls if c["outcome"] == "solve"]
        for i, c in enumerate(calls):
            if not (is_prize_wedge(c["wedge"]) and c["outcome"] == "hit"):
                continue
            mine = [pz for pz in (er or {}).get("prizes") or []
                    if isinstance(pz, dict) and _same_player(pz.get("player"), c)
                    and not V._GIFT_TAG_ITEM.search(str(pz.get("item") or ""))
                    and not _TOKEN_ITEM.search(str(pz.get("item") or ""))
                    and not _HALF_CAR_ITEM.search(str(pz.get("item") or ""))]
            if not mine:
                continue                       # no prize recorded: not a prize wedge
            won = [pz for pz in mine if pz.get("state") == "won"]
            later = calls[i + 1:]
            if won:
                end = "kept"
            elif any(x["player"] == c["player"] and x["outcome"] == "bankrupt"
                     and x["phase"] != "speed_up" for x in later):
                end = "lost: bankrupt"
            else:
                end = "lost: did not solve"
            worth = why = None
            which = won if end == "kept" else mine
            b = (r["banked"] or {}).get(c["player"]) or {}
            if len(which) == 1 and V._num(which[0].get("figure")) is not None:
                worth = int(V._num(which[0].get("figure")))
            elif end == "kept" and len(won) == 1 and b.get("prizes") and not b.get("prizes_unknown"):
                worth = b["prizes"]
            elif len(which) > 1:
                why = "%d prizes recorded for the holder in the round" % len(which)
            elif end == "kept":
                why = "worth not in the round (backed out of the game total, if at all)"
            else:
                why = "the reader recorded no worth for the prize that was not kept"
            out.append({"round_index": r["index"], "wheel_round": r["wheel_round"],
                        "round_label": r["label"], "call_seq": c["seq"], "wedge": c["wedge"],
                        "holder": c["player"], "end": end, "worth": worth, "worth_why": why,
                        "uncertain": incomplete or not solvers})
    return out


_BOARD_NOTE = re.compile(r"aboard|boards?\b|boarding|take[sn]? the express|rides?\b", re.I)
_DECLINE_NOTE = re.compile(r"declin|pass(es|ed)?\b|turn(s|ed)? (it )?down|no thanks|kept spinning"
                           r"|(n[o']t|never) (\w+ )?(go(ing)? |hop |climb |get )?(on )?(a?board|ride)"
                           r"|aboard\W*\.{2,}\s*no\b|whether", re.I)


def express_pickups(rounds, extracted):
    """Every Express pickup in the game and what the holder did with it (2026-10-21, for the
    prize-round notebook). A PICKUP is a correct consonant on a spin that landed on EXPRESS.

    BOARDED OR DECLINED comes from what the READER recorded, in this order (`how` says which):
      1. `spun`: the spec has readers mark every call of an Express run `spun: false`, so the
         holder's next consonant `spun: false` = boarded, and one with a wedge or
         `spun: true` = declined (they spun again);
      2. the reader's NOTE on the landing or the two calls after it: a decline ("declines",
         "passes", "did not board", "hop aboard...NO") wins, else a boarding ("climbs aboard")
         -- some readers marked a run in the note and not in `spun`;
      3. a next consonant with `spun` unmarked = declined, since the spec requires the mark on
         a run.
    Otherwise `choice` is None. `filled` / `total`: letters showing after the landing letter.
    `ride`: for a boarded pickup, `solved` (the holder solved before the turn ended),
    `crashed` (a BANKRUPT ended it), or `other`. `won_round`: the holder solved the round."""
    out = []
    for r, er in zip(rounds, extracted):
        if r["type"] not in MONEY_TYPES:
            continue
        raw = (er or {}).get("calls") or []
        calls = r["calls"]
        solvers = [c["player"] for c in calls if c["outcome"] == "solve"]
        for i, c in enumerate(calls):
            if V.normalize_wedge((c["wedge"] or "").strip() or "-") != "EXPRESS" or c["outcome"] != "hit":
                continue
            rc = raw[i] if i < len(raw) else {}
            turn = []
            for j in range(i + 1, len(calls)):
                if calls[j]["player"] != c["player"]:
                    break
                turn.append((calls[j], raw[j] if j < len(raw) else {}))
            nxt = next(((x, y) for x, y in turn
                        if x["letter"] and str(x["letter"]).upper() not in "AEIOU"
                        and x["outcome"] not in ("solve", "wrong_solve")), None)
            note = " ".join(str(z.get("note") or "") for z in [rc] + [y for _, y in turn[:2]])
            said_board, said_decline = bool(_BOARD_NOTE.search(note)), bool(_DECLINE_NOTE.search(note))
            choice = how = None
            if nxt and nxt[1].get("spun") is False:
                choice, how = "boarded", "spun: false"
            elif nxt and (nxt[0]["wedge"] or nxt[1].get("spun") is True):
                choice, how = "declined", "spun again"
            elif said_decline:
                choice, how = "declined", "reader's note"
            elif said_board:
                choice, how = "boarded", "reader's note"
            elif nxt:
                choice, how = "declined", "next consonant not marked spun: false"
            ride = None
            if choice == "boarded":
                ends = [x["outcome"] for x, _ in turn]
                ride = "solved" if "solve" in ends else "crashed" if "bankrupt" in ends else "other"
            filled = c.get("letters_filled")
            out.append({"round_index": r["index"], "round_label": r["label"], "call_seq": c["seq"],
                        "holder": c["player"], "choice": choice, "how": how, "ride": ride,
                        "filled": None if filled is None else filled + (c.get("count") or 0),
                        "total": c.get("total_letters"),
                        "won_round": bool(solvers) and solvers[-1] == c["player"]})
    return out

def prizes_won(rounds, extracted):
    """Every main-game prize a SOLVER won, one entry each (2026-10-21, for the prize
    notebook). Counted as `_solver_prizes` counts them -- a reader's `state: won` prize of the
    round's solver, leaving out gift tags (their value is in the cash), tokens (Wild Card,
    MDW) and a held half-car tag -- so the entries are the prizes behind `banked.prizes`.

    `worth`: the reader's figure for it; else, when it is the solver's only won prize in the
    round, the round's banked prize total (which can come from the standings,
    `worth_source: round`); else None. Bonus-round prizes are not here."""
    out = []
    for r, er in zip(rounds, extracted):
        who = r.get("solver")
        if not who or r["type"] not in MONEY_TYPES + ("toss_up",):
            continue
        key = V.first_name(str(who))
        mine = [pz for pz in (er or {}).get("prizes") or []
                if isinstance(pz, dict) and pz.get("state") == "won"
                and V.first_name(str(pz.get("player") or "")) == key
                and not (pz.get("held_half") or V._GIFT_TAG_ITEM.search(str(pz.get("item") or ""))
                         or _TOKEN_ITEM.search(str(pz.get("item") or "")))]
        b = (r["banked"] or {}).get(who) or {}
        for pz in mine:
            fig = V._num(pz.get("figure"))
            if fig is not None:
                worth, src = int(fig), "reader"
            elif len(mine) == 1 and b.get("prizes") and not b.get("prizes_unknown"):
                worth, src = b["prizes"], "round"
            else:
                worth, src = None, None
            out.append({"round_index": r["index"], "round_label": r["label"],
                        "wheel_round": r["wheel_round"], "player": who,
                        "item": pz.get("item"), "worth": worth, "worth_source": src})
    return out

def _same_player(written, call):
    """Whether a prize's `player` names the call's player (canonical or as written)."""
    w = V.first_name(str(written or ""))
    return bool(w) and w in (V.first_name(str(call["player"] or "")),
                             V.first_name(str(call.get("player_as_written") or "")))


THEME = {}                                    # filled by `build` from `reread.load_theme()`


def game_theme(game, task):
    """The game's theme week: its title from the recap header, the theme re-read's verdict
    for that title and season (reread5), and `weird_rules` -- the flag the notebooks' theme
    filter keys off (the user, 2026-10-21: drop theme weeks with unusual rules wherever an
    analysis needs a FULL game). Set for a TEAM week, a round carrying a letter multiplier
    (`known_wrong`), or a week the reader marked `yes` or `unclear`. A game with no title, or
    whose title the re-read has not reached, is `classified: False` and NOT flagged."""
    import reread
    title = reread.week_title(task.get("episode_text"))
    entry = THEME.get(reread.theme_key(title, game["season"])) if title else None
    mult = any(r.get("money_status") == "known_wrong" for r in game["rounds"])
    why = []
    if game.get("team_week"):
        why.append("team week")
    if mult:
        why.append("letter multiplier")
    if entry and entry["rules_differ"] in ("yes", "unclear"):
        why.append("theme week (%s): %s" % (entry["rules_differ"], entry.get("how") or ""))
    return {"title": title, "rules_differ": entry["rules_differ"] if entry else None,
            "kinds": entry.get("kinds") if entry else None, "classified": entry is not None,
            "weird_rules": bool(why), "why": why}


# ---------------------------------------------------------------------------------------
# prize worths from the final standings

_GT = re.compile(r"\b(?:GT|GRAND\s+TOTAL)\s*(?:\([^)]*\))?\s*:\s*(?:an?\s+[a-z -]+\s+)?(\$[\d.,]+K?)", re.I)
_OTHERS = re.compile(r"\bOthers?\s*:\s*(\$[\d.,]+K?)\s*(?:each|a\s+(?:head|piece))", re.I)
_OTHERS_PG = re.compile(r"\b(?:Others?|Everyone else|The rest)\b[^:\n]{0,20}:\s*(?:[A-Z]{2,}\s+){0,2}PARTING GIFTS")


def _gt(body):
    """The recap's `GT:` (grand total of the final scores), or None."""
    m = _GT.search(body or "")
    return rp._money(m.group(1)) if m else None


def _others(body):
    """`Others: $1K each` -- the figure every contestant the line does not name has."""
    m = _OTHERS.search(body or "")
    return rp._money(m.group(1)) if m else None


def assign_contestants(labels, roster):
    """The roster member each standings label names, or None. `_match` each label; then BY
    ELIMINATION: when exactly one label is unplaced and exactly one member is unclaimed, the
    label is that member (a recap typo like `Caey` for Casey, a nickname). A label claimed
    twice is unplaced, both times."""
    got = [_match(l, roster) for l in labels]
    dup = {m for m in got if m is not None and got.count(m) > 1}
    got = [None if m in dup else m for m in got]
    free = [m for m in roster if m not in got]
    if got.count(None) == 1 and len(free) == 1:
        got[got.index(None)] = free[0]
    return got


def complete_standings(entries, roster, gt, others):
    """The final standings with every roster member in it, where the recap makes that possible.

    `parse_standings` drops an entry it cannot read (`PARTING GIFTS`, `DESERVING $1K
    GOOSEEGG`, a typo like `S10K`). Two free fills, each labelled in `source`:
      - `others`: the line says `Others: $1K each` / `$3K a head`, which is every member
        it does not name;
      - `gt`: exactly ONE member is missing and the recap prints `GT:`, the sum of the
        final scores, so theirs is GT minus the others.
    A read entry is `source: line`. Nothing is filled when it would be ambiguous."""
    if not entries:
        return entries
    # A GROUP WITH ONE FIGURE APIECE (`Sam & Cheryl: $1K each`, `Men: $500 GOOSEEGG EACH`;
    # 2026-10-19): one entry per member when its name splits into roster members, otherwise
    # the figure of every member the line does not name, as `Others: $1K each` is
    expanded = []
    for e in entries:
        if not e.get("each"):
            expanded.append(e)
            continue
        parts = [x.strip() for x in re.split(r"\s*(?:&|\band\b)\s*", e["player"]) if x.strip()]
        who = [_match(x, roster) for x in parts]
        if len(parts) > 1 and None not in who and len(set(who)) == len(who):
            expanded += [dict(e, player=w, each=False) for w in who]
        elif others is None:
            others = e["cash"]
    entries = expanded
    if not entries:
        return entries
    matched = assign_contestants([e["player"] for e in entries], roster)
    out = [dict(e, source="line", contestant=m) for e, m in zip(entries, matched)]
    if None in matched or len(set(matched)) != len(matched):
        return out      # an entry we cannot place: a fill could duplicate a contestant
    missing = [m for m in roster if m not in matched]
    if missing and others is not None:
        out += [{"player": m, "cash": others, "holdings": [], "prize": None, "source": "others",
                 "contestant": m} for m in missing]
    elif len(missing) == 1 and gt is not None and all(e.get("cash") is not None for e in entries):
        rest = gt - sum(e["cash"] for e in entries)
        if rest >= 0:
            out.append({"player": missing[0], "cash": rest, "holdings": [], "prize": None,
                        "source": "gt", "contestant": missing[0]})
    return out


def standings_player(name, game):
    """The roster member a name in the recap's FINAL standings refers to, or None: the
    `contestant` `complete_standings` assigned it, else `_match`."""
    for e in game.get("final_standings") or []:
        if e.get("player") == name and "contestant" in e:
            return e["contestant"]
    return _match(name, list(game["players"]) + [p for p in game["totals"] if p not in game["players"]])


def _team_of(x):
    """`x` with `player` made its `team` when a reader wrote both and they differ."""
    if isinstance(x, dict) and x.get("team") and x.get("player") and x["team"] != x["player"]:
        return dict(x, player=x["team"], partner=x["player"])
    return x


def _as_teams(er):
    """The round with everything a reader wrote as `player: <partner>, team: <team>` made the
    TEAM's: calls, the Puzzler (`second_puzzle`), category-bonus attempts, transcribed totals
    and prizes. The money functions key on the player, so a team week whose solve or Puzzler
    was written under the partner banked the team nothing (ep79352: `Merry Jo` solves for the
    Gonzalezes, $2,300 lost; ep110112: `Charlotte`'s $3,000 Puzzler for C & J). The partner
    stays in `partner` (and a call's `player_as_written`)."""
    er = dict(er)
    for k in ("calls", "stated_totals", "prizes"):
        if isinstance(er.get(k), list):
            er[k] = [_team_of(x) for x in er[k]]
    if isinstance(er.get("second_puzzle"), dict):
        er["second_puzzle"] = _team_of(er["second_puzzle"])
    cb = er.get("category_bonus")
    if isinstance(cb, dict) and isinstance(cb.get("attempts"), list):
        er["category_bonus"] = dict(cb, attempts=[_team_of(a) for a in cb["attempts"]])
    return er


def fill_from_round_standings(rounds, round_standings, roster):
    """Work out a solver's money for a round from the standings the recap prints AFTER IT.

    Most recaps print every contestant's figure after each round. Across a round, only its
    solver's figure moves (plus any toss-up between the two lines), so the solver's change IS
    what they banked. Two uses, each labelled on the round's `banked` entry:
      - a round whose calls cannot be priced: its cash is the change
        (`cash_source: round standings`);
      - a prize won with no worth: the worth is the change minus the cash
        (`worth_source: round standings`), when the line names the prize, i.e. folds it.
    ACCEPTED ONLY WHEN THE OTHER CONTESTANTS' FIGURES DID NOT MOVE, with or without the
    toss-up money between the lines (recaps place it inconsistently); exactly one of the two
    readings may fit. `from_final: True` when the line used is the game's last, since the
    final standings then confirm it by construction."""
    lines = {}
    for i, r in enumerate(rounds):
        if r["type"] in MONEY_TYPES and r["round_source"] == "structure":
            st = round_standings.get(r["task_label"])
            if st:
                lines[i] = {m: e for e, m in zip(st, assign_contestants([e["player"] for e in st], roster))
                            if m is not None and e.get("cash") is not None}
    last_line = max(lines) if lines else None
    def known(q):
        """Is this round's money settled (so a stretch can be bridged across it)?"""
        if q["type"] == "toss_up":
            return q["banked"] is not None
        if q["type"] not in MONEY_TYPES or q.get("continued_by") is not None:
            return True
        return q["banked"] is not None or q["banked_why_not"] == "nobody solved" or not q["calls"]

    for i, r in enumerate(rounds):
        if r["type"] not in MONEY_TYPES or not r["solver"] or r.get("continued_by") is not None:
            continue
        b = (r["banked"] or {}).get(r["solver"])
        unpriced = r["banked"] is None and r["banked_why_not"] not in (None, "nobody solved")
        worth_gap = b is not None and b.get("prizes_unknown") == 1
        # RULE-PRICED: the solver's money rests on a hit the recap gave no figure for, which
        # our rules priced (the user's call, 2026-10-15: printed standings may override it).
        rule_priced = (b is not None and b.get("cash_source") == "calls"
                       and not b["prizes_unknown"]
                       and any(c["player"] == r["solver"] and c["outcome"] == "hit"
                               and c["value_source"] not in ("stated", None) for c in r["calls"]))
        # TWO PRINTED FACTS AGAINST THE CALLS: the reader's transcribed solve figure differs from
        # what the calls price to; if the standings line's change agrees with that figure, the
        # recap has said the same amount twice and the calls are what is wrong (2026-10-19:
        # ~70 wrong players, e.g. ep1149 Elaina, calls $7,400, "for $6,950", line +$6,950)
        corroborate = (b is not None and b.get("cash_source") == "calls" and not b["prizes"]
                       and not b["prizes_unknown"] and b.get("stated_solve") is not None
                       and b["stated_solve"] not in (b["calls"] + b["floor_lift"], b["cash"]))
        if not (unpriced or worth_gap or rule_priced or corroborate):
            continue
        # THE STRETCH: from the line before this round to the first line at or after it. Other
        # rounds inside it are BRIDGED when their money is settled -- toss-ups as before, and
        # (2026-10-19) money rounds with no line of their own, whose modelled money is
        # subtracted. The solver may bank nothing else in the stretch but toss-ups, so the
        # change cannot belong to another round of theirs. ep489: Amanda's Jackpot Round has
        # no line; the next one, after Casey's Mystery Round, shows her $100 above our calls.
        tu, mr = collections.Counter(), collections.Counter()
        def take(q):
            if q["type"] == "toss_up":
                for who, x in q["banked"].items():
                    tu[who] += x["cash"]
                return True
            if q["type"] in MONEY_TYPES and q["banked"] and q.get("continued_by") is None:
                if r["solver"] in q["banked"]:
                    return False                  # another round of the solver's own
                for who, x in q["banked"].items():
                    mr[who] += x["cash"] + (x["prizes"] or 0)
            return True
        before, k = None, i - 1
        while k >= 0:
            q = rounds[k]
            if q.get("continued_by") == i:
                pass                              # this Speed-Up's own wheel fragment
            elif k in lines:
                before = lines[k]
                break
            elif not known(q) or not take(q):
                break
            k -= 1
        else:
            before = {}
        if before is None:
            continue
        j = i
        while j not in lines:
            j += 1
            if j >= len(rounds) or (j not in lines and (not known(rounds[j]) or not take(rounds[j]))):
                j = None
                break
            if j in lines and not take(rounds[j]):
                j = None
                break
        if j is None:
            continue
        after = lines[j]
        fits = []
        for with_tu in (True, False):
            moved = {}
            for m in roster:
                if m in after and (m in before or not before):
                    moved[m] = (after[m]["cash"] - (before[m]["cash"] if before else 0)
                                - (tu[m] if with_tu else 0) - mr[m])
            if r["solver"] not in moved:
                continue
            if all(v == 0 for m, v in moved.items() if m != r["solver"]):
                fits.append(moved[r["solver"]])
        if len(set(fits)) != 1:
            continue
        delta = fits[0]
        if corroborate and delta >= 0 and b["stated_solve"] in (delta, delta - b["extras"]):
            b.update(cash_from_calls=b["cash"], cash=delta, total=delta,
                     cash_source="round standings (corroborates the printed solve figure)",
                     from_final=j == last_line)
        elif unpriced and delta > 0:          # a solver banks something (ep52620: a $0 back-out)
            r["banked"] = {r["solver"]: {"calls": None, "floor_lift": 0, "extras": 0, "cash": delta,
                                         "prizes": 0, "prizes_unknown": 0, "total": delta,
                                         "cash_source": "round standings",
                                         "why_calls_not": r["banked_why_not"],
                                         "from_final": j == last_line}}
            r["banked_why_not"] = None
        elif rule_priced and delta >= 0 and delta not in (b["cash"], b["cash"] + b["prizes"]):
            # PROPOSED, not applied: `apply_overrides` applies it only to a player whose total
            # disagrees with the final standings (26 of 91 overrides broke a total that
            # already matched, when applied unconditionally). With a prize in the round the
            # line may or may not fold its worth, so both readings are proposed.
            cands = [delta] if not b["prizes"] else [x for x in (delta - b["prizes"], delta) if x >= 0]
            if cands:
                b["override_proposal"] = cands
        elif worth_gap and after[r["solver"]].get("prize") and j == i:
            worth = delta - b["cash"] - b["prizes"]
            if worth > 0:
                b["prizes"] += worth
                b["prizes_unknown"] = 0
                b["total"] = b["cash"] + b["prizes"]
                b["worth_source"] = "round standings"
                b["worth_from_round_standings"] = worth
                b["from_final"] = j == last_line


TEAM_CONSOLATION_FROM = "2003-01-27"   # History Wiki, Season 20 timeline (pasted by the user)


def final_floors(season, team, air_date=None):
    """The figures a FINAL line may print for a player lifted to the minimum -- one place, so
    every check that accepts "printed at the minimum" accepts the same figures.

    The era's house floor, solo and (on a team week) team. PLUS, on a TEAM week from
    2003-01-27 through S22, BOTH $500 and $1,000 (the user's ruling, 2026-10-20): the History
    Wiki's Season 20 timeline says that week "the house minimum and consolation prize for
    two-person teams are increased to $1,000", yet the recaps show the figure varying WEEK BY
    WEEK after it -- $1,000 in some team weeks, $500 in others, every team of one week alike
    (ep40914: "the $1K team minimum wasn't applied"). Nothing in S21 settles which applied when."""
    floors = {V.house_floor(season, None, team=t) for t in (False, team)} - {None}
    if (team and season is not None and int(season) <= 22
            and (air_date or "") >= TEAM_CONSOLATION_FROM):
        floors |= {500, 1000}
    return floors


def apply_overrides(game, rounds, season, team):
    """Apply a round-standings override (`fill_from_round_standings`'s `override_proposal`) to a
    player whose total DISAGREES with the final standings, or whose game prints none. The
    final standings then decide when it applies, so the player is flagged
    `floor_from_standings` (the weaker match) when they have a line to be checked against."""
    fin = {}
    for e in game.get("final_standings") or []:
        p = standings_player(e["player"], game)
        if p is not None:
            fin.setdefault(p, e)
    floors = final_floors(season, team, game.get("air_date"))
    for who, t in game["totals"].items():
        props = [(r, r["banked"][who]) for r in rounds
                 if "override_proposal" in ((r["banked"] or {}).get(who) or {})]
        if not props:
            continue
        if not t["complete"]:
            continue                          # the gap is the missing round, not this one
        e = fin.get(who)
        has_final = e is not None and e.get("cash") is not None
        v = t["cash"] + t["prizes"]

        def agrees(x):
            return e["cash"] == x or (e["cash"] in floors and x < e["cash"])
        if has_final and agrees(v):
            continue                          # already agrees: leave the calls' money
        if len(props) != 1:
            continue                          # several: no single round to blame
        r, b = props[0]
        cands = b["override_proposal"]
        if has_final:
            fit = [d for d in cands if agrees(v - b["cash"] + d)]
            cands = fit if len(fit) == 1 else []
        elif len(cands) != 1:
            cands = []
        if not cands:
            continue
        d = cands[0]
        t["cash"] += d - b["cash"]
        if t["total"] is not None:
            t["total"] += d - b["cash"]
        b.update(cash_from_calls=b["cash"], cash=d,
                 total=None if b["total"] is None else d + b["prizes"],
                 cash_source="round standings (overrides rule-priced calls)")
        if has_final:
            t["floor_from_standings"] = True
    for r in rounds:
        for b in (r["banked"] or {}).values():
            b.pop("override_proposal", None)


def lift_floors_from_standings(game, rounds, season, team, air_date=None):
    """Apply the house minimum to a solve below it when the recap's final standings show it
    was applied.

    The minimum is lifted only WITH EVIDENCE (`banked`): the lift is real on most sub-floor
    solves but not all (team weeks bank $1,500-$1,700 against a $2,000 team floor). A
    player's printed final figure is evidence when it exceeds our total by EXACTLY the lift
    of their unlifted sub-floor solves -- all of them, or exactly one. Each lifted round
    records `floor_evidence: final standings`; the totals move with it."""
    st = {}
    for e in game.get("final_standings") or []:
        p = standings_player(e["player"], game)
        if p is not None:
            st.setdefault(p, e)
    for who, t in game["totals"].items():
        e = st.get(who)
        if e is None or e.get("cash") is None or not t["complete"] or t["prizes_unknown"]:
            continue
        gap = e["cash"] - t["cash"] - t["prizes"]
        # A PAID BONUS WITH NO VALUE (S10-S12 pays $500 or $1,000 with no date boundary):
        # the standings settle it when the gap is exactly one of the two.
        unpriced = [(r, (r["banked"] or {}).get(who)) for r in rounds
                    if (r["banked"] or {}).get(who, {}).get("bonus_unpriced")]
        if unpriced:
            if len(unpriced) == 1 and unpriced[0][1]["bonus_unpriced"] == 1 and gap in (500, 1000):
                r, b = unpriced[0]
                b["extras"] += gap
                b["cash"] += gap
                if b["total"] is not None:
                    b["total"] += gap
                b["bonus_unpriced"] = 0
                b["bonus_evidence"] = "final standings"
                t["cash"] += gap
                if t["total"] is not None:
                    t["total"] += gap
                t["floor_from_standings"] = True
            continue
        if gap <= 0:
            continue
        subs = []
        for r in rounds:
            b = (r["banked"] or {}).get(who)
            if (r["type"] not in MONEY_TYPES or not b or b.get("cash_source") != "calls"
                    or b["floor_lift"]):
                continue
            floor = V.house_floor(season, None, team=team)
            if floor and b["calls"] + b["extras"] < floor:
                subs.append((r, b, floor - b["calls"] - b["extras"]))
        pick = None
        if subs and sum(x for _, _, x in subs) == gap:
            pick = subs
        else:
            one = [s for s in subs if s[2] == gap]
            pick = one if len(one) == 1 else None
        for r, b, x in pick or []:
            b["floor_lift"] += x
            b["cash"] += x
            if b["total"] is not None:
                b["total"] += x
            b["floor_evidence"] = "final standings"
            t["cash"] += x
            if t["total"] is not None:
                t["total"] += x
            t["floor_from_standings"] = True


SOLVED_FROM_FINAL = "final standings (the player's one unpriced round)"


def solve_one_unpriced_round(game, rounds):
    """ONE VALUE MISSING AND SOLVABLE (the user's rule, restated 2026-10-19): a player whose
    ONLY unknown is one money round they solved, with no prize of unknown worth, gets that
    round's cash from their printed FINAL figure minus everything else they banked.

    Nothing independent is left to check it -- the final line supplies the value -- so the
    player is flagged `floor_from_standings` (the weaker match), the round carries
    `cash_source` SOLVED_FROM_FINAL with `from_final`, and `banked_why_not` keeps why the
    calls could not price it. A difference of zero or less is not taken: a solver banks
    something."""
    st = {}
    for e in game.get("final_standings") or []:
        p = standings_player(e["player"], game)
        if p is not None:
            st.setdefault(p, e)
    for who, t in game["totals"].items():
        e = st.get(who)
        if (t["complete"] or t["prizes_unknown"] or len(t["missing_rounds"]) != 1
                or e is None or e.get("cash") is None):
            continue
        r = next((r for r in rounds if r["label"] == t["missing_rounds"][0]), None)
        if r is None or r["banked"] is not None:
            continue
        # a single toss-up whose stake is unreadable (`$K Toss-Up`, 2026-10-19) but whose one
        # correct buzz is this player is solvable the same way
        tu_winner = (r["type"] == "toss_up" and not r.get("puzzles") and
                     [b.get("contestant") for b in r.get("buzzes") or []
                      if b.get("outcome") == "correct_buzz"] == [who])
        if not tu_winner and (r["type"] not in MONEY_TYPES or r["solver"] != who):
            continue
        d = e["cash"] - t["cash"] - t["prizes"]
        # A PRIZE WON IN THAT ROUND is in the final figure too: a known worth comes off the
        # solved amount; an unknown one cannot, so the amount is cash AND worth together
        # (`cash_includes_prize`) -- right for the total, not for a cash question
        up = r.get("unpriced_prizes") or {"known": 0, "unknown": 0}
        cash = d - up["known"]
        if cash <= 0:
            continue
        mixed = bool(up["unknown"])
        r["banked"] = {who: {"calls": None, "floor_lift": 0, "extras": 0, "cash": cash,
                             "prizes": up["known"], "prizes_unknown": 0, "total": d,
                             "cash_source": SOLVED_FROM_FINAL, "cash_includes_prize": mixed,
                             "why_calls_not": r["banked_why_not"], "from_final": True}}
        r["banked_why_not"] = None
        t["cash"] += cash
        t["prizes"] += up["known"]
        t["total"] = t["cash"] + t["prizes"]
        if mixed:
            t["cash_includes_prize"] = True
        t["missing_rounds"], t["complete"] = [], True
        t["floor_from_standings"] = True


def derive_prize_worths(game):
    """Fill a player's unknown prize worth from the recap's FINAL STANDINGS figure.

    THE ONE PLACE THIS FILE USES A VALUE A PATTERN READ FROM A RECAP, and it is labelled so.
    `final_standings` is `recap_parse.parse_standings` over the last standings line. Where a
    player's every round is priced and they hold prizes of unknown worth, their printed
    figure minus the cash and known worths we banked is what those prizes were worth, IF the
    recapper folded the worth in. Over players whose every worth IS known, the figure is cash
    plus worth 85% of the time and cash alone almost never (`check.py games` section 5), so a
    positive difference is read as the worth; zero means the recapper left it out.

    Writes, per player holding an unknown worth: `prizes_derived` (the difference, one prize
    or the SUM of several, see `prizes_unknown`), `total_derived` (cash + prizes + it), and
    `derived_why` naming why there is none. `total` is NOT changed: it stays None, so an
    analysis that wants only the LLM's numbers gets them, and one that accepts derived worths
    reads `total_derived`."""
    st = {}
    for e in game.get("final_standings") or []:
        p = standings_player(e["player"], game)
        if p is not None:
            st.setdefault(p, e)
    for who, t in game["totals"].items():
        if not t["prizes_unknown"]:
            continue
        t["prizes_derived"] = t["total_derived"] = None
        e = st.get(who)
        if not t["complete"]:
            t["derived_why"] = "a round's money is unknown"
        elif e is None or e.get("cash") is None:
            t["derived_why"] = "no final standings figure"
        else:
            d = e["cash"] - t["cash"] - t["prizes"]
            if d > 0:
                t["prizes_derived"] = d
                t["total_derived"] = t["cash"] + t["prizes"] + d
                t["derived_why"] = None
            elif d == 0:
                t["derived_why"] = "the printed figure is our cash: the worth was left out"
            else:
                t["derived_why"] = "the printed figure is below our banked money"


# ---------------------------------------------------------------------------------------
# one game

REREAD = {}                                   # filled by `build` from `reread.load()`
REREAD_SOURCE = "reread: the recap's stated figure"


_ALIAS = "Zzq"
ALIAS_COLLISIONS = True     # False only to measure what the aliasing changes


def collision_aliases(labels):
    """{letters: alias} for the contestants whose first-name KEY collides with another's.

    `V.first_name` is deliberately loose -- one word for a person, a team's two parts in
    sorted order -- so `A & J` and `J & A`, `Jennifer A` and `Jennifer H`, `M & A boys` and
    `M & A girls` are ONE key, and their money pooled under one of them (8 census1 games,
    2026-10-20). Only where the final standings themselves list two such contestants does each
    get an alias: `Zzq` + its letters in order, which `first_name` keeps distinct."""
    by_key = collections.defaultdict(set)
    for lab in labels:
        letters = re.sub(r"[^a-z]", "", (lab or "").lower())
        if letters:
            by_key[V.first_name(lab)].add(letters)
    out = {}
    for group in by_key.values():
        # a name that is the START of a longer one in its group (a bare "Jennifer" beside
        # "Jennifer A") could be either: it is never aliased, so it stays ambiguous
        full = {l for l in group if not any(o != l and o.startswith(l) for o in group)}
        if len(full) > 1:
            out.update({l: _ALIAS + l for l in full})
    return out


def _rename(obj, fn):
    """`obj` with every string (and dict key) passed through `fn`."""
    if isinstance(obj, dict):
        return {fn(k) if isinstance(k, str) else k: _rename(v, fn) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_rename(v, fn) for v in obj]
    return fn(obj) if isinstance(obj, str) else obj


def alias_plan(res, final_standings=None):
    """(to_alias, back) for a game whose contestants collide on a first-name key, else None.

    THE ONE DECISION, used by `build_game` AND the validator, so both alias the same games the
    same way. The names tested are the ones the READER wrote: the final line's labels are not
    used, because its parser cuts and drops labels (`Jennifer H` read as `H`), and a cut label
    split one team in two. A name spelled exactly as one of the colliding contestants is
    theirs; anything else (a bare "Jennifer") is left as written, since it is genuinely
    ambiguous. KEPT ONLY IF THE GAME STILL HAS THREE CONTESTANTS: a reader who wrote ONE team
    both ways round (`C & M`, `M & C`) would otherwise become a fourth player."""
    if not ALIAS_COLLISIONS:
        return None
    labels = list(_names_in(res)[0])
    aliases = collision_aliases(labels)
    if not aliases:
        return None

    def to_alias(s):
        return aliases.get(re.sub(r"[^a-z]", "", s.lower()), s) if len(s) < 40 else s
    back = {}
    for lab in labels:
        a = aliases.get(re.sub(r"[^a-z]", "", (lab or "").lower()))
        if a and a not in back:
            back[a] = lab
    if len(_Roster(_rename(res, to_alias), _rename(final_standings or [], to_alias)).roster) != 3:
        return None
    return to_alias, back


def build_game(path, task, struct, status, cats, team, structure=STRUCT):
    res = json.loads(path.read_text(encoding="utf-8"))
    plan = alias_plan(res, (struct or {}).get("final_standings"))
    if plan:
        to_alias, back = plan
        ares = _rename(res, to_alias)
        astruct = dict(struct or {}, final_standings=_rename((struct or {}).get("final_standings") or [], to_alias))
        # the re-reads name contestants by their real labels, so they are aliased too for the
        # length of this build (else a re-read final looked missing and was added twice)
        eid = res.get("episode_id")
        saved = (REREAD.get(eid), LEDGER.get(eid), ADJ.get(eid))
        try:
            for d, v in zip((REREAD, LEDGER), saved):
                if v is not None:
                    d[eid] = _rename(v, to_alias)
            if saved[2] is not None:
                ADJ[eid] = {(to_alias(w), lab): _rename(x, to_alias) for (w, lab), x in saved[2].items()}
            game = _build_game(ares, path, task, astruct, status, cats, team, structure)
        finally:
            for d, v in zip((REREAD, LEDGER, ADJ), saved):
                if v is not None:
                    d[eid] = v
        game = _rename(game, lambda s: back.get(s, s))
        game["roster_aliased"] = sorted(back.values())
        return game
    return _build_game(res, path, task, struct, status, cats, team, structure)


def _build_game(res, path, task, struct, status, cats, team, structure=STRUCT):
    eid = res.get("episode_id")
    season = task.get("season")
    names = _Roster(res, (struct or {}).get("final_standings"))
    struct_bonus = [r.get("label") for r in (struct or {}).get("rounds") or []
                    if r.get("type") == "bonus"]
    game = {
        "episode_id": eid,
        "air_date": task.get("air_date"),
        "season": season,
        "url": task.get("url"),
        "label": _label(eid),
        "team_week": team,
        "agent": res.get("agent"),
        "file": path.name,
        "players": names.roster,
        "roster_status": names.status,
        "roster_unresolved": names.unresolved,
        "notes": res.get("notes"),
    }
    rounds = []
    prev_rnd = prev_er = prev_round = None
    wheel_round = 0
    walked = [(rnd, _as_teams(er), carried)
              for rnd, er, carried in V.walk_rounds(task, res, structure=structure)]
    game["car_without_entry"] = mark_held_halves([(rnd, er) for rnd, er, _ in walked])
    for index, (rnd, er, carried) in enumerate(walked):
        rtype = er.get("type")
        srow = status.get((path.name, er.get("label")))
        if rtype == "wheel":
            wheel_round += 1
        continues = V.torn_continuation(prev_rnd, rnd, prev_er)
        if continues and prev_round is not None:
            prev_round["final_spin"] = True
            prev_round["continued_by"] = index
        calls_raw = er.get("calls") or []
        phase_unknown = bool(er.get("holds_both_phases")) and not any(c.get("phase") for c in calls_raw)
        answer = _answer(rnd, er)
        crossword = bool(er.get("crossword_words") or rnd.get("crossword_words"))
        letters = [ch for ch in answer.upper() if "A" <= ch <= "Z"]
        shown = set(carried)
        calls = []
        for seq, c in enumerate(calls_raw):
            amt, src = applied_value(c, er, rnd, season) if rtype in MONEY_TYPES else ("", None)
            calls.append({
                "seq": seq,
                "player": names(c.get("player")),
                "player_as_written": c.get("partner") or c.get("player"),
                "letter": c.get("letter"),
                "outcome": c.get("outcome"),
                "count": c.get("count"),
                "value": c.get("value"),
                "value_applied": None if amt == "" else amt,
                "value_source": src,
                "wedge": (c.get("wedge") or "").strip().upper() or None,
                "token_used": (c.get("token_used") or "").strip().upper() or None,
                "flip": c.get("flip"),
                "phase": None if phase_unknown else (c.get("phase") or rtype),
                "penalty_waived": bool(c.get("penalty_waived")),
                "inferred": c.get("inferred"),
                "note": c.get("note"),
                # The board just BEFORE this call: letters in the answer, and how many of
                # them earlier hits (and a wheel fragment's, for its Speed-Up) had revealed.
                "total_letters": len(letters) if letters else None,
                "letters_filled": sum(ch in shown for ch in letters) if letters else None,
            })
            if c.get("outcome") in V.HIT_LIKE and c.get("letter"):
                shown.add(str(c["letter"]).upper())
        # Categories are keyed on the SPLITTER's label (the task round's); a recovered round
        # has none. A bonus round's goes through the splitter's bonus label, as
        # `load_bonus_rounds` always matched it.
        if rtype == "bonus":
            if len(struct_bonus) == 1:
                slabel = struct_bonus[0]
            else:
                hits = [l for l in struct_bonus if V._norm_label(l) == V._norm_label(er.get("label"))]
                slabel = hits[0] if len(hits) == 1 else None
            cat = cats.get((eid, slabel, 0)) if slabel is not None else None
        else:
            cat = None if rnd.get("_recovered") else cats.get((eid, rnd.get("label"), 0))
        r = {
            "index": index,
            "label": er.get("label"),
            "task_label": rnd.get("label"),
            "type": rtype,
            "round_source": "recovered" if rnd.get("_recovered") else "structure",
            "wheel_round": wheel_round if rtype == "wheel" else None,
            "category": (cat or {}).get("category"),
            "category_source": (cat or {}).get("source"),
            "answer": answer or None,
            "crossword": crossword,
            "second_puzzle": bool(er.get("second_puzzle")),
            "holds_both_phases": bool(er.get("holds_both_phases")),
            "phase_unknown": phase_unknown,
            "continues_fragment": continues,
            "continued_by": None,
            "final_spin": (rtype == "speed_up" or bool(er.get("holds_both_phases"))
                           or any(c.get("phase") == "speed_up" for c in calls_raw)),
            "speed_up_rate": er.get("speed_up_rate"),
            "ordering": er.get("ordering"),
            "unclear": bool(er.get("unclear")),
            "g1": (srow or {}).get("g1"),
            "g7": (srow or {}).get("g7"),
            "g8": (srow or {}).get("g8"),
            "money_status": money_status(srow, rnd) if rtype in MONEY_TYPES else None,
            "status_row": srow is not None,
            "calls": calls,
            "solver": None,
            "banked": None,
            "banked_why_not": None,
        }
        if rtype in MONEY_TYPES:
            if any(c["outcome"] == "solve" for c in calls):
                parts = [(er, rnd)]
                why = None
                if continues:
                    if prev_er is None:
                        why = "its wheel fragment is missing"
                    else:
                        parts.append((prev_er, prev_rnd))
                key, got, why2 = banked(parts, season, team, rnd.get("prose"), task.get("air_date"))
                r["solver"] = names.from_key(key, next(
                    (c["player"] for c in calls if c["outcome"] == "solve"), None))
                why = why or why2
                if why:
                    r["banked_why_not"] = why
                    # what the solver won there, so a value solved later can be split
                    pz = [_solver_prizes(e, key) for e, _ in parts]
                    r["unpriced_prizes"] = {"known": sum(x for x, _ in pz),
                                            "unknown": sum(u for _, u in pz)}
                else:
                    r["banked"] = {r["solver"]: got}
                    # A CATEGORY BONUS CAN GO TO A NON-SOLVER (RULES.md): when the solver
                    # misses the follow-up question, another contestant may answer it and bank
                    # the bonus with no call of their own. `banked` only banks the solver.
                    sp = er.get("second_puzzle") if isinstance(er.get("second_puzzle"), dict) else {}
                    for k, amt in V.banked_extras(er, season, task.get("air_date")).items():
                        who = names.from_key(k, k)
                        # A PUZZLER THE READER SAYS THE SOLVER WON, written under a name the
                        # roster cannot place (ep112837: "Kevin" for C & K), is the solver's,
                        # not a fourth player's (2026-10-19)
                        if (who not in names.roster and sp.get("was_solver") is True
                                and V.first_name(str(sp.get("player") or "")) == k and amt):
                            sb = r["banked"][r["solver"]]
                            sb["extras"] += amt
                            sb["cash"] += amt
                            if sb["total"] is not None:
                                sb["total"] += amt
                            sb["puzzler_from"] = sp.get("player")
                            continue
                        if who != r["solver"] and amt:
                            r["banked"][who] = {"calls": 0, "floor_lift": 0, "extras": amt,
                                                "cash": amt, "prizes": 0, "prizes_unknown": 0,
                                                "total": amt, "cash_source": "bonus"}
        elif rtype == "toss_up":
            # Each buzz keeps the reader's fields and gains `contestant`, its roster member.
            r["buzzes"] = [dict(b, contestant=names(b.get("player") or b.get("team")))
                           for b in er.get("buzzes") or []] or er.get("buzzes")
            # A Triple Toss-Up or a Fortune Frenzy holds several puzzles, each with its own
            # buzzes; the reader puts them in `puzzles`, and the round-level `buzzes` is empty.
            r["puzzles"] = [{"answer": pz.get("answer"),
                             "buzzes": [dict(b, contestant=names(b.get("player") or b.get("team")))
                                        for b in pz.get("buzzes") or []]}
                            for pz in er.get("puzzles") or []] or None
            won = V.multi_tossup_money(er, season) if r["puzzles"] else V.tossup_money(er, season)
            if won is None:
                r["banked_why_not"] = "the toss-up cannot be priced (no stake, or several winners)"
            else:
                # A toss-up banks its stake; it is in `calls` and `cash` alike.
                # On a team week a reader can name the PARTNER who buzzed (`player: Mark`) with
                # the team beside it (`team: K & M`). The team banks the money, so key by it.
                teammap = {V.first_name(b["player"]): b["team"]
                           for b in (r["buzzes"] or []) + [b for pz in r["puzzles"] or []
                                                           for b in pz["buzzes"]]
                           if b.get("player") and b.get("team")}

                def _who(k):
                    if k in names.by_key or k not in teammap:
                        return names.from_key(k, k)
                    return names(teammap[k])
                # SUMMED per roster member: on a team week the reader can write one team's
                # puzzles under different names ("Grace & Tony", then "Tony"), and a dict
                # built one key at a time kept only the last -- 13 Triple Toss-Ups, S40-S43,
                # each lost a $2,000 stake (2026-10-19, ep151999)
                per_who = collections.Counter()
                for k, v in won.items():
                    per_who[_who(k)] += v
                r["banked"] = {w: {"calls": v, "floor_lift": 0, "extras": 0, "cash": v,
                                   "prizes": 0, "prizes_unknown": 0, "total": v,
                                   "cash_source": "stake"}
                               for w, v in per_who.items()}
                # A multi-puzzle round has a solver only when one player took every puzzle.
                swept = r["puzzles"] is None or all(
                    sum(b.get("outcome") == "correct_buzz" for b in pz["buzzes"]) == 1
                    for pz in r["puzzles"])
                r["solver"] = (next(iter(r["banked"]), None)
                               if len(r["banked"]) == 1 and swept else None)
        elif rtype == "bonus":
            r.update({
                "outcome": er.get("outcome"),
                "player": er.get("player"),
                "team": er.get("team"),
                "answer": er.get("answer") or er.get("prose_answer"),
                "board_before": er.get("board_before"),
                "picks": er.get("picks"),
                "wild_card_pick": er.get("wild_card_pick"),
                "board_after": er.get("board_after"),
                "said": er.get("said"),
                "landed_on": er.get("landed_on"),
                "prize_figure": er.get("prize_figure"),
                "prize_item": er.get("prize_item"),
                "prize_won": er.get("prize_won"),
                "note": er.get("note"),
            })
        rounds.append(r)
        prev_rnd, prev_er, prev_round = rnd, er, r
    game["rounds"] = rounds

    # THE GAME'S WINNER is who played the bonus round. On a team week the bonus round's
    # `player` is one partner and `team` is the name the calls use.
    bonus = [r for r in rounds if r["type"] == "bonus"]
    if bonus:
        raw = bonus[0].get("team") or bonus[0].get("player")
        game["winner"] = names.from_key(V.first_name(raw or ""), raw)
    else:
        game["winner"] = None

    fill_from_round_standings(rounds, (struct or {}).get("round_standings") or {}, names.roster)

    # WHAT EACH PLAYER BANKED over the game, from every round whose money is known. A round
    # whose money is NOT known is listed, so a total is never mistaken for complete.
    #
    # COMPLETENESS IS PER PLAYER. Only the solver banks anything from a money round, so a
    # round whose money is unknown leaves only ITS SOLVER's total incomplete when the solver
    # is known; everyone else banked $0 there. A toss-up that cannot be priced leaves its
    # winners incomplete when they are known, and everyone when they are not.
    # EVERY BANKED NAME IS ONE OF THE THREE (the user, 2026-10-19: a phantom fourth player
    # "should just never happen"). Money under a name the roster cannot place is set aside in
    # `unassigned_money` and the game reads as a roster that does not line up -- never as a
    # fourth total, and never as one of the three being short.
    # THE TARGETED RE-READ (`reread.py`, 2026-10-19): a round we could not price takes the
    # figure a reader quoted from the recap, once `reread.load` has checked the quote is
    # verbatim and holds the figure. A printed figure, so `cash_source` says where it came from.
    rr = REREAD.get(game["episode_id"]) or {}
    for (lab, who), e in (rr.get("rounds") or {}).items():
        r = next((r for r in rounds if r["label"] == lab and r["banked"] is None), None)
        if r is None or who not in game["players"]:
            continue
        up = r.get("unpriced_prizes") or {"known": 0, "unknown": 0}
        # A FIGURE QUOTED AS CASH AND PRIZES TOGETHER ("$13,250 cash and prizes", or a note
        # saying it includes a prize): the total, with the cash part unstated -- handled as a
        # solved round holding a prize is (`cash_includes_prize`)
        mixed = bool(re.search(r"cash\s*(?:&|and)\s", e["quote"], re.I)
                     or re.search(r"\binclud", e.get("note") or "", re.I))
        if mixed:
            cash = e["cash"] - up["known"]
            if cash < 0:
                continue
            b = {"cash": cash, "prizes": up["known"], "prizes_unknown": 0, "total": e["cash"],
                 "cash_includes_prize": True}
        else:
            b = {"cash": e["cash"], "prizes": up["known"], "prizes_unknown": up["unknown"],
                 "total": None if up["unknown"] else e["cash"] + up["known"]}
        r["banked"] = {who: dict({"calls": None, "floor_lift": 0, "extras": 0,
                                  "cash_source": REREAD_SOURCE, "quote": e["quote"],
                                  "why_calls_not": r["banked_why_not"]}, **b)}
        r["banked_why_not"] = None
        if r["type"] in MONEY_TYPES:
            r["solver"] = who
    game["unassigned_money"] = []
    for r in rounds:
        for who in [p for p in (r["banked"] or {}) if p not in game["players"]]:
            b = r["banked"][who] if who == r["solver"] else r["banked"].pop(who)
            game["unassigned_money"].append({"round": r["label"], "name": who, "cash": b["cash"],
                                             "prizes": b["prizes"]})
        if r["banked"] and r["solver"] is not None and r["solver"] not in game["players"]:
            # the SOLVER is the unplaceable name: the round's money is nobody's we can name
            r["banked"], r["banked_why_not"] = None, "the solver matches no contestant"
    totals = collections.defaultdict(lambda: {"cash": 0, "prizes": 0, "prizes_unknown": 0, "total": 0})
    unknown = []
    incomplete = collections.defaultdict(list)
    everyone = set(game["players"])
    for r in rounds:
        if r["type"] not in MONEY_TYPES + ("toss_up",):
            continue
        if r["type"] in MONEY_TYPES and not r["calls"]:
            continue
        if r.get("continued_by") is not None:
            continue      # a wheel fragment: its money is banked with the Speed-Up
        if r["banked"] is None and r["banked_why_not"] not in (None, "nobody solved"):
            unknown.append(r["label"])
            if r["type"] in MONEY_TYPES and r["solver"] in everyone:
                who = {r["solver"]}
            elif r["type"] == "toss_up" and not r.get("puzzles"):
                w = [b.get("player") or b.get("team") for b in r.get("buzzes") or []
                     if b.get("outcome") == "correct_buzz"]
                who = {names(x) for x in w} if len(w) == 1 and w[0] else set(everyone)
            else:
                who = set(everyone)
            for p in who:
                incomplete[p].append(r["label"])
            continue
        for who, b in (r["banked"] or {}).items():
            t = totals[who]
            t["cash"] += b["cash"]
            t["prizes"] += b["prizes"]
            t["prizes_unknown"] += b.get("prizes_unknown", 0)
            t["total"] = None if t["prizes_unknown"] else t["cash"] + t["prizes"]
    for p in incomplete:
        totals[p]       # a player who banked nothing known still gets an (incomplete) entry
    for p, t in totals.items():
        t["missing_rounds"] = incomplete.get(p, [])
        t["complete"] = not t["missing_rounds"]
    game["totals"] = dict(totals)
    game["totals_missing_rounds"] = unknown
    # `PARTING GIFTS` is a $0 finish only BEFORE S20, when a $0 finisher got gifts instead of
    # cash (the user pasted the history wiki's Season 20 changes, 2026-10-19); from S20 a $0
    # finisher got $500, so the phrase would not mean $0 there
    pre20 = season is not None and int(season) < 20
    others = (struct or {}).get("final_others")
    if others is None and pre20 and (struct or {}).get("final_others_pg"):
        others = 0                        # "Others: PARTING GIFTS": every unnamed member, $0
    fs = []
    for e in (struct or {}).get("final_standings") or []:
        if e.get("parting_gifts"):
            if not pre20:
                continue
            if _match(e["player"], names.roster) is None and others is None:
                others = 0                # "Ladies: PARTING GIFTS": a group, $0 each
                continue
        fs.append(e)
    game["final_standings"] = complete_standings(
        fs or None, names.roster, (struct or {}).get("final_gt"), others)
    # ...and a final figure the line did not give, or gave under a name we could not place
    fin = rr.get("final") or {}
    if fin:
        st = game["final_standings"] or []
        placed = [e for e in st if e.get("contestant") in game["players"]]
        have = {e["contestant"] for e in placed}
        add = [{"player": c, "cash": e["cash"], "holdings": [], "prize": None, "source": "reread",
                "contestant": c, "quote": e["quote"]} for c, e in fin.items() if c not in have]
        if add:
            game["final_standings"] = placed + add
    game["final_gt"] = (struct or {}).get("final_gt")
    apply_overrides(game, rounds, season, team)
    lift_floors_from_standings(game, rounds, season, team, task.get("air_date"))
    for r in rounds:
        for who, b in (r["banked"] or {}).items():
            if b.get("bonus_unpriced") and who in game["totals"]:
                tt = game["totals"][who]
                tt["missing_rounds"].append(r["label"] + " (a paid bonus with no value)")
                tt["complete"] = False
    solve_one_unpriced_round(game, rounds)
    derive_prize_worths(game)
    apply_ledger(game, rounds, LEDGER.get(game["episode_id"]) or {})
    apply_adjudication(game, rounds, ADJ.get(game["episode_id"]) or {})
    apply_bonus_reread(game, rounds, BONUS.get(game["episode_id"]))
    game["mdw"] = mdw_pickups(rounds)
    game["prize_wedges"] = prize_wedge_pickups(rounds, [er for _, er, _ in walked])
    game["express"] = express_pickups(rounds, [er for _, er, _ in walked])
    game["prizes"] = prizes_won(rounds, [er for _, er, _ in walked])
    game["theme"] = game_theme(game, task)
    return game


BONUS = {}                                    # filled by `build` from `reread.load_bonus()`


def apply_bonus_reread(game, rounds, entry):
    """THE BONUS RE-READ (`reread.py export-bonus`, 2026-10-20): a WON bonus round with no
    prize figure takes a value from the reader, labelled by how it was got
    (`prize_value_source`), never into `prize_figure` itself:

      - `printed`: the recap prints the prize's worth (a verbatim quote holding it);
      - `grand total`: the recap prints only the winner's NEW GRAND TOTAL, so the value is
        that total minus the recap's own printed MAIN-GAME final for them -- a value BACKED
        OUT OF A TOTAL (the user's rule), and only when positive. A multi-day total never
        reaches here (`load_bonus` drops it).
    The bonus round stays out of the main-game totals: usability is judged on each apart
    (the user, 2026-10-20)."""
    if not entry:
        return
    b = next((r for r in rounds if r["type"] == "bonus"), None)
    if b is None or not b.get("prize_won") or V._num(b.get("prize_figure")) is not None:
        return
    if isinstance(entry.get("value"), int):
        b.update(prize_value=entry["value"], prize_value_source="printed",
                 prize_value_quote=entry.get("quote"))
        return
    gt = entry.get("grand_total")
    who = b.get("team") or b.get("player")
    fin = next((e.get("cash") for e in game.get("final_standings") or []
                if e.get("contestant") and V.first_name(e["contestant"]) == V.first_name(who or "")), None)
    if isinstance(gt, int) and isinstance(fin, int) and gt > fin:
        b.update(prize_value=gt - fin, prize_value_source="grand total",
                 prize_value_grand_total=gt, prize_value_main_final=fin,
                 prize_value_quote=entry.get("quote"))


ADJ = {}                                      # filled by `build` from `reread.load_adjudications()`
ADJ_SOURCE = "reread3: adjudicated against the recap"


def adjudicated_rounds(game, who, adj, strict=False):
    """{round label: figure} settling every round where this player's two readings disagreed,
    or None when any dispute is UNCLEAR or was not answered. `A` keeps our figure.

    `strict` also refuses a `neither` verdict. Readings A and B are both round TOTALS, prize
    worths included; a reader's third figure is not reliably one -- readers wrote "$X cash &
    trip" as the cash alone in some rounds and with the trip in others (r3_06's note). A
    merge that must then equal the final line catches a wrong one; a verdict that the RECAP
    contradicts itself rests on the figures being right, so it uses `strict`."""
    mine = {lab: d for (w, lab), d in (adj or {}).items() if w == who}
    if not mine or any(d["verdict"] == "unclear" or not isinstance(d.get("cash"), int)
                       and d["verdict"] != "A" for d in mine.values()):
        return None
    # strict: ONLY verdicts for OUR figure. Even reading B can be cash alone where the ledger
    # left a trip out (r3_01, ep721: "B, $8,200 cash" of a $19,835 round), so the only
    # figures known to follow one convention are ours
    if strict and any(d["verdict"] != "A" for d in mine.values()):
        return None
    out = {}
    for lab, d in mine.items():
        if d["verdict"] == "A":
            r = next((r for r in game["rounds"] if r["label"] == lab), None)
            b = ((r or {}).get("banked") or {}).get(who)
            out[lab] = ((b["cash"] or 0) + (b["prizes"] or 0)) if b else 0
        else:
            out[lab] = d["cash"]
    return out


def apply_adjudication(game, rounds, adj):
    """THE ADJUDICATION RE-READ (`reread.py export-adjudicate`, 2026-10-20): a reader shown
    BOTH readings of each disputed round (ours and reread2's ledger) said which one the recap
    supports, with a verbatim quote. For a player whose total disagrees with the final line
    and whose every dispute is settled: if the settled figures make the total EQUAL the
    printed final figure, those rounds take them (`cash_source: ADJ_SOURCE`,
    `totals[p]["from_adjudication"]`), a WEAKER match, since the acceptance is agreement with
    the final line. Otherwise nothing here changes; the report reads the same settlement as
    the recap contradicting itself. NOT an independent read: the reader saw both figures."""
    if not adj or not game.get("final_standings"):
        return
    floors = final_floors(game["season"], game["team_week"], game.get("air_date"))
    for e in game["final_standings"]:
        who, pr = e.get("contestant"), e.get("cash")
        t = game["totals"].get(who)
        if pr is None or not t or not t["complete"] or t["prizes_unknown"] or t.get("from_ledger"):
            continue
        ours = t["cash"] + t["prizes"]
        if pr == ours or (t["prizes"] and pr == t["cash"]) or (pr in floors and ours < pr):
            continue
        settled = adjudicated_rounds(game, who, adj)
        if settled is None:
            continue
        cur = {}
        for r in rounds:
            b = (r["banked"] or {}).get(who)
            if b:
                cur[r["label"]] = (b["cash"] or 0) + (b["prizes"] or 0)
        new_total = sum(v for lab, v in cur.items() if lab not in settled) + sum(settled.values())
        if not (new_total == pr or (pr in floors and new_total < pr)) or new_total == ours:
            continue
        for r in rounds:
            if r["label"] not in settled:
                continue
            old = (r["banked"] or {}).get(who) or {}
            v = settled[r["label"]]
            worth = min(old.get("prizes") or 0, v)
            r["banked"] = dict(r["banked"] or {})
            r["banked"][who] = dict(old, cash=v - worth, prizes=worth, prizes_unknown=0, total=v,
                                    cash_source=ADJ_SOURCE, cash_before_adjudication=old.get("cash"))
        cash = sum((b["cash"] or 0) for r in rounds for p, b in (r["banked"] or {}).items() if p == who)
        worth = sum((b["prizes"] or 0) for r in rounds for p, b in (r["banked"] or {}).items() if p == who)
        game["totals"][who] = dict(t, cash=cash, prizes=worth, total=cash + worth,
                                   from_adjudication=True)


LEDGER = {}                                   # filled by `build` from `reread.load_ledger()`
LEDGER_SOURCE = "reread2: the re-read ledger"


def apply_ledger(game, rounds, led):
    """THE WRONG-GAME RE-READ (`reread.py export-wrong`, 2026-10-20): a contestant whose total
    disagrees with the final line takes their rounds from the reader's LEDGER -- every round
    they won money or a prize in, each with a verbatim quote -- but ONLY when the ledger is
    complete and adds up to the recap's own final figure for them:

      - every win the reader wrote passed `load_ledger`'s quote test (none dropped);
      - every win has a figure, and every prize a printed worth;
      - every round it names is one of this game's;
      - the sum is the printed final figure (or that figure is the house minimum above it).

    The ledger then replaces ALL of that contestant's banked money, round by round
    (`cash_source: LEDGER_SOURCE`, a round we had banked to them that the ledger leaves out
    goes to $0), and `totals[p]["from_ledger"]` marks it. Because its acceptance IS agreement
    with the final line, `check.py games` counts such a game with the WEAKER matches, never as
    VERIFIED. Players whose total already agrees are never touched."""
    if not led or not game.get("final_standings"):
        return
    floors = final_floors(game["season"], game["team_week"], game.get("air_date"))
    printed = {e.get("contestant"): e.get("cash") for e in game["final_standings"]}
    by_label = {r["label"]: r for r in rounds}
    for who, c in led.items():
        pr = printed.get(who)
        t = game["totals"].get(who)
        if pr is None or c["dropped"] or not c["wins"]:
            continue
        if t is not None and t["complete"] and not t["prizes_unknown"]:
            ours = t["cash"] + t["prizes"]
            if pr == ours or (t["prizes"] and pr == t["cash"]) or (pr in floors and ours < pr):
                continue
        # A TOSS-UP WIN WITH NO FIGURE IN THE PROSE: its stake is in the heading or the era's
        # rule (a Triple Toss-Up's puzzles print none), and the summary already priced it when
        # it banked this player that toss-up -- so that stake stands for it
        wins = []
        for w in c["wins"]:
            r = by_label.get(w.get("round"))
            ours = ((r or {}).get("banked") or {}).get(who) if r and r["type"] == "toss_up" else None
            if not isinstance(w.get("cash"), int) and not w.get("prize") and ours is not None:
                w = dict(w, cash=ours["cash"], cash_from="our toss-up stake")
            wins.append(w)
        if any(not isinstance(w.get("cash"), int) and not w.get("prize") for w in wins):
            continue
        if any(w.get("prize") and not isinstance(w.get("prize_worth"), int) for w in wins):
            continue
        if any(w["round"] not in by_label for w in wins):
            continue
        per = collections.defaultdict(lambda: [0, 0])
        for w in wins:
            per[w["round"]][0] += w["cash"] if isinstance(w.get("cash"), int) else 0
            per[w["round"]][1] += w["prize_worth"] if w.get("prize") else 0
        total = sum(a + b for a, b in per.values())
        if not (total == pr or (pr in floors and total < pr)):
            continue
        for r in rounds:
            if r["label"] in per:
                cash, worth = per[r["label"]]
                old = (r["banked"] or {}).get(who) or {}
                r["banked"] = dict(r["banked"] or {})
                r["banked"][who] = {"calls": old.get("calls"), "floor_lift": 0, "extras": 0,
                                    "cash": cash, "prizes": worth, "prizes_unknown": 0,
                                    "total": cash + worth, "cash_source": LEDGER_SOURCE,
                                    "cash_before_ledger": old.get("cash")}
                r["banked_why_not"] = None
            elif who in (r["banked"] or {}) and r.get("continued_by") is None:
                old = r["banked"][who]
                r["banked"] = dict(r["banked"])
                r["banked"][who] = dict(old, cash=0, prizes=0, prizes_unknown=0, total=0,
                                        cash_source=LEDGER_SOURCE + " (not in it)",
                                        cash_before_ledger=old.get("cash"))
        cash = sum(a for a, _ in per.values())
        worth = sum(b for _, b in per.values())
        game["totals"][who] = {"cash": cash, "prizes": worth, "prizes_unknown": 0,
                               "total": cash + worth, "missing_rounds": [], "complete": True,
                               "from_ledger": True}


# ---------------------------------------------------------------------------------------
# build / load

def build(run=RUN, structure=STRUCT, out=None, verbose=True):
    run = pathlib.Path(run)
    out = pathlib.Path(out) if out else run / FILENAME
    res_dir, tasks_dir = run / "results", run / "tasks"
    status_path = res_dir / "_round_status.ndjson"
    results = sorted(res_dir.glob("*_task_*.json"))
    if not results:
        sys.exit("no results in %s" % res_dir)
    # The validator's verdicts must describe THESE results: refuse a status file older than
    # any result, since every g1/g7/g8 and money_status would then be stale.
    if not status_path.exists():
        sys.exit("%s missing -- run validate_extraction.py on this run first" % status_path)
    newest = max(p.stat().st_mtime for p in results)
    if status_path.stat().st_mtime < newest:
        sys.exit("%s is older than the newest result -- re-run validate_extraction.py "
                 "--tasks %s --results %s first" % (status_path, tasks_dir, res_dir))
    status = {}
    for line in status_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            d = json.loads(line)
            status[(d["file"], d["label"])] = d
    from categories import load_categories
    cats = load_categories()
    structs, teams = {}, {}
    with pathlib.Path(structure).open(encoding="utf-8") as fh:
        for line in fh:
            d = json.loads(line)
            last, body = None, ""
            per_round = {}
            for x in d.get("rounds") or []:
                if x.get("type") in MONEY_TYPES:
                    per_round[x.get("label")] = rp.parse_standings(x.get("body") or "") or None
                    # The line after the LAST money round, as `check.py games` reads it: an
                    # earlier round's line is not the final standings.
                    body = x.get("body") or ""
                    last = rp.parse_standings(body) or None
            structs[d["id"]] = {"rounds": [{"label": r.get("label"), "type": r.get("type")}
                                           for r in d.get("rounds") or []],
                                "final_standings": last, "round_standings": per_round,
                                "final_gt": _gt(body), "final_others": _others(body),
                                "final_others_pg": bool(_OTHERS_PG.search(body))}
            teams[d["id"]] = rp.is_team_episode(d.get("rounds") or [])
    fp = _fingerprint(run)
    global REREAD, LEDGER, ADJ, BONUS, THEME
    import reread
    REREAD = reread.load()
    LEDGER = reread.load_ledger()
    ADJ = reread.load_adjudications()
    BONUS = reread.load_bonus()
    THEME = reread.load_theme()
    t0 = time.time()
    n = missing_status = 0
    tmp = out.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as fh:
        fh.write(json.dumps({"_meta": {"version": VERSION, "run": run.name,
                                       "built": time.strftime("%Y-%m-%d %H:%M:%S"),
                                       **fp}}) + "\n")
        for p in results:
            eid = int(p.name.rsplit("_", 1)[1].split(".")[0])
            task = json.loads((tasks_dir / ("task_%s.json" % eid)).read_text(encoding="utf-8"))
            g = build_game(p, task, structs.get(eid), status, cats, teams.get(eid, False), structure)
            missing_status += sum(1 for r in g["rounds"] if not r["status_row"])
            fh.write(json.dumps(g, ensure_ascii=False) + "\n")
            n += 1
    tmp.replace(out)
    if verbose:
        print("%d games -> %s (%.0fs)" % (n, out, time.time() - t0))
        if missing_status:
            print("  %d round(s) have no row in _round_status.ndjson, so no verdicts" % missing_status)
    return out


def load_games(run=RUN, path=None, check=True):
    """Every game in the summary, as a list of dicts. Raises if the summary is missing, from
    an older version of this file, or built from different results than are on disk now."""
    run = pathlib.Path(run)
    path = pathlib.Path(path) if path else run / FILENAME
    if not path.exists():
        raise FileNotFoundError("%s is missing -- build it: python3 math/games.py --run %s"
                                % (path, run))
    with path.open(encoding="utf-8") as fh:
        meta = json.loads(fh.readline())["_meta"]
        if meta.get("version") != VERSION:
            raise RuntimeError("%s was built by games.py version %s, this is %s -- rebuild: "
                               "python3 math/games.py --run %s" % (path, meta.get("version"), VERSION, run))
        if check:
            now = _fingerprint(run)
            stale = [k for k in now if now[k] != meta.get(k)]
            if stale:
                raise RuntimeError("%s is out of date (%s changed since it was built) -- "
                                   "rebuild: python3 math/games.py --run %s"
                                   % (path, ", ".join(stale), run))
        return [json.loads(line) for line in fh if line.strip()]


def keep(game, drop_fan_games=True, drop_unaired=True):
    """The default episode filter: non-broadcast always out; fan games and never-aired
    tapings out unless asked for."""
    lab = game["label"]
    return not (lab == "non_broadcast" or (drop_fan_games and lab == "fan_game")
                or (drop_unaired and lab == "unaired"))


def main_puzzles(game):
    """How many puzzles the main game played: its wheel and Speed-Up rounds, a puzzle the
    bell tore in two (an unsolved round followed by a Speed-Up) counted once. Toss-ups and
    the bonus round are not counted. (The count asked for in chat 2026-11-09; the final-spin
    notebook's "Main-game puzzles per game" and scene 13b read it.)"""
    rs = [r for r in game["rounds"] if r["type"] in ("wheel", "speed_up")]
    torn = sum(1 for i, r in enumerate(rs[:-1])
               if not r.get("solver") and rs[i + 1]["type"] == "speed_up")
    return len(rs) - torn


_GAME_COLS = ("episode_id", "air_date", "season", "label", "team_week", "winner")


def rounds_table(games):
    """One row per round, without its calls. `banked` stays a dict ({player: {cash, prizes,
    total}}); `solver_total` is the solver's total when it is known."""
    import pandas as pd
    rows = []
    for g in games:
        base = {k: g[k] for k in _GAME_COLS}
        for r in g["rounds"]:
            row = dict(base, **{k: v for k, v in r.items() if k not in ("calls", "buzzes", "puzzles")})
            row["n_calls"] = len(r["calls"])
            b = r.get("banked") or {}
            row["solver_total"] = b.get(r.get("solver"), {}).get("total") if r.get("solver") else None
            rows.append(row)
    df = pd.DataFrame(rows)
    df["air_date"] = pd.to_datetime(df["air_date"])
    return df


_ROUND_COLS = ("label", "task_label", "type", "round_source", "wheel_round", "category",
               "answer", "crossword", "second_puzzle", "continues_fragment", "final_spin",
               "ordering", "g1", "money_status", "solver")


def calls_table(games):
    """One row per call in a wheel or Speed-Up round, with its game and round columns."""
    import pandas as pd
    rows = []
    for g in games:
        base = {k: g[k] for k in _GAME_COLS}
        for r in g["rounds"]:
            if r["type"] not in MONEY_TYPES:
                continue
            rb = dict(base, round_index=r["index"], **{("round_" + k if k in ("label", "type") else k): r[k]
                                                      for k in _ROUND_COLS})
            for c in r["calls"]:
                rows.append(dict(rb, **c))
    df = pd.DataFrame(rows)
    df["air_date"] = pd.to_datetime(df["air_date"])
    return df


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", type=pathlib.Path, default=RUN)
    ap.add_argument("--structure", type=pathlib.Path, default=STRUCT)
    ap.add_argument("--out", type=pathlib.Path)
    a = ap.parse_args(argv)
    build(a.run, a.structure, a.out)


if __name__ == "__main__":
    main()
