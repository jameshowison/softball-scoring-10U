# Scoring 10U Softball

## Why a Different Scoresheet?

10U softball is chaos. Walks load the bases, passed balls move everyone, overthrows score runs nobody earned. Standard scoresheets—built for tidy innings with outs—fall apart when an inning has twelve batters and four runs before anyone makes contact.

This repo contains a scoresheet adapted for the joys of 10U softball.  Sure, someone is probably poking at their phone with some online play by play tracking system, but paper is fun too.

In the repo is:
- a tutorial explanation of the scoring approach (rest of this README)
- `make_book.py`, which builds a print-ready scorebook PDF: four instruction pages (a one-page reference, the worked example game above, the same game compressed, and single situations), then blank scoring pages
- printable single sheets, landscape and portrait: `scoresheet_letter_tracks_landscape.html` and `scoresheet_letter_tracks_portrait.html` (and see the bottom for a plain notepad paper approach)
- `generate_scoresheet.py` (Claude written), which makes the sheets and can be used for customization
- `make_example.py`, which draws the full example below, and `make_readme_figures.py`, which draws the small figures in this README (`figures/`)

Here's a filled-in scorebook page: four innings, with half-innings alternating down the columns:

![A worked example: four innings on one scorebook page](example_book.png)

## How to use

This system is **action-centric**. Each row is one action that changes the game state: a batter action (a hit! an out!), or a runner movement (a steal, a passed ball, runs scored). It's 10U softball, so runners advancing on passed balls and overthrows are a big part of things, not to mention exciting tags at home (dropped 3rd strikes, anyone?)

Three ideas carry the whole sheet:

- **All of a batter's pitches go on their first row**, even pitches thrown after a runner moved. The count is always in one place.
- **Plate holds only the batter's own result**: a hit, a walk, an out.
- **Runner lines tell the story of the bases.** When a runner moves, the cause (`p` passed ball, `w` wild pitch, `s` steal, …) is written on their line.

You read the game downward like a timeline, not around a diamond per batter. The base columns show where every runner is at every moment.

---

## The Sheet Layout

A scorebook page is landscape, with three tables side by side. The game is one timeline: **half-innings alternate down each column**, Away 1st, Home 1st, Away 2nd, Home 2nd, … A **changeover row** separates each half-inning from the next, so there are no team sections to keep track of, and a game usually fits on one open spread of the book. When a column fills, carry straight on at the top of the next one, with a dot on each occupied base.

| Column | What Goes Here |
|--------|----------------|
| Batter | Player name and jersey number (e.g., `Ava #7`), on the first row of their at-bat only. |
| Pitches | Every pitch of the at-bat, on the batter's first row, on two tracks: balls above the dashed line, strikes and fouls below it, contact `x` on the line. |
| Plate | The batter's result: `x1` `x2` `x3` `x4` for hits, `BB`, `HBP`, `FC`, `K d3`, and outs (circled). |
| 1B, 2B, 3B | Runner lines. Outs at a base are circled in that base's column. |
| HOME | Runs scored, numbered through the inning: R1, R2, … |

Rows are 30px, which gives 21 rows per table and 63 per page. The columns tell a spatial story: Plate → 1B → 2B → 3B → HOME. Every out goes where it happened.

---

## Your First Inning

Here's a quiet inning. Three outs, no runs. Read it top to bottom:

![First inning: a dropped third strike, a walk, a fly out, a strikeout and a groundout](figures/first_inning.png)

**Ava #7** sees five pitches. Above the line: `..`, two balls. Below the line: `'` (strike looking), `/` (strike swinging), `/` (strike swinging). Read top then bottom, the way the umpire calls it: the count reached 2-2, then strike three. That's three strikes, but the catcher drops strike three and Ava beats it to first. `K d3` in Plate records a dropped third strike: a strikeout for the pitcher, but not an out, so it isn't circled. The line from Plate into 1B shows her reaching base.

**Bea #4** sees four balls: `....` above the line, `BB` in Plate. Bea's line runs from Plate into 1B. Ava is forced to 2B, so her line leaves 1B near the top of Bea's row and arrives at 2B near the bottom. The line has no label, because she moved on the batter's play.

**Cat #6** sees a ball and a swinging strike, then makes contact: `x` sits on the line itself. The circled `F8` in Plate is a fly ball caught by the center fielder (8). **Circles always mean an out.** A fly out resolves at the plate and field, since the batter never reaches a base, so it goes in Plate.

**Deb #8** takes two balls and swings through strike three: circled `K`.

**Eve #2** grounds out to second: circled `4-3` in the 1B column. The second baseman (4) fielded it and threw to first (3). It's in the 1B column because that's where the out was made; Plate is blank because nothing happened at the plate.

Ava and Bea **hold** their bases. Holding is a straight vertical line down the base's column. A **dot** marks each occupied base at the start of every at-bat, so reading across a batter's first row shows who was on base when they came up. At three outs both runners are stranded. Their lines stop at the dot for the last batter who came up: a line is only drawn down to a new batter, so with no new batter there is no line.

---

## Pitch Marks

| Mark | Meaning | Track |
|------|---------|-------|
| `.` | Ball | above the line |
| `/` | Strike swinging | below the line |
| `'` | Strike looking | below the line |
| `-` | Foul | below the line (after strike two, either line) |
| `x` | Contact (bat hit ball) | on the line |

Write the marks left to right in the order they're thrown, each in its own slot, so the two tracks stay in step. To read the count, tally the top track, then the bottom: balls, then strikes, the same order as the umpire's "3-2". A foul only adds a strike until there are two. After that, extra fouls don't change the count, so put them wherever there's room, on either line.

Pitch marks never cause a new row on their own. A new row starts when something happens: the batter's result, or (in the full style) a runner moving. In the compressed style, runner moves stay inside the batter's row; see [Compressed](#compressed-runner-moves-inside-the-batters-row).

### Optional pitch quality marks

For coaches who want pitch-location data after the game, a ball can be written as a direction mark instead of a dot: `^` high, `v` in the dirt, `<` way left, `>` way right. They still sit above the line and still count as balls.

A swinging strike at a bad pitch, a chase, can be written as a squiggly `/` below the line. It still counts as a strike. A called strike needs no mark: the umpire said it was in the zone.

---

## How At-Bats End: Batter Results

These go in Plate and end the at-bat. The next batter starts on a new row.

| Plate | Meaning |
|-------|---------|
| `x1` `x2` `x3` `x4` | Single, double, triple, home run (the `x` makes contact easy to spot) |
| `BB` | Walk |
| `HBP` | Hit by pitch |
| `FC` | Fielder's choice: batter safe, another runner out |
| `CI` | Catcher interference: batter to 1B (rare) |
| circled `K` | Strikeout. Look at the last strike to see swinging (`/`) or looking (`'`) |
| circled `F7` `F8` `F9` | Fly out to left, center, right |
| circled `L3` etc. | Line drive caught by that fielder |
| *(blank)* | Groundout: the circled play goes in the base column where the out was made |

A batter who reaches draws a horizontal line from Plate into the base they reached, on the result row. Doubles and triples run further; the longer lines are a visual celebration :)

**Dropped third strike:** write `K d3` in Plate. It's a K for the pitcher but not necessarily an out, very strange, classic 10U. The three ways it can go:

![Dropped third strike: tagged at the plate, thrown out at first, safe at first](figures/dropped_third.png)

- **Bea**: tagged before she leaves the plate, so `K d3` is circled.
- **Cat**: the catcher throws to first, circled `2-3` in 1B. `K d3` itself isn't circled; the out is at first.
- **Ava**: safe. She draws her line into 1B.

---

## Drawing Runners

- **Moves stay inside their row.** A runner leaves a base near the *top* of the row where the action happened and arrives at the new base near the *bottom*. Because a runner can only take a base after the runner ahead has left it, lines never cross.
- **Holding a base is a straight vertical line** down that base's column. A diagonal only appears on the row where the runner actually moved.
- **Put a dot at each occupied base at the start of a new at-bat.**
- **The batter** draws a horizontal line from Plate into the lower part of the base box they reached, on their result row.
- **An out** ends the line at a circled play, with no arrowhead.
- **A stranded runner's** line ends at the dot for the last batter who came up. With no new batter, no line is drawn.
- **A run** ends the line in HOME, labelled R1, R2, … through the inning.

On a home run, the batter draws a long line all the way from Plate to HOME, and each runner drops down into it with a short diagonal inside their own base's column, like tributaries joining a river:

![Home run: runners on 1B and 2B join the batter's line into HOME](figures/home_run.png)

---

## The 10U Reality: Runner Causes

When a runner moves on something other than the batter's play, write the cause on their line:

| Label | Meaning |
|-------|---------|
| `p` | Passed ball (catcher should have had it) |
| `w` | Wild pitch (ball got past the catcher) |
| `s` | Stolen base, and an attempt that ends in a circled `CS` |
| `bk` | Balk: all runners advance one base |
| `e#` | Error or overthrow by fielder # (e.g. `e4`) |
| `sf` | Scoring on a sacrifice fly |
| *(none)* | Forced, or moved on the batter's play |

In the full style shown here, a runner action ends the row, but not the at-bat. The batter keeps hitting on the next row, and their pitches keep going on their first row. (The compressed style, below, draws these moves inside the batter's row instead.)

Here's Ava on first when the catcher can't hold onto anything:

![Passed balls move Ava around the bases while Bea is still batting](figures/passed_balls.png)

- Ava walks.
- Bea comes up. A pitch gets by the catcher: Ava's line goes from 1B to 2B, labelled `p`. The row ends, but Bea is still hitting.
- Another one: `p` again, Ava to 3B.
- Bea singles: `x1` in Plate, her line into 1B, and Ava scores (R1) on the hit, so that line has no label.

Bea's pitches are all on her first row: `. / . / x`, a 2-2 count before the single. You give up knowing *which* pitch each passed ball came on, but the count is always readable at a glance.

### When a Runner Doesn't Make It

Ava triples, and Eve comes up to bat. A wild pitch, and Ava heads for home, but the catcher recovers and throws to the pitcher covering home:

![Ava thrown out at home on a wild pitch](figures/out_at_home.png)

Ava's line is labelled `w` and ends at a circled `2-1` in HOME: the catcher (2) threw to the pitcher (1) for the tag. Eve's at-bat continues, and she flies out to right (circled F9).

---

## Long At-Bats: the L

When an at-bat runs over several rows, draw an **L** on its continuation rows. The vertical stroke runs down the Batter | Pitches border, and the foot goes about 3/5 of the way across the Pitches box at the bottom of the at-bat. Any row with an L has its pitches on the batter's first row above it. Single-row at-bats don't need an L.

### The Chaos Inning

Three walks load the bases, then contact turns into a multi-run avalanche:

![Chaos inning: three walks, a single and two overthrows score four runs](figures/chaos_inning.png)

Deb singles: Ava scores (R1), everyone moves up. But the throws go wild:

- `e8`: the center fielder's throw gets away. Everyone moves up again, and Bea scores (R2).
- `e4`: the second baseman's overthrow toward third. Cat scores (R3).
- `e1`: the pitcher's overthrow at home. Deb scores (R4), and that's the run limit.

One swing of the bat, four runs, the agony of 10U! Each throw is its own row, so you can see exactly how it unravelled. The rows all belong to Deb's at-bat, so they carry her L.

### A Medium Inning

Here's an inning with multiple runner actions: 4 runs, hitting the run limit:

![Medium inning: a steal and passed balls](figures/medium_inning.png)

- **Ava #7** singles on the third pitch. One row, done.
- **Bea #4** is up. Ava steals second (`s`). The row ends; next row, Bea walks. All six of Bea's pitches are on her first row: four balls above the line, two strikes below.
- **Cat #6**: a passed ball (`p`) moves both runners up. Next row, Cat singles. Ava scores (R1).
- **Deb #8**: another passed ball moves Cat and Bea up. Next row, Deb doubles. Bea scores (R2), Cat goes to 3rd, and Deb's line runs from Plate all the way into 2B.
- **Eve #2**: passed ball, Cat scores (R3). Another passed ball, Deb scores (R4). Run limit. Eve's at-bat never finishes.

Every row ends with something happening. No wasted rows. You can count a pitcher's pitches by reading down the Pitches column.

### Compressed: Runner Moves Inside the Batter's Row

There are two styles: **full**, one row per action, as in everything above, and **compressed**. Compressed is how the sheet actually gets used at games. It is "Option 1" from the original design notes (`explore.md`, removed but still in git history at commit `c281447`), adjusted so the base columns stay exact.

In practice, one row per runner action uses a lot of rows. The compressed style draws the runner moves that happen during an at-bat **inside the batter's own row, in order from top to bottom**. For example, a passed ball is a short diagonal in the upper part of the row, and the advances on the batter's hit are lower down. The batter's own line arrives low in the row, after the runner moves. Here is the same medium inning:

![Medium inning, compressed: runner moves drawn inside each batter's row](figures/medium_compressed.png)

- **Bea #4**: Ava's steal (`s`) and Bea's walk share one row.
- **Cat #6**: the passed ball (`p`) moves Ava to 3rd and Bea to 2nd high in the row. Then Cat singles: Ava scores (R1) and Cat's line arrives at 1B low in the row.
- **Deb #8**: the same pattern. A passed ball, then a double.
- **Eve #2**: two passed balls, each scoring a run, are too much for one row, so the at-bat takes a second row (with the L). Use a second row like this only when things get wild.

Nine rows become six. Base positions are still exact at every row boundary, and the order inside a row reads top to bottom. The scorebook's two example pages show the same game both ways.

The rules for compressed rows:

- A runner move during the at-bat is a diagonal inside the batter's row. Moves that happen first sit higher in the row.
- The cause label (`p`, `w`, `s`, …) goes on the move, as usual.
- The batter's own line arrives low in the row, after the runner moves.
- Overthrows after a hit can stay in the row too, as long as it stays readable.
- When two or more moves by the same runner, or several runs, would crowd one row, use a second row with an L. That's the "things got wild" exception, not the default.

---

## Inning Boundaries and Summaries

When a half-inning ends, the next row is the changeover row. Nobody draws straight lines in the bleachers, so instead of drawing a double line, trace the printed lines above and below the row, and add three short strokes at each end, reaching out past the table into the margin or the gap between tables. It stands out when you scan down the page. In it, write the inning's runs in the HOME column with a square drawn around them, and the rest of the summary just to the left:

`O:2 H:3/5`  ▢`1`

- O: outs this inning
- H: hits this inning / running game total
- ▢: runs this inning, boxed in HOME (the game total is in the box score at the top of the page)

Add `RUN LIMIT` after H when the inning ended on the run limit. Write the next half-inning's pitcher in the changeover row's Batter box, `P:Ava`, and name the next half-inning (`B1`, `T2`, …) in the margin just under the row.

---

## Advanced Plays

### Stolen Base and Caught Stealing

A steal happens on a pitch. The runner's line carries `s`, the row ends, and the at-bat continues. A runner caught stealing gets a circled `CS` in the base they were heading for, and the line stops there:

![Ava steals second, then is caught stealing third](figures/steal_caught.png)

### Runner Leaving Early

Runners can't leave the base until the pitch is released (some 10U leagues say until the ball crosses the plate). A runner who leaves too soon is out, and "no pitch" is called. Circle `LE` in the column of the base the runner left. Their line ends there. Leave the cancelled pitch off the batter's pitches, because the batter's count doesn't change:

![Ava out for leaving 2B early; Bea's at-bat continues](figures/leaving_early.png)

Some rec leagues give a warning the first time instead of calling the out. If so, the runner's line just keeps holding, and a `#` scorer note in the margin records the warning.

### Sacrifice Fly

The batter is out, but a runner tags up and scores. The batter gets the circled fly out in Plate, and the runner's line into HOME on the same row is labelled `sf`:

![Sacrifice fly: Ava tags from third and scores](figures/sac_fly.png)

### Double Play

Each out is circled where it happened. Here the pitcher fields it and throws to the shortstop covering second, who gets Ava (circled `1-6` at 2B), then relays to first for the batter (circled `6-3` at 1B):

![Double play: Ava out at 2B (1-6), batter out at 1B (6-3)](figures/double_play.png)

### Fielder's Choice

The batter reaches safely while a different runner is retired. `FC` goes in Plate, the batter draws her line into 1B, and the retired runner's line ends at a circled play:

![Fielder's choice: Bea safe at 1B, Ava out at 2B](figures/fielders_choice.png)

Ava is out at second, shortstop to second baseman: circled `6-4`.

---

## Pitcher Tracking

The header's `P` box is the home team's starter, who pitches the top of the 1st. The away starter goes in the first changeover row.

**At each changeover:** write the pitcher for the next half-inning in the Batter box of the changeover row, as `P:Ava`. Writing it every time, not only on a change, means the pitcher is always one glance up the column.

**Mid-inning changes:** write `PC: Mia#3` in the Batter column of the next row before the next batter.

### Scorer Notes

Use `#` for a short comment in the margin or across an empty part of the row, e.g. `# Ava#7 injured on play, replaced by Fay#10`.

---

## Batter Blocks

A batter block is all the rows belonging to one plate appearance. The rules:

1. The batter's name **and all their pitches** go on the **first row** of the block.
2. In the full style, the block has one row per action: runner actions during the at-bat, then the batter's result. Rows that follow from the same play (overthrows after a hit) belong to it too. In the compressed style, the block is usually a single row, with the runner moves inside it.
3. Every row after the first gets the **L**.
4. **Runner actions** appear mid-block and do **not** end it. The block ends on exactly one batter result in Plate (or the inning ending mid-at-bat).

---

## Reference

### Complete Symbol Table

| Symbol | Where | Meaning |
|--------|-------|---------|
| `.` | Pitches, above the line | Ball |
| `^` `v` `<` `>` | Pitches, above the line | Optional: ball high, in the dirt, way left, way right |
| `/` | Pitches, below the line | Strike swinging (optionally squiggly for a chase) |
| `'` | Pitches, below the line | Strike looking |
| `-` | Pitches, below the line | Foul (after strike two, either line) |
| `x` | Pitches, on the line | Contact (bat hit ball) |
| `x1` `x2` `x3` `x4` | Plate | Single, double, triple, home run |
| `BB` | Plate | Walk |
| `HBP` | Plate | Hit by pitch |
| `FC` | Plate | Fielder's choice |
| `CI` | Plate | Catcher interference, batter to 1B |
| `K d3` | Plate | Dropped third strike (circled if out at the plate) |
| circled `K` | Plate | Strikeout |
| circled `F#`, `L#` | Plate | Fly out, line drive caught by fielder # |
| circled `4-3` etc. | Base column | Out made at that base |
| circled `CS` | Base column | Caught stealing |
| circled `LE` | Base column | Out for leaving the base early |
| `p` `w` `s` | Runner line | Passed ball, wild pitch, steal |
| `bk` `e#` `sf` | Runner line | Balk, error/overthrow by #, sacrifice fly |
| circle | anywhere | An out |
| dot | Base column | Base occupied at the start of an at-bat |
| L | Batter / Pitches border | Continuation row of an at-bat |
| R1, R2, … | HOME | Runs, numbered through the inning |
| `#` | Margin | Scorer note |
| `P:Name` | Changeover row, Batter box | Pitcher for the next half-inning |
| `PC: Name#N` | Batter | Mid-inning pitching change |

### Fielder Position Numbers

```
    7  8  9           LF   CF   RF
  5  6  4  3         3B  SS  2B  1B
       1                    P
       2                    C
```

| # | Position | | # | Position |
|---|----------|-|---|----------|
| 1 | Pitcher | | 6 | Shortstop |
| 2 | Catcher | | 7 | Left Field |
| 3 | First Base | | 8 | Center Field |
| 4 | Second Base | | 9 | Right Field |
| 5 | Third Base | | | |

The numbering follows baseball convention. Note that SS is 6 (to the left of 2B who is 4) — this can feel counterintuitive at first. Apparently historically SS was once a sort of out fielder that came closer over time.

### Fielding Notation Quick Reference

Plate/field outs (batter never reached a base) go in Plate. Base outs go in the base column where the out was made. All outs are circled; errors never are.

| Code | Meaning | Location |
|------|---------|----------|
| F7, F8, F9 | Fly out to LF, CF, RF | Plate |
| L3 | Line drive caught by 1B | Plate |
| 4-3, 6-3, 5-3, 1-3 | Groundout to 1B from 2B, SS, 3B, P | 1B |
| 3 | Unassisted out at 1B | 1B |
| 2-3 | Catcher to 1B (e.g., dropped 3rd strike) | 1B |
| 2-1 | Catcher to pitcher at home | HOME |
| 1-6, then 6-3 | Double play: each out circled at its base | 2B and 1B |
| CS | Caught stealing | destination base |
| LE | Out for leaving early | base the runner left |
| e# | Error by position #, no out | runner line |

### Making the Scorebook

```
python3 make_book.py --pages 50          # instructions + 50 scoring pages -> book_test.pdf
python3 make_book.py --ink gray          # grey instead of pale blue, plus a true-grayscale copy
python3 make_book.py --holes             # test print: shows where wire-o punches land
```

- Letter landscape, wire at the top, flipped like a steno pad. The wide margin is on the binding edge: the top of fronts, the bottom of backs.
- Three tables of 21 rows per page, with a header line and box score.
- The instruction content (reference page, both example games, situation captions) is in `book_content.py`. `example_book.png` and `example_book_compressed.png` are pages 2 and 3 of the book: `python3 make_book.py --pages 0`, then `pdftoppm -r 150 -png -f 2 -l 2 -singlefile book_test.pdf example_book` (and `-f 3 -l 3` for the compressed page).

### Making a Single Sheet

```
python3 generate_scoresheet.py                         # letter, landscape
python3 generate_scoresheet.py --orientation portrait
```

- An older loose-sheet layout with one team per half, made before the scorebook. You can also ignore the team labels and alternate half-innings down it.
- Rows are 30px: 21 rows per table on a landscape page. `--row-height` changes this; 24px gives 26 rows, 27px gives 23.

To change the example sheet, edit the game data at the top of `make_example.py` and run it. It rebuilds `example_tracks.html` and, if Chrome is installed, `example_tracks.png`. The small figures in this README are built the same way by `make_readme_figures.py`.

---

## Scoring Without a Pre-Printed Sheet

Any lined notebook works. The horizontal lines become rows naturally. For columns, tear out a sheet and slide it behind the current page as a backer, rotated 90° so its lines run vertically through the page — they'll show through as column guides.

Approximate column widths in notebook lines (turned 90°):

| Batter | Pitches | Plate | 1B | 2B | 3B | HOME |
|--------|---------|-------|----|----|----|------|
| 2–3    | 3       | 2     | 1  | 1  | 1  | 2    |

Keep balls in the top half of the row and strikes in the bottom half; on paper you can usually do this by eye, or draw a light pencil line through the Pitches column.

You can leave the sheet behind, or if you have a ruler, you can draw light pencil lines at the column boundaries before the game starts. Half-innings alternate down the page just as in the scorebook, so there are no team sections to plan for.

If the paper is too thick for the lines to show through, you can still use them to create the layout by using the lines on the edge of the torn out page. Mark columns at top, middle, and bottom. With thick paper you might be able to use the edge of the torn out sheet to make a light column.

With smaller cells for bases, you might need to write fielding outs at bases (`3-4`) across multiple columns.

---

## An Alternative Explored: Batter Rows

`--layout batter-rows` gives each batter one tall row split into three event sub-rows. The bottom sub-row is always the batter's result. It fits fewer batters per page (13 per team in landscape), and an at-bat can only hold two runner events. It's kept for comparison; see `example_batter_rows.png`.

---

## Project Management

This project is developed in conjunction with AI agents and the
[job-jobs](https://github.com/jameshowison/how-jobs) task management system.
Job state, planning documents, and work logs live in the how-jobs repo rather
than here, keeping this repo focused on the artifact.

## Design Tradeoffs

### Why this layout works for 10U

- Handles high-chaos innings naturally — passed balls, wild pitches, steals, overthrows and run limits all have clean representations
- The count is always in one place, on the batter's first row, cleanly separated from what the runners did
- Continuous flow handles batting order changes, pinch hitters, and free substitution without special machinery

### What it gives up

The sheet no longer records which pitch a passed ball, wild pitch or steal happened on — only which at-bat it happened in.

### Where traditional scorebooks win

At higher levels where batting orders are stable, outs are frequent, and coaches want per-player stat lines after the game, the traditional diamond-per-batter layout is more practical. This layout is optimized for 10U conditions: continuous batting orders, free substitution, run limits, and base-path chaos.

### Known limitation

It's hard to tally per-batter results across a game. A traditional sheet lets you read horizontally to see "3 for 4, 1 BB, 2 RBI." Here you scan vertically for each name appearance. For 10U this is usually acceptable — game-level stats matter less than getting through the inning accurately.
