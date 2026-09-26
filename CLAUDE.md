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
  - **THE WAYBACK MACHINE IS A DEAD END FOR IT — checked 2026-09-26, do not re-chase.**
    The archive looks promising and is not: it holds `buyavowel.boards.net` board
    indexes for every season S1–S43 with snapshots as recent as 2026-09-15, so a CDX
    query suggests full coverage of exactly the seasons we need. But the forum shows
    post BODIES only to logged-in members, and the crawler was a guest, so an archived
    thread page contains navigation and a "Please Login or Register" line and nothing
    else. Verified on thread 21292 (the May 27 2026 episode recap): **not one of that
    episode's six puzzle categories appears anywhere in the 89 KB of HTML.** Board
    indexes do carry thread TITLES, which is why the coverage looks real.
    - This is also why the bonus compendium worked and this cannot: that one was a
      public Angelfire page (`fetch_bonus_compendium.py`), with no login anywhere.
    - What the forum is, for the record: a per-episode DISCUSSION board, not a tabulated
      compendium. The compendium proper is a separate artefact.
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
