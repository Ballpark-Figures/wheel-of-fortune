# wheel-of-fortune video — specifics

wheel-of-fortune-only conventions. The shared cross-video rules (`bpkfigures/CLAUDE.md`)
and private operational notes (`dotclaude/CLAUDE.md`) load via the two imports
below. `CLAUDE.shared.md` and `CLAUDE.private.md` are **real files in this repo** —
gitignored copies of those two, refreshed at every session start by
`dotclaude/hooks/refresh-claude-imports.py`. They cannot be symlinks: a CLAUDE.md
`@import` will not resolve to a target outside the project directory, by any
route. See `yahtzee/CLAUDE.md` "Config loading" for the measurements and the full
cross-machine history.

@CLAUDE.shared.md
@CLAUDE.private.md

> **Import canary — check this first.** If you cannot see the tokens
> `SHARED-RULES-LOADED` and `PRIVATE-RULES-LOADED` in your context, the imports
> above **silently failed** and you are missing every shared and private
> convention. The copies are machine-local and gitignored, so the usual cause is
> a repo where they were never created — a fresh clone that has not had
> `/sync-videos` run in it, so `.claude/settings.local.json` (and therefore the
> refreshing hook) does not exist yet. Recover by reading `bpkfigures/CLAUDE.md`
> and `dotclaude/CLAUDE.md` directly for this session, then regenerate the copies
> with `python3 <dotclaude>/hooks/refresh-claude-imports.py .` (dotclaude is the repo beside
> the umbrella; the path works at any depth) and tell the
> user to run `/sync-videos`.
>
> Do **not** trust a hook that claims to inject the rules as context: a
> SessionStart hook emitting the full ~121KB gets capped by the harness, saved to
> a file, and replaced with a ~2KB preview — which contains
> `SHARED-RULES-LOADED` and so reads as success while almost everything is
> missing. The tokens only mean anything when they come from the imports.

## Script
- `animations/Script.md` is the video script. Scenes become
  `scenes/NN<name>.py`. (Fill in this video's script/scene conventions.)

## Math / data
- `math/data/` holds source data & pipeline outputs; `math/notebooks/` holds
  Jupyter exploration. NEW data files go here, NOT `animations/assets/` (that's
  render-time scene data caches + visuals).
- **A PUZZLE WORD WHOSE PATTERN NO PUZZLE WORD HAS takes its letter chances from HANGMAN'S
  FREQUENCY-WEIGHTED LIST** (the user's rule, 2026-11-06, for every example puzzle in this
  video): `next_letter.PatternRates(words, fallback=next_letter.hangman_weights())`, the
  hangman repo's `wordlist.freq_weights()` (zipf 2.5 cutoff, weight round(10 ** zipf)),
  read from `../hangman/math`. Only a pattern with NO match in our puzzles falls back; one
  with any match keeps our rates. The fallback is opt-in (off by default, so the notebooks,
  whose puzzles always match themselves, and scene 05's cache are unchanged); a scene's data
  module passes it. 07's steps record the words that used it (`fallback`).
- Split solver outputs by git status: `math/data/shared/<solver>/` is
  **committed** (final results/trees, meant to sync between machines);
  `math/data/local/<solver>/` is **gitignored** (resume checkpoints / memo
  pickles — regenerable, can be GBs). `math/data/local/` is in `.gitignore`.

## Data sources (see `math/TODO.md` for the full plan + open decisions)
- **`andynwof.wordpress.com` is the PRIMARY source** — ~7,000 syndicated episode
  recaps, S12 (1994) through S44 (now), with ordered letter calls, wheel values,
  hit counts, the board state at the solve, a penalty-box ledger, and bonus-round
  letter picks. Pulled via the **public WordPress.com REST API** (`fetch_recaps.py`);
  no scraping, no wall. Credit the source in anything published.
- **The WoF Puzzle Compendium is BLOCKED and was NOT worked around**: buyavowel
  serves a proof-of-work challenge with headless-browser detection, and the Google
  Sites mirror requires a sign-in. Do not defeat either without the user's say-so —
  it's their call, not the agent's. Preferred route is asking the maintainers.
  - **BUT THE COMPENDIUM ITSELF IS PUBLIC AND ARCHIVED — found 2026-09-26.** It lives
    at `buyavowel.boards.net/page/compendium<N>`, ONE STATIC PAGE PER SEASON, N = 1..43,
    plus `compendiumdaytime`, `compendiumintl`, `compendiumau`, `compendiumnz`,
    `compendiumgb`, `compendiumkids`, `compendiumjunior` and others. These are `/page/`
    documents, NOT forum threads, and they carry **no login wall**. Wayback has them.
    - **VERIFIED to contain the CROSSWORD word sets**, which is the thing the 318
      gridless crossword rounds need. `compendium43` (snapshot 20250917173006) row for
      9/9/25 #8207 R1 reads `SWEATE R S SKEL E TON S R OB E TIE S` / `In My Closet` —
      the grid serialised, decoding to SWEATERS / SKELETONS / ROBE / TIES, and matching
      our own gridless round for that date by category.
    - Columns are PUZZLE, CATEGORY, DATE (`9/9/25`), EP# (`#8207`), ROUND. ROUND is a
      code: `T1`-`T5` toss-ups, `R1`-`R4` wheel rounds, `BR` bonus. "Crossword" appears
      in the page NAV as a filter, not as a row value, so a crossword round is just
      whichever `R<n>` it was — identify it by the CATEGORY and the serialised spacing.
    - **CAVEAT, and it decides how useful this is: each season page is archived at only
      a few timestamps, and a snapshot taken mid-season holds only the episodes aired so
      far.** `compendium43`'s is 2025-09-17, i.e. two weeks into S43, so it has S43's
      first handful of episodes and nothing later. Before relying on this, list the
      snapshots per season page and check the LATEST one covers the season's end.
  - **DO NOT SCRAPE IT. `robots.txt` BLOCKS CLAUDE BY NAME — checked 2026-09-26.**
    `buyavowel.boards.net/robots.txt` opens with a section headed `# Block AI Bots`
    listing `anthropic-ai`, `ClaudeBot` and `Claude-Web` among others, followed by
    `Disallow: /` — the whole site, to this agent specifically. A second section,
    `# Block Content Scraping and Data Mining Bots`, disallows everything to `Scrapy`
    and ~30 more, so the objection is to scraping generally and not only to AI training.
    The proof-of-work challenge is the technical enforcement of the same wish.
    - **This is not a robots.txt technicality to route around, and the Wayback copies do
      not launder it.** Reading the archive does not touch their server, but harvesting
      from it exactly what they have forbidden on their own server honours the letter
      while defeating the point. The agent must not do it, by either route, and must not
      propose a user-agent that would evade a rule naming it.
    - **What `robots.txt` DOES permit:** the `User-agent: *` block disallows only
      `/login/`, `/post/`, `/message/`, `/search/`, `/calendar/`, `/conversation/`,
      `/threads/recent`, `/posts/recent`, `/user/`, `/members`, `/thread/new/`,
      `/conversations` and `/admin`. `/page/` is NOT disallowed to a generic agent — so
      the site's stated policy distinguishes an AI crawler from an ordinary one, and a
      tool the USER runs under its own honest identity is within what `*` allows. That
      distinction is the user's to act on, not the agent's to exploit on their behalf.
    - **Preferred route remains asking the maintainers**, which is also what this file
      said before any of this was investigated.
  - **The FORUM half of the site is a dead end, and that is what misled me first.**
    Post bodies are visible only to logged-in members and the crawler was a guest, so an
    archived thread page is navigation plus "Welcome Guest. Please Login or Register."
    Verified on thread 21292 (the May 27 2026 recap): not one of that episode's six
    puzzle categories appears in the 89 KB of HTML. Board indexes do carry thread
    TITLES, which is exactly why they look like coverage. **I recorded "Wayback is a
    dead end" on that basis and it was wrong** — I had tested a thread and generalised
    to the whole domain without checking `/page/`, which is where the data actually is.
- **THE RECAP HTML CARRIES COLOUR THAT NOTHING READS** (found 2026-11-03). The readers get
  the `text` field, HTML stripped. The raw post (`data/local/andynwof/pages/*.json`) colours:
  contestant NAMES by seat (e.g. red / yellow / blue), WHEEL VALUES like the wedge they sit on
  (`$400` yellow, `$300` pink, `$1K` orange), SOLVES right (green) or wrong (red, matching
  letters left plain), and round headers. Boards are coloured only in 137 of 9,044 posts, and
  then the whole board by round, not each letter by caller, so colour does NOT give call order.
  Unmeasured: how consistent each scheme is by season. Too late for this video; the uses are
  (1) a deterministic CHECK of the reader's player, wedge and solve fields, no re-read needed,
  and (2) keeping colour as inline markup in task files for any future read.
- **CATEGORIES: `categories.py` + `check.py categories`, and the RECAP IS NOT THE BEST
  SOURCE FOR THE NAME.** Measured 2026-10-03 over all 49,032 rounds. The recaps carry a
  category for **100% of wheel rounds (21,901) and 100% of toss-ups (14,975)**, 90.4% of
  speed-ups, and **0% of the 6,368 BONUS rounds** — a bonus body prints a prize, a wheel
  landing, boards, letters and an answer, and no category, in every single case.
  - **The Compendium CSV on disk closes it: 7,316 bonus categories, S1–S44, and 97.1% of
    ours join on air date.** With the speed-up gap (every one of the 556 is a torn round
    whose heading and boards landed in different structure rounds), the reachable total is
    **51,772 of 51,996 puzzle-rounds, 99.6%**.
  - **THREE JOINS, strongest first** (`categories.build`): exact puzzle-text match on the
    same air date; a bonus round against the date's single `BR` row; and a POSITIONAL
    `slot` join of the Nth wheel-or-speed-up round against the Compendium's `R<N>`, which
    exists only because a CROSSWORD round has a word SET instead of an answer and so can
    never match on puzzle text. **The slot join is accepted only when the round counts
    match AND every pair where we already have an answer agrees** — verified on 4,604
    episodes, with 799 where the answers disagree and 794 where the counts differ, all
    reported rather than forced.
  - **88% of recap-vs-Compendium "conflicts" are NOTATION, and the recap is the one
    abbreviating** — `WAYD?` for `WHAT ARE YOU DOING?` (1,792 rounds), `BEFORE AND AFTER`
    for `BEFORE & AFTER`, `THE 80's` for `THE 80'S`, and a trailing `(PRIZE PUZZLE)` /
    `(PUZZLER)` that is the round FORMAT and already lives in `format`. So where both name
    the same category the **Compendium's spelling is the canonical one and is what gets
    used** (5,426 rounds upgraded); the recap's raw string is kept in `recap_raw`.
  - **THE CROSSWORD CASE IS NOT A DISAGREEMENT — IT IS TWO DIFFERENT FIELDS, and I got
    this wrong first.** I recorded it as "the Compendium gives the FORMAT where the recap
    gives the topical category, so the recap must win". Wrong. The Compendium row reads
    `PUZZLE=DIPLOMA PARTY GOWN CAP | CAT=CROSSWORD | CLUE=GRADUATION DAY` — there is a
    separate **`CLUE/BONUS`** column, populated on **783 of 783** crossword rows and 73 of
    73 `BLANK` rows. The category IS `CROSSWORD`; `GRADUATION DAY` is the **CLUE**, and the
    recap's heading prints the clue where a category goes.
    - So the entry stores **all three**: `category` (`CROSSWORD`), `clue`
      (`GRADUATION DAY`), `recap_category` (what the recap printed). 650 wheel rounds are
      this case, `source: compendium_over_clue`, and they are NOT counted as conflicts.
    - **EVERY entry carries `recap_category` and `compendium_category` whenever each source
      has one** (41,233 of them), so nothing is ever lost to the choice of which to display.
    - The lesson generalises: **before calling two sources contradictory, check whether they
      are answering the same question.** A whole column of the Compendium was invisible to
      me, and its absence turned a clean field separation into a fake 650-round conflict.
  - **The 758 that survive normalisation (1.5%) KEEP THE RECAP'S VALUE and are recorded,
    never resolved** — a disagreement between two sources convicts neither. Many are
    Puzzler rounds where the two sources describe different puzzles, i.e. a join artifact.
  - **It is a SIDECAR at `data/local/categories.json`, gitignored** (the user's decision:
    use the names here, hold off committing the results). It deliberately does NOT write
    into `structure.ndjson` or `data/shared/answers.csv`, because
    `export_for_extraction.py:121` copies a round's `category` into the task file — filling
    the structure would change every task hash AND hand the reader an unverifiable value to
    reason from. `load_categories()` RAISES when the sidecar is absent rather than returning
    `{}`, because an empty mapping reads exactly like "no categories exist".
- **Every puzzle passes a completeness GATE before it counts** (`recap_parse.gate`):
  the parsed letter calls, applied to the answer, must exactly reproduce the board
  state the recap printed, and must agree with the penalty box. A puzzle that fails
  is DROPPED, never patched. Parse recall is negotiable; precision is not.
- Raw corpus -> `math/data/local/` (regenerable, gitignored). Derived results and
  coverage reports -> `math/data/shared/` (committed).

## THE NUMBERS ARE THE LLM'S. THE DETERMINISTIC LAYER ONLY CHECKS — IT NEVER REPORTS

**The user's words, 2026-10-03: "I only ever want to get numbers from the LLM trials. That is
the thing that I thought you had been giving me the whole time. Those are the only things that
I care about."**

Said after a recap handed them three "open decisions" that were ALL artifacts of
pattern-matching code: a bonus-outcome coverage/precision trade (24.6% vs 42%), 1,714 puzzles
where a candidate matcher declined to choose between two board-consistent answers, and a
toss-up actor rule built on roster intersection. **None of those are data.** An LLM reading the
surrounding prose resolves all three, and the user had asked for the LLM to read these recaps
from the beginning.

- **A FIELD PRODUCED BY DETERMINISTIC CODE IS NOT DATA AND IS NEVER REPORTED.** Not as
  coverage, not as a percentage, not as an interim while the LLM catches up, and above all not
  as a DECISION for the user to make about precision versus coverage. If a regex produced the
  value, it is scaffolding, and scaffolding has no coverage figure worth the user's attention.
- **THE DETERMINISTIC LAYER HAS EXACTLY TWO LEGITIMATE JOBS, AND BOTH STAY.**
  1. **It CHECKS the LLM** — apply the LLM's calls to the LLM's answer and demand that the
     board the recap PRINTED reproduces exactly; reconcile against the printed penalty box;
     sum against the printed total. These are closed loops over facts the recap happens to
     state twice. **An LLM cannot replace them, because the LLM is the thing being checked** —
     a second reader of the same prose returns a verdict correlated with its own errors.
  2. **It PREPARES INPUT** — splitting, the task files, the export. See "THE READER DECIDES
     WHAT EXISTS", and note `--whole-episode` exists precisely so the splitter's enumeration
     is a correctable hint rather than a decision.
- **SO EVERY RATE REPORTED IS A RATE OVER LLM OUTPUT.** "Miss recall 97.4%" is the LLM's calls
  against the recap's printed ledger: reportable. "Bonus picks 95.3%" is a board-solving
  script's own recall: NOT reportable, and quoting it beside the gate numbers is what made the
  trials look far more complete than they were.
- **THE TELL: you are about to quote a coverage figure whose denominator is the whole
  6,394-episode corpus.** No LLM has read the whole corpus, so no LLM number can span it. A
  corpus-wide percentage is a deterministic percentage, every single time.
- **Corollary for the toss-up and bonus-pick cross-checks already recorded below:** their value
  was diagnostic — they proved the deterministic method is biased (names a loser as the winner)
  and blind (cannot see a dud pick). That is an argument for the LLM reading every round, not a
  reason to keep the deterministic field. Read those two sections as post-mortems on retired
  scaffolding.

### A DOUBLE READ MEASURES REPRODUCIBILITY. IT IS AN UPPER BOUND ON ACCURACY, NEVER ACCURACY

The user chose (2026-10-03) to double-read the WHOLE corpus rather than a 400-episode sample,
and the reason is sound: **a sample gives the RATE, a census gives the ROUNDS.** Every toss-up
round then carries either "two readers agreed" or "flagged, they disagreed", which converts the
largest permanently-uncheckable block in the corpus — 14,975 toss-up rounds with no printed
fact stated twice — into a checked one.

**But name what the number is before it goes anywhere.** Two reads by the SAME model under the
SAME spec have correlated errors: a passage that misleads one reader misleads the other, and
they agree while both being wrong. So:

- **"The readers agreed on 99% of rounds" means 99% REPRODUCIBLE, not 99% CORRECT.** It bounds
  accuracy from above and says nothing about the floor. Report it in those words.
- **A DISAGREEMENT, by contrast, is hard evidence**: it convicts one reader without saying
  which (see the toss-up cross-check below, where reading three disagreements by hand showed
  the prose was right all three times). So the census's real product is the FLAGGED SET — a
  worklist of rounds known to be contestable — not the headline percentage.
- **Where a printed fact exists, the gates remain the stronger check** and the double read adds
  little: a round whose board reproduces and whose ledger reconciles is already pinned. The
  double read earns its cost on the fields with NO oracle — toss-up buzzers above all.
- **Mode: run BOTH arms `--whole-episode`.** Measured 2026-10-01 on a 20-episode control: rounds,
  calls and misses were IDENTICAL to sliced, and 3 rounds of 164 additionally reconciled `exact`
  because the penalty box, `BANKRUPT TRASH` and the standings lines sit OUTSIDE the round bodies.
  A reader handed one slice cannot use the recap's own money oracles; a reader handed the episode
  can. Cost is +11.2% input text.
- **Independence comes only from shard COMPOSITION and the readers not seeing each other's
  output**, so composition is worth a guarantee rather than a shuffle. `export_for_extraction
  --overlap-transpose` treats arm A's shards as the ROWS of a grid and gives arm B the
  COLUMNS: two episodes share a row and a column only if they are the same episode, so **no
  pair read together in arm A is read together again in arm B.** Tested in
  `math/test_export_overlap.py`, which also asserts the check can still catch the broken
  version.
  - **The broken version is the lesson.** The first attempt strided over the speed-up-RANKED
    list — a different ordering than arm A's grid — and left **2 of 9 co-shard pairs intact**.
    It looked right, it usually separated the pairs, and the guarantee had already been
    written into the code comment, the `--help` text and this file before anything tested it.
    A nine-episode smoke export disproved it in one read. **A property stated as a guarantee
    needs a test that can fail, and striding over a reordered list is not a transpose.**
  - Even with zero repeated pairs this is WEAK independence — same model, same spec — which is
    exactly why the first bullet binds.

## EVERY ANALYSIS READS THE GAME SUMMARY (`math/games.py`) — never walk the results yourself
(The user's decision, 2026-10-14, after four separate walks of the extraction results —
`load_regular_calls`, `load_bonus_rounds`, `build_calls`, and two notebook cells — each made
its own choices about which rounds to drop, how to number rounds and how to price money. The
final-spin winnings cell left every solve below the house minimum at $0 because it read the
reader's `floor_topup` and never applied the floor the validator applies.)

- **`python3 math/games.py` builds `data/local/extraction/<run>/games.ndjson`** (gitignored,
  ~12s): one nested summary per game. That holds the episode facts, players (one spelling
  each), every round in order with its calls, the board before each call, each call's money
  (`value_applied`), the solver and what they **banked**, the validator's verdicts (`g1`, `g7`,
  `g8`, `money_status`), Million Dollar Wedge pickups and how each ended (`mdw`), the winner
  and game totals.
- **Read it with `games.load_games()`**, or flatten with `calls_table` / `rounds_table`.
  `load.load_regular_calls` and `load.load_bonus_rounds` are now filters over it, proved to
  return exactly what they did before (274,445 calls, 6,354 bonus rounds, every column).
- **A new question that needs a new field gets it ADDED TO `games.py`**, not computed in a
  notebook. The notebook-side walk is exactly what this replaced.
- **ORDER: extraction, then `validate_extraction.py`, then `games.py`.** The summary reads the
  validator's `_round_status.ndjson`; `games.py` refuses a status file older than the results,
  and `load_games` refuses a summary built from different results than are on disk. A stale
  summary reads exactly like a current one, so staleness is an error, not a warning.
- **No new math lives there.** Banking uses the validator's functions (`round_money`,
  `house_floor`, `banked_extras`, `tossup_money`). **The house minimum is lifted only with
  evidence**, as G7/G8 accept it: the reader's `floor_topup`, the recap saying the minimum
  applied, or a transcribed solve figure that is exactly an era floor. Lifting every solve was
  measured wrong: team weeks bank $1,500–$1,700 against a $2,000 team floor.
- **`banked` comes in parts** — `calls`, `floor_lift`, `extras` (category bonus, Puzzler,
  Jackpot pot), `cash`, `prizes`, `prizes_unknown`, `total` (None when a won prize has no
  worth) — so a cash question keeps rounds whose prize worth is unknown.
- **The game totals are money BANKED IN ROUNDS. They do not add the end-of-game house
  minimum** (a player finishing below the floor is credited it — 550 of 6,249 final-standings
  comparisons). Whether totals should include it is UNDECIDED; ask before a figure depends on it.
- **`python3 math/check.py games` checks it**: banked cash against the recaps' printed solve
  figures (97.1% of 16,914 match) and EVERY player's game total, prize holders included,
  against the last standings line: **94.1% of 15,153 players match** (2026-10-15; 61.3% exactly,
  26.8% with the prize worth folded in, 6.0% once the end-of-game house minimum is applied).
  The 816 wrong are sorted by what the validator says of their rounds: HALF have every round
  confirmed `exact`, so the error is OUTSIDE the round checks -- the next worklist.
  `python3 math/test_games.py` holds the rules.
- **ONE VALUE MISSING AND SOLVABLE COUNTS** (the user's rule, restated 2026-10-19, and "something
  we've talked about"): when a game or round has everything but one value and the recap lets us
  solve for it, solve it and count the game, as a WEAKER match since nothing independent is left
  to check it. Apply it wherever it holds -- do not compute such a value and then leave it out of
  the verdict, as the derived prize worths were for weeks. Implemented: `derive_prize_worths`
  (counted from 2026-10-19), `solve_one_unpriced_round` (a player's single unpriced round from
  their final figure; a known prize won there comes off, an unknown one marks the round
  `cash_includes_prize`), and the standings back-outs. A solved value can still absorb a prize the
  reader never recorded (ep19728, a $30,833 Crossword/Mystery round), which is why it stays weaker.
- **THE TARGETED RE-READ, `reread1`** (2026-10-19, the user approved the allowance): `python3
  math/reread.py export` writes a task per game the summary cannot settle (a final line short of
  three placeable players, a round it cannot price), with the questions and the whole recap;
  readers answer each with a VERBATIM QUOTE; `reread.load` keeps an answer only when the quote is
  in the recap and holds the figure, and `games.py` merges what it keeps (`source: reread` on a
  final entry, `cash_source: reread: ...` on a round; a figure quoted as "cash & <prize>" is
  treated as cash and worth together, `cash_includes_prize`). 108 episodes, 10 agents, ~1.9M
  tokens; 297 of 321 final figures and 33 of 63 round figures accepted. Usable 84.4 to 84.9%;
  wrong 247 to 261, because games that could not be checked now can, and some disagree.
  - **THE WRONG-GAME RE-READ, `reread2`** (2026-10-20, the user approved it): `python3
    math/reread.py export-wrong` writes a task per WRONG game (`wrong_targets` reproduces
    `check.py games`' 299 exactly, less the 7 whose roster has two names on one first-name key).
    Readers write a LEDGER for all three contestants: every main-game win, verbatim quote, and
    the final figure; they never see our numbers. 292 episodes, 29 shards of 10, ~190K tokens a
    shard (~19K an episode; the 3-episode pilot's 56K each was its fixed cost). `load_ledger`
    kept 1,895 of 1,978 wins and 830 of 875 finals; a toss-up's figure may come from its HEADING.
    `games.apply_ledger` takes a contestant's rounds from their ledger ONLY when it is complete
    and ADDS UP to the printed final figure (a toss-up with no figure in the prose takes our
    stake), so it counts as a WEAKER match, never VERIFIED: 137 players, WRONG 299 to 205,
    USABLE 93.5 to 94.9%. It also found rounds the census reader skipped entirely (`type`
    None in the summary) -- how many exist corpus-wide is unmeasured.
    - **`ledger_contradiction` (report)**: a WRONG player whose complete ledger agrees with OUR
      money in EVERY round, while the sum is not the printed final, is the recap contradicting
      itself -- two independent reads against a final line that does not add up. 37 games
      (WRONG 191 to 152). Strict: of 7 players readers called self-contradictory, it labels 3;
      the other 4 have a round where the two reads differ and stay WRONG.
    - **TWO CONTESTANTS ON ONE FIRST-NAME KEY bank apart now** (2026-10-20, the user's go-ahead;
      summary VERSION 9). `V.first_name` stays loose on purpose (one team written either way
      round is one name), so `games.build_game` aliases only the names the READER wrote that
      collide (`A & J`/`J & A`, `Jennifer A`/`Jennifer H`, `M & A boys`/`M & A girls`), keeps it
      only if the game still has three contestants, and maps back at the end; a bare `Jennifer`
      beside both stays ambiguous. 8 games; 7 improve, no other game's totals change; WRONG 152
      to 146. The final line's labels are NOT used to detect it -- its parser cuts them
      (`Jennifer H` as `H`) and a cut label split one team in two. **The validator applies the
      same plan** (`games.alias_plan`, one decision for both), to the reader's names, the
      penalty box's and the standings' alike. It changed NO verdict in 48,973 rounds: G7 keys
      calls by the reader's EXACT name (`by_player.get(str(who))`), not `first_name`, so it
      never pooled them. I had told the user its "exact" on ep111840 was unreliable; that was
      an assumption, and wrong. The pooling was in the summary's money tally only.
    - **THE ADJUDICATION RE-READ, `reread3`** (2026-10-20, the user approved ~2-3M; it cost
      ~2.0M, 11 shards). `reread.py export-adjudicate`: for each WRONG player, every round where
      our figure (A) and the reread2 ledger's (B) disagree; the reader, SHOWN BOTH, says which
      the recap supports, with a verbatim quote -- NOT an independent read. 105 games, 160
      disputes, all 160 kept: A 80, B 47, neither 26, unclear 7. `games.apply_adjudication`
      takes the settled figures when they make the total EQUAL the final line (weaker tier,
      `from_adjudication`); a player whose every dispute went to OUR figure and still misses
      the final line is the recap contradicting itself ("by adjudication"). That label is
      `strict`: readers wrote "$X cash & trip" as cash alone in some answers and as the round
      total in others, and even reading B was cash-only where the ledger left a trip out, so
      only OUR figures are known to follow one convention. WRONG 129 to 42; USABLE 95.4 to 96.3%.
    - **`reread3` is gitignored and `games.py` RAISES without it**; copied 2026-10-20 to the
      desktop and the older Mac.
    - **THE BONUS ROUND IS JUDGED APART FROM REGULAR PLAY** (the user, 2026-10-20). USABLE is
      the main game; `check.py games` prints THE BONUS ROUND, JUDGED ON ITS OWN over every WON
      bonus round: **99.4% of 2,497 have a value** -- 2,321 from the census reader, and from
      the bonus re-read `reread4` (176 games, ~2.3M tokens) 2 printed worths and 159 BACKED OUT
      as the winner's printed NEW GRAND TOTAL minus their printed main-game final. Nearly no
      recap prints a bonus prize's own worth. Known-positive: 144 of the 159 backed-out values
      equal a bonus value recorded that season; the 15 that do not are cars, and repeat
      exactly (a MINI Roadster $34,250 twice, a Mercedes $43,275 twice). A MULTI-DAY total
      ("2-day total") is never backed out. `reread4` is gitignored; `games.py` RAISES without
      it; copied to the desktop and the older Mac.
    - **THE END-OF-GAME MINIMUM, measured** (players who banked nothing, by their printed
      final): $0 S10-S19, $500 S20-S22, $1,000 S23 on; team weeks $2,000 from S23. **SETTLED
      for S20-S22 team weeks (the user, 2026-10-20):** the History Wiki's Season 20 timeline,
      under "January 27 [2003] is Teen Best Friends. During this week:", says "The house
      minimum and consolation prize for two-person teams are increased to $1,000"; but the
      recaps show it varying WEEK BY WEEK after that ($1,000 some weeks, $500 others, every
      team of one week alike; ep40914: "the $1K team minimum wasn't applied"), and the user
      found nothing in S21. So `games.final_floors` accepts BOTH $500 and $1,000 as a team's
      final at the minimum from 2003-01-27 through S22. It is the ONE place the accepted
      final-line minimums live; every check calls it. The PER-ROUND team floor is unchanged
      (a recap's stated "$1K minimum" still wins there). WRONG 42 to 35, USABLE 96.3 to 96.4%.
    - **WHAT THE LAST WRONG GAMES ARE**: mostly recap-side -- S14 charity weeks with a $5,000
      minimum (ep86593, ep48399), a recap that starts mid-game (ep106106), 7 disputes the
      recap itself does not settle, and cash-versus-trip conventions the adjudication mixed.
    - **CONTRADICTED IS NOT USABLE** (the user's call, 2026-10-20). A value BACKED OUT of the
      final line makes the total match by construction, so it absorbs any error elsewhere.
      `reports.games.backout_contradictions` tests each against evidence the final line did
      not produce: a round solved from the final line below what its own calls price after
      the last Bankrupt, and a derived prize worth that differs from every same-season
      printing of that prize. 7 games, set aside as CONTRADICTED; USABLE 95.5 to 95.4%.
      `check.py usable-audit` (registered) runs these and the gap checks by tier: no USABLE
      game shows a solved round that banks nothing, a won toss-up that banks nothing, or a
      money round with no solve. Its known-positive: the first fires 18 times outside USABLE.
      77 derived worths have no same-season printing and stay UNTESTED.
    - **A SOLVED WHEEL ROUND IS NEVER A FRAGMENT** (2026-10-20). `torn_continuation` called any
      wheel round before a Speed-Up a torn first half if it had no KNOWN ANSWER, so 50 solved
      rounds were pooled into the Speed-Up after them (ep37279: John's unsolved Round 4 calls,
      $21,200, added to a $3,000 Speed-Up). It now takes the reader's record of the earlier
      round and refuses when someone solved it. Every verdict that moved improved: 40 G7 n/a
      now close, 2 G1 fails pass; VERIFIED 75.3 to 75.7%, WRONG 146 to 129.
    - **The Triple Toss-Up sweep ($10,000 in all from S39) was ALREADY priced**
      (`TRIPLE_SWEEP_BONUS`); readers who flagged it did not know the rule.
    - **20 games' readers left `type` off every wheel round** (S12, S22), so nothing banked;
      `walk_rounds` now fills it from the task. VERIFIED 74.9 to 75.2%.
    - **Readers' repeated findings, unadjudicated:** most remaining WRONG games are the recap
      contradicting itself (a standings line off by $50-$3,000; a toss-up the final line drops);
      figures printed as "$X cash & trip" that already include the trip; and in ep149277 and
      ep152805 a Triple Toss-Up SWEEP worth $10,000 more than its puzzle stakes -- possibly a
      sweep bonus we never price. Look it up before using it.
  - **`reread2` is gitignored too, and `games.py` RAISES without it.** Copied 2026-10-20 to the
    desktop and the older Mac.
  - **`reread1` IS GITIGNORED LLM OUTPUT AND LIVES ONLY WHERE IT WAS READ** (the older Mac).
    A machine without it would have built a summary that looked current and was missing every
    re-read value, because `reread.load` returned `{}` (found on the newer Mac before any
    build); it now RAISES. On a new machine, copy
    `math/data/local/extraction/reread1/` over (rsync from `mac-old`), then run the validator
    and `games.py`. Checked 2026-10-20 on the newer Mac: the rebuilt `_round_status.ndjson`
    and `games.ndjson` match the older Mac's apart from build timestamps and list order.
  - **"PARTING GIFTS" IS A $0 FINISH BEFORE S20 -- SETTLED 2026-10-19.** The history wiki's
    Season 20 changes (pasted by the user): "Contestants who finish with $0 are now given $500
    cash instead of parting gifts, to alleviate the cost of travel." The corpus agrees exactly:
    final lines say PARTING GIFTS 707 times in S10-S19 and never after; a printed consolation
    figure ($X GOOSEEGG) appears 873 times from S20 and twice before. `parse_standings` reads it
    as $0 (flagged `parting_gifts`); `games.py` takes it only pre-S20, including "Others: (DOUBLE)
    PARTING GIFTS" and a group label ("Ladies: PARTING GIFTS") as $0 for every unnamed member.
    Verified 63.7 to 67.9% of games: 234+ games whose final line could not be read now check.
    The same page: from 2003-01-27 (S20) the house minimum and consolation for two-person teams
    rose to $1,000.
  - ep10072: the true FINAL SCORES line sits in a tiebreaker round the summary does not read as
    the final, so the pre-tiebreak "Ladies: $24K each" line is taken instead.
- **`CASH USABLE`** (2026-10-19, printed beside USABLE): USABLE plus the games where every player's
  CASH is accounted for and only a prize worth is unknown, less those whose solved round mixes in
  an unknown worth. For questions that need no prize worth. 93.7% of 6,355 on 2026-10-19.
- **THE OFFICIAL GAME-LEVEL FIGURE IS `USABLE`** (the user's choice, 2026-10-19), printed by
  `check.py games` with its parts: VERIFIED + VERIFIED with a mid-game value + COMPLETE NOT
  CHECKED + the weaker matches. **96.4% of 6,355** (6,125 games) on 2026-10-20, was 84.8% (5,391)
  that morning: VERIFIED 75.7% + mid-game 6.5% + complete-not-checked 2.9% + weaker 11.2%; CONTRADICTED 0.1% (7); WRONG
  0.6% (35), recap contradicts itself 0.9% (58) + 0.6% (37) by the re-read + 0.4% (28) by adjudication. It
  means every value in the game is accounted for, NOT that every value is checked: only the two
  VERIFIED rows (81.4%) are checked end to end, so always quote usable WITH its parts.
  - **USABLE IS THE USER'S DEFINITION** (confirmed 2026-10-20): every instance of a player
    winning money -- PRIZES INCLUDED, they count as money -- has a value, recorded or backed
    out of a total. No amount needs to be individually checked. A total that disagrees with
    the final line stays out, because the disagreement is the evidence a win was missed.
  - **TOKENS ARE NOT PRIZES** (2026-10-20, the 84.8 to 93.5 jump). Readers write a token KEPT
    to the end of a round as `prizes: state: won`, and the summary counted each as a prize of
    unknown worth: the Wild Card and the MDW (`_TOKEN_ITEM`, 241 entries), and above all a
    LONE ½ CAR tag (`mark_held_halves`, ~600). A car is won only by SOLVING while holding BOTH
    halves; a Bankrupt loses them (fan sources: gameshowforum, the licensed game; no official
    rulebook found). Known-positive: of the 711 players it freed, 687 (96.6%) now match their
    printed final figure exactly. An entry the reader priced is never dropped.
  - **TOSS-UP MONEY IS SAFE FROM BANKRUPT -- measured, 2026-10-20** (no published rule found):
    of 2,410 players who won a toss-up and BANKRUPTed in the very next round, 2,358 (97.8%)
    match their final figure only with the toss-up kept, 6 only with it lost. So a final line
    that drops a toss-up the same recap awarded is the RECAPPER's slip (it carries a
    non-winner's earlier figure forward): `self_contradiction` now judges FINAL SCORES too,
    which it never saw, since the final line is not a round's line (ep37182, ep924 -- whose
    own GRAND TOTAL includes the $3,000 its final line leaves out -- and ep537). Only 3 games
    moved; the rest of the "off by exactly one toss-up stake" players have other causes.
    That label only means the gap EQUALS some stake in the game, so a $1,000 gap from any
    cause qualifies: it is a hint, not a diagnosis.
  - The weaker row is split by what the FINAL line supplied: a sub-floor solve lifted to the
    house minimum (138 + 3 games), a rule-priced round overridden by the standings (55 + 2), a
    value backed out of the LAST standings line (33 + 1), an S10-S12 bonus settled at $500 or
    $1,000 (8). An overridden round's calls still sum to `cash_from_calls`, so a CALL-level money
    question should leave those rounds out.
  - The estimate given 2026-10-15 for how far it can go: ~79-80% with free work, ~81-82% with a
    targeted LLM re-read of unpriced rounds and unmatched names, ~88% a hard ceiling (11% of
    games have a prize worth the recap never printed). Cash-only questions could reach the low
    90s once a cash-only check exists (not built). Judgement calls, not measurements.
- **THE HEADLINE FOR GAME TOTALS IS THE GAME-LEVEL VERDICT in section 3, not "picks the winner"**
  (the user, 2026-10-15: the verified rate is "much more relevant than the 76% number"). Over
  all 6,355 broadcast games, is EVERY player's total confirmed by the recap's final standings?
  51.8% before the roster; after the 2026-10-15 fixes **59.8% VERIFIED**, 2.2% matching only
  once a house-minimum lift or an S10-S12 bonus value the standings CHOSE is applied (weaker,
  counted apart), 7.4% COMPLETE with no final standings to check against (the user's rule: a
  game whose every value is priced counts), **8.3% WRONG** somewhere, the rest unverifiable
  (prize worth unknown 12.8%, an unpriced round 6.9%).
  - The fixes that moved it, each a value the readers had recorded but the summary dropped or
    left unpriced: a PAID category bonus with no amount (era value, `category_bonus_value`),
    a won Puzzler with no amount, and a sub-floor solve the standings show was lifted.
  - **A paid bonus with no value must never bank $0 silently**: `unpriced_bonuses` marks the
    player's total incomplete unless the standings settle it.
  - **Values are BACKED OUT of the recap's per-round standings** (`fill_from_round_standings`):
    across a round only its solver's figure moves, so the change is what they banked. That
    prices a round whose calls cannot be (219 rounds, `cash_source: round standings`) and a
    prize worth the line folds in (`worth_source: round standings`), and only when the other
    two figures did not move. A value from a MID-GAME line is still checked by the final line
    ("VERIFIED, with a value backed out of a MID-GAME standings line", 2.7%); one from the
    final line itself is `from_final` and counted with the weaker matches.
  - **Final-standings names are assigned BY ELIMINATION** (`assign_contestants`): two of three
    placed, the third label is the remaining contestant.
  - **A prize's worth comes from the reader's ROUND FIGURE** when it is above the round's cash
    (`worth_source: stated round figure`, 212 rounds), and a category bonus a NON-SOLVER
    answered is banked to them (`cash_source: bonus`).
  - **TEAM WEEKS: everything a reader wrote as `player: <partner>, team: <team>` is the
    team's** (`_as_teams`: calls, Puzzler, bonus attempts, totals, prizes). Before, a solve or
    Puzzler written under the partner banked the team $0.
  - **A ROUND WITH NO LINE OF ITS OWN IS BRIDGED** (2026-10-19, `fill_from_round_standings`): the
    stretch runs from the line before to the first line after, across other rounds whose money
    is settled, subtracting their modelled money; every OTHER player's printed change must equal
    what we modelled, and the solver may bank nothing else in the stretch but toss-ups. Wrong
    games 314 to 246, no total that matched broke. An override never applies to a player whose
    total is incomplete: the gap is the missing round (ep407). Do NOT suppress an override where
    the printed solve figure equals the calls -- tried, broke 19 totals; the solve figure can
    leave out what the line includes.
  - **TWO PRINTED FACTS BEAT THE CALLS** (2026-10-19, `fill_from_round_standings`): when the
    reader's transcribed solve figure differs from the call-priced cash and the standings line's
    change for the round equals that figure, the round banks the line's amount
    (`cash_source: round standings (corroborates the printed solve figure)`, calls' figure kept in
    `cash_from_calls`). Not when the round has a prize. 43 rounds: 40 totals fixed, 0 broken.
  - **`RECAP CONTRADICTS ITSELF`** is its own verdict (54 games, 2026-10-19): two printed facts
    disagree, so it is not our error. Two shapes: (1) the line before agrees with us, the round
    is the player's ONLY money since that line (toss-ups aside), our money for it equals the
    recap's printed figure (transcribed or matched), and the line after does not; (2) the recap
    awards a toss-up, the player's next figure ignores it, and the other two figures moved as
    ours did (the recapper dropped a $3K Toss-Up from FINAL SCORES ~20 times, S19-S36). The
    only-money condition matters: without it, an error in an EARLIER round with no line after
    it was blamed on the recap (30 players, e.g. ep15993 Luke).
  - **PRINTED STANDINGS MAY OVERRIDE RULE-PRICED ROUND MONEY** (the user's call, 2026-10-15),
    via `apply_overrides`, and only when: the solver has a hit the recap gave no figure for;
    the other two figures did not move across the round; and the player's total DISAGREES
    with the final standings (or the game has none). Applied unconditionally, 26 of 91 broke
    a total that already matched; gated, 73 of 73 applied overrides fix one and none break
    one. The calls' figure stays in `cash_from_calls`. These count as the weaker match.
  - State (2026-10-15): VERIFIED 62.6% + 2.8% with a mid-game derived value, COMPLETE
    unchecked 7.5%, weaker 3.7%, recap self-contradiction 0.9%, **WRONG 5.3%** (338). "Picks the
  winner" counts a game right whenever the top total is the right person, even with the other
  two wrong, so it flatters.
- **EVERY GAME HAS A ROSTER OF EXACTLY THREE** (`players`; three TEAMS on a team week), built by
  `_Roster`: every name the reader wrote, spelling variants merged, a partner named beside a team
  folded into the team, and the recap's final standings as the tiebreak. `roster_status` says
  which step settled it. 6,351 of 6,355 broadcast games come out at three; before, nothing
  required it and 53 team weeks split a team's money across a partner's name.
  **NO MONEY EVER BANKS TO A FOURTH NAME** (the user, 2026-10-19: it "should just never
  happen"): a Puzzler the reader marks `was_solver` goes to the round's solver; any other money
  under a name the roster cannot place goes to `unassigned_money`, and the game reads as a roster
  that does not line up, never as WRONG. `test_games.py` asserts no total sits outside the three.
  **A TEAM WEEK'S TOSS-UPS PRICE BY THE TEAM** (`multi_tossup_money`, 2026-10-19): readers write
  one team's Triple Toss-Up puzzles under different partners, and keying by the partner made the
  banked dict keep only the last (13 rounds, S40-S43, each lost $2,000) and hid two sweeps'
  $4,000 bonus. Stakes per roster member are now SUMMED, never assigned key by key.
- **The final standings are completed where the recap allows** (`complete_standings`, each entry
  labelled `source`): `others` for `Others: $1K each`, `gt` for the one entry the parser could
  not read, as the printed `GT:` minus the other two. 737 games had a short line; 72 still do.
- **THE CHECK THAT MATTERS FOR ANY GAME-LEVEL QUESTION IS SECTION 4: do our totals pick the
  player who actually played the bonus round?** Before 2026-10-15 they did in 46.5% of 6,355
  games and **0% of S40-S44**, because the Triple Toss-Up was never priced. Every money report
  counted wheel and Speed-Up rounds only, so the missing round sat outside every denominator
  for two weeks after its rule was settled. Now **73.4%** (LLM numbers only) and **79.0%** with
  derived worths; S40-S44 88.8%. Section 6 lists every KIND of round's priced rate by era, so
  a missing kind reads as a row of zeros.
- **Labels added 2026-10-15 (VERSION 5):**
  - `banked[p]["cash_source"]`: `calls`, `stake` (a toss-up), or `stated` (the reader's
    transcribed solve figure, used when the calls cannot be priced; 1,286 rounds).
  - Totals are complete PER PLAYER (`totals[p]["complete"]`, `missing_rounds`): an unpriced
    round only leaves its solver incomplete, since nobody else banks in it.
  - `totals[p]["prizes_derived"]` / `total_derived`: an unknown prize worth backed out of the
    recap's final standings (`derive_prize_worths`), the ONE value in the summary a pattern
    read. `total` is never overwritten. Its known-positive: where worths are known, the
    figure is cash + worth for 90.4% of 4,253 players.
  - `rounds[i]["puzzles"]`: a Triple Toss-Up's or Fortune Frenzy's per-puzzle buzzes, which
    the summary used to drop.
- **S18's two toss-ups are $1,000 each and tiebreakers $0 (2003, 2006) / $1,000 (2016)**, from
  the history wiki's Toss-Ups page, which the user pasted (the fetcher gets a 402). **When a
  published rule is on that wiki, ask the user to paste the page.**
- **A won Puzzler with no amount recorded banks its era value** (`puzzler_value`: $2,000 S15,
  $3,000 S16-S17), and a stated solve figure gets the recorded bonus added on top, because a
  printed solve figure leaves the bonus out in 693 of 770 rounds that have both.

## Using the extracted data — FILTER THE KNOWN-BAD ROUNDS, every time
- **Never read `calls.csv` (or a future `events.csv`) raw. Use `math/load.py`:**
  `from load import load_calls; df = load_calls(path)` — it drops the known-bad rounds by
  default. `include_rejected=True` when you are deliberately inspecting them.
- **Why this is a rule and not a nicety:** the bad rows ARE in the file. `build_calls.py`
  labels them and its own header says not to use them, but it writes them anyway, so the
  only thing between a known-wrong round and a published number used to be a comment in a
  file nobody writing a notebook opens.
- **TWO INDEPENDENT VERDICTS, and conflating them is how a wrong number gets called
  verified:**
  - `verification` — the LETTERS and the turn order. `verified_exact` means the board
    reproduces from the calls and the ordering is exact. **It says NOTHING about money.**
    Reject `contradicted` and `abandoned`.
  - `money_status` — the MONEY, separately. `exact` reconciles against the recap's own
    total; `unreconciled` was checked and does not add up; `not_checked` could not be
    examined (**about half of all rounds** — many recaps print no comparable total);
    `known_wrong` carries a letter multiplier the money path does not apply (the `DL`/`TL`
    Words-With-Friends weeks). Reject `known_wrong`.
  - `not_checked` is NOT rejected: unverified is not the same as wrong, and dropping it
    would discard about half the corpus for no reason. But **a figure that depends on the
    money being right must pass `money="exact"`**, not merely a good `verification`.
- **State which filter you applied when you report a number.** "4.2 misses per round
  (money=exact, n=658 calls)" is a claim; the same number with no filter named is not.
- `python3 math/load.py <csv>` prints what a load keeps and drops, so the filter is never
  invisible.

## NINE EPISODES IN THE CORPUS ARE FICTION, AND THEY PASS EVERY GATE
(2026-10-03, found by census1 shard c15 reading ep51825 and confirmed by a corpus sweep)

**`andynwof.wordpress.com` hosts TEST RECAPS — invented episodes the site's contributors
wrote to try out a new editor — and they sit in `structure.ndjson` alongside real ones.**
ep51825 opens *"Skipps Largo w/ another test recap on the Blocks Editor"*, the recapper
appears as a contestant, and it closes *"Even though this isn't real"*.

**THE DANGEROUS PART IS THAT THEY ARE INTERNALLY CONSISTENT.** ep51825's `GT` and
`BANKRUPT TRASH` lines both close to the dollar, so **every money gate passes on it** while
it carries zero information about the show. A record that fails is harmless; a fabricated
record that reconciles is not.

| | |
|---|---|
| episodes self-declaring as a test recap | **9** |
| rounds of fabricated gameplay they carry | **75** |
| episodes with BOTH `air_date` and `season` null | **20** — the 9 are a subset |

The nine: **38590, 47669, 49956, 51213, 51341, 51825, 54634, 58159, 108654.** Every one has
`air_date` and `season` null, which is also why **no era-split money rule can be applied to
them at all** — and nearly every money rule in this corpus is era-split.

- **THE OTHER 11 BOTH-NULL EPISODES ARE UNEXAMINED.** They may be real episodes with missing
  metadata or more fiction that does not announce itself. `air_date`/`season` both null is the
  SUSPECT POOL, not the verdict.
- **A `test recap` text match is NOT the test — it has a 25% false-positive rate.** Three real
  episodes matched: ep72185 (S38) and ep48620 (S37) merely *reference* someone's test recap,
  and ep101766 (S39) says a contestant's wrong answer *"isn't even real"*. All three carry a
  real air date and season, which is what separates them.
- **Exclusion is the user's call and is NOT yet wired.** The project's own convention is to
  LABEL and let `load.py` drop by default (§ "Using the extracted data"), which is what
  `verification`, `money_status` and `round_source` all do. Until that exists, any aggregate
  over the corpus silently includes 75 invented rounds.
- The lesson generalises past this corpus: **a source can contain records that are about the
  source rather than about the world**, and internal-consistency checks cannot see them
  because they are consistent on purpose.

## OUR ANSWERS NOW HAVE AN EXTERNAL CHECK — 98.11%, AND A DISAGREEMENT DOES NOT INDICT US
(2026-10-03, `python3 math/check.py answer-vs-compendium`)

`answer-vs-board` compares an answer against the board the SAME recap printed. That is
internal consistency: it catches an answer that cannot have produced the board, and it can
never catch a recap that printed a wrong puzzle consistently. **The Compendium is a second,
independent transcription of the same puzzles, so it is the first external check the answers
have ever had.**

Pairing is positional — the Nth wheel-or-speed-up round against the Compendium's `R<N>` on
the same air date, only where the counts match (5,403 of 6,394 episodes align). **The
alignment is self-confirming: 98% of pairs agree character-for-character once punctuation is
set aside, which a wrong alignment could not produce.**

| over 21,460 round pairs | |
|---|---|
| identical, character for character | 20,523 (95.63%) |
| identical once punctuation is set aside | 518 (2.41%) |
| **differ in actual WORDS** | **405 (1.89%)** |

- **THE 405 ARE A WORKLIST, NOT AN ERROR RATE — and reading ten of them is why.** At least
  two are **Compendium typos** (`FIDDLESTCKS` for FIDDLESTICKS, `CHCOLATES` for CHOCOLATES)
  and several are dropped articles on their side (`WIN BEST PICTURE AT OSCARS` for
  `... AT THE OSCARS`). Others are genuine content splits where neither source is obviously
  right (`CASTLES AND CATHEDRALS` vs `PALACES AND CATHEDRALS`, `TINY UMBRELLA` vs `PINK
  UMBRELLA`, `OCTOBERFEST` vs `OKTOBERFEST`).
- **OUR SIDE CARRIES A GUARANTEE THEIRS DOES NOT:** an answer is only accepted if the letters
  called, applied to it, reproduce the board the recap printed. So where the two differ, ours
  is the one with a structural reason to be right. That is an argument about PROVENANCE, not
  a proof about any individual puzzle.
- **Ten hand-read cases PRICE this and do not SETTLE it.** The split between "their typo",
  "our transcription" and "genuinely contested" over all 405 is unmeasured.
- **Punctuation is transcription style, not puzzle content.** Comparing with it in makes one
  puzzle look like two: `&` vs the word `AND`, a colon in `SPIDER-MAN: BRAND NEW DAY`, an
  en-dash where the other has a hyphen, a trailing `!`. 518 pairs (2.41%) are exactly this.
  A comparison of puzzle TEXT must strip to letters and digits first.

## THE BONUS PICKS ARE ACCURATE AND INCOMPLETE, AND THE GAP IS EXACTLY THE WRONG GUESSES
(2026-10-03, `python3 math/check.py bonus-picks`)

`bonus_picks_andynwof.csv` holds 5,788 rows and its own `method` column says
`board_invariant` for 5,720 of them — **the picks were SOLVED from the printed board.** Two
consequences, and the second is the one that matters for analysis.

- **CHECKING THEM AGAINST THE BOARD IS CIRCULAR.** It restates the derivation. The same trap
  as asking whether an ANSWER agrees with the board that accepted it, which `data-quality`
  now refuses to print a number for.
- **THE BOARD IS STRUCTURALLY BLIND TO A DUD PICK.** A letter that does not occur in the
  answer reveals nothing, so the board method cannot recover it. The independent check is
  the LLM pass, which reads the PROSE: measured over 567 rounds where both exist, the two
  agree on **every letter the board can see with no contradiction anywhere**, and the prose
  additionally recovers a dud pick in **30 of 567 rounds (5.3%)**.

**So do not describe the picks as "95% accurate" — they are accurate and INCOMPLETE, and the
missing letters are precisely the wrong guesses.** For any figure about guessing behaviour in
the bonus round, the deterministic file alone understates misses; it is sound for what was
CALLED and unsound for what was MISSED. (The 5.3% is over the LLM-extracted subset, which was
selected for money-rule coverage rather than at random, so it is not a corpus estimate.)

## THE TOSS-UP BUZZER IS 97.5% RIGHT, AND ITS ERRORS NAME A LOSER AS THE WINNER
(2026-10-03, `python3 math/check.py tossup-cross`)

`tossups_coverage.json` said there was **no independent oracle** for a toss-up buzz — the
penalty box records zero DQs under a toss-up label — which left 12,077 rounds, 81% of all
toss-ups, as the largest wholly unchecked block in the corpus. **There is one after all, and
it is the same trick that worked for the bonus picks:** the deterministic extractor
intersects a segment's capitalised tokens with the episode ROSTER, while the LLM reads who
the sentence says solved it. Different methods, same page.

Measured over the 1,426 rounds both have read: **97.5% agree on every correct buzzer**, 1.4%
are the documented `group_boards` collapse (a Triple Toss-Up whose puzzles share a letter
count, so one is LOST rather than misattributed), and **1.1% genuinely name a different
person.**

**THE 1.1% IS NOT NOISE — IT IS A SYSTEMATIC FAILURE MODE, AND IT POINTS THE WORST WAY.** The
roster rule assumes the one roster name in the segment IS the actor, and often it is not:

- *"Cynthia spots a PEACEFUL SWAN… wrong adjective. A GRACEFUL SWAN triples up Rufus's
  dough"* — the named player **lost** the buzz;
- *"C&F take too long on the last word, so Laura steals it for her team"* — the named team
  **failed**;
- *"Joanna ties Robin for second w/ SCULPTURE GARDEN"* — Robin is who the solver **tied with**.

All three were read by hand and **in all three the prose is right.** So the error is biased
toward recording a LOSER as the WINNER, which inverts the statistic a buzz is collected for.
Three cases price the problem; they do not settle the rate.

**CONSEQUENCE FOR USE: a per-player toss-up win count from `tossups_andynwof.csv` alone
carries that bias.** Prefer the LLM's buzzer where both exist, and treat a toss-up round whose
segment names more than one roster member as suspect. Note also that a two-word first name
(`Anna Lisa`, `Beth Anne` against a roster holding `Lisa`, `Anne`) is NOT a conflict, and a
comparison that keys on the first token alone manufactures about 1% of false ones.

## MISSES ARE IMPORTANT, NOT DOMINANT — the video is about the SHOW, not one field

**Corrected by the user 2026-10-02, in these words: "I want to be clear that misses are not
significantly more important than other aspects of the show or anything, but they are indeed
important."**

Earlier notes and run briefs said "with MISSES the priority", and that framing had started to
steer real decisions — it was the stated reason for recommending that a miss gate be wired
before anything else, and for reporting miss recall as *the* trust number while money,
toss-ups, bonus rounds and board state got a line each. Misses are one important field among
several.

- **Weight the work by what is WEAKEST, not by what was once called the priority.** Toss-ups
  and bonus rounds are 43% of all rounds and were skipped entirely until recently; pre-S34
  seasons are sampled at ~6%; several gates have examined almost nothing. Those compete with
  the miss gate on merit.
- **A trust summary names more than one number.** "Misses are 99.4% recalled" is not a
  statement about the corpus; it is a statement about one field over the 30% of rounds where
  an independent check exists.
- **A run brief should not rank the fields for the extractor** beyond what the extraction
  genuinely needs — "record every miss, never drop one" is a fidelity instruction and is
  fine; "misses matter more than hits for this analysis" is an editorial claim the agent
  invented and should not be repeating to shards.
- This does NOT demote the miss gate. The ~70% of rounds with no independent miss check is
  still a real hole; it is one hole among several rather than the hole.
- **CORRECTION 2026-10-03: THAT ~70% WAS NEVER A SOURCE LIMIT. IT WAS A PARSER GAP, AND IT
  IS NOW CLOSED.** `parse_penalty_box` read an HTML TABLE; most episodes print the same
  ledger INLINE per round (`DUDS: N (Steve), I (Tammy)`). Measured over all 6,394 episodes:
  1,982 (31.0%) had a parsed table, **4,357 (68.1%) printed a real inline ledger that
  nothing read**, and only 55 (0.9%) print no miss ledger at all.
  `recap_parse.parse_inline_penalty_box` now reads it, and the oracle covers **99% of
  episodes**. On one trial run G3 went from 44 to 158 rounds examined and G4 from 116 to
  445, both holding a **99% pass rate** — which is the evidence the parser is right, since
  a wrong dud FAILS a correct extraction rather than passing quietly.
  - **The lesson is about where to look, not about misses.** A coverage figure quoted for
    weeks as a property of the SOURCE was a property of one function. The number was real;
    its CAUSE was never opened. **Before recording any coverage ceiling as a source limit,
    open the parser.**

## THE READER DECIDES WHAT EXISTS; THE REGEX MAY ONLY ADMIT DOUBT

Settled 2026-10-01, after the splitter was found to have silently absorbed **262 real
rounds** — 214 of them bonus rounds.

- **`recap_parse.split_rounds` cuts a recap at header lines, and a body runs to the next
  header it RECOGNISES.** So an unrecognised header never produced a short round; it
  silently extended the round ABOVE it. The lost round reached no task file, so no gate
  could fire on it and no reader was ever shown it.
- **A regex may DECLARE DOUBT, never decide.** `split_rounds` now attaches
  `suspect_headers` to every round: the header-shaped lines inside its body that the
  splitter could not parse. That flag is passed to the extractor and read by
  `check.py round-headers`. Absorption is now self-declaring instead of silent.
- **THE ASYMMETRY THAT DECIDES EVERY TRADE-OFF HERE: an over-split is VISIBLE to whoever
  reads the round, an absorbed round is INVISIBLE because it never reaches one.** So the
  splitter errs GENEROUS and the reader prunes. A mid-change attempt to suppress one false
  split by requiring sponsor words to look like names deleted FIVE real rounds — real
  sponsors carry lowercase words (`Ticket to Paradise`, `Chock full o'Nuts`, `myQ`) — and
  was reverted. Trading five real rounds for one spurious one is backwards.
- **A round the extractor found and the splitter did not is KEPT, never discarded.**
  `walk_rounds` matches on a normalised label (case, whitespace, curly quotes, a trailing
  `#6`, a parenthetical) and otherwise returns a RECOVERED round built from the extractor's
  own output. It still files a failure row, because a round only the extractor can see is a
  splitter defect, but the calls survive. The old behaviour deleted them.
- **`round_source` is a THIRD verdict, orthogonal to `verification` and `money_status`.**
  `structure` = the splitter produced the round, so its answer and boards are independent of
  the extractor. `recovered` = only the extractor saw it, so every gate it passes is
  self-consistent rather than independently checked — treat it like `money_status: derived`,
  admissible for coverage, not evidence alone. **A figure going on screen restricts to
  `structure`.** Not rejected by default; `load.py` reports it.
- **`export_for_extraction.py --whole-episode` gives the extractor the WHOLE recap** and
  demotes the splitter's enumeration to a hint it is told to correct. Measured cost: **+11.2%
  input text**, not a doubling, because the duplicated per-round `prose` is dropped. Off by
  default; a NEW run directory, since `snapshot_run.py` refuses a run whose task hashes drift.
- **A SAFETY NET MUST NOT SHARE VOCABULARY WITH THE THING IT PROTECTS** (2026-10-02). The
  `suspect_headers` detector was built from the same keyword patterns as the splitter, so it
  inherited the same blind spots and failed in exactly the same places. `$1K Toss- Up` — a
  hyphen followed by a space — was invisible to BOTH, so a whole round vanished in silence,
  and in one episode it was the FIRST round and got absorbed into the contestant bios.
  - **The fix is a second test keyed on a DIFFERENT axis**, not a wider version of the same
    one: the detector now also matches `<anything>: <A CATEGORY WE KNOW>`, i.e. the far side
    of the colon. It catches the hyphen case while knowing nothing about hyphens, and it
    immediately found two more real round classes (`$3K T-U`, `$10K Round`).
  - The category list is harvested from what the splitter has successfully parsed, so it is
    calibrated by the data rather than typed from memory — but the property that matters is
    that it shares no vocabulary with `_ROUND_RE`.
  - **The tell, generally: if the net and the thing it guards would fail on the same input,
    it is not a net.** Ask what axis the net is measuring and whether it is the same axis.
  - A corollary already applied: a class that occurs ONCE stays flagged rather than
    patterned. The net catching it IS the win; a pattern per occurrence is the treadmill.
- **MEASURED VERDICT ON `--whole-episode`, 66 episodes, 2026-10-01.** All 66 had already been
  extracted in sliced mode, so every difference is the mode and not the sample. Two arms:
  **46 hard** (the splitter had absorbed a round there, or flags a suspect line) and **20
  control** (random from the same baseline).
  - **Control arm: rounds, calls and misses all IDENTICAL** (164 / 781 / 92 both ways). The
    only movement is money — **3 more rounds reconcile `exact`**, because the penalty box,
    `BANKRUPT TRASH` and the standings lines sit OUTSIDE the round bodies, so a reader given
    one slice cannot use them as oracles. Three rounds of 164 is the honest size of that.
  - **Hard arm: 5 rounds found that the sliced run missed**, misses identical (256 both ways).
    All five were sponsor- or stake-prefixed headings — `T-Mobile $1K Tossup`,
    `AT LONG LAST, MILLION DOLLAR BONUS ROUND #1`, `$1,700 Speed-Up`.
  - **So the mode's value is DIAGNOSTIC, and it has already been spent.** Every one of those
    five classes is now fixed in the splitter, so a fresh sliced export finds them too. What
    the mode bought was discovering the gaps — including two the doubt detector could not see
    — not a standing +11% on every run. **Do not pay 11% per episode on a full run expecting
    round discovery; pay it on a sample when you suspect a new gap.**
  - A residual artifact worth knowing: two readers can label ONE round differently
    (`$1,700 Speed-Up` vs `Speed-Up`), and that reads as a simultaneous find and drop. The
    normaliser strips the decorations the splitter accepts, but NOT a leading stake, because a
    leading stake distinguishes `$1K Toss-Up` from `$2K Toss-Up` and stripping it would
    collide two genuinely different rounds.
- **Fix header SHAPES, not sponsor NAMES.** The 262 came back from four general relaxations —
  trailing `#N`, a trailing ` Round`, a trailing parenthetical, and `$`/`,` as sponsor-word
  characters so the stake may FOLLOW the sponsor. Every per-sponsor pattern added before that
  covered only the headings already seen, which is why the loss kept recurring.

## WHERE THE RUN STANDS, AND WHY IT IS A SAMPLE AND NOT A CENSUS
(2026-10-04. Written because this state existed only in one long conversation, which is
exactly the thing that does not survive. If a fresh session can reproduce today from
CLAUDE.md plus `check.py` plus the data, context loss costs nothing; this section is part
of making that true.)

### What has been read
**`census1`, 279 episodes of 6,377** (corrected 2026-10-04 from "320": shards 1–32 cover
shuffle positions 0–319, and 41 of those never finished — all of them in within-shard
slots 6–9 of shards 17–32, the same recap length as the ones that did, so the gap is
position-driven and the 279 remain a random sample). Whole-episode mode, shards of ~10.

**The sample plan exists and spends nothing:** `export_for_extraction.py --plan-sample
<run> --sample 1000 --double 400` treats the shuffle's first 1,000 positions as the sample
and writes `sample1000_armA_N.txt` (720 unread, 73 shards) and `sample1000_armB_N.txt`
(397, 40 shards) into `census1/tasks/`. Arm B is repaired against what arm A ACTUALLY read
together, `resume_*` groups included — the bare grid repeated 4 pairs. 3 of the 279 read
are test recaps, so the sample holds 996 real episodes.

**ARM A RAN 2026-10-04: 999 of 1,000 now read** (the 1 unread is a non-broadcast test recap, skipped by design; shard `a02` was re-run after the classifier first denied it) (710 new, shards `a01`–`a73`, results
`a<NN>_task_<EP>.json`). Cost: harness `subagent_tokens` of
241K–339K per shard, **~30K per episode** (not the 44K planning figure), ~21M in all.
Gates over the 710 new episodes match the earlier 279 (G1 99.1% of 2,964 rounds, G4 97.9%
of 3,717 calls, G7 89.5% of 2,542 rounds with a stated figure). Arm B (397 episodes,
`sample1000_armB_*`) has NOT run.
- **Readers recovered 7+ rounds the splitter swallowed**, three of them `Dot Com Puzzle of
  the Night` (S17) folded into the Jackpot Round — a splitter class to add.
- **Repeated reader findings to adjudicate** (claims files hold the detail): an S29 prize
  wedge closing at $0/letter (5 shards); a bare `$10K` paying flat at S24–S25 (3); a Free Play
  vowel charged $250 (2); the splitter's `holds_both_phases` missing on ~15 wheel-then-speed-up
  rounds; and hint `known_answer`s that are a contestant's WRONG guess (3, toss-up and wheel).
- 10 hit calls in 3 gridless-crossword rounds carry `count: 0` for unknown (a21 ×2, a54);
  the brief now says `null`.
- **Fixed after the run (2026-10-04):** `Dot Com Puzzle of the Night` now splits; the two-phase
  hint misses 13 reader-marked rounds of 4,111, was 32 (`check.py phase-flag`); a caps run after
  a miss verb is no longer an answer candidate (a guess introduced by `said` still gets through
  — `said` also introduces right answers). Prize-wedge S29 boundary KEPT on measurement
  (`check.py prize-boundary`: 11 vs 2) though the published date is S30; bare `$10K` is flat
  through S26; Free Play vowel stays free.
- **NEWEST-FIRST BLOCK, started 2026-10-06 (the user's call; NOT random — figures about the
  whole show still come from the 1,000-episode sample).** `export_for_extraction.py
  --plan-recent <run>` writes every unread episode, newest air date first, as
  `tasks/recent_armA_<K>.txt` (10 each) and RE-PLANS from what is read, so always run it
  just before dispatching. Batch 1 = shards `n101`–`n130`, 300 episodes, S42–S44 (back to
  2024-10-10), ~290K tokens per shard; gates G1 99.8% of 1,165 rounds, G4 99.3% of 1,496
  calls, G7 90.4% of 1,073 rounds with a figure. **Batch 2 (2026-10-07) = `n201`–`n220`, 200 episodes back to 2023-04-19 (S40-S41); G1 99.6% of 784 rounds, G4 99.1% of 964 calls. 1,499 episodes read in all; 4,865 unread.** Batch 3 (2026-10-07) = `n301`-`n320` via `--dispatch`, 200 episodes back to 2022-02-15 (S39-S40); G1 99.9% of 756 rounds, G4 99.3% of 986 calls. **1,699 read in all.** Batch 4 (2026-10-07) = `n401`-`n420`, 200 episodes back to 2020-12-08 (S38-S39). **1,899 read in all.** Batch 5 = `n501`-`n520`, 200 episodes back to 2019-05-22 (S37-S38). **2,099 read in all.** Batch 6 = `n601`-`n620`, 200 episodes back to 2018-03-07 (S35-S36). **2,299 read in all.** Batch 7 = `n701`-`n720`, 200 episodes back to 2016-12-30 (S34-S35), the first read under the 2026-10-07 money rules; G1 99.5% of 844 rounds examined, G4 98.6% of 951 calls, G7 94.2% of 771 rounds with a figure. **2,499 read in all.** Batch 8 = `n801`-`n820`, 200 episodes back to 2015-11-11 (S33-S34); G1 99.5% of 869 rounds examined, G4 96.1% of 904 calls (team-week labels like `guys`/`men` in the ledger), G7 92.4% of 779 rounds with a figure. **2,699 read in all.** Batch 9 = `n901`-`n920`, 200 episodes back to 2014-06-10 (S31-S33); G1 99.7% of 860 rounds examined, G4 98.5% of 849 calls, G7 94.0% of 755 rounds with a figure. **2,899 read in all.** Batch 10 = `n1001`-`n1020`, 200 episodes back to 2013-04-19 (S30-S31); G1 99.1% of 846 rounds examined, G4 97.6% of 871 calls, G7 94.4% of 751 rounds with a figure, G8 85.9% of 177. **3,099 read in all.** Batch 11 = `n1101`-`n1120`, 200 episodes back to 2012-02-20 (S29-S30); G1 99.1% of 858 rounds examined, G4 98.1% of 774 calls, G7 93.1% of 651 rounds with a figure, G8 98.8% of 167. **3,299 read in all.** Batch 12 = `n1201`-`n1220`, 200 episodes back to 2010-12-02 (S28-S29); G1 98.9% of 831 rounds examined, G4 97.0% of 761 calls, G7 92.6% of 653 rounds with a figure, G8 94.0% of 150. **3,499 read in all; complete from 2026-09-21 back to 2010-12-02.** Batch 13 = `n1301`-`n1320`, 200 episodes back to 2009-10-16 (S27-S28); G1 99.3% of 859 rounds examined, G4 97.7% of 783 calls, G6 100% of 6,847, G7 95.4% of 657 rounds with a figure, G8 98.1% of 154. **3,699 read in all; complete back to 2009-10-16.** Batch 14 = `n1401`-`n1420`, 200 episodes back to 2008-04-17 (S25-S27, mostly thin S26 retro recaps); G1 99.6% of 842 rounds examined, G4 96.9% of 894 calls (most fails are team labels the ledger writes as colours or joined first names), G6 99.8% of 6,861, G7 97.3% of 515 rounds with a figure (only 31% of rounds have one), G8 98.3% of 115. **3,899 read in all; complete back to 2008-04-17.** Batch 15 = `n1501`-`n1520`, 200 episodes back to 2007-01-19 (S24-S25); G1 99.7% of 870 rounds examined, G4 99.2% of 968 calls, G6 99.9% of 6,853, G7 97.0% of 792 rounds with a figure, G8 92.5% of 199. **4,099 read in all; complete back to 2007-01-19.** Batch 16 = `n1601`-`n1620`, 200 episodes back to 2005-11-14 (S23-S24), the first under the worked-out-values brief; `round-coverage` over its 872 money rounds: money value for every call 95.9% (85.3% confirmed + 3.3% worked out + 7.2% complete-but-unconfirmed), 1.7% do not add up, 2.4% incomplete; board confirms letters on 96.7%. Readers worked out 123 prize worths but no skipped-play money (only 8 gap markers in these fuller recaps). **4,299 read in all; complete back to 2005-11-14.** Batch 17 = `n1701`-`n1720`, 200 episodes back to 2004-09-06 (S22-S23); `round-coverage` over its 865 money rounds: money value for every call 96.3% (88.0% confirmed + 1.8% worked out + 6.5% complete-but-unconfirmed), 1.8% do not add up, 1.8% incomplete; board confirms letters on 96.1%. Two worked-out Mystery Wedge car worths were later confirmed exactly by worths printed in other episodes. **4,499 read in all; complete back to 2004-09-06.** Batch 18 = `n1801`-`n1820`, 200 episodes from 2003-04-02 to 2004-06-04 (S20-S21); `round-coverage` over its 904 money rounds: money value for every call 96.2% (80.5% confirmed + 3.8% worked out + 11.9% complete-but-unconfirmed), 1.2% do not add up, 2.5% incomplete; board confirms letters on 93.4%, lower because 46 money rounds print no board at all. Worked-out car worths matched same-week printed worths again (Ford Ranger, KIA Spectra). **4,699 read in all; complete back to 2003-04-02.** Batch 19 = `n1901`-`n1920`, 200 episodes from 2002-01-11 to 2003-03-31 (S19-S20); `round-coverage` over its 902 money rounds: money value for every call 96.7% (83.1% confirmed + 3.1% worked out + 10.4% complete-but-unconfirmed), 1.1% do not add up, 2.2% incomplete; board confirms letters on 93.1%. **4,899 read in all; complete back to 2002-01-11.** Batch 20 = `n2001`-`n2020`, 200 episodes from 2000-10-20 to 2002-01-10 (S18-S19); `round-coverage` over its 921 money rounds: money value for every call 95.4% (76.4% confirmed + 3.9% worked out + 15.1% complete-but-unconfirmed), 1.3% do not add up, 3.3% incomplete; board confirms letters on 91.4%. Readers repeatedly report the recapper folding a pre-S30 gift tag's $1,000 into "$X cash & GC" figures, and two S19 tags carried above $1,000 in the standings (Blockbuster $4,000, Meade $3,500). **5,099 read in all; complete back to 2000-10-20.** Batch 21 = `n2101`-`n2120`, 200 episodes from 1999-05-21 to 2000-10-19 (S16-S18, almost all S17, no toss-ups); `round-coverage` over its 906 money rounds: money value for every call 95.5% (81.8% confirmed + 3.1% worked out + 10.6% complete-but-unconfirmed), 1.3% do not add up, 3.2% incomplete; board confirms letters on 92.7%. Readers recovered 7 `Dot Com Puzzle of the Night` rounds, because EVERY task file in census1 was exported 2026-10-03, before the splitter learned that heading -- no splitter fix since then had reached a reader's hint. FIXED 2026-10-14: `structure.ndjson` rebuilt and the 1,078 unread task files re-exported (`--episodes <unread ids> --whole-episode` into scratch, then copied over); 67 changed (28 two-phase flags, 1 round list), the 67 old files are in `census1/tasks_backup_2026-10-03/`, and `manifest.json`'s shas were updated with a `reexports` entry. Re-validating every read episode against the rebuilt structure moved 5 G8 verdicts and failed none. **AFTER ANY SPLITTER FIX, DO THE SAME BEFORE THE NEXT DISPATCH**, or the fix never reaches a reader. **5,299 read in all; complete back to 1999-05-21.** Batch 22 = `n2201`-`n2220`, 200 episodes from 1998-03-18 to 1999-05-20 (S15-S16, no toss-ups); `round-coverage` over its 895 money rounds: money value for every call 96.3% (84.1% confirmed + 2.9% worked out + 9.3% complete-but-unconfirmed), 0.3% do not add up, 3.4% incomplete; board confirms letters on 94.6%. Eight shards independently found the category bonus at $2,000 in S16, which `check.py category-bonus-era` then confirmed corpus-wide ($2,000 S14 to 1999-09-29, $3,000 from 1999-10-06). **5,499 read in all; dated episodes complete back to 1998-03-18. 146 UNDATED episodes (S17-S43) are still unread -- dispatch puts them last.** Batch 23 = `n2301`-`n2320`, 200 episodes from 1997-01-14 to 1998-03-17 (S14-S15, no toss-ups), the first read after the 2026-10-14 era corrections; `round-coverage` over its 857 money rounds: money value for every call 97.7% (90.3% confirmed + 3.7% worked out + 3.6% complete-but-unconfirmed), 0.9% do not add up, 1.4% incomplete; board confirms letters on 98.0%. **5,699 read in all; dated episodes complete back to 1997-01-14; 519 dated (S10-S14) + 146 undated left.** Batch 24 = `n2401`-`n2420`, 200 episodes from 1995-10-18 to 1997-01-13 (S13-S14, no toss-ups); `round-coverage` over its 865 money rounds: money value for every call 93.9% (79.7% confirmed + 4.4% worked out + 9.8% complete-but-unconfirmed), 1.3% do not add up, 4.9% incomplete; board confirms letters on 93.8%. S13 is DOUBLE PLAY's season, which is deliberately unpriced. **5,899 read in all; dated episodes complete back to 1995-10-18; 319 dated (S10-S13) + 146 undated left.** Batch 25 = `n2501`-`n2520`, 200 episodes from 1994-03-11 to 1995-10-17 (S11-S13, no toss-ups), the first read with DOUBLE PLAY priced; `round-coverage` over its 888 money rounds: money value for every call 97.9% (78.3% confirmed + 9.3% worked out + 10.2% complete-but-unconfirmed), 0.9% do not add up, 1.2% incomplete; board confirms letters on 93.6%. **6,099 read in all; dated episodes complete back to 1994-03-11; 119 dated (S10-S11) + 146 undated left.** Batch 26 = `n2601`-`n2620`, 200 episodes: the last 119 dated (1992-09-07 to 1994-02-22, S10-S11) plus 81 undated (S25-S36); `round-coverage` over its 885 money rounds: money value for every call 96.3% (82.9% confirmed + 9.0% worked out + 4.3% complete-but-unconfirmed), 0.6% do not add up, 3.2% incomplete; board confirms letters on 97.2%. The undated ep11 is a real S33 broadcast (America's Game II, 2016-01-01), not a test recap. **6,299 read in all; EVERY dated episode is read; 78 undated left.** Batch 27 = `n2701`-`n2707`, the last 65 undated episodes (S16-S43); `round-coverage` over its 273 money rounds: money value for every call 94.9% (84.6% confirmed + 1.8% worked out + 8.4% complete-but-unconfirmed), 1.5% do not add up, 3.7% incomplete; board confirms letters on 93.4%. Shard n2701 found five TAPED-BUT-NEVER-AIRED games (the 2012 Lottery Experience, 71507, and the 2017 Linked Game Second Chance Promotion games 1-4, 71556/71573/71619/71654); they carry a season, so the both-null test missed them, and they are now in `load.UNAIRED` (dropped by default, `drop_unaired=False` keeps them -- the user's choice, 2026-10-14). **census1 ARM A IS COMPLETE: 6,364 of 6,377 read. The 13 never dispatched are skipped by design (9 non-broadcast, 4 Social Distancing fan games); 9 read episodes are now labelled non-broadcast and drop by default.** Whole run after batch 27: money value for every call on 25,481 of 27,650 money rounds (92.2%) = 81.2% confirmed + 3.8% worked out + 7.1% complete-but-unconfirmed; 1.9% do not add up, 5.9% incomplete; board confirms letters on 95.5%.
  Name the next batch `n2NN`. A session runs at most 20 subagents at once.
  - Rules the batch surfaced, unadjudicated: the S42–S43 EC expedition wedge closes at
    $1,000/letter (5 exact); a letter on an MDW landing pays $0 (~10 closes); the S43 Year of
    Fun wedge (a recap calls it a $1K plate on a $500 space, but one close needs $7,000 for 4
    letters); the S42 Bragging Rights Round 1 Jackpot ($0 start, +$500 per spin).
- **DISPATCH A BATCH WITH `--dispatch <run> <prefix> <N>`, AND ASK THE DISK WHAT IS DONE.**
  (2026-10-07: a finished shard was reported to the user as "still running" for ~50 minutes,
  because progress was tracked by tallying completion notices and the tally slipped.)
  `--dispatch` freezes the batch as `tasks/<prefix><NN>.txt` + `dispatch_<prefix>.json`,
  never rewritten, so a live batch's lists cannot be renumbered under it. **Before telling
  the user anything is running or done, run `python3 math/check.py run-status`** — it counts
  each shard's saved results against its frozen list. A notice is a prompt to check, never
  the record.
- **Re-running `--plan-sample` REWRITES the shard files**, renumbering what is still unread from
  `_1`. A dispatch that names an old shard number then finds no file — it cost one empty agent. Validated at
160: six letter gates between 97% and 99.8% over 1,223 rounds, money reconciling on 89.4%
of the 47% it can examine, **one splitter miss in 1,223 rounds**, and every shard reporting
the splitter hint matched exactly.

### THE BUDGET, WHICH IS THE BINDING CONSTRAINT
- **Measured cost: ~44,000 fresh tokens per episode**, stable across eight shards
  (410K–488K each for 10 episodes, the harness's own `subagent_tokens`).
- **Finishing both arms needs ~554M fresh. The whole project to date is ~273M.** So a census
  costs about twice everything ever spent here, and it does not fit.
- **A SAMPLE IS THE ANSWER AND WAS THE ORIGINAL PLAN.** ~1,000 episodes is ~44M, with a
  400-episode double-read subset giving the toss-up agreement to about ±1%. That is ~8% of
  the census cost. **The census only ever looked affordable because of a cost figure that
  was wrong by 40x** (see "SHARD SIZE DECIDES WHETHER A SHARD FINISHES").
- **The main session is not cheap either**: 9,367 turns and 4.88B tokens of cache reads
  against 2.83B for all 240 subagents combined. The private rules already name the lever —
  SESSION LENGTH, not avoiding subagents.

### Decisions the user settled on 2026-10-03/04
- **Non-broadcast episodes: LABEL and drop by default**, not delete. Done, `load.py`.
  The Social Distancing fan games are a SEPARATE list because whether they count as the show
  is still open.
- **`blank: true` extended to buzzes and bonus rounds.** Done.
- **Look the rules up before adjudicating them.** Done for Big Money and Red-Letter, both
  published; Multiplier split into a documented S43 promo and an unconfirmed notation.
- **Arm B waits until arm A is well along**, because the spec changed seven times in one day
  off reader findings and an independent second read is worth nothing if it inherits them.

### STILL UNRECORDED ELSEWHERE — pick these up first
- **168 of 1,341 Triple Toss-Up rounds (12.5%) are missing at least one answer** in
  `answers.csv`: 153 have two of three, 15 have one. ~183 puzzles with no answer oracle. The
  validator's `prose_answer` fallback recovers them when a reader supplies one, so this is a
  deterministic-extractor gap rather than a data loss.
- **`BRIEF.md` LIVES UNDER `data/local/` AND IS THEREFORE GITIGNORED**, yet it accumulated
  real rules: the refuted prize-folding hypothesis and what replaces it, the `DOUBLE PLAY`
  transcription ruling, and the `BANKRUPT TRASH`-has-omissions caution. **Those three exist
  nowhere committed.** A run brief holding rules that survive the session but not the machine
  is the wrong shape; the durable half belongs in `EXTRACTION_SPEC.md`.
- Four event types shards hit that the schema still cannot express or price: a Wild Card that
  is SPENT rather than landed on, and a letter on an MDW landing (both RULE gaps, not schema
  ones). The two schema gaps were closed by extending `blank`.

## CELEBRITY WHEEL IS A SEPARATE CORPUS, `celebrity1` (built 2026-10-14, NOT YET READ)
The primetime charity show. The blog files it under `Celebrity WoF Season N`; until now
`build_structure.py` skipped it, so nothing about it was ever read or counted.
- `python3 math/build_structure.py --corpus celebrity` writes `structure_celebrity.ndjson`:
  **75 recaps, Celebrity S1-S6, and each recap is an HOUR = TWO COMPLETE GAMES** (the second
  game's rounds carry a ` #2` label), so 150 games and 1,086 rounds.
- `python3 math/export_for_extraction.py --corpus celebrity --n 9999 --whole-episode --out
  math/data/local/extraction/celebrity1/tasks` wrote the 75 task files. **They carry
  `season: null` and `celebrity_season: N`**, because every syndicated era rule keys off
  `season` and Celebrity S6 priced as syndicated S6 would be silently wrong. The syndicated
  default of both scripts is unchanged (three census1 tasks re-export byte-identical).
- `celebrity1/BRIEF.md` (gitignored) tells readers to TRANSCRIBE, never price from the
  syndicated tables, and to file `celebrity_rule` claims: the show's rules (solve bonuses,
  $30K minimum, four MDWs, $25K-$100K bonus envelopes) come from a fan wiki and are unconfirmed.
- **READ 2026-10-14 in two waves** (`c101`-`c103`, then `c201`-`c212`, 5 episodes a shard via
  `--dispatch ... --per 5`). Wave 1 corrected the brief twice: the SAME three celebrities play
  both games of an hour, and the $30,000 minimum is per HOUR. Confirmed rules are in
  `celebrity1/BRIEF.md`; the user ruled that a second MDW while holding one pays $1,000/letter.
- **ALL 75 READ 2026-10-14.** `round-coverage -- --run math/data/local/extraction/celebrity1`
  over 488 money rounds: money value for every call 96.1% (82.8% confirmed + 13.3%
  complete-but-unconfirmed), 1.2% do not add up, 2.7% incomplete; the board confirms letters on
  92.6%. The rules are in RULES.md, "CELEBRITY WHEEL OF FORTUNE".
- **VALIDATE WITH `--structure math/data/local/andynwof/structure_celebrity.ndjson`.** Without it
  the checker reads the syndicated structure, finds no ledger or standings for these ids, and
  reports 0 rounds examined for G3/G4/G8 -- an empty result that looks like a clean one.

## SHARD SIZE DECIDES WHETHER A SHARD FINISHES. IT BARELY DECIDES THE COST
(2026-10-03. **This section replaces a wrong one I committed an hour earlier**, which
claimed 1.6M tokens per episode and projected 4.4–16.8 BILLION for one arm. Both figures
were ~40x too high. Keeping the correction visible because the error is instructive.)

### The cost, authoritatively

**The authoritative figure is the harness's own `subagent_tokens`, in the task completion
notification. Nothing computed from a transcript beats it.** Measured on `census1` shard
`r04`, 8 episodes, whole-episode mode:

| | |
|---|---|
| harness `subagent_tokens` | **358,564** |
| `measure_agent_cost.py`'s folded sum | 14,333,518 |
| ratio | **40x** |

**≈45K tokens per episode**, so one arm of 6,377 is ~**286M** and a both-arms census is
~**572M** — not the 8.8B I reported. For scale, one long main session here consumed 2.67B,
so the whole double read is a fraction of a single long session.

### WHY I GOT IT WRONG, FOUR TIMES RUNNING

`measure_agent_cost.py` summed `cache_read_input_tokens` into an `ALL TOKENS` line, and
**cache reads are the SAME fixed context re-read on every turn** — `r04`'s 61 turns each
re-read ~113K–356K, which the sum counted 61 times. **The tool's own docstring already
warned that folding them in "would overstate the run's cost several times over", and I
quoted the folded line anyway.** The output now refuses to print it as a cost.
- A per-turn context size of 855,638 does NOT mean 855,638 tokens were spent that turn.
- **The known-positive existed and arrived too late**: the harness reports real usage on
  completion. Any cost claim must be held against it BEFORE being repeated. Earlier
  attempts at this number produced 2.5B and 14B against a ~240M forecast; the forecast was
  closer than any of my measurements.

### What shard size DOES decide: whether the shard survives

Context genuinely grows as a shard works, and that is real and measured:

| shard | episodes | per-turn context, first -> last | outcome |
|---|---|---|---|
| `c01` | 80 assigned | 113,446 -> 855,638 (x7.5 over 45) | **STALLED at 45/80** |
| `r04` | 8 assigned | 113,415 -> 355,753 (x3.1) | **8/8, 28 min, 61 turns** |

- **So keep shards SMALL — around 10 episodes — for VIABILITY, not for cost.** An
  80-episode shard died with its context still climbing; a 9-episode shard finished every
  episode. That conclusion survives the cost correction intact.
- **A FAILED SHARD IS NOT A LOST SHARD.** All 45 results `c01` wrote are valid and
  validate cleanly. Re-dispatch only the missing episodes.
- **Wall clock, not tokens, is the real budget.** `r04` took 28 minutes for 8 episodes,
  7.6 turns each. 638 shards per arm at ~30 min is ~300 agent-hours per arm, so the run is
  paced by how many shards run concurrently, not by the token count.
- Fitted coefficients from one shard are a single sample; the RISING SHAPE is the robust
  part, and it varied a lot between the two shards measured (+16,493 vs +30,292 per
  episode).

## A NEW CHECK IS A REPORT IN `math/reports/`, NEVER A NEW TOP-LEVEL SCRIPT
`math/` reached **47 Python files**, 18 of which had never been run, because the reflex for
every question was a fresh `audit_<thing>.py`: write it, quote its number once, abandon it.
That is how the crossword detector came to exist in three copies that disagreed (782 rounds
vs 765), and how a rule measured in one file stayed unwired in another for weeks. The
measurement existed; nobody could find it.

- **Every standing check lives in `math/reports/<name>.py` and is registered in
  `math/check.py`'s `REPORTS` table.** One entry point, three groups matching the three
  things that must hold before the corpus is trustworthy:
  - `rules` — do we trust the values we price with? (wedge cash, wedge notation, prize folding)
  - `conflicts` — where do two sources disagree, or the recap contradict itself? (board typos,
    answer vs board, the two bonus sources, bonus answers, Compendium crossword sets,
    inter-agent agreement)
  - `coverage` — how much did we extract, and how much of THAT is actually checked? (gaps,
    gate coverage, sufficiency, round headers, merged rounds, crossword, inferred calls,
    turn accounting, run diff)
- **`python3 math/check.py all` runs all 16 that need no arguments; `--list` shows the set.**
  Run it after any change to the pipeline. A report that RAISES is reported and the run
  continues — an exception in a check is itself a finding, and the first full run found two
  reports broken by their own required arguments.
- **A report that can examine only ONE run is invoked once per run**, never handed a single
  default: "sufficiency over final5" reported as the sufficiency figure is the
  missing-denominator failure this project keeps relearning.
- **Adding a check means two edits — a file in `reports/` and a row in `REPORTS`.** A new
  top-level `audit_*.py` is the mistake, however small the question. If an existing report
  nearly answers it, EXTEND that report (§ Reuse over reinvention in the shared rules).
- Old names are mapped to new ones in `reports/__init__.py`, so a grep for
  `audit_gate_coverage.py` in an older commit or doc still lands somewhere useful.
## NOTHING CHECKS THE CHECKER — SO A NUMBER COMES FROM A REGISTERED REPORT, NEVER A FRESH SCRIPT

**Written 2026-10-03 after the user asked, fairly, "how do you keep giving me this many wrong
numbers?"** The answer was four mechanisms, and this section exists so the next session does
not rediscover them. The gates check the LLM. **NOTHING checks the gates, the reports or the
probes** — so a defect in the measurement layer does not crash, it emits a plausible figure.

The actual damage, all of it reported to the user as fact before being caught:

| reported | true | mechanism |
|---|---|---|
| gift_tag 235 rounds | 95 | a TypeError swallowed into `None`; `None is not True` made `discriminates()` return True **unconditionally** |
| G3 158/159 | 79/80 | one counter incremented in two places |
| coverage 117% | — | gates counting rounds, calls and episodes stacked under one denominator |
| agent cost 2.5B, then 14B tokens | unmeasured | measured all subagents, then analysis agents mistaken for extractors |
| money 86.7% | 33.6% of rounds | of FIGURES EXAMINED, quoted as if of rounds |
| miss recall 90.4% | 97.4% | pooled 27 stale `_validation.json` files across a dozen code versions |
| no-pair-repeat "guarantee" | 2 of 9 pairs survived | asserted in code, `--help` AND this file before any test ran |

### The four mechanisms, because the fix differs per mechanism

1. **Code nothing can contradict.** The shared rules already say *"TELL: you are about to add
   a feature to code that nothing can contradict. Build the differential test FIRST."* That
   rule was read as being about SOLVERS. **A report is the same thing.** So is a probe, a
   counter and a cost script.
2. **One quantity living in several places, and whichever was touched last gets quoted.**
   Bonus coverage was 10.6% (LLM runs) and 95.3% (deterministic file); money was 86.7% (of
   figures) and 33.6% (of rounds). Both members of each pair are true and answer different
   questions. Nothing declares which is canonical, so every answer re-derives from whatever
   is nearest — and re-derivation is where the drift enters.
3. **Measuring something that is not a measurement.** The house minimum is PUBLISHED; it was
   derived from the mode of 1,044 prose mentions and came out $2,000 against a real $1,000
   from S23. The "70% of rounds have no miss witness" repeated for weeks as a property of the
   SOURCE was a property of ONE FUNCTION that read only HTML tables.
4. **THE ERRORS SKEWED OPTIMISTIC, AND THAT IS NOT CHANCE.** A figure that looked good stopped
   being interrogated; a figure that looked bad got its cause hunted down. So the residual
   error in anything reported is biased toward making the data look MORE trustworthy than it
   is — the only direction that costs the user anything.

### The five rules that follow

- **A NUMBER REPORTED TO THE USER COMES FROM A REGISTERED REPORT** (`math/reports/` + a row in
  `check.py`'s `REPORTS`), not from a script written minutes earlier. A scratchpad probe may
  INVESTIGATE; the moment its output would be quoted, it becomes a report. (The money-n/a
  split was measured in scratchpad and then promoted for exactly this reason — it is
  `check.py money-gaps`.)
- **EVERY RATE PRINTS ITS DENOMINATOR INSIDE THE SAME STRING**, so copying cannot separate
  them. A printout that CAN emit a bare `100%` eventually will.
- **A PROBE GETS A KNOWN-POSITIVE BEFORE IT GETS QUOTED**, and the best known-positive is an
  existing total it must reproduce. The money-n/a probe is trusted because its `not_checked`
  came to 1,400, matching `build_calls` exactly; the cost figures are not trusted because
  nothing of the kind was available.
- **ONE CANONICAL PLACE PER QUANTITY.** If two numbers answer "how much money do we have",
  the report names both and says which is which, every time, in the output itself.
- **WHEN THE NUMBER IS GOOD, GO FIND THE DENOMINATOR BEFORE TYPING IT.** This is the cheapest
  of the five and the one that catches mechanism 4.

**Why the existing rules did not prevent any of this:** nearly all of them are phrased as a
TELL to notice in the moment, and noticing requires recognising the situation as an instance.
A report is not a solver, a chat message is not a printout, a coverage figure is not a pass
rate. **The recognition step failed, not the rule** — which is why this section leads with the
table rather than with a principle.


## "SOLVED WITHOUT GUESSING" MEANS NO CALL AT ALL -- A VOWEL IS A GUESS
(The user's definition, given twice: for the final-spin notebook's "Solving without calling a
consonant first", and again 2026-11-03 for `early_solves.no_call_solves`.) A solve "without
guessing a consonant" / "without making a guess" is a solving turn with NOTHING before the solve.
A turn where the solver called a vowel and then solved is NOT one: the vowel may have given the
puzzle away. Never fold vowel-then-solve turns into it; set them apart if they are counted at all.

## Gameplay layout
- **A WEDGE TAKEN TO A CORNER: a money value STAYS on the wheel, a physical piece LEAVES
  it** (as on the show; the user, 2026-11-14). A money wedge (01, 02c, 13's $600, 17's $500
  under the Wild Card) goes to the bottom-left as a COPY (`take_wedge`: "the wheel keeps its
  own space"). A piece a player picks up (09's prize, 12's Express, 17's Wild Card, 18's
  Million Dollar Wedge) goes to the HELD spot and is hidden on the wheel as it lifts
  (`P09._set_looks(space, ..., 0)`). (Bit us on 17a: asked to send the $500 to the corner
  too, the agent hid the whole space, so the $500 vanished from the wheel.)
- **A HELD wedge (the PRIZE, and any wedge kept past its spin) sits by the board's TOP-LEFT
  corner** (the user, 2026-11-09), not the bottom-left spot of the current money wedge
  (`scoreboard.wedge_spot`): its left edge where that wedge's is, its top level with the
  board's. That is where a speech bubble grows, so **the bubble draws over it**
  (z above `WEDGE_Z`). Scene 09's `_take_held` is the only user so far; promote it to
  `scoreboard.py` when a second scene needs it (that edit re-renders every scene).
- **Another era's wheel REUSES the S44 wheel's colours** (the user, 2026-11-06: "I'd
  generally like to reuse colors from the other wheel in most cases"): map each
  `spaces.csv` colour name in `wheel.py` `CSV_COLORS` to a colour already on the S44
  wheel, two names sharing one where no two neighbouring spaces then match. A new shade
  only when the user asks for one (the 1983 wheel's `WHEEL_PALE_GREEN`, for its $1,000;
  its olive spaces are `LIGHT_GREEN`, a DIFFERENT green: two greens, not one).
- **Charts in this video are LIGHT_BLUE** (scene 93's bars). `LIGHT_TEAL` replaces it
  only where config.py says (multi-part bars and pies tinting a word); never extend
  that to other charts without asking.
- **Y IS A CONSONANT, everywhere in this video** (the user, 2026-11-06): it is never bought,
  so every vowel set here is `AEIOU` (the math modules and scene 03 already are). The shared
  `bpkfigures.tier_list` counts Y a vowel by default (hangman's convention), so any tier list
  or tier-list letter here passes `vowels=tl.WITHOUT_Y` (05 does). Check any other shared
  helper that colours or splits vowels before using it.
- **A called consonant scores by the box COUNTING UP, with NO money flying from the tiles**
  (the user, 2026-11-10): the letters' reveal (glock, thud, the bubble fading) plays with
  the box's `count_anim` to the new total, as 01's calls (`01intro.py:131`) and 10d do.
  `scoreboard.money_flights` (the wedge's value popping out of each letter and flying to the
  box) was for the intro and rules (02) and is OFF by default: use it only when asked.
- **A puzzle being solved plays the `tada` sound, by default, in every scene** (the user's
  call, 2026-11-04). Solve through `WheelOfFortuneScene.play_solve` (`animations/config.py`):
  the remaining letters appear left to right with no blue lead-in, each with the letter
  thud, and `SOLVE_SFX` as the first appears. Don't hand-roll a solve. Where the
  user asks for no tada, pass `tada=False` (the thuds stay): 01k, 2026-11-12.
- **Every pie animation plays ONE sound, centred in it, by default in every scene** (the
  user's calls, 2026-11-05): a fan-in plays `swish-open` pitched by the first wedge it
  brings in (the first wedge 2 semitones down, `swish-open-down2`, then up 2 a wedge:
  `swish-open`, `-up2` .. `-up8`), so a slice-by-slice build climbs and a pie that grows
  in one go plays the lowest; wedges being eaten play `swish-close`. The list is
  `PIE_OPEN` in config.py. `config.py` turns them on
  for every pie with `pie_chart.set_sounds`, so a scene adds nothing; pass `sound=False`
  to one call to skip it. Don't add a pie sound by hand.
- **Every list item showing up plays `tut` as its fade starts** (the user's call,
  2026-11-05): a table row, a column of labels. Bring list items in with
  `WheelOfFortuneScene.play_items` (config.py: the house rising LaggedStart, the sound
  per item); don't hand-roll the LaggedStart.
- **A "QUICK FILL" is a letter shown with NONE of a call's apparatus** (the user's
  definition, 2026-11-05): no spin, no wedge, no speech bubble. The letter's tiles light
  and show quickly (01b's step == delay timing) while the player's box counts up by the
  letter's value, which still counts even though no wedge shows it. 01b and scene 02's
  `_quick` are both quick fills. **Sound is decided per scene** (the user's call): 01b's
  script asks for a quiet glock and thud; 02's quick fills are silent.
- **NO VOWEL-COST ANIMATION AFTER SCENE 02** (the user, 2026-11-10: "I don't really want
  it anywhere after the rules"). `play_cost` (scoreboard `money_out`, the "-$250" popping
  out of the box with the register) belongs to 02, which teaches the rule. From 03 on, a
  bought vowel's $250 is the player's box counting down as the vowel's tiles show, in the
  same play, nothing else (09f's `_quick`, 12h's and 12m's calls).
- **"QUICK SCORING" is how a letter's tiles SCORE, whatever else the call has** (the
  user's term, asked for in 07m-t, 09f and 12m): every tile of the letter lights at once
  with ONE glock, every letter shows together `QUICK_STEP` (0.35 s, 07's) later with ONE
  thud, and the box counts the letter's whole money in one go. **A vowel's cost is that
  count going down, with NO cost animation** (no `play_cost` / `money_out` pop; the user,
  2026-11-10, for every scene that uses quick scoring). A call's bubble or a spin stays if
  the beat has them (12m keeps its bubbles). 09's `_quick` and 12's `_quick_score` are the reference. The opposite is
  02's regular reveal, a glock per tile as it lights and a thud per letter as it shows.
  (Recorded 2026-11-10: the user had asked for it "in tons of different scenes" and it was
  never written down, so a new session did not know the term.)
- **Every sound setting (effect, gain, peak) goes in `animations/sounds.py`, not
  `config.py`** (2026-11-05): the snapshot cache leaves that file out of its key, so
  retuning a sound no longer rebuilds every scene's snapshots. Nothing that affects a
  frame goes there. See "Snapshot cache" in the shared rules.
- **A move with no sound of its own plays the TONAL WHOOSH** (the user's call, 2026-11-05):
  `sounds.py` `MOVE`, the first whoosh of "Designed, Whoosh, Tonal Whoosh Bubbly Resonance
  Tonal 01", loudest at the middle of the move (`at = run_time / 2 - peak`). Not where the
  motion already has a sound (a whoosh, a bar bubble, a pie swish, a list tut, a poof).
  Scene 03's `_move_sfx` is the reference.
- **The standard WHOOSH is for BIG moves; a smaller move gets the QUICK WHOOSH** (the
  user's call, 2026-11-06). Big = a whole frame sent off as the next comes on (03/05's
  sends off the top, 06p, 06t): `WheelOfFortuneScene.whoosh_sfx`. One element coming on
  or going off (a title, the tier list, a board into a column; 06a, b, d, h, k, m):
  `quick_whoosh_sfx`, sounds.py's `QUICK_WHOOSH_*`, loudest mid-move. Both in config.py.
- **A quick fade-out plays the POOF** (the user's call, 2026-11-05): wordle's poof, its
  `VANISH_SFX`, which is this video's `QUICK_WHOOSH_*` in `sounds.py` (`whoosh-mids`,
  −17 dB), timed loudest mid-fade (`at = run_time / 2 - QUICK_WHOOSH_PEAK`). For a fade on
  its own (03c, 03i, 03p via `_poof`), not one riding along with a move.
- (Describe this video's on-screen layout and the assets in `animations/assets/`.)

## Style
- Uses `bpkfigures` style + the local `config.py` for colors/fonts.

## THE MONEY HEADLINE IS `check.py round-coverage`, OVER EVERY MONEY ROUND
(The user's choice, 2026-10-10.) For weeks the money figure was reported as "96%", which was
96% of the 44% of rounds the check could examine. The one money number to quote is the
report's HEADLINE line: **a money value for every call**, over ALL wheel + speed-up rounds,
always WITH its parts. At 4,099 episodes, after the 2026-10-11 checker fixes: 15,720 of
17,617 (89.2%) = 79.7% confirmed by a printed figure + 3.5% worked out + 6.1%
complete-but-unconfirmed; 2.8% do not add up, 8.0% incomplete (was 89.0% / 78.8% confirmed
before them). Letters from the same report: the board confirms 16,906 of 17,617 (96.0%).
- **Never quote G7's own pass rate as the money figure.** It is a rate over the rounds G7
  could examine, and dropping that denominator is exactly how the 96% happened.
- Toss-ups and bonus rounds are excluded ONLY because they carry no running money.
- A figure going ON SCREEN still restricts to the confirmed set.

## `money_status` has FOUR useful tiers, and `derived` is not `exact`
The filtering convention above lists `exact | unreconciled | not_checked | known_wrong`.
There is now a fifth value between the first and third:

- **`derived`** — a figure the recap never wrote was SOLVED from the round's own stated
  total (spec RULE 2b `value_derived`), and the validator RECOMPUTED the arithmetic. The
  value is forced and admissible, but the round reconciles **by construction**, so it is
  not independently checked the way `exact` is.

**Use `exact` alone when a number is going on screen or into a published claim.** Use
`exact` + `derived` when you want coverage and can live with a value that is forced rather
than corroborated. `derived` is strictly better than `not_checked` — which is "we have no
idea" — and strictly weaker than `exact`.

## READ `value_applied`, NOT `value` — the money you want is in the other column
`value` is the TRANSCRIBED figure and is blank whenever the recap wrote none, which is a
third of all scoring hits. That does NOT mean the money is unknown: most of those are
speed-up calls priced by the round's rate, or wedges whose value is settled.

**`value_applied`** is what the call actually contributed, and **`value_source`** says which
authority supplied it — `stated`, `rate`, `wedge`, `derived`, `rule` (structural, e.g. a
bought vowel's −$250) or `unknown`. Coverage is **96% of scoring calls**, against 46% for
`value` alone.

**Hold your own bar rather than accepting the pipeline's.** For a number going on screen,
restrict to `value_source == "stated"` and `money_status == "exact"`. For aggregate
behaviour, take everything but `unknown`. The pipeline no longer decides what is good
enough for you — it labels, and you filter.

## END EVERY UPDATE WITH A SHORT "WHERE WE ARE" BLOCK (agent, EXTRACTION THREADS ONLY)

**Scope: chat threads working on the EXTRACTION (the LLM runs, gates, splitter, money
rules), and nowhere else** (the user's correction, 2026-10-12). Analysis work such as the
notebooks does not get the block.

**Scope history: wheel-of-fortune only.** It was written into the shared bpkfigures/CLAUDE.md by
mistake and moved here (2026-10-03, the user's correction). "Where trust stands" means
whether the transcriptions extracted from the blog data can be used. Other repos do not use
this block.

**The user asked for this on 2026-10-01, in these words: "At the end of your updates, could
you give a quicker summary of what's going on? I feel like I'm losing track of where we are."**

A long, thorough update is not the same as a legible one. On a multi-session project the user
is tracking a goal, not a diff, and a reply that reports six findings in full detail can leave
them less oriented than one that reports four lines. So every substantive update CLOSES with a
short block, and short means short — roughly:

- **the goal**, one line, restated rather than assumed;
- **what changed**, one line each, no more than about five;
- **where trust stands**, one line — the number that says whether the data can be used;
- **what is waiting on the user**, named explicitly, or "nothing";
- **next steps** — what the agent would do next, in priority order, two or three at most.

**`waiting on you` and `next steps` are DIFFERENT LINES and must not be merged.** The first is
a decision only the user can make; the second is work the agent would get on with. Collapsing
them either hands the user a to-do list they did not ask for, or buries a real decision inside
a plan and lets the agent proceed as though it were settled. "Nothing is waiting on you, and
next I would do X" is the common and useful case.

Rules for it:
- **It goes at the END**, after the detail, not instead of it. The detail is still owed; the
  block is what makes it navigable.
- **It is not a changelog.** "Fixed the normaliser" means nothing to someone tracking a goal;
  "the regex no longer decides which rounds exist" does.
- **Numbers over adjectives**, and a number that moved gets its before-and-after.
- **If nothing is waiting on the user, say so.** A missing "waiting on you" line reads as an
  implicit ask and is the thing that makes a long thread feel unbounded.
- The tell that it is needed: the reply has more than about three sections, or the work spanned
  several independent threads.

