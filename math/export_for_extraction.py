#!/usr/bin/env python3
"""Export recaps as self-contained extraction tasks for the LLM pass (Phase 3).

One task = one episode. The episode is the right unit because the penalty box, our
independent miss ledger, is per-episode; splitting finer would throw that check away.

Each task carries everything needed to extract AND to check the extraction:
round labels, types, categories, the board states, the already-recovered answer, and
the prose. The answers are included deliberately -- the extractor should not be
re-deriving what we already know deterministically, it should be reading CALLS.

Usage:
    python3 math/export_for_extraction.py --n 40 --out <dir>
    python3 math/export_for_extraction.py --n 40 --out <dir> --require-penalty-box
"""

import argparse
import collections
import csv
import datetime
import hashlib
import json
import pathlib
import random
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import recap_parse as rp  # noqa: E402

BASE = pathlib.Path(__file__).resolve().parent
SRC = BASE / "data" / "local" / "andynwof" / "structure.ndjson"
ANSWERS = BASE / "data" / "shared" / "answers.csv"


NULLC = re.compile(r"NULL\s*CYCLE|NULL\s*CUT", re.I)
# CROSS retired -- `recap_parse.round_format` is the ONE detector now. Three copies of
# this regex existed and disagreed by 17 rounds; see that function.
PUZ = re.compile(r"puzzler", re.I)


def _sha(path):
    p = pathlib.Path(path)
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _git_head():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(BASE),
                              capture_output=True, text=True,
                              timeout=10).stdout.strip() or None
    except Exception:
        return None


def has_complication(d):
    """The four structural cases that need special handling. 30% of episodes."""
    rounds = d["rounds"]
    for i, r in enumerate(rounds):
        if r["type"] not in ("wheel", "speed_up"):
            continue
        if NULLC.search(r["body"] or ""):
            return True
        if "crossword" in rp.round_format(r["label"], r["category"]).split("|"):
            return True
        if PUZ.search(r["category"] or ""):
            return True
        # Board heuristic is adequate HERE: this function only decides whether an
        # episode counts as "regular", and has no answers in scope. The precise test
        # lives in rounds_for(), which does.
        if (r["type"] == "wheel" and not r["boards"] and i + 1 < len(rounds)
                and rounds[i + 1]["type"] == "speed_up"):
            return True
    return False


_SOLVED_HERE = re.compile(r"\b(?:solved|IDed|ID'd|ID-ed)\b", re.I)


def rounds_for(d, answers, xwords=None):
    """Round records, with multi-puzzle answers and speed-up carry-over resolved."""
    out = []
    rounds = d["rounds"]
    for i, r in enumerate(rounds):
        got = answers.get((d["url"], r["label"]), [])
        # A MULTI-PUZZLE round must not be handed the WRONG puzzle's answer. A PUZZLER
        # bonus follows the wheel puzzle under one heading, and in 37 rounds the only
        # answer recovered is the PUZZLER's -- `NEXT IN LINE` where the wheel puzzle was
        # `BANK TELLER`, `SNACKS` where it was `MINI MARKET`, `COCOON` where it was
        # `CATERPILLAR BECOMES A BUTTERFLY`. An agent caught one and noted that a
        # membership gate would report four defects that are not defects.
        #
        # A WRONG answer is worse than none: G1 and G6 fail against it, and an agent may
        # "correct" real letters to match it. So when the round has several boards and no
        # recovered answer fits the FIRST one -- the wheel puzzle -- `known_answer` is left
        # NULL and the agent supplies `prose_answer` instead, which they do for 92% of
        # answerless rounds. The candidates stay in `known_answers` for reference.
        primary = got[0] if got else None
        if len(r["boards"]) > 1 and got:
            fitting = [a for a in got if rp.board_matches(r["boards"][0], a)]
            if fitting:
                primary = fitting[0]
            elif any(rp.board_matches(b, a) for b in r["boards"][1:] for a in got):
                # It fits a LATER board, which PROVES it belongs to another puzzle.
                primary = None
            # else: it fits NO board. Keep it -- board_matches is strict on length and
            # revealed letters, so a board TYPO makes a correct answer fail, and
            # withholding on that basis would cost 195 rounds a good answer to save 54.
        rec = {
            "label": r["label"],
            "type": r["type"],
            # FORMAT and STAKE, exported so the task file carries them and the shape is fixed
            # BEFORE a long run starts. `snapshot_run.py` refuses a run whose task hashes have
            # drifted, so a field added mid-run strands everything already extracted. Read
            # with a fallback rather than required, so the five existing trials still load.
            "format": r.get("format") or rp.round_format(r["label"], r.get("category")),
            "stake": r.get("stake") if r.get("stake") is not None
                     else rp.round_stake(r["label"]),
            "category": r["category"],
            "known_answer": primary,
            "known_answers": got,
            "board_states": r["boards"],
            "prose": r["body"],
            # Where the SPLITTER admits this body may hold more than one round. Passed to the
            # extractor because it is the single most useful pointer we can give it: an
            # absorbed round is almost always sitting under one of these lines.
            "suspect_headers": r.get("suspect_headers") or [],
        }
        # CROSSWORD WORD SET from the Compendium, only under --compendium and only where
        # the round has neither an answer nor a grid. Those 314 gridless crosswords are
        # the single largest category the pipeline abandons: with no answer and no board
        # there is nothing to check calls against, so the round is dropped whole.
        #
        # It goes in `crossword_words`, NOT `known_answer` -- a crossword is a word SET
        # and a concatenated string would have the validator comparing a grid against
        # nonsense. That exact mistake cost a re-gate pass earlier today.
        #
        # Task files live under `data/local/` and are gitignored, so this does not
        # redistribute their text; see `fill_answers_from_compendium.py` for why that
        # matters and what is still undecided.
        if xwords is not None and not primary and not r["boards"]:
            got_words = xwords.get((str(d["id"]), r["label"], "0"))
            if got_words and "crossword" in rec["format"].split("|"):
                rec["crossword_words"] = got_words.split()
        # A MIXED round holds a wheel phase AND a speed-up phase under one heading (878
        # of them). Say so explicitly, because the round's `type` cannot: it names one
        # phase and is wrong about the other half. The spec's `phase` rule and gate G10
        # both key off this, and an agent that cannot see it has to re-derive the fact
        # from the prose every time.
        if r.get("wheel_phase") and r.get("speed_up_phase"):
            rec["holds_both_phases"] = True
        # A final spin called MID-ROUND splits one puzzle across two records: a wheel
        # fragment with no answer and no board, then a speed_up whose OPENING board is
        # already lit with exactly that fragment's hits. 545 rounds corpus-wide. Hand
        # the continuation answer over rather than losing the calls.
        # The test is "this round has NO answer of its own", not "it has no board":
        # a timed-out fragment often DOES keep a partial board, and requiring an empty
        # one missed 45 of the 593 genuine fragments.
        # BUT A ROUND WHOSE OWN TEXT SAYS IT WAS SOLVED IS NOT A FRAGMENT, however empty its
        # answer slot: in S11-S13 answers.csv often lacks a complete round's answer, and the
        # carry then handed it the next Speed-Up's. Measured on census1 (2026-10-14): "solved"
        # or "IDed" in the body marks 23 of the 42 carries readers proved wrong and 0 of the
        # 518 they confirmed.
        if (r["type"] == "wheel" and not got and i + 1 < len(rounds)
                and rounds[i + 1]["type"] == "speed_up"
                and not _SOLVED_HERE.search(r.get("body") or "")):
            nxt = answers.get((d["url"], rounds[i + 1]["label"]), [])
            if nxt:
                rec["carried_answer"] = nxt[0]
                rec["carried_from"] = rounds[i + 1]["label"]
        out.append(rec)
    return out


def independent_shards(items, per, n_shards):
    """Arm B: the same episodes, same shard SIZE, no pair read together in arm A.

    Index each episode as (a, b) with `a, b = divmod(i, per)`, so arm A -- contiguous
    blocks of `per` -- is exactly "group by a". Arm B groups by **(a + b) mod n_shards**.

    WHY IT IS A GUARANTEE: two episodes share an arm-A shard iff a1 == a2, and an arm-B
    shard iff a1 + b1 == a2 + b2 (mod n_shards). If a1 == a2 and b1 != b2 then the arm-B
    keys differ, provided `per <= n_shards` -- which holds whenever the corpus is split
    into at least as many shards as there are episodes in one. So NO PAIR read together
    in arm A is read together again in arm B.

    WHY NOT A TRANSPOSE, which was the first implementation: transposing couples the two
    arms' SHAPES. Arm A at 638 shards of 10 transposes to arm B at 10 shards of 638, and
    a 638-episode shard cannot run -- measured on census1 c01, per-turn context climbs
    16,493 tokens per accumulated episode and an 80-episode shard already stalled at
    856K. This construction keeps BOTH arms at the same shard size.

    A shard is shared CONTEXT, so this is the only independence a same-model, same-spec
    pair of readers has. It is not accuracy: see "A DOUBLE READ MEASURES REPRODUCIBILITY"
    in wheel-of-fortune/CLAUDE.md.
    """
    if not items or per < 1 or n_shards < 1:
        return []
    # THE PRECONDITION IS `per <= n_shards`, and the modulus enforces it rather than
    # trusting it: with a smaller modulus two episodes in one arm-A shard can wrap onto
    # the same arm-B key (at n=10 in 3 shards, `per` is 4 and episodes 0 and 3 collide --
    # caught by test_export_overlap.py, not by inspection). Taking max() keeps the
    # no-repeat guarantee unconditional; the exporter separately REFUSES the shapes where
    # holding it would force a lopsided arm B.
    mod = max(per, n_shards)
    groups = {}
    for i, name in enumerate(items):
        a, b = divmod(i, per)
        groups.setdefault((a + b) % mod, []).append(name)
    return [groups[k] for k in sorted(groups)]


def co_read_pairs(groups):
    """Every unordered pair of episodes that share a group (a shard = shared context)."""
    out = set()
    for g in groups:
        g = sorted(g)
        for i in range(len(g)):
            for j in range(i + 1, len(g)):
                out.add((g[i], g[j]))
    return out


def sample_plan(files, rows, resumes, read, excluded, sample, double, per):
    """Turn an existing census export into a SAMPLE: its first `sample` shuffle positions,
    with the first `double` of them read a second time.

    The export's task list is a seeded shuffle and arm A's rows are contiguous blocks of
    it, so any PREFIX is a uniform random sample and every episode already read inside it
    counts. Nothing is re-exported, so no task hash moves.

    `rows` are arm A's original shards and `resumes` the groups stalled episodes were
    re-read in; together with the new groups this returns, they are what was ACTUALLY
    read together. Arm B is `independent_shards` over the double-read prefix, which
    guarantees no repeat against the ROWS only -- so the resumes and the regrouped
    leftovers are checked here, and the plan refuses rather than ship a repeated pair.

    Returns (arm_a_todo, arm_b). Excluded (non-broadcast) episodes are dropped from both:
    they are dropped at load time anyway, so reading them buys nothing.
    """
    prefix = files[:sample]
    in_prefix = set(prefix)
    arm_b = [[x for x in g if x not in excluded]
             for g in independent_shards(prefix[:double], per, max(1, double // per))]
    arm_b = [g for g in arm_b if g]

    # The resume groups already put episodes from DIFFERENT rows together, which the grid
    # cannot know about (census1: 4 such pairs land together again in arm B). Repair by
    # swapping one member of each repeated pair with an episode in another arm B shard,
    # accepting a swap only if it creates no new repeat on either side.
    resumed = {x for g in resumes for x in g}
    done_pairs = co_read_pairs(
        [[x for x in row if x in read and x not in resumed] for row in rows]
        + [list(g) for g in resumes])
    partners = collections.defaultdict(set)
    for a, b in done_pairs:
        partners[a].add(b)
        partners[b].add(a)
    clash = lambda x, g: any(y in partners[x] for y in g if y != x)
    for g in arm_b:
        for x in list(g):
            if x not in g or not clash(x, g):
                continue
            for h in arm_b:
                if h is g:
                    continue
                y = next((y for y in h if not clash(y, [z for z in g if z != x])
                          and not clash(x, [z for z in h if z != y])), None)
                if y is not None:
                    g[g.index(x)], h[h.index(y)] = y, x
                    break
    b_key = {x: k for k, g in enumerate(arm_b) for x in g}

    todo, leftovers = [], []
    for row in rows:
        row = [x for x in row if x in in_prefix]
        if not row:
            continue
        if not any(x in read or x in resumed for x in row):
            todo.append([x for x in row if x not in excluded])   # untouched: keep the row
        else:
            leftovers += [x for x in row if x not in read and x not in excluded]
    # Stalled episodes get NEW partners, so choose partners arm B never pairs them with.
    regrouped = []
    for x in leftovers:
        for g in regrouped:
            if len(g) < per and (x not in b_key or all(b_key.get(y) != b_key[x] for y in g)):
                g.append(x)
                break
        else:
            regrouped.append([x])
    todo = [g for g in todo if g] + regrouped

    # What arm A actually read together: the rows (for episodes read in their row), the
    # resume groups, and the new todo groups.
    row_read = [[x for x in row if x in in_prefix and x not in resumed and (x in read)]
                for row in rows]
    actual_a = row_read + [list(g) for g in resumes] + todo
    repeat = co_read_pairs(actual_a) & co_read_pairs(arm_b)
    if repeat:
        sys.exit("sample plan refused: %d pair(s) would be read together in BOTH arms, "
                 "e.g. %s" % (len(repeat), sorted(repeat)[:3]))
    planned = {x for g in todo for x in g}
    assert planned.isdisjoint(read), "the plan re-reads an arm A episode"
    assert planned | (read & in_prefix) | (excluded & in_prefix) >= in_prefix, \
        "the plan leaves a prefix episode neither read nor planned nor excluded"
    return todo, arm_b


def write_recent_plan(run, per=10):
    """--plan-recent: every UNREAD episode of a run, NEWEST AIR DATE FIRST, in shards of
    `per`, written as `recent_armA_<N>.txt`. Re-running it re-plans from what is read now,
    so an interrupted shard's leftovers simply reappear.

    NOT A RANDOM SAMPLE: a figure about the whole show still comes from the shuffle-prefix
    sample (`--plan-sample`); this block only adds coverage, newest seasons first.
    Episodes with no air date go LAST, ordered by id, since date order cannot place them.
    """
    from load import NON_BROADCAST, FAN_GAMES, UNAIRED
    run = pathlib.Path(run)
    tasks = run / "tasks"
    files = json.loads((tasks / "manifest.json").read_text())["files"]
    read = {"task_%s.json" % m.group(1) for p in (run / "results").glob("*_task_*.json")
            for m in [re.search(r"_task_(\d+)\.json$", p.name)]}
    excluded = {"task_%d.json" % i for i in NON_BROADCAST | FAN_GAMES | UNAIRED}
    todo = []
    for f in files:
        if f in read or f in excluded:
            continue
        t = json.loads((tasks / f).read_text())
        todo.append((t.get("air_date") or "", f))
    dated = sorted((x for x in todo if x[0]), reverse=True)
    undated = sorted((x for x in todo if not x[0]), key=lambda x: int(re.sub(r"\D", "", x[1])))
    order = [f for _, f in dated + undated]
    for old in tasks.glob("recent_armA_*.txt"):
        old.unlink()
    for k in range(0, len(order), per):
        (tasks / ("recent_armA_%d.txt" % (k // per + 1))).write_text("\n".join(order[k:k + per]) + "\n")
    print("recent plan over %s: %d unread episodes (%d read, %d non-broadcast skipped), "
          "%d shard(s) of <=%d, newest first: %s to %s; %d with no air date last"
          % (run.name, len(order), len(read), len(excluded & set(files)),
             (len(order) + per - 1) // per, per,
             dated[0][0] if dated else "-", dated[-1][0] if dated else "-", len(undated)))


def write_dispatch(run, prefix, n_shards, per=10):
    """--dispatch: FREEZE the next batch -- the newest unread episodes, `n_shards` x `per` --
    as `tasks/<prefix><NN>.txt` (one per shard, named as the shard is) plus
    `tasks/dispatch_<prefix>.json` ({shard: [task files]}).

    WHY IT EXISTS (2026-10-07): progress was tracked by counting completion notices, a shard
    that had finished was reported as still running for ~50 minutes, and re-running
    --plan-recent renumbered the `recent_armA_<K>` lists under a live batch. These files are
    written once and never rewritten, so `check.py run-status` can compare them with the
    results on disk -- the disk is the record of what is done, not the notifications.

    Episodes already listed in an EARLIER dispatch and still unread are NOT re-dispatched
    (they may be in flight); their count is printed so a stalled shard stays visible.
    """
    from load import NON_BROADCAST, FAN_GAMES, UNAIRED
    run = pathlib.Path(run)
    tasks = run / "tasks"
    manifest = tasks / ("dispatch_%s.json" % prefix)
    if manifest.exists():
        sys.exit("refusing: %s already exists -- a dispatch is never rewritten; pick a new "
                 "prefix" % manifest.name)
    files = json.loads((tasks / "manifest.json").read_text())["files"]
    read = {"task_%s.json" % m.group(1) for p in (run / "results").glob("*_task_*.json")
            for m in [re.search(r"_task_(\d+)\.json$", p.name)]}
    excluded = {"task_%d.json" % i for i in NON_BROADCAST | FAN_GAMES | UNAIRED}
    in_flight = set()
    for old in tasks.glob("dispatch_*.json"):
        for eps in json.loads(old.read_text()).values():
            in_flight |= set(eps) - read
    todo = []
    for f in files:
        if f in read or f in excluded or f in in_flight:
            continue
        t = json.loads((tasks / f).read_text())
        todo.append((t.get("air_date") or "", f))
    dated = sorted((x for x in todo if x[0]), reverse=True)
    undated = sorted((x for x in todo if not x[0]), key=lambda x: int(re.sub(r"\D", "", x[1])))
    order = [f for _, f in dated + undated][:n_shards * per]
    shards = {}
    for k in range(0, len(order), per):
        name = "%s%02d" % (prefix, k // per + 1)
        shards[name] = order[k:k + per]
        (tasks / (name + ".txt")).write_text("\n".join(shards[name]) + "\n")
    manifest.write_text(json.dumps(shards, indent=1) + "\n")
    print("dispatch %s: %d shard(s), %d episodes, %s to %s; %d unread episode(s) from earlier "
          "dispatches left out as possibly in flight -> %s"
          % (prefix, len(shards), len(order),
             dated[0][0] if dated else "-",
             min(d for d, f in dated if f in set(order)) if dated else "-",
             len(in_flight), manifest.name))


def write_sample_plan(run, sample, double):
    """--plan-sample: write the shard lists for `sample_plan` beside an existing run."""
    from load import NON_BROADCAST, FAN_GAMES, UNAIRED
    run = pathlib.Path(run)
    tasks = run / "tasks"
    files = json.loads((tasks / "manifest.json").read_text())["files"]
    num = lambda p: int(re.search(r"_(\d+)\.txt$", p.name).group(1))
    rows = [p.read_text().split() for p in sorted(tasks.glob("shard_[0-9]*.txt"), key=num)]
    resumes = [p.read_text().split() for p in sorted(tasks.glob("resume_*.txt"), key=num)]
    per = len(rows[0])
    if double % per or double > sample:
        sys.exit("--double must be a multiple of the shard size (%d) and at most --sample"
                 % per)
    read = {"task_%s.json" % m.group(1) for p in (run / "results").glob("*_task_*.json")
            for m in [re.search(r"_task_(\d+)\.json$", p.name)]}
    excluded = {"task_%d.json" % i for i in NON_BROADCAST | FAN_GAMES | UNAIRED}
    todo, arm_b = sample_plan(files, rows, resumes, read, excluded, sample, double, per)

    tag = "sample%d" % sample
    for old in tasks.glob(tag + "_arm*.txt"):
        old.unlink()
    for k, g in enumerate(todo, 1):
        (tasks / ("%s_armA_%d.txt" % (tag, k))).write_text("\n".join(g) + "\n")
    for k, g in enumerate(arm_b, 1):
        (tasks / ("%s_armB_%d.txt" % (tag, k))).write_text("\n".join(g) + "\n")
    prefix = set(files[:sample])
    n_read = len(read & prefix)
    n_exc = len((excluded & prefix) - read)
    n_todo = sum(map(len, todo))
    n_b = sum(map(len, arm_b))
    print("%s over %s: first %d of %d shuffle positions" % (tag, run.name, sample, len(files)))
    print("  arm A: %d already read, %d non-broadcast skipped, %d TO READ in %d shard(s) "
          "(%s_armA_N.txt)" % (n_read, n_exc, n_todo, len(todo), tag))
    print("  arm B: %d episodes (first %d positions, non-broadcast skipped) in %d shard(s) "
          "(%s_armB_N.txt), no pair repeats arm A's actual co-reading"
          % (n_b, double, len(arm_b), tag))
    print("  total episodes still to read: %d" % (n_todo + n_b))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=40)
    # Episodes per shard for --dispatch. 10 is sized for a syndicated recap; a Celebrity
    # recap is an hour (two games, ~1.8x the text), so its shards take 5.
    ap.add_argument("--per", type=int, default=10)
    # CELEBRITY WHEEL (primetime) is a separate corpus with its own season numbering, so its
    # tasks carry `season: null` and the show's own season in `celebrity_season`. Every
    # syndicated era rule keys off `season`, and Celebrity S6 priced as syndicated S6 (1988)
    # would be silently wrong; null makes those checks report n/a instead.
    ap.add_argument("--corpus", choices=("syndicated", "celebrity"), default="syndicated")
    ap.add_argument("--out")
    ap.add_argument("--plan-sample", metavar="RUN_DIR", default=None,
                    help="export NOTHING: turn an existing run into a sample of its first "
                         "--sample shuffle positions, --double of them read twice. Writes "
                         "sample<N>_armA_K.txt (what is still unread) and sample<N>_armB_K.txt "
                         "into RUN_DIR/tasks. Episodes already read count toward the sample.")
    ap.add_argument("--plan-recent", metavar="RUN_DIR", default=None,
                    help="export NOTHING: every unread episode of RUN_DIR, newest air date "
                         "first, as RUN_DIR/tasks/recent_armA_K.txt shards of 10. NOT random.")
    ap.add_argument("--dispatch", nargs=3, metavar=("RUN_DIR", "PREFIX", "N_SHARDS"),
                    default=None,
                    help="export NOTHING: freeze the next N_SHARDS x 10 newest unread episodes "
                         "as RUN_DIR/tasks/<PREFIX><NN>.txt + dispatch_<PREFIX>.json, never "
                         "rewritten. Check progress with `check.py run-status`.")
    ap.add_argument("--sample", type=int, default=1000)
    ap.add_argument("--double", type=int, default=400)
    ap.add_argument("--require-penalty-box", action="store_true",
                    help="only episodes with the independent miss ledger")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--regular", action="store_true",
                    help="only episodes with NO known complication -- no null cycle, "
                         "crossword, torn round or Puzzler. 69%% of the corpus.")
    ap.add_argument("--complicated", action="store_true",
                    help="ONLY episodes with a complication -- the 30%% of the corpus "
                         "--regular excludes, and the part never measured for call "
                         "quality. Every Tier C figure so far describes the easy 70%%.")
    ap.add_argument("--label-matches", default=None,
                    help="only episodes with a round whose LABEL matches this regex "
                         "(e.g. 'crossword' to exercise the word-set path)")
    ap.add_argument("--prose-matches", default=None,
                    help="only episodes whose wheel/speed-up prose matches this regex "
                         "(e.g. 'NULL CYCLE' to target the gapped-ordering case)")
    ap.add_argument("--episodes", default=None,
                    help="comma-separated episode ids to include ALWAYS, ahead of the "
                         "random pick and exempt from every filter. For a REGRESSION "
                         "trial: name the episodes a previous run got wrong, so the "
                         "next run re-extracts exactly those.")
    ap.add_argument("--standard-only", action="store_true",
                    help="only STANDARD-format episodes -- excludes team/theme weeks, "
                         "which have different money (the house floor is per CONTESTANT, "
                         "so a pair is paid double). 89%% of S34+. See recap_parse."
                         "episode_format and RULES.md 'Format'.")
    ap.add_argument("--min-season", type=int, default=None,
                    help="only seasons >= this. The target set is roughly the last ten "
                         "seasons (S34+); older eras have settled but DIFFERENT rules "
                         "(DOUBLE PLAY is S13-only, the house floor was $500 pre-S23).")
    ap.add_argument("--compendium", action="store_true",
                    help="supply crossword WORD SETS from the Compendium fill for rounds "
                         "with neither an answer nor a grid -- the 314 gridless crosswords "
                         "the pipeline abandons whole. Task files are gitignored, so this "
                         "does not redistribute their text.")
    ap.add_argument("--max-season", type=int, default=None,
                    help="only seasons <= this. The counterpart to --min-season, and the "
                         "way to sample the PRE-S34 era on its own: the user asked for "
                         "progress and success rates tracked separately before and after "
                         "S34, and every trial so far has been S34+, so the older 70%% of "
                         "the corpus has never been measured under the current spec.")
    ap.add_argument("--whole-episode", action="store_true",
                    help="give the extractor the WHOLE recap text and let it enumerate the "
                         "rounds itself, with our splitter's enumeration demoted to a hint "
                         "it is told to correct. Drops the duplicated per-round `prose`, so "
                         "it costs 11%% more input text, measured, not 100%%. A reader "
                         "handed only the slices cannot notice a round the splitter "
                         "absorbed, because the absorbed round is INSIDE a slice.")
    ap.add_argument("--overlap", type=int, default=0,
                    help="ALSO write shard_overlap.txt naming N episodes to be extracted a "
                         "SECOND time by a different agent. `math/check.py agent-agreement` needs "
                         "duplicated work and there has never been any -- zero double-"
                         "extracted episodes across 179 -- so the one check that can catch "
                         "an extraction consistently wrong in a way the gates cannot see "
                         "has never run. Overlap picks the rounds most likely to diverge: "
                         "episodes with a SPEED-UP, because a speed-up rotates after every "
                         "call so G2's turn accounting cannot run there, and 48%% of "
                         "speed-up misses currently have no witness at all.")
    ap.add_argument("--overlap-independent", action="store_true",
                    help="write arm B's shards as the TRANSPOSE of arm A's, so a census "
                         "double read is runnable and no pair of episodes read together in "
                         "arm A is read together again in arm B. Needs --shard and an "
                         "--overlap covering every exported episode. Removes shared-context "
                         "correlation and nothing else: both arms are the same model under "
                         "the same spec, so agreement still bounds accuracy from above "
                         "rather than measuring it (CLAUDE.md, 'A DOUBLE READ MEASURES "
                         "REPRODUCIBILITY').")
    ap.add_argument("--shard", type=int, default=0, help="split output into N shards")
    args = ap.parse_args()
    if args.dispatch:
        return write_dispatch(args.dispatch[0], args.dispatch[1], int(args.dispatch[2]),
                              per=args.per)
    if args.plan_recent:
        return write_recent_plan(args.plan_recent)
    if args.plan_sample:
        return write_sample_plan(args.plan_sample, args.sample, args.double)
    if not args.out:
        ap.error("--out is required unless --plan-sample is given")
    if args.overlap_independent and not (args.overlap and args.shard):
        sys.exit("--overlap-independent needs both --overlap and --shard: arm B is\n"
                 "derived from arm A's grid, so there must be an arm A grid")



    # A round can legitimately hold SEVERAL puzzles -- a Puzzler bonus after the main
    # solve (306 rounds in S16-S17), a Triple Toss-Up, a Fortune Frenzy. Keying one
    # answer per (url, label) silently let the LAST one overwrite the first, so a
    # Puzzler's answer replaced the wheel puzzle's and the round looked mismatched.
    # Carry them all and let the extractor match calls to the right one.
    answers = collections.defaultdict(list)
    for r in csv.DictReader(ANSWERS.open(encoding="utf-8")):
        if not r["flag"]:
            answers[(r["url"], r["round_label"])].append(r["answer"])

    shas = {}
    xwords = None
    if args.compendium:
        fill = BASE / "data" / "local" / "compendium" / "answers_filled.csv"
        if not fill.exists():
            sys.exit("--compendium given but %s is missing; run "
                     "fill_answers_from_compendium.py first" % fill)
        xwords = {}
        with fill.open(encoding="utf-8") as fh:
            for _r in csv.DictReader(fh):
                if _r.get("source") == "compendium":
                    xwords[(_r["episode_id"], _r["round_label"], _r["puzzle_idx"])] = \
                        _r["answer"]

    global SRC
    if args.corpus == "celebrity":
        SRC = SRC.with_name("structure_celebrity.ndjson")
    pool = []
    forced_ids = set()
    if args.episodes:
        forced_ids = {int(x) for x in re.split(r"[,\s]+", args.episodes.strip()) if x}
    forced = {}
    for line in SRC.open(encoding="utf-8"):
        d = json.loads(line)
        # A forced episode bypasses every filter, including --require-penalty-box: it
        # was named deliberately, so a filter silently dropping it would make the
        # regression look like it passed.
        if d["id"] in forced_ids:
            forced[d["id"]] = d
            continue
        if args.require_penalty_box and not d["penalty_box"]:
            continue
        if args.min_season and (d.get("season") or 0) < args.min_season:
            continue
        if args.max_season and (d.get("season") or 0) > args.max_season:
            continue
        if args.standard_only and rp.episode_format(d["rounds"]) != "solo":
            continue
        if not any(r["type"] == "wheel" for r in d["rounds"]):
            continue
        if args.regular and has_complication(d):
            continue
        if args.complicated and not has_complication(d):
            continue
        if args.label_matches:
            rx = re.compile(args.label_matches, re.I)
            if not any(rx.search(r["label"] or "") for r in d["rounds"]):
                continue
        if args.prose_matches:
            rx = re.compile(args.prose_matches, re.I)
            if not any(rx.search(r["body"] or "") for r in d["rounds"]
                       if r["type"] in ("wheel", "speed_up")):
                continue
        pool.append(d)

    random.seed(args.seed)
    random.shuffle(pool)
    forced_list = [forced[i] for i in sorted(forced_ids) if i in forced]
    missing = sorted(forced_ids - set(forced))
    if missing:
        print("WARNING: --episodes named ids not in the corpus: %s" % missing)
    picked = forced_list + pool[: max(0, args.n - len(forced_list))]

    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for d in picked:
        rounds = rounds_for(d, answers, xwords)
        task = {
            "episode_id": d["id"],
            "air_date": d.get("air_date"),
            "season": d["season"],
            "url": d["url"],
            "rounds": rounds,
        }
        if args.corpus == "celebrity":
            task.update({"season": None, "corpus": "celebrity",
                         "celebrity_season": d["season"], "posted": d.get("posted")})
        if args.whole_episode:
            # THE EXTRACTOR READS THE WHOLE RECAP AND ENUMERATES THE ROUNDS ITSELF, with the
            # splitter's own enumeration demoted to a HINT it is told to correct.
            #
            # The reason this mode exists: a reader handed only the slices CANNOT NOTICE a
            # round the splitter absorbed, because the absorbed round is inside a slice,
            # under a heading the reader was never told to treat as a boundary. 262 real
            # rounds were lost that way, and every fix for it until now was another header
            # pattern -- which only ever covers the headings already seen.
            #
            # MEASURED COST: +11.2% input text, not a doubling, which is what makes it
            # practical. The per-round bodies sum to 22.06 MB against the full recap's 24.54
            # MB, so dropping the duplicated `prose` and sending ONE copy of the episode
            # costs 11% more rather than 100%. The 11% is the material the slices discard --
            # contestant bios, the intro, inter-round standings -- which is also where an
            # absorbed round's heading tends to sit.
            #
            # An earlier version of this comment claimed 2%, from a measurement that had
            # silently returned ZERO because the `text` key did not exist on the structure
            # record yet. Re-measured once it did.
            task["episode_text"] = d.get("text") or ""
            for r in rounds:
                r.pop("prose", None)
            task["splitter_hint"] = (
                "`rounds` is what OUR SPLITTER found, and it is a HINT, not the truth. Read "
                "`episode_text` yourself and report the rounds YOU find, in order, each with "
                "its heading copied VERBATIM from the page. If a round is missing from the "
                "hint, include it anyway -- it will be kept. If the hint has a round the "
                "page does not support, say so in `notes` rather than inventing calls for "
                "it. `suspect_headers` on a hint round lists lines inside that round's prose "
                "which look like headings our splitter could not parse; they are the most "
                "likely place a second round is hiding.")
        p = out / f"task_{d['id']}.json"
        body = json.dumps(task, indent=2, ensure_ascii=False)
        p.write_text(body)
        written.append(p.name)
        shas[p.name] = hashlib.sha256(body.encode("utf-8")).hexdigest()

    # ARM A's shards: contiguous blocks of the task list.
    arm_a = []
    if args.shard:
        per = (len(written) + args.shard - 1) // args.shard
        for i in range(args.shard):
            chunk = written[i * per:(i + 1) * per]
            if chunk:
                arm_a.append(chunk)
                # Trailing newline on purpose: without it `cat shard_*.txt` fuses the last
                # id of one file to the first of the next, silently turning two
                # episodes into one garbage token. That produced a wrong
                # coverage count (73 where the answer was 80) before anyone
                # noticed the files were being concatenated at all.
                (out / f"shard_{i+1}.txt").write_text("\n".join(chunk) + "\n")

    # OVERLAP: name the episodes worth a second independent reading. Chosen for SPEED-UPS,
    # where the turn-accounting gate cannot run and misses are least witnessed.
    if args.overlap:
        def su_rounds(d):
            return sum(1 for r in d["rounds"] if r["type"] == "speed_up")
        ranked = sorted(picked, key=lambda d: (-su_rounds(d), d["id"]))
        chosen = [f"task_{d['id']}.json" for d in ranked[:args.overlap]]
        (out / "shard_overlap.txt").write_text("\n".join(chosen) + "\n")
        print("overlap: %d episode(s) for a SECOND agent -> shard_overlap.txt" % len(chosen))

    # ARM B, for a CENSUS double read: the TRANSPOSE of arm A's grid. Arm A's shards are
    # the ROWS of a (shards x shard_size) grid; arm B takes the COLUMNS. Two episodes
    # share a row and a column only if they are the SAME episode, so NO PAIR that was read
    # together in arm A is read together again in arm B -- which is the whole point, since
    # a shared shard is shared context.
    #
    # This is a GUARANTEE and it is tested (test_export_overlap.py). A first attempt strided
    # over the speed-up-RANKED list instead, which is a different ordering than arm A's
    # grid, and 2 of 9 co-shard pairs survived into arm B. Striding only works over the
    # SAME ordering the rows were cut from.
    #
    # It removes shared-context correlation and NOTHING ELSE. Both arms are the same model
    # under the same spec, so their errors still correlate and agreement remains an UPPER
    # BOUND on accuracy -- see CLAUDE.md, "A DOUBLE READ MEASURES REPRODUCIBILITY".
    if args.overlap_independent:
        if len(chosen) != len(written):
            sys.exit("--overlap-independent needs --overlap to cover EVERY exported "
                     "episode (got %d of %d): the no-repeat property is only a guarantee "
                     "over the full set" % (len(chosen), len(written)))
        per = (len(written) + args.shard - 1) // args.shard
        if per > len(arm_a):
            sys.exit("--overlap-independent refused: %d episodes per shard against only "
                     "%d shards. Both arms cannot be this size at once -- arm B would "
                     "come out lopsided, and a large shard is the one thing that is "
                     "measurably unaffordable (context grows per accumulated episode). "
                     "Use more, smaller shards." % (per, len(arm_a)))
        arm_b = independent_shards(written, per, len(arm_a))
        for j, grp in enumerate(arm_b):
            (out / f"shard_overlap_{j+1}.txt").write_text("\n".join(grp) + "\n")
        print("arm B: %d shards of <=%d (shard_overlap_N.txt) -- same size as arm A's %d, "
              "no pair of episodes repeats" % (len(arm_b), per, len(arm_a)))

    # PROVENANCE. An extraction run costs hours and cannot be reproduced -- the agents
    # are stochastic -- so a result has to stay joinable to the exact input that
    # produced it. `answers.csv` changed three times in one day, and a later re-export
    # would silently hand a saved result different input than the agent actually read.
    # Recording a hash per task plus the versions of every input makes that drift
    # detectable instead of invisible.
    (out / "manifest.json").write_text(json.dumps(
        {"count": len(written), "files": written,
         "require_penalty_box": args.require_penalty_box,
         "standard_only": args.standard_only, "min_season": args.min_season,
         "max_season": args.max_season,
         "regular_only": args.regular, "complicated_only": args.complicated,
         "label_matches": args.label_matches, "prose_matches": args.prose_matches,
         "forced_episodes": sorted(forced_ids) or None,
         "overlap": args.overlap or None,
         "overlap_independent": args.overlap_independent or None,
         "seed": args.seed, "exported_utc": _now(),
         "inputs": {"answers.csv": _sha(ANSWERS), "structure.ndjson": _sha(SRC),
                    "EXTRACTION_SPEC.md": _sha(BASE / "EXTRACTION_SPEC.md"),
                    "RULES.md": _sha(BASE / "RULES.md")},
         "git_commit": _git_head(),
         "task_sha256": shas}, indent=2))
    print(f"wrote {len(written)} tasks -> {out}")
    if args.shard:
        print(f"sharded into {args.shard} lists (shard_N.txt)")


if __name__ == "__main__":
    sys.exit(main())
