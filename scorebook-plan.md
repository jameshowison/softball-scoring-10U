# Print-Ready Scorebook: Plan and Findings

Goal: a printed, wire-bound scorebook (Mixam, Wire-O) of the tracks scoresheet.
It has a few pages of instructions and worked examples, then about 50 blank
scoring pages. Pages are letter landscape, wire at the top, with three tables
per page. Innings alternate away/home down the columns.

## Status

- [x] Three-column page prototype: `make_book.py` → `book_test.pdf` (4 pages = 2 sheets, a mid-book sample; `--pages 50` for the full run)
- [x] Grey/tint and margin changes (blue default; `--ink gray` adds a true-grayscale copy via gs)
- [x] Reference strip tried and dropped: a one-line legend was too compressed to read
- [x] `--tumble` flag pre-rotates the backs 180° in case Mixam needs it
- [x] Indicative punch marks (`--holes`, test prints only): 3:1 pitch, 4mm, centred 0.22" from the edge. Home print (2026-12-17) put them in the right place and the steno-style flip works; Mixam spec still to confirm
- [ ] **Home print test**: print `book_test.pdf` (built with `--holes`) double-sided at 100% / "actual size", score an inning in pencil, erase hard
- [x] Notation change (from game day): balls on the top track, strikes and fouls below, `x` on the line; a foul after strike two goes on either track
- [x] Half-innings alternate down each column (Away 1st, Home 1st, Away 2nd…)
- [x] Instruction pages, drawn as vector in the book's own tables, with pencil-grey "handwriting": p1 reference, p2 worked 4-inning example game (one row per action), p3 the same game compressed (runner moves inside the batter's row; second row only when wild), p4 situations. Scoring pages now start on a front
- [x] Changeover row after each half-inning: scorer traces its printed top/bottom rules and adds three short strokes at each end; holds the inning's runs boxed in HOME, O and H beside them, and the next pitcher (`P:Ava`, Batter box). Next half-inning named (T2, B2) in the margin just under it. Column gap widened to 0.22" for those names
- [x] Header: home starter `P` (far left, over the first Batter column), AWAY, HOME, DATE, FIELD, PAGE, box score. Away starter goes in the first changeover row
- [x] Half-innings carry straight on from the bottom of one column to the top of the next (dots on occupied bases)
- [ ] Covers
- [ ] Full assembly: cover, instructions, ~50 scoring pages, back cover
- [ ] Resolve with Mixam: top binding on landscape wire-o, head-to-foot backs, side vs sheet count
- [ ] Order one proof copy

## Vendor and product

- **Printer:** Mixam (mixam.com/wiro), Wire-O. One PDF, all pages in order, front cover first and back cover last. Quote for 5 books of about 50 pages: $56 B&W, $70 colour.
- **Paper:** uncoated 80 lb text (about 120 gsm), or 100 lb (about 150 gsm) for heavy erasing. Avoid coated stock because pencil smears and won't erase.
- **Page count:** Mixam counts printed sides. 50 pages = 25 sheets.
- **Cover:** heavier stock, laminated if offered. Flap covers aren't offered for wire-o.

## Unverified items (confirm with Mixam before the final export)

1. Whether top binding is available for landscape wire-o, and the hole pitch, size and edge distance. The punch marks in `make_book.py` are guesses. **Never build the order PDF with `--holes`.**
2. Back-page orientation. Top-bound sheets flip like a steno pad, so the open book shows the back of the previous sheet above the wire. Find out whether Mixam rotates the backs (head-to-foot) or expects the PDF to carry it (`--tumble`).
3. Order one proof first.

## Page design decisions (as built in make_book.py)

- Margins are at least 0.65" at the binding edge and 0.4" elsewhere. Content hugs the edge away from the binding, and slack goes to the binding side (about 0.85" in total on fronts). Read upright, a back has its binding edge at the bottom.
- Tables are 3 × 21 rows of 30px. Columns: Batter 17, Pitches 23, Plate 12, 1B/2B/3B/HOME 12% each, which makes each base about 0.40" wide. Check this with the pencil test.
- Each page has one header line (DATE / AWAY / HOME / FIELD / PAGE) and a compact box score at the right (Away/Home × innings 1–6 + R, cells about 0.3" × 0.15", inning numbers faint in the corners). Inning summaries still go inline under the double line.
- Blue ink: lines `#5b7fb0`, 1B/3B shading and 5th-row band both `#e0ebf8` (one flat tint, crossings not darker), strike/ball divider 0.75pt dashed `#4f75aa`.
- Grey ink: 1B/3B and 5th-row band both `#dedede`, divider 0.75pt `#777`. Everything stays above the roughly 10% tint floor where digital presses speckle.
- Chrome outputs RGB. For B&W printing, use the `_gray.pdf` (gs DeviceGray conversion).
- PDFs come from headless Chrome (`--no-pdf-header-footer`, CSS `@page` named pages), so Puppeteer isn't needed.
