#!/usr/bin/env python3
"""A TARGETED LLM RE-READ of the games the summary cannot settle (2026-10-19, the user's call).

`games.py` leaves a game unusable when a value is missing that the deterministic layer cannot
read: a round whose calls cannot be priced, a final standings line that names fewer than
three players or names them in a way the roster cannot place. A reader can usually find the
value in the prose. So this asks a reader exactly those questions, and nothing else:

  - FINAL: each contestant's final main-game figure, as the recap prints it;
  - ROUNDS: what the solver (or toss-up winner) banked in each round we could not price.

EVERY ANSWER CARRIES A VERBATIM QUOTE, and `load` keeps an answer only when the quote is in
the recap and contains the figure. The reader supplies the number; this file only checks it
(CLAUDE.md, "THE NUMBERS ARE THE LLM'S").

    python3 math/reread.py export --run math/data/local/extraction/reread1
    python3 math/reread.py check  --run math/data/local/extraction/reread1

Results go to `<run>/results/<episode_id>.json`; `games.py` merges what `load` accepts.
"""
import argparse
import json
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

CENSUS = BASE / "data" / "local" / "extraction" / "census1"
RUN = BASE / "data" / "local" / "extraction" / "reread1"

BRIEF = """# Targeted re-read (reread1)

You are answering a few SPECIFIC questions about Wheel of Fortune episodes, from the episode
recaps on andynwof.wordpress.com. Each task file `tasks/<episode_id>.json` holds the recap's
full text (`episode_text`), the three contestants (`contestants`, exactly as our data names
them -- a team week has three TEAMS), and the questions.

Answer ONLY from the recap text. Never compute a value the recap does not state, never use
outside knowledge of the show's rules, and never guess.

## Questions

1. `final` -- for EACH of the three contestants, their final main-game figure as the recap
   prints it, usually in a FINAL SCORES / final standings line near the end, before the Bonus
   Round. A recapper may write a group figure ("Others: $1K each", "Both women: $2K apiece",
   "Ladies: $24K each"), a surname or initials for a team, a partial or misspelt name, or omit
   a player; map each figure to the contestant it belongs to. If the recap genuinely never
   states a contestant's final figure, give `cash: null` and say why in `note`.
   - `cash`: the dollar figure printed for them (an integer: "$1K" is 1000, "$12,250" is
     12250, "GOOSEEGG" / "ZIP" with no figure is 0 only if the recap prints it as zero).
   - `with_prizes`: true if that printed figure is described as including prizes ("cash &
     trip", "cash & prizes"), else false.
   - `quote`: the EXACT text from the recap that states the figure, copied character for
     character, short (one line or less) and containing the figure as printed.

2. `rounds` -- for each listed round, what the named player BANKED in that round: their
   money from that round as the recap states it ("for $6,950", "bringing her to $12,500" when
   the earlier total is also stated, "so he gets another $5,850"). Give `cash` (integer) and a
   verbatim `quote` containing the figure. If the round's figure includes a prize's worth, say
   so in `note` and give the cash part if the recap states it. If the recap never states it,
   `cash: null` and why in `note`.

## Output

Write `results/<episode_id>.json`:

    {"episode_id": 645,
     "final": [{"contestant": "Omari", "cash": 12250, "with_prizes": false,
                "quote": "Omari: $12,250", "note": ""}, ...three entries...],
     "rounds": [{"round": "PP/Express Round: EVENT", "player": "Omari", "cash": 3500,
                 "quote": "Omari solved ... for $3,500", "note": ""}]}

Use the contestant names and round labels EXACTLY as the task file gives them. A quote that
does not appear verbatim in `episode_text`, or does not contain the figure, is discarded.
"""


def norm(s):
    s = (s or "").replace("’", "'").replace("‘", "'").replace("“", '"')
    s = s.replace("”", '"').replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", s).strip().lower()


def figures(quote):
    """Every dollar amount a quote contains, as integers ($1K, $1.5K, $12,250)."""
    out = set()
    for m in re.finditer(r"\$\s*([\d,]+(?:\.\d+)?)\s*([kK])?", quote or ""):
        v = float(m.group(1).replace(",", ""))
        out.add(int(round(v * 1000)) if m.group(2) else int(round(v)))
    return out


def targets(games):
    """{episode_id: {"final": bool, "rounds": [(label, player)]}} for the games to re-read."""
    sys.path.insert(0, str(BASE / "reports"))
    import games as G
    out = {}
    for g in games:
        if g["label"] != "broadcast":
            continue
        st = g.get("final_standings") or []
        names_bad = (bool(st) and (any(G.standings_player(e["player"], g) is None for e in st)
                                   or (len(st) != 3 and not g["team_week"]))
                     or bool(g.get("unassigned_money")))
        rounds = []
        for who, t in g["totals"].items():
            for lab in t["missing_rounds"]:
                r = next((r for r in g["rounds"] if r["label"] == lab), None)
                if r is not None:
                    rounds.append((lab, who))
        if names_bad or rounds:
            out[g["episode_id"]] = {"final": True, "rounds": rounds}
    return out


LEDGER_BRIEF = """# Targeted re-read (reread2): every win of every contestant

You are answering SPECIFIC questions about Wheel of Fortune episodes, from the episode recaps
on andynwof.wordpress.com. Each task file `tasks/<episode_id>.json` holds the recap's full
text (`episode_text`), the three contestants (`contestants`, exactly as our data names them --
a team week has three TEAMS), and the episode's rounds in order (`rounds`, our labels).

Answer ONLY from the recap text. Never compute a value the recap does not state, never use
outside knowledge of the show's rules, and never guess. Read the WHOLE recap: standings lines,
the penalty box, `BANKRUPT TRASH` and `GRAND TOTAL` lines are all part of it.

## The question: a LEDGER per contestant

For EACH of the three contestants, list every round in which they WON money or a prize in the
main game (not the Bonus Round), in round order:

- `round`: the round's label EXACTLY as `rounds` gives it.
- `cash`: the money they banked in that round, as the recap states or makes plain ("solve for
  $3,450", "TURKEY JERKY" on a $3K Toss-Up, "bringing her up to $12,100" when the earlier figure
  is also printed). An integer. null if the recap shows they won the round but gives no figure.
- `prize` / `prize_worth`: a prize they won and KEPT in that round, and its worth if the recap
  prints it (else null). A token is not a prize (Wild Card, Million Dollar Wedge, a single 1/2
  CAR tag); a car won with both halves is.
- `quote`: the EXACT text from the recap that shows the win, copied character for character,
  short, and containing the figure when there is one.
- `note`: anything that matters -- a Bankrupt that took it back later, the house minimum, a
  figure the recap gives two different ways.

Then their `final`: the final main-game figure the recap prints for them (`cash`, `quote`), as
in reread1 -- a group figure ("Others: $1K each") counts.

If the recap is ambiguous about who won something, say so in `note` rather than choosing.

## Output

Write `results/<episode_id>.json`:

    {"episode_id": 537,
     "ledger": [{"contestant": "Mike",
                 "wins": [{"round": "$1K Tossup", "cash": 1000, "prize": null, "prize_worth": null,
                           "quote": "Mike solves AIRPLANE HANGAR", "note": ""}, ...],
                 "final": {"cash": 9100, "quote": "Mike: $9,100 cash & Vegas"}},
                ...three contestants...]}

Use the contestant names and round labels EXACTLY as the task file gives them. A quote that does
not appear verbatim in `episode_text` is discarded, and so is a figure the quote does not contain.
"""

RUN2 = BASE / "data" / "local" / "extraction" / "reread2"


def wrong_targets(games, skip_collisions=True):
    """{episode_id: [players whose total disagrees with the final line]} -- the game-level WRONG
    verdict of `check.py games`, minus games whose roster has two names on one key (their money
    is merged by the key, so a re-read cannot be merged back; 2026-10-20)."""
    from reports import games as R      # the REPORT; plain `games` is the summary module
    import validate_extraction as V
    lines = R.round_lines({g["episode_id"] for g in games})
    out = {}
    for g in games:
        if g["label"] != "broadcast" or not g.get("final_standings") or g.get("unassigned_money"):
            continue
        keys = [V.first_name(p) for p in g["players"]]
        if skip_collisions and len(set(keys)) < len(keys):
            continue
        floors = G_final_floors(g)
        raw = None
        wrong = []
        for e in g["final_standings"]:
            who = R.standings_player(e["player"], g)
            if who is None:
                continue
            # a contestant who banked nothing has no totals entry: $0, as the report counts it
            t = g["totals"].get(who) or {"cash": 0, "prizes": 0, "prizes_unknown": 0, "complete": True}
            if not t["complete"] or t["prizes_unknown"]:
                continue
            pr, cash, worth = e.get("cash"), t["cash"], t["prizes"]
            if pr == cash + worth or (worth and pr == cash) or (pr in floors and cash + worth < pr):
                continue
            if raw is None:
                raw = {x.get("label"): x for x in
                       json.loads((CENSUS / "results" / g["file"]).read_text())["rounds"]}
            if not R.self_contradiction(g, who, raw, lines.get(g["episode_id"], {})):
                wrong.append(who)
        if wrong:
            out[g["episode_id"]] = wrong
    return out


def export_wrong(run):
    sys.path.insert(0, str(BASE))
    import games as G
    run = pathlib.Path(run)
    (run / "tasks").mkdir(parents=True, exist_ok=True)
    (run / "results").mkdir(parents=True, exist_ok=True)
    (run / "BRIEF.md").write_text(LEDGER_BRIEF)
    gs = G.load_games()
    by = {g["episode_id"]: g for g in gs}
    tg = wrong_targets(gs)
    for ep in sorted(tg):
        g = by[ep]
        task = json.loads((CENSUS / "tasks" / ("task_%d.json" % ep)).read_text())
        (run / "tasks" / ("%d.json" % ep)).write_text(json.dumps({
            "episode_id": ep, "air_date": g["air_date"], "season": g["season"],
            "contestants": g["players"], "team_week": g["team_week"],
            "rounds": [r["label"] for r in g["rounds"] if r["type"] != "bonus"],
            "episode_text": task["episode_text"]}, indent=1))
    print("%d task files -> %s (%d players disagree with the final line)"
          % (len(tg), run / "tasks", sum(len(v) for v in tg.values())))


ADJ_BRIEF = """# Adjudication re-read (reread3): which figure does the recap support?

Two earlier readings of these Wheel of Fortune recaps (andynwof.wordpress.com) DISAGREE about what
a contestant banked in some rounds. Each task file `tasks/<episode_id>.json` holds the recap's
full text (`episode_text`), the contestants, and `disputes`: for each, the contestant, the round,
reading A's figure and reading B's figure (null means that reading says they won NOTHING there).

For EACH dispute, read the recap and say what it supports:

- `verdict`: "A", "B", "neither" (the recap supports some third figure, which you give), or
  "unclear" (the recap does not settle it).
- `cash`: the figure the recap supports for what that contestant banked in that round (an
  integer; 0 if they won nothing there), or null when `unclear`.
- `quote`: the EXACT recap text that settles it, copied character for character, short.
- `note`: why, briefly -- e.g. "the $1,000 is the house minimum the recap mentions", "the Speed-Up
  win is printed under Round 4", "the trip is folded into the printed figure".

Answer ONLY from the recap. Never compute a figure the recap does not state or make plain, and
never use outside knowledge of the show. Reading A and reading B are both machine readings; neither
is more likely to be right.

## Output: `results/<episode_id>.json`

    {"episode_id": 721,
     "disputes": [{"contestant": "Jana", "round": "Mystery Round", "verdict": "B", "cash": 8200,
                   "quote": "...", "note": "..."}, ...]}

Use the contestant names and round labels EXACTLY as the task gives them.
"""

RUN3 = BASE / "data" / "local" / "extraction" / "reread3"


def disputes(games, led):
    """{episode_id: [(contestant, round, ours, theirs)]} -- every round where a WRONG player's
    re-read ledger (reread2) and the summary disagree. `ours`/`theirs` is None for nothing
    won there. Players the report already explains (recap contradictions) are not included."""
    from reports import games as R
    out = {}
    for g in games:
        if g["label"] != "broadcast" or not g.get("final_standings"):
            continue
        L = led.get(g["episode_id"]) or {}
        floors = G_final_floors(g)
        for e in g["final_standings"]:
            who = e.get("contestant")
            t = g["totals"].get(who)
            c = L.get(who)
            if not t or not c or not t.get("complete") or t.get("prizes_unknown") or e.get("cash") is None:
                continue
            s = t["cash"] + t["prizes"]
            if e["cash"] == s or (t["prizes"] and e["cash"] == t["cash"]) or (e["cash"] in floors and s < e["cash"]):
                continue
            if R.ledger_contradiction(g, who, L):
                continue
            theirs = {}
            for w in c["wins"]:
                v = w.get("cash") if isinstance(w.get("cash"), int) else None
                if w.get("prize") and isinstance(w.get("prize_worth"), int):
                    v = (v or 0) + w["prize_worth"]
                theirs[w["round"]] = (theirs.get(w["round"]) or 0) + (v or 0) if v is not None else theirs.get(w["round"])
            ours = {}
            for r in g["rounds"]:
                b = (r["banked"] or {}).get(who)
                if b and ((b["cash"] or 0) + (b["prizes"] or 0)):
                    ours[r["label"]] = (b["cash"] or 0) + (b["prizes"] or 0)
            for lab in sorted(set(ours) | set(theirs)):
                if ours.get(lab) != theirs.get(lab):
                    out.setdefault(g["episode_id"], []).append((who, lab, ours.get(lab), theirs.get(lab)))
    return out


def G_final_floors(g):
    import games as G
    return G.final_floors(g["season"], g["team_week"], g.get("air_date"))


def V_house_floor(season, team):
    import validate_extraction as V
    return V.house_floor(season, None, team=team)


def export_adjudicate(run):
    sys.path.insert(0, str(BASE))
    import games as G
    run = pathlib.Path(run)
    (run / "tasks").mkdir(parents=True, exist_ok=True)
    (run / "results").mkdir(parents=True, exist_ok=True)
    (run / "BRIEF.md").write_text(ADJ_BRIEF)
    gs = G.load_games()
    by = {g["episode_id"]: g for g in gs}
    dp = disputes(gs, load_ledger())
    for ep, ds in sorted(dp.items()):
        g = by[ep]
        task = json.loads((CENSUS / "tasks" / ("task_%d.json" % ep)).read_text())
        (run / "tasks" / ("%d.json" % ep)).write_text(json.dumps({
            "episode_id": ep, "season": g["season"], "contestants": g["players"],
            "disputes": [{"contestant": w, "round": lab, "reading_A": a, "reading_B": b}
                         for w, lab, a, b in ds],
            "episode_text": task["episode_text"]}, indent=1))
    print("%d task files -> %s (%d disputed rounds)"
          % (len(dp), run / "tasks", sum(len(v) for v in dp.values())))


def load_adjudications(run=RUN3):
    """{episode_id: {(contestant, round): entry}} from reread3, keeping a verdict only when its
    quote is verbatim in the recap (and holds the figure, when it gives one). RAISES when the
    run is missing, as `load` does."""
    run = pathlib.Path(run)
    if not (run / "results").is_dir():
        raise FileNotFoundError(
            "no re-read results at %s -- it is gitignored LLM output, so copy the run from "
            "the machine that has it (it cannot be rebuilt without re-reading)" % (run / "results"))
    out = {}
    for p in sorted((run / "results").glob("*.json")):
        try:
            res = json.loads(p.read_text())
            task = json.loads((run / "tasks" / p.name).read_text())
        except (OSError, ValueError):
            continue
        text = norm(task["episode_text"])
        asked = {(d["contestant"], d["round"]) for d in task["disputes"]}
        got = {}
        for d in res.get("disputes") or []:
            k = (d.get("contestant"), d.get("round"))
            q = d.get("quote")
            cash = d.get("cash")
            if k not in asked or d.get("verdict") not in ("A", "B", "neither", "unclear"):
                continue
            if d["verdict"] != "unclear" and not (q and norm(q) in text):
                continue
            if isinstance(cash, int) and cash > 0 and cash not in figures(q) and cash not in figures(k[1]):
                d = dict(d, figure_not_in_quote=True)
            got[k] = d
        out[int(res.get("episode_id") or p.stem)] = got
    return out


BONUS_BRIEF = """# Bonus-round re-read (reread4): what did the bonus winner win, and what was it worth?

Each task file `tasks/<episode_id>.json` holds a Wheel of Fortune recap (`episode_text`, from
andynwof.wordpress.com), the contestants, and `bonus_player`: who played the Bonus Round, which an
earlier reading says they WON. Only the Bonus Round matters here.

Answer ONLY from the recap. Never compute a value it does not state, never use outside knowledge
of the show (what a prize "usually" is worth), and never guess.

- `won`: true if the recap shows the bonus round won, false if it shows it lost.
- `prize`: what they won in the bonus round, as the recap names it ("$40,000", "a Mercedes",
  "the $1 million").
- `value`: the prize's dollar value AS THE RECAP PRINTS IT (an integer). For a cash prize that is
  the cash; for a car or trip, its printed worth. null if the recap never prints one.
- `quote`: the EXACT recap text that gives the value (or, when `value` is null, that names the
  prize), copied character for character, short, containing the figure when there is one.
- `note`: anything that matters -- e.g. "the recap gives only the winner's grand total", "the
  envelope amount is not shown", "a car with no price".

A figure the recap gives only as the winner's NEW GRAND TOTAL is not the prize value; say so in
`note` and give `value` only if the recap also states the prize itself.

## Output: `results/<episode_id>.json`

    {"episode_id": 721, "won": true, "prize": "$40,000", "value": 40000,
     "quote": "...", "note": ""}
"""

RUN4 = BASE / "data" / "local" / "extraction" / "reread4"


def export_bonus(run):
    """A task per broadcast game whose bonus round was WON with no prize figure recorded."""
    sys.path.insert(0, str(BASE))
    import games as G
    from reports import games as R
    run = pathlib.Path(run)
    (run / "tasks").mkdir(parents=True, exist_ok=True)
    (run / "results").mkdir(parents=True, exist_ok=True)
    (run / "BRIEF.md").write_text(BONUS_BRIEF)
    n = 0
    for g in G.load_games():
        if g["label"] != "broadcast" or not R.bonus_unvalued(g):
            continue
        b = next(r for r in g["rounds"] if r["type"] == "bonus")
        task = json.loads((CENSUS / "tasks" / ("task_%d.json" % g["episode_id"])).read_text())
        (run / "tasks" / ("%d.json" % g["episode_id"])).write_text(json.dumps({
            "episode_id": g["episode_id"], "season": g["season"], "contestants": g["players"],
            "bonus_player": b.get("team") or b.get("player"),
            "episode_text": task["episode_text"]}, indent=1))
        n += 1
    print("%d task files -> %s" % (n, run / "tasks"))


def load_bonus(run=RUN4):
    """{episode_id: entry} from reread4, keeping a value only when its quote is verbatim in
    the recap and contains it. RAISES when the run is missing, as `load` does."""
    run = pathlib.Path(run)
    if not (run / "results").is_dir():
        raise FileNotFoundError(
            "no re-read results at %s -- it is gitignored LLM output, so copy the run from "
            "the machine that has it (it cannot be rebuilt without re-reading)" % (run / "results"))
    out = {}
    for p in sorted((run / "results").glob("*.json")):
        try:
            res = json.loads(p.read_text())
            task = json.loads((run / "tasks" / p.name).read_text())
        except (OSError, ValueError):
            continue
        text = norm(task["episode_text"])
        q = res.get("quote")
        if not (q and norm(q) in text):
            continue
        v = res.get("value")
        if isinstance(v, int) and v not in figures(q):
            res = dict(res, value=None, value_dropped="the figure is not in the quote")
        # THE WINNER'S NEW GRAND TOTAL, when the recap prints no prize value (nearly every
        # case, 2026-10-20): the bonus value can be BACKED OUT of it (`games`), so keep it --
        # but ONLY a figure inside the verified quote, the quote holding exactly one, and
        # never a MULTI-DAY total ("2-day total"), which carries an earlier show's money
        if res.get("value") is None and res.get("won"):
            figs = figures(q)
            multi = re.search(r"\b([2-9]|two|three|four|five)[- ]day\b",
                              (q or "") + " " + str(res.get("note") or ""), re.I)
            if len(figs) == 1 and not multi:
                res = dict(res, grand_total=next(iter(figs)))
            elif multi:
                res = dict(res, grand_total_dropped="a multi-day total")
        out[int(res.get("episode_id") or p.stem)] = res
    return out


THEME_BRIEF = """# Theme-week re-read (reread5): does this week play by different rules?

Each task file `tasks/<key>.json` is ONE theme week of Wheel of Fortune in one season: its
title as the recap's header prints it (`title`), the season, how many episodes carry it, and
the OPENING of the recap of the week's first episode (`opening`, the first ~5,000 characters of
an andynwof.wordpress.com recap). The opening is all you get; say so when it is not enough.

THE QUESTION: compared with STANDARD Wheel of Fortune play of that era, do the rules differ this
week? Prizes changing with the theme do NOT count -- every week has themed trips and gifts. What
counts is a change to HOW THE GAME IS PLAYED OR SCORED, for example:

- teams instead of individual contestants (couples, families, friends, a celebrity partner);
- a different minimum or consolation (e.g. "$5K minimum for charities");
- changed money: altered wedge values, doubled amounts, a "Big Money" format, a multiplier;
- an extra or changed round, jackpot rule, tournament or progressive format, a week-long
  cumulative total, or a celebrity / charity format;
- anything else the recap says is different about how this week is played.

Answer ONLY from the opening. Never use outside knowledge of the show.

Write `results/<key>.json`:

    {"key": "...", "rules_differ": "yes" | "no" | "unclear",
     "kinds": ["teams", "minimum", "money", "format", "other"],   // [] when "no"
     "how": "one line: what differs",
     "quote": "the EXACT text from the opening that shows it (character for character), or ''",
     "note": ""}

"unclear" when the opening does not say either way (a bare title and straight into play is
"no" unless the title itself names a rule, like "Big Money Week" -- then "unclear" with a note).
A quote that does not appear verbatim in `opening` is discarded.
"""

RUN5 = BASE / "data" / "local" / "extraction" / "reread5"
_EP_TITLE = re.compile(r"EPISODE\s*#\s*\d+\s*:\s*([^\n]{2,80}?)(?:\s{2,}|\n|\$1K|\$1,000|Toss)")


def week_title(text):
    """The theme-week title from a recap's `EPISODE #N: <TITLE>` header, normalised, or None.
    Input preparation only (the header is a structured line, not prose): which titles change
    the rules is the READER's answer (reread5), never this."""
    m = _EP_TITLE.search(text or "")
    return re.sub(r"[^A-Z0-9 &'!]", "", m.group(1).upper()).strip() if m else None


def theme_key(title, season):
    return "%s__S%s" % (re.sub(r"[^A-Z0-9]+", "_", title).strip("_"), season)


def export_theme(run, chars=5000):
    """One task per (title, season): the earliest episode's recap opening."""
    sys.path.insert(0, str(BASE))
    import games as G
    run = pathlib.Path(run)
    (run / "tasks").mkdir(parents=True, exist_ok=True)
    (run / "results").mkdir(parents=True, exist_ok=True)
    (run / "BRIEF.md").write_text(THEME_BRIEF)
    groups = {}
    for g in G.load_games():
        if g["label"] != "broadcast":
            continue
        text = json.loads((CENSUS / "tasks" / ("task_%d.json" % g["episode_id"])).read_text()).get("episode_text")
        t = week_title(text)
        if not t:
            continue
        k = theme_key(t, g["season"])
        groups.setdefault(k, {"title": t, "season": g["season"], "eps": []})["eps"].append(
            (g["air_date"] or "9999", g["episode_id"], text))
    for k, v in sorted(groups.items()):
        first = min(v["eps"])
        (run / "tasks" / ("%s.json" % k)).write_text(json.dumps({
            "key": k, "title": v["title"], "season": v["season"], "episodes": len(v["eps"]),
            "episode_ids": sorted(e[1] for e in v["eps"]), "sample_episode": first[1],
            "opening": first[2][:chars]}, indent=1))
    print("%d task files -> %s" % (len(groups), run / "tasks"))


def load_theme(run=RUN5):
    """{key: entry} from reread5, a quote kept only when verbatim in the opening. RAISES when
    the run is missing, as `load` does."""
    run = pathlib.Path(run)
    if not (run / "results").is_dir():
        raise FileNotFoundError(
            "no re-read results at %s -- it is gitignored LLM output, so copy the run from "
            "the machine that has it (it cannot be rebuilt without re-reading)" % (run / "results"))
    out = {}
    for p in sorted((run / "results").glob("*.json")):
        try:
            res = json.loads(p.read_text())
            task = json.loads((run / "tasks" / p.name).read_text())
        except (OSError, ValueError):
            continue
        if res.get("rules_differ") not in ("yes", "no", "unclear"):
            continue
        q = res.get("quote") or ""
        if q and norm(q) not in norm(task["opening"]):
            res = dict(res, quote="", quote_dropped=True)
        out[p.stem] = dict(res, episode_ids=task["episode_ids"], title=task["title"],
                           season=task["season"])
    return out


def export(run):
    sys.path.insert(0, str(BASE))
    import games as G
    run = pathlib.Path(run)
    (run / "tasks").mkdir(parents=True, exist_ok=True)
    (run / "results").mkdir(parents=True, exist_ok=True)
    (run / "BRIEF.md").write_text(BRIEF)
    gs = G.load_games()
    by = {g["episode_id"]: g for g in gs}
    tg = targets(gs)
    for ep, q in sorted(tg.items()):
        task = json.loads((CENSUS / "tasks" / ("task_%d.json" % ep)).read_text())
        g = by[ep]
        (run / "tasks" / ("%d.json" % ep)).write_text(json.dumps({
            "episode_id": ep, "air_date": g["air_date"], "season": g["season"],
            "contestants": g["players"], "team_week": g["team_week"],
            "questions": {"final": "each contestant's final main-game figure",
                          "rounds": [{"round": lab, "player": who} for lab, who in q["rounds"]]},
            "episode_text": task["episode_text"]}, indent=1))
    print("%d task files -> %s" % (len(tg), run / "tasks"))
    print("  final only: %d; with rounds to price: %d (%d rounds)" % (
        sum(1 for q in tg.values() if not q["rounds"]), sum(1 for q in tg.values() if q["rounds"]),
        sum(len(q["rounds"]) for q in tg.values())))


def load(run=RUN):
    """{episode_id: {"final": {contestant: entry}, "rounds": {(label, player): entry}}}, keeping
    only answers whose quote is verbatim in the recap and contains the figure."""
    run = pathlib.Path(run)
    out = {}
    # RAISE, never return {}: the run is gitignored and machine-local, and an empty mapping
    # reads exactly like "the re-read accepted nothing", so a machine without it would build
    # a summary that looks current while missing every re-read value (as `load_categories`).
    if not (run / "results").is_dir():
        raise FileNotFoundError(
            "no re-read results at %s -- it is gitignored LLM output, so copy the run from "
            "the machine that has it (it cannot be rebuilt without re-reading)" % (run / "results"))
    for p in sorted((run / "results").glob("*.json")):
        try:
            res = json.loads(p.read_text())
            task = json.loads((run / "tasks" / p.name).read_text())
        except (OSError, ValueError):
            continue
        text = norm(task["episode_text"])
        roster = set(task["contestants"])
        rounds = {q["round"]: q["player"] for q in task["questions"]["rounds"]}

        def ok(e):
            c = e.get("cash")
            return (isinstance(c, int) and c >= 0 and e.get("quote")
                    and norm(e["quote"]) in text and c in figures(e["quote"]))
        fin = {e["contestant"]: e for e in res.get("final") or []
               if e.get("contestant") in roster and ok(e)}
        rnd = {(e["round"], e["player"]): e for e in res.get("rounds") or []
               if rounds.get(e.get("round")) == e.get("player") and ok(e)}
        out[int(res.get("episode_id") or p.stem)] = {"final": fin, "rounds": rnd}
    return out


def check(run):
    run = pathlib.Path(run)
    files = sorted((run / "results").glob("*.json"))
    tasks = sorted((run / "tasks").glob("*.json"))
    got = load(run)
    n_fin = sum(len(json.loads((run / "tasks" / p.name).read_text())["contestants"]) for p in files)
    n_rnd = sum(len(json.loads((run / "tasks" / p.name).read_text())["questions"]["rounds"]) for p in files)
    print("results: %d of %d task files" % (len(files), len(tasks)))
    print("final figures accepted: %d of %d asked (quote verbatim and holds the figure)"
          % (sum(len(v["final"]) for v in got.values()), n_fin))
    print("round figures accepted: %d of %d asked"
          % (sum(len(v["rounds"]) for v in got.values()), n_rnd))


def load_ledger(run=RUN2):
    """{episode_id: {contestant: {"wins": [entry], "final": entry or None, "dropped": n}}} from
    reread2. A win is kept only when its quote is verbatim in the recap and, when it carries a
    figure, the quote contains it; a final only on the same test. RAISES when the run is
    missing, for the reason `load` does."""
    run = pathlib.Path(run)
    if not (run / "results").is_dir():
        raise FileNotFoundError(
            "no re-read results at %s -- it is gitignored LLM output, so copy the run from "
            "the machine that has it (it cannot be rebuilt without re-reading)" % (run / "results"))
    out = {}
    for p in sorted((run / "results").glob("*.json")):
        try:
            res = json.loads(p.read_text())
            task = json.loads((run / "tasks" / p.name).read_text())
        except (OSError, ValueError):
            continue
        text = norm(task["episode_text"])
        roster, labels = set(task["contestants"]), set(task["rounds"])

        def quoted(e, fig):
            q = e.get("quote")
            return bool(q) and norm(q) in text and (fig is None or fig in figures(q))
        led = {}
        for c in res.get("ledger") or []:
            who = c.get("contestant")
            if who not in roster:
                continue
            wins, dropped = [], 0
            for w in c.get("wins") or []:
                fig = w.get("cash") if isinstance(w.get("cash"), int) else None
                # a toss-up's stake is in its HEADING ("$3K Tossup"), not the sentence that
                # says who solved it, so a figure the round label states is in the recap too
                if fig is not None and fig in figures(w.get("round")):
                    fig = None
                if w.get("round") in labels and quoted(w, fig):
                    wins.append(w)
                else:
                    dropped += 1
            f = c.get("final") or {}
            fin = f if isinstance(f.get("cash"), int) and quoted(f, f["cash"]) else None
            led[who] = {"wins": wins, "final": fin, "dropped": dropped}
        out[int(res.get("episode_id") or p.stem)] = led
    return out


def check_ledger(run):
    run = pathlib.Path(run)
    files = sorted((run / "results").glob("*.json"))
    tasks = sorted((run / "tasks").glob("*.json"))
    got = load_ledger(run)
    wins = sum(len(c["wins"]) for g in got.values() for c in g.values())
    dropped = sum(c["dropped"] for g in got.values() for c in g.values())
    finals = sum(1 for g in got.values() for c in g.values() if c["final"])
    print("results: %d of %d task files" % (len(files), len(tasks)))
    print("wins kept: %d of %d written (quote verbatim and holds the figure)" % (wins, wins + dropped))
    print("final figures kept: %d of %d contestants" % (finals, sum(len(g) for g in got.values())))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("export", "check", "export-wrong", "check-wrong", "export-adjudicate",
                                    "export-bonus", "export-theme"))
    ap.add_argument("--run", default=None)
    a = ap.parse_args(argv)
    if a.cmd in ("export", "check"):
        (export if a.cmd == "export" else check)(a.run or str(RUN))
    elif a.cmd == "export-adjudicate":
        export_adjudicate(a.run or str(RUN3))
    elif a.cmd == "export-bonus":
        export_bonus(a.run or str(RUN4))
    elif a.cmd == "export-theme":
        export_theme(a.run or str(RUN5))
    else:
        (export_wrong if a.cmd == "export-wrong" else check_ledger)(a.run or str(RUN2))


if __name__ == "__main__":
    main()
