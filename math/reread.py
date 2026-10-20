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


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("export", "check"))
    ap.add_argument("--run", default=str(RUN))
    a = ap.parse_args(argv)
    export(a.run) if a.cmd == "export" else check(a.run)


if __name__ == "__main__":
    main()
