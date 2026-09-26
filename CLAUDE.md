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
> with `python3 ../../dotclaude/hooks/refresh-claude-imports.py .` and tell the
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
- **Every puzzle passes a completeness GATE before it counts** (`recap_parse.gate`):
  the parsed letter calls, applied to the answer, must exactly reproduce the board
  state the recap printed, and must agree with the penalty box. A puzzle that fails
  is DROPPED, never patched. Parse recall is negotiable; precision is not.
- Raw corpus -> `math/data/local/` (regenerable, gitignored). Derived results and
  coverage reports -> `math/data/shared/` (committed).

## Gameplay layout
- (Describe this video's on-screen layout and the assets in `animations/assets/`.)

## Style
- Uses `bpkfigures` style + the local `config.py` for colors/fonts.
