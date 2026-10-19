"""Structural parsing of andynwof recaps, plus the per-puzzle completeness gate.

Deterministic only — no LLM. This layer produces the scaffolding (rounds, board
states, the penalty-box ledger) that a later extraction pass fills in with ordered
letter calls, and the gate that decides whether such a parse is trustworthy.

The gate is the whole point: a puzzle is kept only if the letters we believe were
called reproduce, exactly, the board state the recap printed. See math/TODO.md.
"""

import html
import re
import unicodedata

# The wheel-round FORMAT tokens, which the recapper combines with `/` in either
# order and prefixes with a sponsor. Used by the general pattern at the end of
# ROUND_PATTERNS; see the comment there.
_FORMAT = r"(?:Mystery|Crossword|Big Money|Jackpot|Express|Prize Puzzle|PP)"
# `[ \t]+` and NOT `\s+`: `\s` matches a NEWLINE, so the optional prefix words happily
# span line breaks and swallow the line ABOVE the header. That put a summary line inside
# 490 labels -- `"NO BANKRUPT TRASH\n\nBonus Round"` -- and the label is the join key
# between a task file and an agent's result, so an agent writing back the clean
# `"Bonus Round"` would have its whole round DISCARDED.
# `$` and `,` ARE sponsor-word characters, because the stake can FOLLOW the sponsor as
# easily as precede it -- `Latitude Margaritaville $100K Bonus Round`, and the same for
# `EC`, `XL`, `Slotomania`, `LG`. The pattern below offers an optional stake only as a
# PREFIX, so without this those 22 bonus rounds were absorbed into the round above.
# Fixing the SHAPE covers every ordering and every future sponsor; enumerating sponsor
# names does not, and that enumeration is what kept this class of loss alive.
# A SPONSOR WORD IS NOT CONSTRAINED TO LOOK LIKE A NAME, and the attempt to make it so was
# REVERTED: real sponsors carry lowercase words -- `Ticket to Paradise`, `Chock full
# o'Nuts`, `myQ` -- so requiring each word to start with a capital deleted FIVE real rounds
# to prevent ONE false split (`Debut of the Jackpot Round (Sept. 16, 1996)`, a retro
# recap's section heading whose body is the episode's contestant bios).
#
# THE ASYMMETRY THAT DECIDES THIS, and it governs the whole splitter: an OVER-split is
# VISIBLE to whoever reads the round -- a body of contestant bios under a round heading is
# obvious on sight, and an extractor can say so. An ABSORBED round is INVISIBLE, because it
# never reaches a task file and no reader is ever shown it. So the splitter errs GENEROUS
# and the reader prunes. Trading five real rounds for one spurious one is backwards.
_SPONSOR = r"(?:[A-Za-z0-9'\u2019&.,$\-]+[ \t]+){0,3}"

# --- round labels, in the order we try them -------------------------------------
ROUND_PATTERNS = [
    # A TOSS-UP TAKES A SPONSOR PREFIX TOO, and these were the only patterns here without
    # one. `T-Mobile $1K Tossup`, `T-Mobile $2K Tossup` and `T-Mobile Triple Tossup` were
    # absorbed in TOTAL SILENCE -- not split, and not even flagged by `suspect_headers` --
    # until a whole-episode extraction read ep97712 and reported three missing rounds. The
    # bonus and wheel patterns have carried `_SPONSOR` all along; the inconsistency was the
    # whole defect.
    # `Toss[-_ \t]*Up` and not `Toss[- ]?Up`: the recapper sometimes writes `$1K Toss- Up` with a
    # hyphen FOLLOWED by a space, and the single-character class could not span both. 14
    # episodes, each losing a whole toss-up round, and in one of them the lost round was the
    # episode's FIRST -- so its body was absorbed into the contestant-bio preamble rather than
    # into a preceding round, and it appeared in no `suspect_headers` either. Found by two
    # shards independently; the giveaway is that the same episode's other toss-up headings are
    # spelled normally and were split correctly.
    ("toss_up",   _SPONSOR + r"Fortune Frenzy"),
    ("toss_up",   _SPONSOR + r"(?:Triple )?Toss[-_ \t]*Up(?:\s*#?\d)?(?:\s*\$[\d,K]+)?"),
    # `Toss?`: the recapper's `$3K Tos-Up` typo absorbed a whole round (ep68318, census1).
    ("toss_up",   _SPONSOR + r"\$[\d,K]+ Toss?[-_ \t]*Up"),
    # TWO CLASSES THE NEW CATEGORY-SIDE DETECTOR FOUND, which the keyword detector could not:
    # `$3K T-U: AROUND THE HOUSE` (the recapper's abbreviation, 7 occurrences) and
    # `$10K Round: PHRASE` (5). Both were caught by matching the CATEGORY after the colon,
    # which is the whole argument for a net that shares no vocabulary with the splitter.
    #
    # The stake prefix is REQUIRED on the first: a bare `T-U` is far too short to match on.
    # The second needs its own row because `$10K` is not a FORMAT word, so the generic
    # sponsor-format-Round pattern cannot reach it.
    ("toss_up",   r"\$[\d,K]+ T-?U"),
    # `PP/$10K Round: PHRASE` -- a Prize Puzzle on the $10K round, absorbed into a toss-up
    # (ep84340, census1).
    ("wheel",     r"(?:PP\s*/\s*)?\$[\d,K]+ Round"),
    # A sponsor or a stake can prefix the bonus round the same way it prefixes a wheel
    # round -- `Sony Card Bonus Round`, `Million Dollar Bonus Round`.
    ("bonus",     r"(?:\$[\d,K]+[ \t]+)?" + _SPONSOR + r"Bonus Round"),
    # A tiebreaker is a real extra round, played when two players finish level.
    # A stake may lead and `T-U` may abbreviate: `$1K Tiebreaker T-U: OCCUPATION` was absorbed
    # into the Speed-Up above it (ep10072, census1).
    ("toss_up",   r"(?:\$[\d,K]+[ \t]+)?Tiebreak(?:ing|er) (?:Toss[-_ \t]*Up|T-?U\b)"),
    ("speed_up",  r"Tiebreak(?:ing|er) Speed[- \t]*Up"),
    ("wheel",     r"Tiebreak(?:ing|er) Round"),
    # The Puzzler is a bonus mini-puzzle played AFTER the main round solve
    # (mostly S15-S17). It has its own board and answer but NO letter calls, so
    # leaving it unsplit attached ITS answer to the preceding round and made the
    # round look like it held two puzzles.
    # BUT A `Puzzler Round` HEADING IS A PLAYED WHEEL ROUND that hosts the Puzzler (ep86798:
    # five callers, a solve, then the Puzzler) -- census1 n2204 readers re-typed both such
    # rounds as wheel, 2026-10-14. Only the bare `Puzzler` is the mini-puzzle itself.
    ("wheel",     r"Puzzler\s+Round"),
    ("puzzler",   r"Puzzler"),
    # `Final`/`Last` prefix, and the recapper's own typos. Six real rounds were lost to
    # these -- 0.012% of the corpus, but they are whole rounds and the fix is exact
    # strings rather than fuzzy matching, so nothing else can match them by accident.
    # A SPEED-UP HEADING CARRIES ITS RATE, and without a prefix here that absorbed the whole
    # round: ep171857's page reads `$1,700 Speed-Up: WHERE ON EARTH?` and the splitter
    # produced no speed-up round for that episode at all. The rate is also the `speed_up_rate`
    # the money path wants, so recovering the heading recovers a figure as well as a round.
    #
    # A STAKE ONLY, NOT `_SPONSOR` -- and this is the one place the two differ, established by
    # measurement rather than taste. Using `_SPONSOR` here recovered 15 real rounds and
    # FABRICATED 39, because its three-word prefix eats the recapper's dud-ledger headings:
    # `DUDS BEFORE SPEED-UP`, `SOLE DUD BEFORE SPEED-UP`, `During speed-up`. Those are
    # annotation lines that `suspect_headers` was correctly flagging as NOT rounds, and
    # turning 39 of them into speed-up rounds is fabrication at a scale no reader would prune.
    # The toss-up patterns above DO take `_SPONSOR`, because `T-Mobile $1K Tossup` needs a
    # NAME as well as a stake, and there the same measurement came back clean: 21 recovered,
    # zero fabricated.
    ("speed_up",  r"(?:\$[\d,K]+[ \t]+)?(?:Final |Last )?Speed[- \t]*Up(?: Round)?"
                  + r"|(?:\$[\d,K]+[ \t]+)?Spped[- ]?Up"),
    # Mystery rounds carry a SPONSOR prefix that changes every few seasons
    # (Prevagen, Eggland's Best, AARP, MAGNILIFE, Qunol, Blue-Emu, XL ...), and the
    # round is sometimes combined with another format. Missing these merged two
    # puzzles into one round record and silently dropped the second puzzle's calls.
    # `[ \t]+`, not `\s+`, for the same reason as _SPONSOR below: `\s` crosses a NEWLINE,
    # so the sponsor prefix swallowed the line above the header. Here it absorbed the
    # recapper's `PR` personal-record annotation into 45 labels as `"PR\n\nMystery Round"`.
    # This one predates the general pattern and had the flaw all along.
    ("wheel",     r"(?:[A-Za-z0-9'\u2019&.\-]+[ \t]+){0,2}Mystery(?:[ \t]*/[ \t]*(?:Big Money|Crossword))?[ \t]*Round"),
    ("wheel",     r"Jackpot Round"),
    # Observed typos, exact: `Mytsery Round`, `Crossowrd/Mystery Round`, and
    # `Mystery/Round` where the second format word is simply missing.
    ("wheel",     r"Mytsery Round|Crossowrd\s*/\s*Mystery Round|Mystery\s*/\s*Round"),
    ("wheel",     r"(?:Mystery\s*/\s*)?Crossword Round"),
    ("wheel",     r"Big Money Round"),
    ("wheel",     r"Cashpot Puzzle"),
    # S17's `Dot Com Puzzle of the Night: THING` is a PLAYED wheel round, not a home-viewer
    # puzzle -- all 10 corpus occurrences (2026-10-04) open with named callers and letter
    # calls, and census1 readers recovered three of them from inside the Jackpot Round they
    # had been absorbed into, one closing to the dollar. The `strip_trailing_filler`
    # docstring had listed it among the sponsor puzzles nobody plays; that was wrong.
    ("wheel",     r"Dot Com Puzzle of the Night"),
    ("wheel",     r"(?:XL\s+)?(?:PP\s*/?\s*)?Express Round"),
    ("wheel",     r"PP Round"),
    ("wheel",     r"Prize Puzzle(?: Round)?"),
    # `Round ?\d`: `Round1: THING (PRIZE PUZZLE)` had no space and was absorbed (ep64010).
    # `Round: 2: PHRASE` -- a stray colon between `Round` and its number folded the round
    # into the one above (ep48773, census1 n2210, 2026-10-14).
    # `Rounds 2: BEFORE & AFTER` -- a stray plural (ep52200, census1 n2504, 2026-10-14).
    ("wheel",     r"(?:XL\s+)?Rounds?(?::[ \t]*| ?)\d+"),
    # A GENERAL form for the sponsored and slash-combined wheel rounds, added because
    # the specific patterns above missed 164 rounds whose headers sit INLINE in the
    # previous round's body -- and a missed header does not fail loudly. The text
    # stays glued to the preceding round, the task file gets no slot for it, and an
    # agent that correctly extracts the round anyway has every call DISCARDED for
    # having an unknown label. 18 calls vanished that way in ep 21949 with no gate
    # firing, which is how this was found.
    #
    # Deliberately ADDITIVE: the specific patterns are tried first and keep matching
    # exactly what they matched before, so this can only add splits, never move one.
    #
    # Two things the earlier patterns got wrong, both visible in the audit:
    #   * `Crossword/Mystery Round` (76 occurrences) -- only the OTHER slash order was
    #     covered, and the recapper writes both.
    #   * `Jackpot Round` took no sponsor prefix, though `Mystery Round` did, so
    #     `Eggland's Best Jackpot Round` and 15 other sponsors were lost.
    # The sponsor prefix also widens from 2 words to 3, for `Ticket to Paradise` and
    # `Jackpot Magic Slots`.
    #
    # `math/check.py round-headers` is the standing check; run it after touching this list.
    # It still reports the labels deliberately NOT matched here -- home-viewer
    # sweepstakes puzzles, `Repeating Classic Bonus Puzzle` flashbacks, `Next Up`
    # teasers -- which are not contestant play and must stay unsplit.
    ("wheel",     _SPONSOR + _FORMAT + r"(?:\s*/\s*" + _FORMAT + r")*\s*Round"),
]
# A trailing `#N` is DECORATION, not a different kind of round. 170 occurrences of
# `MILLION DOLLAR BONUS ROUND #3` -- the Million Dollar weeks number the bonus across the
# run -- were absorbed into the Speed-Up above purely because the whole-line `$` anchor
# ended the line before the `#3` could be consumed. It is captured INSIDE the group so the
# label stays VERBATIM: the label is the join key between a task file and an agent's
# result, and the agent reads the heading off the page as written.
# The alternation MUST be wrapped in its own group before any suffix is appended: `|` has
# the lowest precedence in a regex, so `A|B|C(?:#\d)?` attaches the suffix to C alone. That
# typo is why a first attempt at this fix left all 170 `#3` cases still absorbed.
#
# Two suffixes, both pure DECORATION rather than a different kind of round:
#   * `#N` -- `MILLION DOLLAR BONUS ROUND #3`, 170 occurrences; the Million Dollar weeks
#     number the bonus across the run.
#   * ` Round` -- `Triple Toss-Up Round`, 39 occurrences, where the pattern expects the
#     bare `Triple Toss-Up`.
# Both are captured INSIDE the group so the label stays VERBATIM, which matters because the
# label is the join key between a task file and an agent's result, and the agent reads the
# heading off the page as written.
_ROUND_RE = re.compile(
    # A WEDGE NAMED IN FRONT, slash-joined: `$10K/Puzzler Round: THE 60's` (ep86876, census1
    # n2204, 2026-10-14) -- the round was named after the wedge on it and was absorbed into
    # Round 1. A SHAPE (a stake then a slash), so it covers any heading, not just this one.
    r"^\s*((?:\$[\d,K]+[ \t]*/[ \t]*)?(?:" + "|".join(p for _, p in ROUND_PATTERNS) + r")"
    + r"(?:\s+Round)?(?:\s*/\s*[A-Za-z0-9 '&.\-]{2,40})?"
    + r"(?:\s*#\s*[\d?]+)?(?:\s+of\s+[A-Za-z0-9 ']{2,24})?"
    + r"(?:\s*\([^)\n]{0,60}\)?)?"
    # The category may follow with NO colon when it is all capitals (`Speed-Up SONG TITLE`,
    # `Round 5 THING`): 4 such headings in the whole corpus, all real rounds, one of which
    # was folded into the toss-up above it (ep773, census1 n1008, 2026-10-07). The capitals
    # lookahead is what keeps an ordinary prose line from splitting -- and it is scoped
    # case-SENSITIVE (`(?-i:...)`), because the pattern is compiled with re.I and an
    # unscoped capitals test silently matched `Speed-Up was quick today`.
    + r")\s*(?:(?::\s*|[ \t]+(?=(?-i:[A-Z0-9][A-Z0-9 '\u2019&?!.,\-/]{2,60})\s*$))(.+?))?\s*$",
    re.M | re.I,
)


def _is_header(m):
    """Accept a `_ROUND_RE` match as a heading. ONE place for both the splitter and the
    doubt detector, so they cannot disagree about what a heading is.

    The colonless form (`Speed-Up SONG TITLE`) is accepted only when the heading WORD has
    lowercase in it. Measured 2026-10-07 over 6,377 census1 episodes: the 4 real colonless
    headings are all normally cased, while the 48 all-capitals lines the same shape caught
    were not headings -- `SPEED-UP MODE` marks the switch to the speed-up INSIDE Round 4 in
    an older recap style, and `SPEED-UP AT A CRITICAL TIME` is shouted prose.
    """
    if not m:
        return False
    if m.group(2) is None:
        return True
    after = m.string[m.end(1):m.end(1) + 3].lstrip(" \t")
    if after.startswith(":"):
        return True
    return any(ch.islower() for ch in m.group(1))


def round_type(label):
    # The slash-joined wedge prefix `_ROUND_RE` accepts (`$10K/Puzzler Round`) names the
    # wedge, not the round, so it is dropped before typing.
    label = re.sub(r"^\s*\$[\d,K]+[ \t]*/[ \t]*", "", label)
    for kind, pat in ROUND_PATTERNS:
        if re.fullmatch(pat, label.strip(), re.I):
            return kind
    for kind, pat in ROUND_PATTERNS:
        if re.match(pat + r"\b", label.strip(), re.I):
            return kind
    return "unknown"


# --- headers the slicer could NOT split on: where it ADMITS DOUBT ----------------
# A body that still contains a header-shaped line almost certainly holds a round that was
# ABSORBED. A round's body runs to the next header the slicer RECOGNISES, so an
# unrecognised header does not produce a short round -- it silently extends the round
# ABOVE it, and the lost round never reaches a task file at all. Measured 2026-10-01:
# 400 such lines across 357 episodes (171 bonus, 39 Triple Toss-Up, the rest mixed).
#
# THIS DETECTOR NEVER DECIDES ANYTHING. Its output marks a round SUSPECT, so that the
# extractor is told to look harder at that prose and the validator ACCEPTS an extra round
# instead of discarding it. A false positive therefore costs one sentence in a prompt,
# which is why it is deliberately loose: the only honest job for a pattern here is
# admitting doubt, never resolving it. Resolving it is the reader's job.
#
# TWO FILTER BUGS, both found 2026-10-01 in reports/round_headers.py, and BOTH of them hid
# the single commonest absorbed round -- `MILLION DOLLAR BONUS ROUND #3`, 170 occurrences
# -- from the report whose entire purpose was to find it:
#   * it tested `_ROUND_RE` against the extracted LABEL rather than the LINE. The label
#     `MILLION DOLLAR BONUS ROUND` matches the bonus pattern; the line `...ROUND #3` does
#     not, because the pattern anchors the whole line with `$`. The line is all the slicer
#     ever sees, so the label test asks a question nothing depends on.
#   * it skipped any label `round_type()` could classify -- which is every one of them,
#     because round_type falls back to a PREFIX match and so answers "bonus" for a line
#     the slicer will not split on.
# Hence exactly ONE question is asked below: would `_ROUND_RE` split on THIS LINE?
#
# The KEYWORD is case-SENSITIVE (`Round`/`ROUND`, never `round`) and that single choice
# does most of the work, dropping the recapper's prose asides -- `It's all Elaina this
# round`, `Monica filled in most of the puzzle` -- which were otherwise the bulk of the
# output. Annotation headings that remain (`SOLE DUD OF THE ROUND`, `SWEEPSTAKES PUZZLE`)
# are left IN on purpose: an exclusion list is another chance to guess wrong and lose a
# round silently, and the cost of carrying them is a prompt line.
# DELIBERATELY LOOSER THAN THE SPLITTER. Anything after the keyword is allowed, because a
# header carrying junk the splitter cannot parse -- `$100K Bonus Round (sponsored by
# "Cookie Jam" this week)`, `MILLION DOLLAR BONUS ROUND #??`, `Final Bonus Round of S32` --
# must still be FLAGGED. If the suspect test were as strict as the splitter, those lines
# would be neither split nor flagged, which is exactly the silent absorption this whole
# change exists to make impossible. The keyword stays case-SENSITIVE, which is what keeps
# the recapper's prose asides (`It's all Elaina this round`) out.
_SUSPECT_HEAD = re.compile(
    r"^\s*([A-Z][A-Za-z0-9'\u2019&.\-/$#, ]{2,64}?"
    r"(?:Round|ROUND|Toss[- ]?[Uu]p|TOSS[- ]?UP|Up|UP|Puzzle|PUZZLE|Frenzy|FRENZY"
    r"|Puzzler|PUZZLER))"
    r"(?:[ \t]*[#(:].{0,70})?$")


# EVERY CATEGORY THE SPLITTER HAS EVER PARSED, and the point is that this list shares NO
# VOCABULARY WITH THE ROUND-NAME PATTERNS. `suspect_headers` used to be built from the same
# keywords as `_ROUND_RE`, so it inherited the splitter's blind spots and failed in exactly
# the same places -- a safety net that fails identically to the thing it protects is not a
# net. The miss that proved it: `$1K Toss- Up: PHRASE`, a hyphen followed by a space, which
# the splitter could not match AND the detector could not see, so a whole round vanished
# in silence. Keying on the CATEGORY, the other side of the colon, catches that line without
# knowing anything about hyphens or round names.
#
# Harvested from the categories `split_rounds` successfully parsed across the whole corpus,
# keeping those seen 3 or more times, so it is calibrated by the data rather than typed from
# memory. Regenerate after a splitter change with:
#     python3 -c "import json,collections; ..." over data/local/andynwof/structure.ndjson
# counting `rounds[].category`. A category appearing here does not make a line a round -- it
# makes it WORTH A READER'S ATTENTION, which is all `suspect_headers` ever claims.
_CATEGORIES = frozenset((
    '$1K SLOGAN', "(70'S) SONG LYRICS", "(70'S) SONG TITLE", "(80'S) SONG LYRICS",
    "(80'S) SONG TITLE", '(MOVIE) TITLE', "80'S FUN & GAMES", "80'S MOVIE TITLE",
    "80'S SONG LYRICS", "80'S TV TITLE", "80'S WAYW?", "A NUMBER'S GAME", 'A NUMBERS GAME',
    'ACT YOUR AGE', 'ALL ABOARD!', 'AMERICANA', 'ANOTHER PHRASE', 'AROUND THE HOUSE',
    'AROUND THE HOUSE (PRIZE PUZZLE)', 'ARTIST/SONG', 'AUTHOR/TITLE', 'BACK IN THE DAY',
    'BEFORE & AFTER', 'BEFORE & AFTER (BIGGIE ALERT)', 'BEFORE & AFTER (PRIZE PUZZLE)',
    'BEFORE & AFTER (TOP LINE NOT USED)', 'BEFORE & AFTER AGAIN', 'BEFORE AND AFTER',
    'BEST SELLER', 'BIRDBRAIN', 'BLANK', 'BODY TEMPERATURE', 'CATCH ME IF YOU CAN!',
    'CATEGORY', 'CHARACTER', 'CHARACTERS', 'CHECK THE CALENDAR', 'CHITCHAT', 'CLASSIC TV',
    'CLASSIC TV (PUZZLER)', 'CLUE', 'COLLEGE LIFE', 'COLORFUL LANGUAGE', 'DO YOU READ ME?',
    'ECALP', 'EMIT EMYHR', 'ESARHP', 'EVENT', 'EVENT (PRIZE PUZZLE)', 'EVENT (PUZZLER)',
    'EVENTS', 'EVENTS (PRIZE PUZZLE)', 'FAMILY', 'FAMOUS DUO', 'FICTIONAL CHARACTER',
    'FICTIONAL CHARACTER (PRIZE PUZZLE)', 'FICTIONAL CHARACTER (PUZZLER)',
    'FICTIONAL CHARACTERS', 'FICTIONAL CHARACTERS (PUZZLER)', 'FICTIONAL FAMILY',
    'FICTIONAL PLACE', 'FILL IN THE BLANK', 'FILL IN THE NUMBER', 'FOOD & DRINK',
    'FOOD & DRINK (BIGGIE ALERT)', 'FOOD & DRINK (PRIZE PUZZLE)',
    'FOOD & DRINK (TOP LINE NOT USED)', 'FOOD & DRINK! 😋', 'FOOD AND DRINK',
    'FOOD AND DRINK (PRIZE PUZZLE)', 'FOOD FOR THOUGHT', 'FUN & GAMES',
    'FUN & GAMES (PRIZE PUZZLE)', 'FUN AND GAMES', 'FUN AND GAMES (PRIZE PUZZLE)', 'GNIHT',
    'GNIHT GNIVIL', 'GUILTY PLEASURE', 'HAPPY HOUR', 'HEADLINE', 'HEADLINE (PUZZLER)',
    'HUMAN OR ANIMAL?', 'HUSBAND & WIFE', 'HUSBAND AND WIFE', "I'M PUZZLED", 'IN THE KITCHEN',
    'JUST DESSERTS', 'KNIRD & DOOF', 'LANDMARK', 'LANDMARK (PRIZE PUZZLE)',
    'LANDMARK (PUZZLER)', 'LANDMARKS', "LIFE'S A BEACH", 'LIVE IT UP!', 'LIVING THING',
    'LIVING THING (PRIZE PUZZLE)', 'LIVING THINGS', 'LIVING THINGS (PRIZE PUZZLE)',
    'MEET & GREET', 'MEGAWORD', 'MOST LIKELY TO', 'MOST LIKELY TO...', 'MOVIE QUOTE',
    'MOVIE TITLE', 'MOVIE TITLE (PRIZE PUZZLE)', 'NEVER HAVE I EVER', 'NEXT LINE PLEASE',
    'NICKNAME', 'OCCUPATION', 'OCCUPATION (PRIZE PUZZLE)', 'OCCUPATION (PUZZLER)',
    'OCCUPATIONS', 'OLD SCHOOL', 'ON MY PLAYLIST', 'ON THE COURT', 'ON THE MAP',
    'ON THE MAP (ONE-WORDY ALERT)', 'ON THE MAP (PRIZE PUZZLE)', 'ON THE MAP (PUZZLER)',
    'ON THE MENU', 'ON THE MENU (PRIZE PUZZLE)', 'OPPOSITES ATTRACT', 'PAM EHT NO', 'PEOPLE',
    'PEOPLE (PRIZE PUZZLE)', 'PEOPLE (PUZZLER)', 'PEOPLE (TM)', 'PERSON',
    'PERSON (PRIZE PUZZLE)', 'PERSON (PUZZLER)', 'PERSON/TITLE', 'PET LIFE', 'PET PEEVE',
    'PHRASE', 'PHRASE (BIG PUZZLE ALERT)', 'PHRASE (BIGGIE ALERT)', 'PHRASE (PRIZE PUZZLE)',
    'PHRASE (PUZZLER)', 'PHRASE (RED LETTER PUZZLE)', 'PHRASE (THREE-LINER ALERT)',
    'PHRASE (TOP LINE NOT USED)', 'PHRASE (W/ A ! AT THE END)', 'PHRASE (W/ A ? AT THE END)',
    'PHRASE (W/ AN ! AT THE END)', 'PHRASE AGAIN', 'PICK A CARD, ANY CARD', 'PLACE',
    'PLACE (PRIZE PUZZLE)', 'PLACE (PUZZLER)', 'PLACES', 'PLACES (PRIZE PUZZLE)',
    'PROPER NAME', 'PROPER NAME (PRIZE PUZZLE)', 'PROPER NAME (PUZZLER)', 'PROPER NAMES',
    'QUOTATION', 'QUOTATION (BIGGIE ALERT)', 'QUOTATION (PRIZE PUZZLE)',
    'QUOTATION (PUZZLER)', 'RETFA & EROFEB', 'RHYME TIME', 'RHYME TIME (BIG PUZZLE ALERT)',
    'RHYME TIME (BIGGIE ALERT)', 'RHYME TIME (PRIZE PUZZLE)', 'RHYME TIME (PUZZLER)',
    'RISKY BUSINESS', 'ROCK ON!', 'SAME LETTER', 'SAME LETTER (BIGGIE ALERT)', 'SAME NAME',
    'SAME NAME (TOP LINE NOT USED)', 'SAY CHEESE!', 'SEMAG & NUF', 'SGNIHT', 'SHOW BIZ',
    'SHOW BIZ (PRIZE PUZZLE)', 'SHOW BIZ (PUZZLER)', 'SHOW ME A SIGN', 'SHOW ME THE MONEY',
    'SHOWBIZ', 'SLANG', 'SLOGAN', 'SMALL TALK', 'SONG & ARTIST', 'SONG AND ARTIST',
    'SONG LYRICS', 'SONG LYRICS (BIGGIE ALERT)', 'SONG LYRICS (PRIZE PUZZLE)', 'SONG TITLE',
    'SONG TITLE (PRIZE PUZZLE)', 'SONG/ARTIST', 'SONG/ARTIST (PRIZE PUZZLE)', 'STAR & ROLE',
    'STAR & ROLE (PRIZE PUZZLE)', 'STAR & ROLE (PUZZLER)', 'STAR AND ROLE', 'STARS & ROLES',
    'TECH TALK', "THE 20'S", "THE 30'S", "THE 50'S", "THE 60'S", "THE 60'S (PUZZLER)",
    "THE 70'S", "THE 70'S (PUZZLER)", 'THE 70S', "THE 80'S", "THE 80'S (PUZZLER)", 'THE 80S',
    "THE 90'S", 'THE NEXT 50 YEARS', 'THE OFFICE', 'THING', 'THING (PRIZE PUZZLE)',
    'THING (PUZZLER)', 'THING (RED LETTER PUZZLE)', 'THINGS', 'THINGS (PRIZE PUZZLE)',
    'TITLE', 'TITLE (PRIZE PUZZLE)', 'TITLE (PUZZLER)', 'TITLE/AUTHOR', 'TITLES', 'TNEVE',
    'TRAVEL TIPS', 'TV QUOTE', 'TV TITLE', 'UP IN THE AIR', 'WAYD?', 'WAYD? (PRIZE PUZZLE)',
    'WAYW?', 'WE ARE FAMILY', 'WEATHER REPORT', 'WHAT ARE YOU DOING?',
    'WHAT ARE YOU DOING? (PRIZE PUZZLE)', 'WHAT ARE YOU WEARING?', 'WHAT THE FUN!',
    'WHAT TIME IS IT?', "WHAT'S THAT SONG?", 'WHERE ARE WE?', 'WHERE ON EARTH?',
    'WHO ARE THEY?', 'WHO IS IT?', 'WHO SAID IT?', 'WHO WINS?', 'WORDPLAY', 'WORKING OUT',
    'WTII?', 'ZIB WOHS',
))

# `<round name>: <CATEGORY>` where the tail is a category we know. The head is bounded and the
# obvious annotation heads are excluded, because `Gift Tag: NOVICA`, `MY RATING: 10!` and
# `BANKRUPT TRASH: NONE!` have the same shape and are not rounds.
_CAT_TAIL = re.compile(r"^(.{2,56}?):\s*(.{1,34})$")
_NOT_A_ROUND_HEAD = frozenset((
    "category", "cat", "bonus category", "prize", "my rating", "my grade",
    "bankrupt trash", "featured prize", "featured trip", "featured ss", "gift tag",
))


def _category_header(s):
    """True when `s` reads as `<something>: <A CATEGORY WE KNOW>`.

    The SECOND, INDEPENDENT test behind `suspect_headers`, deliberately keyed on the far side
    of the colon so that it cannot share `_ROUND_RE`'s assumptions about how a round's NAME is
    spelled. It is what makes the net stop failing wherever the splitter fails.
    """
    m = _CAT_TAIL.match(s)
    if not m:
        return False
    head, tail = m.group(1).strip(), m.group(2).strip().upper()
    if tail not in _CATEGORIES:
        return False
    low = head.lower()
    return not any(low == h or low.endswith(h) for h in _NOT_A_ROUND_HEAD)


def suspect_headers(body):
    """Header-shaped lines inside `body` that `split_rounds` did NOT split on.

    A non-empty list means this round's prose probably holds MORE THAN ONE round. Loose
    by design: the caller adjudicates, this only raises a hand.
    """
    out = []
    for line in (body or "").split("\n"):
        s = line.strip()
        if _is_header(_ROUND_RE.match(s)):
            continue
        if _SUSPECT_HEAD.match(s) or _category_header(s):
            out.append(s)
    return out


# --- html -> text ----------------------------------------------------------------
# A board row: nothing but single-character letter/blank tokens and separators, with at least
# three of them. `M A D _ _ O N` and `_ O O V E R / D _ M` match; any prose line does not,
# because prose contains multi-character words.
_BOARD_ROW = re.compile(
    r"^[ \t\xa0]*(?:[A-Z_&?'0-9\u2019]|/|\u2013|-|,|\.|!)"
    r"(?:[ \t\xa0]+(?:[A-Z_&?'0-9\u2019]|/|\u2013|-|,|\.|!)){1,}[ \t\xa0]*$")


def plain_text(content):
    """Flatten post HTML to text, keeping line breaks and dropping tables."""
    t = re.sub(r"<table.*?</table>", "\n", content, flags=re.S)
    t = re.sub(r"<script.*?</script>", "", t, flags=re.S)
    t = re.sub(r"<br\s*/?>", "\n", t)
    t = re.sub(r"</(?:p|div|h\d|li)>", "\n\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    t = unicodedata.normalize("NFKC", t)
    t = t.replace("’", "'").replace("‘", "'")
    # WHITESPACE IS COLLAPSED IN PROSE AND PRESERVED ON A BOARD ROW, because on a board row
    # the SPACING IS THE DATA. A crossword's grid encodes which word a letter belongs to, and
    # whether two words share a cell, purely in its column positions -- which the recapper
    # writes as runs of non-breaking spaces. Collapsing them destroyed the geometry before any
    # reader saw it: `MADISON` across with `DEAN` and `BOND` down came out as
    # `D B R O _ N / E O / M A D _ _ O N / N D`, from which exactly one layout is recoverable
    # and only by hand. Found by an extraction shard on ep67830. Measured at 355 posts, every
    # one a crossword.
    #
    # A BOARD ROW IS IDENTIFIED BY SHAPE, NOT BY CONTEXT: single-character letter or blank
    # tokens, which is what a WoF board line is and what a prose line never is. Prose keeps
    # its old collapsing exactly, so the splitter, the board finder and everything downstream
    # see unchanged input on every line that is not a grid.
    out = []
    for ln in t.split("\n"):
        out.append(ln.rstrip() if _BOARD_ROW.match(ln) else re.sub(r"[ \t\xa0]+", " ", ln))
    t = "\n".join(out)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


def tables(content):
    """Every <table> as a list-of-rows-of-cell-strings."""
    out = []
    for tbl in re.findall(r"<table.*?</table>", content, re.S):
        grid = []
        for row in re.findall(r"<tr.*?</tr>", tbl, re.S):
            cells = [
                html.unescape(re.sub(r"<[^>]+>", "", c)).replace("\xa0", " ").strip()
                for c in re.findall(r"<t[dh].*?</t[dh]>", row, re.S)
            ]
            if cells:
                grid.append(cells)
        if grid:
            out.append(grid)
    return out


# --- board states ----------------------------------------------------------------
# Text form: "F A N T A S T I C" / "_ _ E A S E" with " / " between words.
_BOARD_LINE = re.compile(r"^[A-Z0-9_'&@$#%.,!?:;–—/()\- ]+$")
# A CROSSWORD grid is sometimes printed with one bullet per word:
#     • H O T _ A _ E S
#     • I _
# The bullet is not part of the puzzle, and leaving it in made the line fail
# `_BOARD_LINE` so the whole grid was invisible -- ep 71006's round read as gridless
# while its grid sat in the prose. Only 4 rounds in the corpus do this, but a grid we
# already have is worth more than one we would have to source elsewhere.
_BOARD_BULLET = re.compile(r"^\s*[•▪◦·]\s*")


def looks_like_board_line(line):
    s = _BOARD_BULLET.sub("", line.strip())
    toks = s.split()
    if len(s) < 3 or not toks or len(toks) < 2:
        return False
    # A MISTYPED CELL IS LOWERCASE, and it used to lose the whole line.
    #
    # `_BOARD_LINE` admits no lowercase, so ep66852's `_ _ _ p - _ _ A` -- the DEEP-SEA
    # half of DEEP-SEA DIVER, with a lowercase p for the revealed P -- failed, and the
    # round's `board_states` kept only the DIVER line. A shard found it. That half of a
    # board carries the reveal level a toss-up buzz is measured at, so it is not cosmetic.
    #
    # Tolerate lowercase ONLY in a WHOLE SINGLE-CHARACTER token, never inside a word.
    # MEASURED over all 142,567 lines that pass the single-token test below: widening the
    # character class outright gains the real board but also admits two LEDGER lines,
    # `M & A girls: N` and `M & A boys: P`. The per-token form gains exactly ONE line --
    # the real board -- loses none, and rejects both. `letters()` and `_canon()` both
    # uppercase, so the lowercase cell reads as revealed downstream.
    if not _BOARD_LINE.match(" ".join(t.upper() if len(t) == 1 else t for t in toks)):
        return False
    # board lines are spaced out one glyph at a time
    return sum(len(t) == 1 for t in toks) / len(toks) >= 0.8


# A board line holding ONE cell -- the `?` of a FILL IN THE BLANK, or a one-letter
# word. `looks_like_board_line` rejects both (too short, too few tokens), which
# TRUNCATES the board at that line: `HARRIET / ? / STOWE` came through as `HARRIET`,
# and the S, O and W hits then looked like calls on letters not in the answer.
# Deliberately ONLY `?` and `_`, never a letter or digit. Accepting a lone LETTER
# line merged boards that were correctly separate and cost 66 answers corpus-wide
# (48,072 to 48,006) while fixing a handful -- a strictly worse trade. `?` and `_`
# are board glyphs that do not occur as a standalone line of prose.
_BOARD_CELL = re.compile(r"^[?_]$")


def looks_like_board_continuation(line):
    """A single-cell line, accepted ONLY when already inside a board block.

    Requiring that we are mid-board is what keeps a stray `?` or initial in the prose
    from opening one.
    """
    return bool(_BOARD_CELL.match(line.strip()))


def board_from_text(lines):
    """Join spaced-out board lines into canonical 'WORD WORD' form."""
    words, cur = [], []
    for line in lines:
        # A crossword grid's per-word bullet is not part of the puzzle. It must be
        # dropped HERE as well as in looks_like_board_line, or it lands inside the
        # canonical board string as a glyph.
        for tok in _BOARD_BULLET.sub("", line.strip()).split():
            if tok == "/":
                if cur:
                    words.append("".join(cur))
                    cur = []
            else:
                cur.append(tok)
        if cur:
            words.append("".join(cur))
            cur = []
    return " ".join(w for w in words if w)


def board_from_grid(grid):
    """A board rendered as a one-glyph-per-cell HTML table."""
    words, cur = [], []
    for row in grid:
        for cell in row:
            c = cell.strip()
            if not c:
                if cur:
                    words.append("".join(cur))
                    cur = []
            else:
                cur.append(c)
        if cur:
            words.append("".join(cur))
            cur = []
    return " ".join(words)


def is_board_grid(grid):
    cells = [c for row in grid for c in row]
    return bool(cells) and all(len(c.strip()) <= 1 for c in cells) and any(
        c.strip() for c in cells
    )


# The recaps close most rounds with a STANDINGS line -- `M&M: $2,050 / Pauls: $0 /
# J&B: $14,900 cash & trip` -- which is the game's state after that round: what each
# player has BANKED, and what they are holding. It is the only cross-round record the
# recaps keep, and parsing it deterministically (rather than asking an agent) makes it
# an INDEPENDENT oracle, the way the penalty box already is: a check the extraction
# cannot satisfy by agreeing with itself.
#
# Parsed from the TAIL only. Two earlier attempts scanned the whole body and were
# abandoned as unsound, because a play-by-play line is also `Name: ...` and a regex
# cannot tell the `WC` in a holding from the `WC` in "(WC lost)".
# 2026-10-19: a name may carry a HYPHEN (`Carol-Lyn` parsed as `Lyn`), and up to two
# ALL-CAPS words may sit before the figure (`Parkers: DESERVING $2K GOOSEEGG`, `Cat: FINAL $1K
# GOOSEEGG OF SEASON`), which dropped the entry and left the line one player short.
_PRE = r"(?:[A-Z]{2,}\s+){0,2}"
_STAND_RUN = re.compile(
    r"((?:[A-Z][A-Za-z'&.\- ]{1,22}:\s*" + _PRE + r"(?:\$[\d.,]+K?|NIL|NADA|ZIP|NOTHING|PARTING GIFTS)[^|/\n]{0,34}"
    r"\s*(?:\||/)\s*){1,3}"
    r"[A-Z][A-Za-z'&.\- ]{1,22}:\s*" + _PRE + r"(?:\$[\d.,]+K?|NIL|NADA|ZIP|NOTHING|PARTING GIFTS)[^|/\n]{0,34})")
_STAND_ENTRY = re.compile(
    r"([A-Z][A-Za-z'&.\- ]{1,22}):\s*" + _PRE + r"(\$[\d.,]+K?|NIL|NADA|ZIP|NOTHING|PARTING GIFTS)([^|/\n]{0,34})")
_HOLDING = re.compile(r"\b(WC|MDW|FS|DP)\b")
# The first entry in a run can pick up the sentence that precedes it ("They solve it.
# M&M: $2,050"), so a name is trimmed to the trailing run of name-ish words.
_NAME_TAIL = re.compile(r"([A-Z][A-Za-z'&.\-]*(?:\s*&\s*[A-Z][A-Za-z'&.\-]*)*)\s*$")
# `PARTING GIFTS`: before S20 a contestant who finished with $0 got parting gifts and no cash
# (history wiki, Season 20 changes: "Contestants who finish with $0 are now given $500 cash
# instead of parting gifts"), so it reads as $0 -- flagged, and `games.py` takes it only pre-S20
_ZERO = ("NIL", "NADA", "ZIP", "NOTHING", "PARTING GIFTS")


def _money(raw):
    """`$1K` is a thousand, not one -- the recaps abbreviate constantly."""
    if raw.upper() in _ZERO:
        return 0
    t = raw.replace("$", "").replace(",", "")
    if t.upper().endswith("K"):
        return int(round(float(t[:-1]) * 1000))
    return int(round(float(t)))


def parse_standings(body):
    """[{player, cash, holdings, prize}] after this round, or [] if none is printed.

    `cash` is what the player has BANKED -- solving is the only way it grows. `holdings`
    are the wheel-ledge instruments they carry; `prize` is a named prize banked earlier.
    """
    runs = _STAND_RUN.findall(body or "")
    if not runs:
        return []
    tail = runs[-1]
    out = []
    for m in _STAND_ENTRY.finditer(tail):
        name = _NAME_TAIL.search(m.group(1).strip())
        if not name:
            continue
        # "Others: $3K each" and "Other couples: $2K" are a SUMMARY of the remaining
        # players, not a player. Treating them as one invents a contestant who holds
        # whatever the line mentions.
        if re.match(r"(others?|other\s|everyone|the rest|all)\b",
                    name.group(1), re.I):
            continue
        note = m.group(3)
        holdings = sorted(set(_HOLDING.findall(note)))
        # `{1,20}` and NOT `{2,20}`: the old bound needed THREE characters, so any prize
        # abbreviated to two letters was missed -- `Craig: $12,900 cash & HI` parsed with
        # prize None. That mattered because G8 excludes a prize-carrying entry from its
        # cash comparison, and this one slipped through: Craig won $300 plus a $7,600
        # Maui trip, his standings folded both, and G8 reported him banking $7,900 more
        # than his calls explain. A false failure, from two characters.
        # `.` is allowed because abbreviations carry them -- `cash & C.R.` for Costa Rica,
        # `cash & St. Maarten`, `cash & L.A.` -- and excluding it left those with no prize
        # at all, which is another false G8 failure. Over-capture is bounded: _STAND_ENTRY
        # already caps the note at 34 characters, and the prize NAME is not used for
        # gating, only its PRESENCE, so a truncated or slightly long label costs nothing.
        prize = re.search(r"cash\s*&\s*([A-Za-z'][A-Za-z'. ]{1,20})", note)
        label = prize.group(1).strip() if prize else None
        if label:
            # "cash & Bali WC" names the prize Bali and a holding, not a prize "Bali WC".
            label = _HOLDING.sub("", label).strip() or None
        # `Sam & Cheryl: $1K each`, `Men: $500 GOOSEEGG EACH`, `Both women: $2K apiece` name a
        # GROUP with one figure apiece; flagged so a reader of the line can expand it
        each = bool(re.search(r"\b(each|apiece)\b", note, re.I))
        pg = m.group(2).upper() == "PARTING GIFTS"
        out.append({"player": name.group(1).strip(), "cash": _money(m.group(2)),
                    "holdings": holdings, "prize": label, **({"each": True} if each else {}),
                    **({"parting_gifts": True} if pg else {})})
    return out


def find_board_blocks(text):
    """Board-ish lines, collapsed into one canonical board each.

    A thin wrapper over `find_board_spans` so the two views of the same parse cannot
    drift. Callers that need to know WHERE in the prose a board sat -- to read the
    narration between two reveal states, which is what a toss-up buzz is -- use the
    spans version. The boards themselves are COMPACTED (`HOWL_NG ___D`) while the body
    holds them spaced (`H O W L _ N G`), so a caller cannot recover the position by
    searching for the returned string.
    """
    return [b for b, _lo, _hi in find_board_spans(text)]


def find_board_spans(text):
    """[(canonical board, first line index, last line index)] for each board block.

    A puzzle occupies several board LINES and the recaps often put a blank line
    between them, so a blank does NOT end a board -- only a line of prose does.
    Splitting on blanks was wrong: it chopped "FRUIT CUP" into "_R__T" and "___" as
    if they were two separate puzzles, which breaks both answer extraction and the
    equal-length invariant that pairs a before-board with its after-board.
    """
    lines = text.split("\n")

    def next_is_board(i):
        """Does a real board line follow, ignoring blanks? Decides whether a lone
        cell OPENS a block -- `A / GOOD / V_BE` must not lose its first word."""
        for nxt in lines[i + 1:]:
            if not nxt.strip():
                continue
            return looks_like_board_line(nxt)
        return False

    blocks, cur, lo = [], [], None
    for i, line in enumerate(lines):
        cell = looks_like_board_continuation(line)
        if looks_like_board_line(line) or (cell and (cur or next_is_board(i))):
            if not cur:
                lo = i
            cur.append(line)
        elif not line.strip():
            continue                      # a blank line does not end a board
        else:
            if cur:
                blocks.append((board_from_text(cur), lo, i - 1))
                cur, lo = [], None
    if cur:
        blocks.append((board_from_text(cur), lo, len(lines) - 1))
    return [(b, lo, hi) for b, lo, hi in blocks
            if "_" in b or len(b.replace(" ", "")) >= 6]


def board_len(board):
    """Character length of a board ignoring word gaps, for comparing reveal states."""
    return len(re.sub(r"\s+", "", board))


def is_complete(board):
    """A board with nothing hidden IS the answer."""
    return "_" not in board and bool(re.search(r"[A-Z]", board))


# --- penalty box -----------------------------------------------------------------
_ENTRY = re.compile(r"([A-Z])\s*\(([^)]+)\)")


def parse_penalty_box(grid):
    """{round_label: {'duds': [(letter, player)], 'lats': [...], ...}} or None."""
    if not grid or "PENALTY BOX" not in (grid[0][0] or "").upper():
        return None
    headers = [h.strip().lower() for h in grid[0][1:]]
    out = {}
    for row in grid[1:]:
        if not row or not row[0].strip():
            continue
        label, rec = row[0].strip(), {}
        for h, cell in zip(headers, row[1:]):
            cell = (cell or "").strip()
            if h.startswith("dud"):
                rec["duds"] = _ENTRY.findall(cell)
            else:
                rec[h] = [x.strip() for x in cell.split(",") if x.strip()]
        out[label] = rec
    return out


# --- the INLINE penalty box ------------------------------------------------------
#
# THE MISS ORACLE WAS NEVER A SOURCE LIMIT. IT WAS A PARSER GAP, AND IT COST 68% OF THE
# CORPUS ITS ONLY INDEPENDENT CHECK ON MISSES.
#
# `parse_penalty_box` reads an HTML TABLE whose first cell says PENALTY BOX. Most episodes
# do not use one -- they print the same ledger INLINE, per round, as `DUDS: N (Steve), I
# (Tammy)`. MEASURED over all 6,394 episodes: 1,982 (31.0%) have a parsed table, **4,357
# (68.1%) print a real inline ledger that nothing read**, and only 55 (0.9%) print no miss
# ledger at all. So "~70% of rounds have no independent miss check" -- repeated in this
# project's docs for weeks as a property of the SOURCE -- was a property of this parser.
#
# The two formats are almost perfectly MUTUALLY EXCLUSIVE: exactly ONE episode carries both,
# so the two parsers cannot be cross-validated against each other and G3/G4 are the check.
#
# CASE-SENSITIVE ON PURPOSE, AND THIS IS THE WHOLE TRAP. A case-insensitive `LaTs?` matches
# the "Lat" of **Lateefah, Latisha and Latanya** -- contestant names -- which manufactured
# 5,820 phantom ledger lines on the first attempt. The recapper writes `DUD`/`DUDS`, `LaT`
# and `DQ` in exactly those casings, so the pattern requires them.
_LEDGER_HEAD = re.compile(
    r"^[ \t]*((?:SOLE|AIRED|CRITICAL|NON-?BANKRUPT)?[ \t]*"
    r"(?:DUDS?|LaTs?|DQs?)(?:[ \t]+[A-Z][A-Za-z\- ]{0,18})?)[ \t]*:[ \t]*(.+)$", re.M)
# `I (Tammy)`, and a RUN of letters sharing one parenthesis: `Y, R (both by M & H)` is TWO
# duds, not one. Requiring each letter to carry its own parens dropped the Y silently.
_LEDGER_PAIR = re.compile(r"((?:\b[A-Z]\b[ \t]*,[ \t]*)*\b[A-Z]\b)[ \t]*\(([^)]+)\)")
# The parenthesis is not always a bare name. `both by M & H`, `all by Jasmin`, `Hollie
# before S-U`, `Annie in S-U` all appear, and the qualifier wrecks `first_name` -- which is
# how a dud came to be attributed to a player called `h`.
# The qualifier words need a WORD BOUNDARY: without one, `all` ate the start of `Allison`
# (leaving `ison`), `Allens` (`ens`) and `Bothwell` (`well`) -- 10 census1 G4 failures
# blamed on players who do not exist. Found 2026-10-07.
_LEDGER_WHO = re.compile(r"^(?:(?:both|all|each)\b[ \t]*)?(?:by\b[ \t]+)?(.*?)"
                         r"(?:[ \t]+(?:before|after|in|during|on)\b.*)?$", re.I)


def _ledger_who(raw):
    """The player out of a parenthesis that may carry a qualifier."""
    m = _LEDGER_WHO.match((raw or "").strip())
    who = (m.group(1) if m else raw or "").strip(" ,.;")
    return who or (raw or "").strip()


def parse_inline_penalty_box(rounds):
    """{round_label: {'duds': [(letter, player)], 'lats': [...], 'dqs': [...]}} or None.

    Same shape as `parse_penalty_box`, so G3 and G4 need no change to consume it.

    A LETTER IS ONLY EVER TAKEN FROM A `LETTER (player)` PAIR. Three real shapes would
    otherwise poison the oracle, and a WRONG dud is worse than a missing one because it
    fails a correct extraction:
      * `LaTs: 2 (Steve)` is a COUNT in the parens position, not a letter;
      * `SOLE LaT: Althea` names a player and no letter at all;
      * `SOLE DQ: Lizanne's T repeat` is a description, and its `T` is not a dud.
    So `dqs` and `lats` keep the raw text and only a DUD head contributes letters.
    """
    out = {}
    for r in rounds or []:
        label = r.get("label")
        if not label:
            continue
        rec = {}
        for m in _LEDGER_HEAD.finditer(r.get("body") or ""):
            head, val = m.group(1).strip().upper(), m.group(2).strip()
            if "DUD" in head:
                pairs = []
                for letters, who in _LEDGER_PAIR.findall(val):
                    ls = re.findall(r"\b([A-Z])\b", letters)
                    # `L, N (Tonya and Johnny, respectively)` pairs the letters with the
                    # names IN ORDER (census1 n26, ep549): read as one shared parenthesis
                    # it blamed both duds on "Tonya and Johnny". When the counts disagree
                    # the entry is DROPPED -- a missing dud costs coverage, a misattributed
                    # one fails a correct extraction.
                    if re.search(r"\brespectively\b", who, re.I):
                        names = [n.strip() for n in re.split(
                            r"\s*,\s*|\s+and\s+|\s*&\s*",
                            re.sub(r",?\s*respectively\b.*", "", who, flags=re.I)) if n.strip()]
                        if len(names) == len(ls):
                            pairs.extend((l.upper(), _ledger_who(n)) for l, n in zip(ls, names))
                        continue
                    # A run sharing one parenthesis is several duds by the same player.
                    for l in ls:
                        pairs.append((l.upper(), _ledger_who(who)))
                if pairs:
                    rec.setdefault("duds", []).extend(pairs)
            elif "LAT" in head:
                rec.setdefault("lats", []).append(val)
            elif "DQ" in head:
                rec.setdefault("dqs", []).append(val)
        if rec:
            out[label] = rec
    return out or None


# A TEAM EPISODE, derived from the STANDINGS rather than from prose (2026-10-01).
#
# WHY THIS IS NOT A PROSE PATTERN. The house minimum is per CONTESTANT, so a two-person
# team is paid double, and `validate_extraction._TEAM_MIN` used to find that out by
# searching each round's prose for the words "team minimum". Measured over the corpus,
# **663 episodes (10.4%) are team weeks and only 3 of them say it** — one shard found a
# $2,000 team floor applied with no wording at all, which no pattern however widened can
# see. So the floor was wrong by $1,000 on hundreds of episodes whenever the recapper did
# not happen to use the phrase.
#
# The signal is structural and already parsed: a team episode's CONTESTANTS are teams, and
# `parse_standings` returns their names. `S & D`, `A&B`, `Callahans`, `Flahertys`,
# `Thompsons` are teams; `Liz`, `Austin`, `Erika` are not. That is a property of the
# EPISODE, decided once, rather than a phrase a given round may or may not contain.
#
# Validated against 13 team weeks that extraction shards identified independently: 11 are
# found. The two misses name individual contestants in their standings (`Jamie`, `John`,
# `Marisa`), so they are not recoverable from names at all — and a missed team week falls
# back to the solo floor, which is the pre-existing behaviour rather than a new error.
_TEAM_AMP = re.compile(r"&|\s(?:and|\+)\s", re.I)
_TEAM_PLURAL = re.compile(r"^[A-Z][A-Za-z'’\-]{2,}(?:s|es)$")


def standings_roster(rounds):
    """Every contestant name the episode's standings lines name, across all rounds."""
    names = set()
    for r in (rounds or []):
        for s in parse_standings(r.get("body") or r.get("prose") or ""):
            n = (s.get("player") or "").strip()
            if n:
                names.add(n)
    return names


def is_team_episode(rounds):
    """True when this episode's CONTESTANTS are teams (couples, families, pairs).

    Requires TWO team-shaped names, or one of each shape, so a single plural nickname in an
    otherwise solo episode cannot convict it.
    """
    names = standings_roster(rounds)
    if not names:
        return False
    amp = {n for n in names if _TEAM_AMP.search(n)}
    plural = {n for n in names if _TEAM_PLURAL.match(n)}
    return len(amp) >= 2 or len(plural) >= 2 or bool(amp and plural)


# --- the gate --------------------------------------------------------------------
def reveal(answer, called):
    """Board as it should read after `called` letters, given the full answer."""
    called = {c.upper() for c in called}
    out = []
    for ch in answer.upper():
        if ch.isalpha():
            out.append(ch if ch in called else "_")
        else:
            out.append(ch)
    return "".join(out)


def _canon(board):
    """Collapse whitespace/punctuation differences so two boards are comparable."""
    b = unicodedata.normalize("NFKC", board.upper())
    b = b.replace("’", "'").replace("‘", "'")
    b = b.replace("–", "-").replace("—", "-")
    b = re.sub(r"[^A-Z0-9_'&$#%.,!?:;/()\- ]", " ", b)
    return re.sub(r"\s+", " ", b).strip()


def gate(answer, called, observed_board):
    """Does `called` applied to `answer` reproduce the board the recap printed?

    Returns (ok, diagnostics). A False means the parse is not trustworthy and the
    puzzle should be dropped — never patched up.
    """
    expected = _canon(reveal(answer, called))
    observed = _canon(observed_board)
    diag = {"expected": expected, "observed": observed}

    if expected == observed:
        return True, diag

    # Same letters in the same places, differing only in spacing/punctuation?
    e = re.sub(r"[^A-Z_]", "", expected)
    o = re.sub(r"[^A-Z_]", "", observed)
    diag["letters_only_match"] = e == o
    if e == o:
        return True, diag

    if len(e) == len(o):
        diag["mismatch_positions"] = [i for i, (a, b) in enumerate(zip(e, o)) if a != b]
        # A letter revealed on the board that we never recorded as called
        diag["missed_calls"] = sorted(
            {o[i] for i in diag["mismatch_positions"] if o[i] != "_"}
        )
        # A letter we think was called that the board does not show revealed
        diag["phantom_calls"] = sorted(
            {e[i] for i in diag["mismatch_positions"] if e[i] != "_"}
        )
    else:
        diag["length_mismatch"] = (len(e), len(o))
    return False, diag


def split_rounds(text):
    """Slice a recap into rounds: [{label, type, category, body}].

    `body` is the prose for that round — the raw material a later extraction pass
    reads to recover the ordered letter calls.
    """
    marks = [m for m in _ROUND_RE.finditer(text) if _is_header(m)]
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        label = m.group(1).strip()
        out.append({
            "label": label,
            "type": round_type(label),
            "category": (m.group(2) or "").strip() or None,
            "body": text[m.end():end].strip(),
        })
    # Absorption is now SELF-DECLARING. A round whose body still holds a header-shaped
    # line is flagged here rather than quietly presented as one round, because the
    # alternative -- the round above silently growing to swallow it -- is the single way
    # this pipeline loses whole rounds without any gate firing. See `suspect_headers`.
    for r in out:
        r["suspect_headers"] = suspect_headers(r["body"])
    return out


# --- episode air date ------------------------------------------------------------
# The post date is when Andy WROTE the recap, which for a Retro Recap can be decades
# after the episode aired. The air date is in the title. Getting these two confused
# silently mislabels the era of every retro recap, and breaks any join to another
# source, so the air date is parsed explicitly and never inferred from the post date.
_MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"], 1)}

_TITLE_DATE = re.compile(
    r"(" + "|".join(_MONTHS) + r")\s+(\d{1,2}),?\s+(\d{4})", re.I)


def episode_date(title):
    """'WoF Retro Recap: June 20, 1995' -> '1995-06-20'. None if absent."""
    m = _TITLE_DATE.search(title or "")
    if not m:
        return None
    mon = _MONTHS[m.group(1).lower()]
    day, year = int(m.group(2)), int(m.group(3))
    if not (1 <= day <= 31 and 1980 <= year <= 2100):
        return None
    return f"{year:04d}-{mon:02d}-{day:02d}"


# --- matching a prose answer against a board -------------------------------------
# Recaps usually do NOT print a finished board; they print a partially revealed one
# and write the answer out in the prose. The board is then a CONSTRAINT the answer
# must satisfy -- same letter count, and every revealed letter in the right place --
# which turns "which caps run is the answer" from a guess into a check.

# Puzzle answers carry punctuation, and every character MISSING from this class
# silently truncates the candidate so it can never match the board's length:
#   "? PASTRY ? KISS ? ACCENT ? GUIANA"  (FILL IN THE BLANK) fragmented at each ?
#   "BOATS, BEACHES, BARS, & BALLADS"    (SAME LETTER) fragmented at each comma
#   "SPIDER-MAN: BRAND NEW DAY"          truncated at the colon
# Over-capturing is harmless -- a wrong candidate simply fails board_matches -- while
# under-capturing loses the answer outright. So keep this class generous.
# TWO patterns, and both are needed -- using only one loses answers either way.
#
# NARROW stops at , . ? : ; so it recovers the answer cleanly when the recap runs
# straight on into more prose. WIDE spans that punctuation, which is the only way to
# catch answers that CONTAIN it: "BOATS, BEACHES, BARS, & BALLADS",
# "SPIDER-MAN: BRAND NEW DAY", "? PASTRY ? KISS ? ACCENT ? GUIANA".
#
# Widening alone was tried and made things WORSE -- 973 fewer answers -- because a
# greedy run swallows the answer plus trailing prose and the exact string stops being
# a candidate. So emit both and let board_matches choose; extra candidates are free,
# a missing one is not.
# A caps run may CONTAIN a digit but must not END on one. Ending on a digit let a
# trailing number from the surrounding prose attach to the answer:
#   "Jason drinks some SPARKLING WINE... 2-for-2"    -> "SPARKLING WINE... 2"
#   "I was SHOWCASING MY SKILLS 1 1/2 years ago"     -> "SHOWCASING MY SKILLS 1 1/2"
# Both were caught by the board check, since neither trailing fragment is on the board.
# Safe to require: across all 47,761 answers exactly TWO end in a digit, and they are
# these two.
# `#` IS PART OF THE ANSWER. A number puzzle displays `##` cells rather than the digits,
# so `ALI BABA AND THE ## THIEVES` is the puzzle as it stood, and the number is a SEPARATE
# bonus the contestant says afterwards ("correctly said 40 for the missing number").
# Excluding `#` broke the run in two and the joiner glued the halves into
# `ALI BABA AND THE THIEVES`, an answer one word short of its own board. 49 rows.
_CAPS_RUN_NARROW = re.compile(r"[A-Z#][A-Z0-9#'’&\- ]{2,}[A-Z#]")
_CAPS_RUN_WIDE = re.compile(r"[A-Z?#][A-Z0-9#'’&.,?!:;/\-\u2013\u2014 ]{2,}[A-Z#!?.]")


def letters_only(s):
    return re.sub(r"[^A-Z]", "", (s or "").upper())


def revealed_count(board):
    """How many cells the board actually shows. The STRENGTH of `board_matches`.

    Matching a prose candidate against a board is a CHECK rather than a guess only
    because the revealed letters pin it down. With nothing revealed the board
    constrains the candidate's LENGTH and nothing else, which on a short puzzle is no
    constraint at all -- measured against the independent Angelfire transcription,
    every bonus answer resting on a zero-reveal board was wrong (2 of 2), against
    1-3% for boards showing anything.
    """
    return len(re.findall(r"[A-Z0-9]", (board or "").upper()))


def board_matches(board, candidate):
    """Could `candidate` be the answer to this partially revealed `board`?"""
    # `#` is KEPT on both sides. A number puzzle shows `#` per digit, and that cell is a
    # real board position, so a candidate carrying `##` must line up against a board that
    # shows `##` -- and one that does NOT must not. Stripping `#` let `#1 SONG OF THE
    # YEAR` match a board reading `S_N_ __ THE YE_R`, which has no number cell at all.
    b = re.sub(r"[^A-Z0#]", "", board.upper().replace("_", "0"))
    # A FILL IN THE BLANK answer writes its blank as "?", and that blank still
    # OCCUPIES a board position (rendered "_"). Dropping it made the candidate
    # shorter than the board and no such answer could ever match.
    c = re.sub(r"[^A-Z0#]", "", candidate.upper().replace("?", "0"))
    if len(b) != len(c) or not c:
        return False
    return all(x == "0" or x == y for x, y in zip(b, c))


# A single-letter capital WORD ("I", "A") immediately before a caps run, optionally
# with one of Andy's lowercase parentheticals wedged between. He habitually weaves the
# answer into his own sentence -- "I (may) NEED MORE BANDWIDTH", "I (already) FOUND A
# NEW JOB" -- and both caps-run patterns need four characters, so the leading word is
# never captured as a run at all and the join below has nothing to join it to. The
# whole answer is then one letter short of its board and gets rejected.
_LEADING_WORD = re.compile(r"(?<![A-Za-z])([IA])\s+(?:\([^)]{0,20}\)\s+)?(?=[A-Z])")


# Andy appends a nostalgia puzzle to the END of a round's write-up -- "Puzzle of the
# Week", a "Classic Bonus Puzzle", a dated "Blast From The Past (1990)". It belongs to
# no round, but the answer harvester reads it as the round's own, giving 105 rounds a
# SECOND answer that nothing played for. An agent handed two answers may then match
# calls against the wrong one, which is what produced a contradicted round.
#
# Deliberately NOT matched: a bare "BLAST FROM THE PAST for $4,900", which in some eras
# is a real segment actually played. The forms below are the trailing, unplayed ones.
# Found by ENUMERATING the corpus rather than guessing: every phrase that introduces a
# dated puzzle. The first pass covered only "Classic Bonus Puzzle" and missed "Bonus
# Puzzle Flashback", which is the MOST common of the four at 73 occurrences.
# The SPONSOR-NAMED home-viewer puzzles belong here too, and did not use to. They are
# printed after a round's standings, played by nobody on stage, and their BOARD was
# landing in the host round: ep 148525's Crossword round had exactly ONE board,
# `G__AT TA_T_ H_A_T H_A_THY`, which is the Honey Nut Cheerios puzzle. That is worse
# than having no board, because a gridless round then looks grid-verified and G1 would
# fail it against letters it never held.
#
# Deliberately NOT generalised to "<words> Puzzle": `Prize Puzzle` and `Cashpot Puzzle`
# are REAL rounds actually played, so the keyword has to be one only the home-viewer
# puzzles use.
_TRAILING_FILLER = re.compile(
    r"(Bonus Puzzle Flashback|Classic Bonus Puzzle|Puzzle of the Week"
    r"|Retro Clip|WHEEL Memory of the Week|BR Blast From The Past"
    r"|Blast From The Past \(\d{4}\)"
    # ANCHORED to a line start. Unanchored, and with re.I in force, the optional
    # sponsor-prefix words match lowercase too and creep BACKWARDS over the preceding
    # sentence -- "x. SH Sweepstakes Puzzle" cut from position 0 and took the round's
    # last words with it. These headers always begin a line, so `^` both fixes that and
    # is a truer description of the form.
    r"|^(?:[A-Z][\w'&\-]*\s+){0,3}(?:Sweepstakes|Promotional|MMS)\s+Puzzle"
    r"|^(?:Honey Nut Cheerios|V8 Special)\s+Puzzle)", re.I | re.M)


def strip_trailing_filler(body):
    """A round's prose with any appended nostalgia or home-viewer puzzle removed.

    TWO CUTS, and the second one needs no sponsor vocabulary at all.

    The keyword list above enumerates home-viewer puzzle names, and its own comment explains
    why it cannot generalise to `<words> Puzzle`: `Prize Puzzle` and `Cashpot Puzzle` are real
    rounds. Enumerating sponsors is the treadmill, and it duly missed a family -- `pogo Instant
    Solve`, `Holland America Puzzle of the Night`, `LG Instant Solve`, `Chumba Casino Instant
    Solve` -- whose printed BOARDS were therefore attributed to
    the round above, so that round's board set held two different puzzles.

    The second cut uses `_category_header`: a line whose colon-tail is a CATEGORY WE KNOW means
    a new PUZZLE starts there. That is exactly the right cut point for board extraction, and it
    distinguishes precisely the thing a keyword list cannot -- a ledger line like
    `DUDS BEFORE SPEED-UP: T (Nicole), L (Ellen), N (Jeff)` has a tail that is not a category,
    so it is left alone and the round keeps its dud list and standings.

    A body never contains its OWN header (`split_rounds` consumes it), and any header the
    splitter recognised became a boundary. So a category-tailed line INSIDE a body is a
    home-viewer puzzle, an archival puzzle, or a round the splitter missed -- and in all three
    cases the boards after it are not this round's.
    """
    body = body or ""
    cut = len(body)
    m = _TRAILING_FILLER.search(body)
    if m:
        cut = m.start()
    pos = 0
    for line in body.split("\n"):
        if pos >= cut:
            break
        if _category_header(line.strip()):
            cut = pos
            break
        pos += len(line) + 1
    return body[:cut]


# A CONTESTANT'S WRONG GUESS IS PRINTED IN CAPS RIGHT BESIDE THE ANSWER, and it fits the
# board, because the board is blank exactly where the guess is wrong. census1 readers found
# three such hint answers in 710 episodes (2026-10-04): `Fawn misses w/ GETTING WARPED UP`
# for WARMED, `she just missed w/ TARI SPELLING BEE` for TORI, and `blows the $6,100 solve
# by one letter with ... "THE FEAR"` for BEAR. A run introduced by a miss cue is never a
# candidate. Where the right answer is not printed at all (TORI), the round then gets NO
# answer, which a reader fills, rather than a wrong one that every gate would trust.
_WRONG_GUESS_CUE = re.compile(
    r"(?:\bmiss(?:es|ed)?|\bblows|\bblew|\bwhiffs?|\bbotch(?:es|ed)?|\bflubs?)\b"
    r"(?:(?!\bw/|\bwith\b)[^.\n]){0,45}?(?:\bw/|\bwith)\s+[\"\u201c']?(?:[A-Z][\w\-']*[ \t]+){0,4}[\"\u201c']?$",
    re.I)
# NOT `answer of` / `guess of`: tried and measured, they caught `the RIGHT answer of PIZZA
# PARLOR` and dropped ~100 correct answers. Only a MISS verb marks a guess as wrong.


def answer_candidates(body, boards, max_join=3):
    """Caps runs in the prose, plus short joins of adjacent runs.

    The join exists because a recap can break the answer across a parenthetical --
    "THE STAR(s) OF THE SHOW" arrives as two runs that must be rejoined.
    """
    prose = body
    for b in boards:
        prose = prose.replace(b, " ")
    prose = "\n".join(
        ln for ln in prose.split("\n")
        if not (ln.strip() and
                sum(len(t) == 1 for t in ln.split()) / max(len(ln.split()), 1) >= 0.8)
    )
    runs, guesses = [], set()
    for rx in (_CAPS_RUN_NARROW, _CAPS_RUN_WIDE):
        for m in rx.finditer(prose):
            t = m.group(0).strip().strip(",;:")
            if _WRONG_GUESS_CUE.search(prose[max(0, m.start() - 120):m.start()]):
                guesses.add(t)
            elif t and t not in runs:
                runs.append(t)
    runs = [t for t in runs if t not in guesses]
    out = list(runs)
    for n in range(2, max_join + 1):
        for i in range(len(runs) - n + 1):
            out.append(" ".join(runs[i:i + n]))
    # Re-attach a leading "I"/"A" where the prose actually shows one before a
    # candidate. Anchored on the candidate rather than generated blindly, so this
    # cannot invent a prefix: measured +13 answers, +2 ambiguous, and NOT ONE
    # previously-found answer lost. The board still has to accept the result.
    for m in _LEADING_WORD.finditer(prose):
        rest = prose[m.end():]
        for c in list(out):
            if rest.startswith(c):
                out.append(m.group(1) + " " + c)
    return out


# --- the Speed-Up round hides under a plain "Round N" label ----------------------
# The final round is played differently: the wheel gets one last spin and then play
# ROTATES after every call, hit or miss. So the turn-accounting rule that defines a
# normal wheel round ("you keep calling until something ends your turn") does NOT
# hold there, and applying it flags correct extractions as broken.
#
# Recaps usually label it "Speed-Up", but 1,360 rounds -- about 5% -- just call it
# "Round 4" or "Round 5". Those must be retyped from CONTENT, or they poison both the
# turn-accounting gate and the count of rounds that carry reliable miss data.
_SPEEDY = re.compile(r"final spin|speed[- ]?up", re.I)
_SU_CALL_LINE = re.compile(
    r"^\s*([A-Z][A-Za-z.'\- ]{1,20}):\s*(?:\d\s+)?([A-Z])(?:'s)?\s*(\(DUD\))?\s*$", re.M)


def looks_like_speed_up(body):
    """Content signature of a Speed-Up: a final-spin mention, or a rotation list."""
    return bool(_SPEEDY.search(body or "")) or len(_SU_CALL_LINE.findall(body or "")) >= 3


# The explicit HAND-OFF wording, where a round's puzzle passes into speed-up mode
# partway through. Includes a bare `SPEED-UP` at the END of a call line, which is how
# the recapper marks it inline: `Marc: $1,200 S pair, 2 I's, $300 P, SPEED-UP`.
# A FOURTH phrasing-independent attempt was tried on 2026-09-29 and ABANDONED, like the
# three before it. Four agents each found a `Round 4` typed `speed_up` that holds a wheel
# phase and carries no flag (eps 149264, 152399, 160534, 166405), and every one announces
# the handoff through the FINAL SPIN rather than the words "Speed-Up": `Final Spin Amount:
# $1,500`, `the $1,500 Final Spin sweep`, `final spin time`, `the SPEED-UP bell sounds`.
#
# Matching those took the corpus-wide count from 971 to 1,885 -- it nearly DOUBLED -- and
# narrowing to boundary-looking forms only brought it to 1,622, still +651 rounds for 3 of
# the 4 known catches. The reason is structural, not a matter of a better regex:
#
#   * `Final Spin Amount:` is a standard HEADER FIELD in modern recaps, present in
#     essentially every speed-up round. It is boilerplate, not an event.
#   * `leftover consonants worth $N` IS the speed-up RATE statement, so it tests "is this
#     a speed-up" rather than "did a wheel phase precede".
#   * a retrospective `final spin` sits LATE in the body, so every one of the round's own
#     speed-up call lines precedes it and `_CALL_LINE` fires -- the wheel-phase
#     discriminator stops discriminating exactly when the marker is late.
#
# So the flag stays a HINT, as the docstring says and as the spec tells agents. Agents have
# caught every missed case by reading the prose, which is the right division of labour: the
# handoff is written a dozen ways and only some of them are events.
_CALL_LINE = re.compile(
    r"^\s*([A-Z][A-Za-z.'\- ]{1,20}):\s*(?:\d\s+)?([A-Z])(?:'s)?\s*(\(DUD\))?\s*$", re.M)


def looks_like_speed_up(body):
    """Content signature of a Speed-Up: a final-spin mention, or a rotation list."""
    return bool(_SPEEDY.search(body or "")) or len(_SU_CALL_LINE.findall(body or "")) >= 3


# The explicit HAND-OFF wording, where a round's puzzle passes into speed-up mode
# partway through. Includes a bare `SPEED-UP` at the END of a call line, which is how
# the recapper marks it inline: `Marc: $1,200 S pair, 2 I's, $300 P, SPEED-UP`.
_SU_HANDOFF = re.compile(
    r"board for (?:the )?S-?U(?: mode)?|(?:S-?U|Speed-?Up)\s+mode|S-?U time|"
    r"shifted into S-?U|(?:go(?:es)?|went|going) into (?:the )?S(?:peed)?-?Up|"
    r"time for the (?:final |last )?(?:S-?U|Speed-?Up)|"
    r"(?:S-?U|Speed-?Up)\s+time|"
    # "are EACH worth", "were now worth" -- words sit between the verb and `worth`.
    # WORDS MAY SIT BETWEEN `consonants` AND THE VERB, and requiring adjacency here cost
    # a real round: ep37687 Round 4 announces its handoff as `the leftover consonants in
    # S-U are worth $1,500 each`, where `in S-U` blocks the match. `_SU_RATE` below already
    # allows 26 characters there, but it is only consulted for a SPEED_UP-typed round and
    # this one is typed `wheel`, so the looser clause never reached it. Found by a census1
    # shard reading the prose, which is the fifth phrasing a reader has caught here.
    r"(?:remaining|leftover|last)\s+consonants?\b[^.\n]{0,26}?(?:were|was|are|is)\s+"
    r"(?:\w+\s+){0,2}worth|"
    r",\s*SPEED-?UP\b|\bSPEED-?UP\s*$|"
    # The recapper sometimes SPLITS HIS OWN DUDS LINE BY PHASE -- `SOLE DUD BEFORE FS: L
    # (Michelle)` next to `SOLE DUD IN S-U: D (Darryl)`, or `DUDS (only the first one was
    # called before speed-up)`. That is about as explicit as the source ever gets about a
    # round holding both phases, it is high precision, and an agent proposed it after the
    # prose detector missed its round for the fifth time. 216 rounds carry it.
    r"DUDS?\s+BEFORE\s+(?:FS|S-?U|SPEED)|DUDS?\s+IN\s+S-?U|"
    r"before\s+speed-?up\)|"
    # THE BELL AND THE FINAL SPIN, which is how the recapper most often marks the handoff and
    # which none of the above matched. Measured 2026-10-04 against the phase marks census1
    # readers put on 4,100 rounds: the detector missed 32 two-phase rounds, and their
    # handoffs read `the S-U signal`, `we hear the S-U Bell`, `time for S-U Mode`, `we
    # mercifully went into S-U`, `time's running short...`, `a $1,500 Final Spin`, `just as
    # the Speed-Up bell sounded`, `shift into Speed-Up`. For a SPEED_UP-typed round these
    # still need a wheel call BEFORE the marker (below).
    r"(?:S-?U|Speed-?Up)\s+(?:signal|bells?)|hear(?:d)?\s+the\s+bells?|"
    r"\binto\s+(?:the\s+)?(?:S-?U|Speed-?Up)\b|"
    r"time'?s\s+running\s+(?:short|out)", re.I | re.M)
# `Final Spin` marks the handoff ONLY in a WHEEL-typed round. In a speed_up-typed one it is
# how the recapper OPENS a pure speed-up (`it's a $6K Final Spin!`), and adding it to the
# shared pattern took false flags from 7 to 52 against census1's reader phase marks.
_SU_HANDOFF_WHEEL = re.compile(r"\bfinal\s+spin\b", re.I)
# The bare RATE statement, which EVERY ordinary speed-up makes. On its own it says
# nothing about a transition; it only locates one when something precedes it.
# Words can sit between "consonants" and "were worth" -- `Consonants in SPEED-UP were
# worth $1,500`. Requiring them adjacent missed 23 two-phase rounds outright, since the
# marker was never found at all.
_SU_RATE = re.compile(r"consonants?\b[^.\n]{0,26}?(?:were|was|are|is)\s+worth", re.I)
# THE FINAL SPIN, in the four shapes the handoff list missed. Four extraction agents,
# working independently on a crossword batch, each found a `Round 4` typed `speed_up` that
# holds a wheel phase and carries no flag -- eps 149264, 152399, 160534 and 166405 -- and
# every one announces the handoff through the FINAL SPIN rather than through the word
# "Speed-Up": `Final Spin Amount: $1,500`, `the $1,500 Final Spin sweep`, `final spin time`,
# `the SPEED-UP bell sounds`.
#
# The final spin IS the boundary -- it is the event that converts the round -- so naming it
# is as good a handoff marker as naming the mode, and the omission was an accident of which
# phrasings happened to be sampled first.
#
# `leftover consonants worth $N` is added to _SU_RATE's shape rather than here, since
# _SU_RATE requires a `were/was/are/is` that this construction omits.
#
# NARROWED, and the first attempt is worth recording. A bare `final spin\b` caught all four
# but took the corpus-wide count from 971 to 1,885 -- it nearly DOUBLED. The phrase appears
# retrospectively in pure speed-up rounds ("completes the final spin sweep" as a summary),
# and when the marker sits late in the body, every one of the round's own speed-up call
# lines precedes it, so `_CALL_LINE` fires and the wheel-phase discriminator stops
# discriminating. Only BOUNDARY forms are matched here -- ones the recapper writes AT the
# handoff, not about it.
# `leftover consonants worth $N` was tried here and dropped: it IS the standard speed-up
# RATE statement, present in nearly every speed-up round, so it tests "is this a speed-up"
# rather than "did a wheel phase precede". It alone accounted for ~650 of the over-fire.
_CALL_LINE = re.compile(r"^[A-Z][A-Za-z'&.\- ]{1,24}:\s*\S", re.M)
# A WHEEL CALL: a dollar figure BOUND TO A NAMED LETTER, either order. Bare money is not
# enough -- `After Pat's BANKRUPT near $500, the consonants were worth $900 each` opens a
# PURE speed-up, and that $500 is a locator on the host's own spin with no letter called.
# Bare money flagged 37 rounds that way, all of them `Pat's BANKRUPT near $N`.
# `K?` and the COUNTED letter (`three T's`) added 2026-10-14 from census1's missed rounds:
# `Stuart's first moves are a $1K N pair` and `three T's ... two H's for a grand` hold a
# wheel phase the hint could not see. Measured with `check.py phase-flag` before keeping.
_WHEEL_CALL = re.compile(
    r"\$[\d,]+K?\s*(?:pair|trio|quartet|quintet)?\s*(?:of\s+)?[A-Z]\b"
    r"|\b[A-Z]'?s?\s+(?:for|on)\s+(?:the\s+)?\$[\d,]+K?"
    r"|\b(?:two|three|four|five|six)\s+[A-Z]'s\b", re.M)
# A wheel call that earned NOTHING still proves a wheel phase ran, and carries no money
# for `_WHEEL_CALL` to find -- `After Rebecca struck out on the spot w/ S, the consonants
# in Speed-Up were worth $1,600`. A named letter in a miss phrase is the signal.
_MISS_CALL = re.compile(
    r"\b(?:struck|strike|strikes|struck)\s+out\b[^.\n]{0,24}?w/?\s*(?:the\s+)?[A-Z]\b"
    r"|\bmissed?\b[^.\n]{0,18}?w/?\s*(?:the\s+)?[A-Z]\b"
    r"|\bno\s+[A-Z]\b|\b[A-Z]\s+for\s+[a-z]{3,}"
    r"|\b(?:said|picks?|picked)\s+(?:up\s+)?(?:of\s+)?[A-Z]\b"
    r"|\bdud\s+(?:of|w/)\s+[A-Z]\b", re.M)


def mark_mixed_phases(rounds):
    """Flag rounds holding a WHEEL phase and a SPEED-UP phase under one heading.

    A round's `type` can only say one thing, and for these it is wrong about half the
    round either way: a wheel-typed one prices its speed-up calls as spins, INVENTING a
    wheel space, and a speed_up-typed one treats its wheel calls as spinless, DISCARDING
    a real spin the prose states outright. `retype_speed_up` below creates most of the
    second kind, by converting the whole round when its content looks like a speed-up.

    Detection differs by type because the evidence does:
      * a WHEEL round stating a handoff runs its TAIL in speed-up mode, by definition
      * a SPEED_UP round needs proof a wheel phase ran FIRST, and two signals give it,
        because the recaps come in two styles. Modern ones list `Name: calls` lines, so
        a call line before the marker is decisive. Early ones are continuous prose with
        no such lines, so the signal there is a dollar figure BOUND TO A LETTER -- a
        wheel call carries a value while a speed-up call does not, its rate being stated
        once for the round.

    Both halves of that second signal were wrong on the first attempt, each found by a
    different extraction agent, and each in the opposite direction:
      * BARE MONEY over-fires. `After Pat's BANKRUPT near $500, the consonants were
        worth $900 each` opens a PURE speed-up: that figure locates the host's own spin
        and no letter was called. 37 rounds were flagged on exactly this shape, so the
        figure must be bound to a named letter.
      * requiring "consonants" ADJACENT to "were worth" under-fires. `Consonants in
        SPEED-UP were worth $1,500` never matched, so 23 genuinely two-phase rounds were
        never examined.
    Net effect of those corrections: 985 flagged before, 971 after. A third signal was
    then added for a wheel phase that earned NOTHING, which carries no money to find --
    `After Rebecca struck out on the spot w/ S, the consonants in Speed-Up were worth
    $1,600` -- reported by a fourth agent.

    THIS FLAG IS A HINT AND IS NOT EXHAUSTIVE, and the spec tells agents so. It keys off
    prose the recapper writes a dozen ways, and a fourth attempt at a phrasing-independent
    signal was abandoned: "a standalone capital letter before the marker" sounds robust and
    adds 454 rounds, almost all of them BOARD LINES, where every letter stands alone.
    Extraction agents have caught every missed case by reading the prose themselves, which
    is why the spec's rule is written against the prose and not against this field.
    

    `type` is left ALONE: it still drives round counting and G2's speed-up exemption,
    and changing it would move numbers unrelated to this.
    """
    n = 0
    for r in rounds:
        t = r.get("type")
        if t not in ("wheel", "speed_up"):
            continue
        body = r.get("body") or r.get("prose") or ""
        handoff = _SU_HANDOFF.search(body)
        if t == "wheel":
            handoff = handoff or _SU_HANDOFF_WHEEL.search(body)
            if not handoff:
                continue
        else:
            m = handoff or _SU_RATE.search(body)
            if not m:
                continue
            head = body[:m.start()]
            if not (_CALL_LINE.search(head) or _WHEEL_CALL.search(head)
                    or _MISS_CALL.search(head)):
                continue
        r["wheel_phase"] = True
        r["speed_up_phase"] = True
        n += 1
    return n


def retype_speed_up(rounds):
    """Retype the LAST wheel round as speed_up when the episode labels none.

    Deliberately conservative: only the last wheel round, and only when no round is
    already labelled a Speed-Up, so an ordinary round that merely mentions the phrase
    is left alone.
    """
    if any(r.get("type") == "speed_up" for r in rounds):
        return 0
    wheels = [r for r in rounds if r.get("type") == "wheel"]
    if not wheels:
        return 0
    last = wheels[-1]
    if looks_like_speed_up(last.get("body") or last.get("prose") or ""):
        last["type"] = "speed_up"
        last["retyped_from"] = "wheel"
        return 1
    return 0

# ---------------------------------------------------------------------------
# EPISODE FORMAT -- standard solo play, or a team/theme week?
#
# The target set is standard-format play, so a team week has to be EXCLUDABLE rather
# than silently averaged in. The signal is the STANDINGS LABEL, because that is a closed
# vocabulary per episode; free prose is not, and two attempts to classify from prose
# failed in opposite directions (one called 75% of episodes team, the next 100%, which is
# the detector speaking and not the data).
#
# Validated on a quantity it never sees: the house-minimum figure splits 53% at $1,000
# for SOLO against 98% at $2,000 for TEAM, which is also what establishes that the floor
# is $1,000 PER CONTESTANT. See RULES.md "Format".
# ---------------------------------------------------------------------------

# What the recapper calls the players who scored nothing ("Ladies: NOTHING"). These appear
# in ordinary solo episodes and are not teams.
_COLLECTIVE = frozenset((
    "ladies", "guys", "boys", "girls", "gents", "others", "men", "women", "kids",
    "fellas", "gals", "both", "rest", "panel", "field",
))
_TEAM_AMP = re.compile(r"[&+]")
# A plural SURNAME ("Callahans", "Greenias"). NB a first name ending in s -- Jess, Thomas,
# Chris, Lucas -- has the same shape, which is why a SINGLE match never decides.
_TEAM_PLURAL = re.compile(r"^(?:the\s+)?[A-Z][a-z]{2,}(?:es|ys|s)$")


def episode_format(rounds):
    """"solo", "team" or "unknown" from the standings labels across an episode."""
    labels = set()
    for r in rounds or []:
        for e in parse_standings(r.get("body") or "") or []:
            who = (e.get("player") or "").strip()
            if who:
                labels.add(who)
    live = [l for l in labels if l.lower() not in _COLLECTIVE]
    if not live:
        return "unknown"
    amp = sum(1 for l in live if _TEAM_AMP.search(l))
    plural = sum(1 for l in live if _TEAM_PLURAL.match(l))
    # CONSISTENCY, not any single match: two team-shaped labels, or one unambiguous
    # ampersand label plus a second of either kind.
    if amp >= 2 or plural >= 2 or (amp >= 1 and amp + plural >= 2):
        return "team"
    return "solo"

# ---------------------------------------------------------------------------
# ROUND FORMAT -- orthogonal to `type`, and computed ONCE.
#
# `type` is only ever wheel / speed_up / toss_up / bonus / puzzler, so Crossword, Jackpot,
# Mystery, Prize Puzzle and Express rounds are ALL `wheel` and the format survives only
# inside the label and category strings. Three places re-detect crossword from those
# strings and THE COPIES DISAGREE:
#
#   export_for_extraction.py  label + category
#   validate_extraction.py    label ONLY  <- so G6's crossword n/a is marked on the wrong
#                                            rounds, roughly 17 of them
#   math/check.py crossword   label or a `^CROSSWORD` category, and its own comment
#                             records the divergence: 782 rounds against 765
#
# One field ends that. It is a SET, pipe-joined, not a scalar, because the recapper
# genuinely combines formats: `Mystery/Crossword Round`, `Crossword/Mystery Round`,
# `XL PP/Express Round`.
_FORMAT_TOKENS = (
    ("crossword",    r"crossw?ord|crossowrd"),      # `Crossowrd` is a real recap typo
    ("mystery",      r"mystery|mytsery"),           # so is `Mytsery`
    ("jackpot",      r"jackpot"),
    ("express",      r"express"),
    ("prize_puzzle", r"prize puzzle|\bPP\b"),
    ("big_money",    r"big money|\bBM\b"),
    ("cashpot",      r"cashpot"),
    ("xl",           r"\bXL\b"),
    ("triple",       r"triple"),
    ("frenzy",       r"fortune frenzy|frenzy"),
    ("tiebreaker",   r"tiebreak(?:ing|er)?"),
)


def round_format(label, category=None):
    """The format SET for a round, as a sorted pipe-joined string ("" for a plain round).

    Reads label AND category, because a Crossword round is sometimes only identifiable
    from the category (`^CROSSWORD`) -- which is the exact discrepancy between the three
    detectors this replaces.
    """
    hay = "%s %s" % (label or "", category or "")
    found = [name for name, rx in _FORMAT_TOKENS if re.search(rx, hay, re.I)]
    return "|".join(sorted(found))


# A round's STAKE, when the label names it: `$1K Toss-Up` -> 1000, `$100K Bonus Round`
# -> 100000. Deterministic, and it is where 89% of toss-up money lives.
_STAKE_RE = re.compile(r"\$([\d,]+)\s*([KM]?)", re.I)


def round_stake(label):
    """The dollar figure named in the label, or None."""
    m = _STAKE_RE.search(label or "")
    if not m:
        return None
    n = int(m.group(1).replace(",", ""))
    mult = {"K": 1000, "M": 1000000}.get(m.group(2).upper(), 1)
    return n * mult
