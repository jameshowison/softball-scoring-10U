#!/usr/bin/env python3
"""
Build print-ready scorebook pages: three tracks tables per landscape page,
innings flowing away/home down the columns, for a top-bound (wire-o) book.

Usage:
    python3 make_book.py                      # 4 instruction pages + 4 scoring pages -> book_test.pdf
    python3 make_book.py --pages 50           # 50 scoring pages
    python3 make_book.py --no-instructions    # scoring pages only
    python3 make_book.py --ink gray           # grey shading; also writes a true-grayscale PDF
    python3 make_book.py --tumble             # pre-rotate backs 180° (if the printer needs it)
    python3 make_book.py --holes              # draw where the wire-o punches should land (test only)

Page sides:
  Odd pages are fronts: the binding is at the top, so the wide clear margin
  sits at the top.
  Even pages are backs. In the open book a back shows above the wire, so read
  upright its binding edge is at the BOTTOM: the wide margin goes there.
  --tumble rotates the backs 180° in the PDF, for a printer that duplexes
  head-to-head and expects the file to carry the rotation.

Instruction pages (content in book_content.py):
  p1 front  reference: the whole method on one page
  p2 back   worked example game, one row per action, in pencil on a real scoring page
  p3 front  the same game compressed: runner moves inside the batter's row
  p4 back   single situations with captions
"""

import argparse
import json
import math
import os
import subprocess

import book_content as bc
import make_example as ex
from make_readme_figures import FIGURES as README_FIGURES

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
PX_PER_IN = 96

# ── Page geometry (inches): letter landscape, wire at the top edge ────────────
PAGE_W, PAGE_H = 11.0, 8.5
BIND_MARGIN = 0.65   # binding edge: clear of the wire holes
EDGE_MARGIN = 0.4    # the other three edges
COL_GAP = 0.22       # gap between the three tables: room for T2 / B2 names

ROW_PX = 30          # pencil-friendly row height (as the tracks sheet)
HEADER_PX = 28       # DATE / AWAY / HOME / FIELD / PAGE line + box score
BOX_INNINGS = 6      # box score: innings 1-6, then R
HEADER_GAP_PX = 10   # breathing room between that line and the tables
THEAD_PX = 16
PENCIL = '#3a3a3a'   # "handwriting" in the examples: graphite, as scored

# Indicative Wire-O punch marks (--holes, test prints only). Assumed, not from
# Mixam: 3:1 pitch (3 holes per inch, usual for books under ~1/2" thick),
# ~4mm round holes centred ~0.22" from the binding edge. Confirm with Mixam.
HOLE_PITCH = 1 / 3
HOLE_D = 0.16
HOLE_CENTER = 0.22
HOLE_END_CLEAR = 0.25  # no hole centre closer than this to a side edge

# Rebalanced for a ~3.3" table: bases and HOME get 12% (~0.40") each, room for
# a circled 6-3 in pencil. Pitches loses a little (still ~0.76").
COLUMNS = [
    ('col-ab',    'Batter',  17),
    ('col-p',     'Pitches', 23),
    ('col-plate', 'Plate',   12),
    ('col-b1',    '1B',      12),
    ('col-b2',    '2B',      12),
    ('col-b3',    '3B',      12),
    ('col-home',  'HOME',    12),
]

# ── Ink schemes ───────────────────────────────────────────────────────────────
# gray: ~13% column shading and ~16% row band. Digital presses render tints
#       under ~10% as speckle, so the old #f0f0f0 / #e8e8e8 were too light.
# blue: pale tints for a colour press. They recede behind pencil, and uncoated
#       paper mutes them, so they're slightly stronger than they look on screen.
INKS = {
    'gray': dict(line='#666666', head='#c4c4c4', shade='#dedede', band='#dedede',
                 band_shade='#dedede', divider='#777777', text='#333333'),
    'blue': dict(line='#5b7fb0', head='#bcd0ea', shade='#e0ebf8', band='#e0ebf8',
                 band_shade='#e0ebf8', divider='#4f75aa', text='#2b4a78'),
}

def rows_per_table():
    content_px = (PAGE_H - BIND_MARGIN - EDGE_MARGIN) * PX_PER_IN
    avail = content_px - HEADER_PX - HEADER_GAP_PX - THEAD_PX - 8  # 8px slack for gaps
    return math.floor(avail / (ROW_PX + 1))  # each row prints ~1px taller (borders)


def table_html(rows, filled=()):
    """A scoring table of `rows` rows; the first len(filled) rows written in pencil."""
    head = ''.join(
        f'<th class="{c}">{lbl}</th>' for c, lbl, _ in COLUMNS)

    def cell(c):
        if c == 'col-p':
            return '<td class="col-p"><div class="trk trk-top"></div><div class="trk trk-bot"></div></td>'
        return f'<td class="{c}"><div></div></td>'

    row = '<tr>' + ''.join(cell(c) for c, _, _ in COLUMNS) + '</tr>'
    body = '\n'.join([ex.row_html(*r) for r in filled] + [row] * (rows - len(filled)))
    return f'<table><thead><tr>{head}</tr></thead><tbody>\n{body}\n</tbody></table>'


def holes_html():
    n = int((PAGE_W - 2 * HOLE_END_CLEAR) / HOLE_PITCH) + 1
    x0 = (PAGE_W - (n - 1) * HOLE_PITCH) / 2
    return ''.join(f'<div class="hole" style="left:{x0 + i * HOLE_PITCH - HOLE_D / 2:.4f}in"></div>'
                   for i in range(n))


def box_html(fill=None):
    # Inning numbers sit faintly in the top corner of the Away cells, so the box
    # score needs only two rows and fits the header line.
    nums = [str(i + 1) for i in range(BOX_INNINGS)] + ['R']
    fill = fill or {}
    a = fill.get('away', [''] * len(nums))
    h = fill.get('home', [''] * len(nums))
    def cls(n):
        return ' class=r' if n == 'R' else ''
    away = ''.join(f'<td{cls(n)}><span class="n">{n}</span><span class="pv">{v}</span></td>'
                   for n, v in zip(nums, a))
    home = ''.join(f'<td{cls(n)}><span class="pv">{v}</span></td>' for n, v in zip(nums, h))
    return (f'<table class="box"><tr><th>AWAY</th>{away}</tr>'
            f'<tr><th>HOME</th>{home}</tr></table>')


def header_html(fill=None):
    fill = fill or {}
    def field(key, label, cls=''):
        return (f'<div class="f {cls}"><label>{label}</label>'
                f'<div class="ul"><span class="pv">{fill.get(key, "")}</span></div></div>')
    # Only the home starter, who pitches T1: it sits at the far left, over the first
    # Batter column, where each later pitcher goes in the changeover rows (P:Hal).
    # The away starter is written in the first changeover row.
    return ('<div class="hdr">' + field('home_p', 'P', 'f-p') + field('away', 'AWAY', 'f-team') +
            field('home', 'HOME', 'f-team') +
            field('date', 'DATE', 'f-date') + field('field', 'FIELD', 'f-field') +
            field('page', 'PAGE', 'f-pg') + box_html(fill.get('box')) + '</div>')


def sheet(side, inner, tumble, holes, zones=None):
    """One printed page. zones: pencil drawing data for the .zone tables inside it."""
    attrs = f' data-zones=\'{json.dumps(zones)}\'' if zones else ''
    if side == 'back' and tumble:
        attrs += ' data-rot="1"'   # rotated after the pencil lines are drawn
    return f'<div class="sheet {side}"{attrs}>{inner}{holes_html() if holes else ""}</div>'


def scoring_page(side, rows, tumble, holes):
    t = table_html(rows)
    grid = ''.join(f'<div class="col">{t}</div>' for _ in range(3))
    return sheet(side, f'{header_html()}<div class="grid">{grid}</div>', tumble, holes)


def example_page(side, rows, tumble, holes, game):
    cols, zones = [], []
    for halves in game['columns']:
        filled, zone = bc.stack(halves)
        assert len(filled) <= rows, f'example column has {len(filled)} rows, page has {rows}'
        cols.append(f'<div class="col zone">{table_html(rows, filled)}</div>')
        zones.append(zone)
    fill = dict(game['header'], box=game['box'])
    label = f'<div class="ex-label">{game["label"]}</div>'
    inner = f'{label}{header_html(fill)}<div class="grid">{"".join(cols)}</div>'
    return sheet(side, inner, tumble, holes, zones)


def figures_page(side, tumble, holes):
    cols = []
    for column in bc.FIGURES:
        blocks = []
        for name, title, caption in column:
            if name is None:
                blocks.append(f'<div class="fig"><h3>{title}</h3><p class="cap">{caption}</p></div>')
                continue
            fig = README_FIGURES[name]
            zone = {k: fig[k] for k in ('runners', 'at_bats', 'summary') if k in fig}
            frows = ex.changeover(fig['rows'])
            zone['breaks'] = ex.breaks(frows)
            blocks.append(
                f'<div class="fig" data-zones=\'{json.dumps([zone])}\'><h3>{title}</h3>'
                f'<div class="zone">{table_html(len(frows), frows)}</div>'
                f'<p class="cap">{caption}</p></div>')
        cols.append(f'<div class="col">{"".join(blocks)}</div>')
    return sheet(side, f'<div class="grid figs">{"".join(cols)}</div>', tumble, holes)


def reference_page(side, tumble, holes):
    demo = f'<table class="pdemo-t"><tr>{ex.pitches_cell("..\'/-x")}</tr></table>'
    html = bc.REFERENCE_HTML.replace('<!--PDEMO-->', demo)
    return sheet(side, f'<div class="ref-page">{html}</div>', tumble, holes)


DRAW_ALL_JS = """
document.querySelectorAll('[data-zones]').forEach(el => drawZones(el, JSON.parse(el.dataset.zones)));
document.querySelectorAll('[data-rot]').forEach(el => el.classList.add('rot'));
"""


def build_html(pages, ink, tumble, holes=False, instructions=True):
    k = INKS[ink]
    rows = rows_per_table()
    col_css = '\n'.join(f'  .{c} {{ width: {p}%; }}' for c, _, p in COLUMNS)

    css = f'''
  /* Margins are padding on a full-page .sheet, so punch marks can sit in them
     and --tumble can rotate a whole back page. Content hugs the edge away from
     the binding; any slack goes to the binding side. */
  @page {{ size: {PAGE_W}in {PAGE_H}in; margin: 0; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: monospace; font-size: 8pt; color: {k['text']};
          -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  .sheet {{ position: relative; width: {PAGE_W}in; height: {PAGE_H}in; overflow: hidden;
            display: flex; flex-direction: column; break-after: page; }}
  .sheet:last-child {{ break-after: auto; }}
  .sheet.front {{ padding: {BIND_MARGIN}in {EDGE_MARGIN}in {EDGE_MARGIN}in; justify-content: flex-end; }}
  .sheet.back  {{ padding: {EDGE_MARGIN}in {EDGE_MARGIN}in {BIND_MARGIN}in; justify-content: flex-start; }}
  .sheet.rot   {{ transform: rotate(180deg); }}
  .hole {{ position: absolute; width: {HOLE_D}in; height: {HOLE_D}in; border-radius: 50%;
           border: 0.75pt solid #999; }}
  .front .hole {{ top: {HOLE_CENTER - HOLE_D / 2}in; }}
  .back  .hole {{ bottom: {HOLE_CENTER - HOLE_D / 2}in; }}

  .hdr {{ height: {HEADER_PX}px; display: flex; gap: 0.15in; align-items: flex-end; margin-bottom: {HEADER_GAP_PX}px; }}
  .f {{ flex: 1; display: flex; align-items: flex-end; gap: 4px; }}
  .f label {{ font: bold 7pt sans-serif; letter-spacing: 0.5px; white-space: nowrap; }}
  .f .ul {{ flex: 1; border-bottom: 0.75pt solid {k['text']}; height: 14px; }}
  .f-team {{ flex: 1; }}
  .f-p {{ flex: 0 0 calc((100% - {2 * COL_GAP}in) / 3 * {COLUMNS[0][2] / 100}); }}  /* = Batter column */
  .f-date {{ flex: 0 0 0.85in; }} .f-field {{ flex: 0 0 1.05in; }} .f-pg {{ flex: 0 0 0.6in; }}
  table.box {{ flex: 0 0 auto; width: auto; height: {HEADER_PX}px; }}
  table.box th {{ background: none; border: none; font: bold 6.5pt sans-serif; text-align: right;
                  padding: 0 4px 0 0; height: {HEADER_PX // 2}px; line-height: {HEADER_PX // 2}px; }}
  table.box td {{ width: 0.3in; height: {HEADER_PX // 2}px; position: relative; vertical-align: top;
                  border: 0.5pt solid {k['line']}; }}
  table.box td.r {{ width: 0.36in; border-left: 1.25pt solid {k['line']}; }}
  table.box .n {{ position: absolute; top: 0; left: 1.5px; font: 5pt sans-serif; color: {k['line']}; line-height: 1; }}

  .grid {{ display: flex; gap: {COL_GAP}in; padding-right: 1pt; }}
  .col  {{ flex: 1; min-width: 0; }}
  table {{ width: 100%; border-collapse: collapse; table-layout: fixed; }}
{col_css}
  th, td {{ border: 0.5pt solid {k['line']}; padding: 0; overflow: hidden; white-space: nowrap; }}
  td div {{ height: {ROW_PX}px; }}
  th {{ height: {THEAD_PX}px; line-height: {THEAD_PX}px; font-size: 7pt; font-weight: bold;
        background: {k['head']}; text-align: center; }}
  th.col-ab, th.col-p {{ text-align: left; padding-left: 3px; }}
  td.col-b1, td.col-b3 {{ background: {k['shade']}; }}
  tr:nth-child(5n) td {{ background: {k['band']}; }}
  tr:nth-child(5n) td.col-b1, tr:nth-child(5n) td.col-b3 {{ background: {k['band_shade']}; }}
  td.col-p .trk {{ height: {ROW_PX / 2}px; }}
  td.col-p .trk-top {{ border-bottom: 0.75pt dashed {k['divider']}; }}
'''
    pencil_css = ex.CSS.replace(ex.INK, PENCIL) + PENCIL_CSS.format(pencil=PENCIL, row=ROW_PX, **k)
    makers = []
    if instructions:
        makers += [lambda side: reference_page(side, tumble, holes),
                   lambda side: example_page(side, rows, tumble, holes, bc.EXAMPLE),
                   lambda side: example_page(side, rows, tumble, holes, bc.EXAMPLE_COMPRESSED),
                   lambda side: figures_page(side, tumble, holes)]
    makers += [lambda side: scoring_page(side, rows, tumble, holes)] * pages
    sheets = '\n'.join(make('front' if i % 2 == 0 else 'back') for i, make in enumerate(makers))
    script = (f'<script>\nconst INK = "{PENCIL}";\n{ex.DRAW_JS}{DRAW_ALL_JS}</script>\n'
              if instructions else '')
    html = ('<!DOCTYPE html>\n<html>\n<head>\n<meta charset="utf-8">\n'
            '<title>10U Softball Scorebook</title>\n'
            f'<style>{css}{pencil_css}</style>\n</head>\n<body>\n{sheets}\n{script}</body>\n</html>\n')
    return html, rows, len(makers)


# Pencil writing, figures and the reference page. str.format: {{ }} are braces.
PENCIL_CSS = """
  td div.ink {{ line-height: {row}px; }}
  .pv {{ font: bold 11pt "Bradley Hand", cursive; color: {pencil}; padding-left: 4px; position: relative; top: -5px; }}
  table.box .pv {{ position: absolute; left: 0; right: 0; top: 0; text-align: center; font-size: 9.5pt;
                   padding: 0; line-height: 15px; }}
  .ex-label {{ font: italic 7.5pt sans-serif; margin-bottom: 2px; }}
  /* narrow book columns: runs right-aligned in HOME, clear of the arriving line */
  .grid td.col-home .mk {{ padding-left: 0; padding-right: 2px; text-align: right; }}
  .grid td.col-b1 .mk, .grid td.col-b2 .mk {{ padding-left: 8%; }}
  .grid svg text.summary {{ font-size: 9pt; }}

  .figs .col {{ display: flex; flex-direction: column; gap: 14px; }}
  .fig {{ position: relative; }}
  .fig h3 {{ font: bold 8.5pt sans-serif; margin-bottom: 3px; }}
  .fig .cap {{ font: 7.5pt/1.35 sans-serif; margin-top: 4px; white-space: normal; }}

  .ref-page {{ font: 9.5pt/1.4 sans-serif; height: 100%; display: flex; flex-direction: column; }}
  .ref-title {{ border-bottom: 1pt solid {line}; padding-bottom: 6px; margin-bottom: 10px; }}
  .ref-title h1 {{ font: bold 22pt sans-serif; }}
  .ref-title p {{ font-size: 11pt; }}
  .ref-cols {{ display: flex; gap: 0.3in; }}
  .ref-col {{ flex: 1; min-width: 0; }}
  .ref-col h2 {{ font: bold 11pt sans-serif; margin: 14px 0 4px; border-bottom: 0.5pt solid {line}; }}
  .ref-col h2:first-child {{ margin-top: 0; }}
  .ref-col p {{ margin: 4px 0; }}
  .ref-col ul {{ margin: 4px 0 6px 14px; }}
  table.ref {{ width: 100%; margin: 4px 0; }}
  table.ref th, table.ref td {{ border: none; border-bottom: 0.5pt solid {shade}; background: none;
                               height: auto; line-height: 1.35; padding: 2px 4px; white-space: normal;
                               font-size: 9.5pt; text-align: left; vertical-align: top; }}
  table.ref th {{ width: 36%; font-weight: bold; }}
  .k {{ font: bold 10.5pt monospace; }}
  table.ref th.k {{ font-size: 10.5pt; }}
  .posfig {{ margin-top: 4px; }}
  .posfig svg {{ display: block; width: 2.6in; margin: 2px auto 0; }}
  .posfig p {{ font-size: 8.5pt; }}
  .pf-line {{ stroke: {line}; stroke-width: 1; }}
  .pf-in {{ fill: {shade}; }}
  .pf-dot {{ fill: white; stroke: {line}; stroke-width: 1.2; }}
  .pf-n {{ font: bold 11px sans-serif; fill: {line}; text-anchor: middle; }}
  .pf-l {{ font: 9.5px sans-serif; fill: {line}; }}
  table.pdemo-t {{ width: 1.1in; margin: 6px 0 2px; zoom: 1.6; }}
  table.pdemo-t td {{ border: 0.5pt solid {line}; }}
  table.pdemo-t td.col-p .trk-top {{ border-bottom: 0.75pt dashed {divider}; }}
  .pdemo-cap {{ font-size: 8.5pt; font-style: italic; }}
           font: bold 12pt "Bradley Hand", cursive; color: {pencil}; }}
"""


def to_pdf(html_path, pdf_path):
    subprocess.run([CHROME, '--headless', '--disable-gpu', '--no-pdf-header-footer',
                    f'--print-to-pdf={pdf_path}', f'file://{html_path}'],
                   check=True, capture_output=True)


def to_gray(pdf_in, pdf_out):
    subprocess.run(['gs', '-q', '-o', pdf_out, '-sDEVICE=pdfwrite',
                    '-sColorConversionStrategy=Gray', '-dProcessColorModel=/DeviceGray',
                    pdf_in], check=True)


def main():
    ap = argparse.ArgumentParser(description='Build scorebook scoring pages')
    ap.add_argument('--pages', type=int, default=4, help='scoring pages (printed sides)')
    ap.add_argument('--ink', choices=list(INKS), default='blue')
    ap.add_argument('--tumble', action='store_true', help='pre-rotate back pages 180°')
    ap.add_argument('--out', default='book_test', help='output basename (no extension)')
    ap.add_argument('--no-instructions', action='store_true', help='scoring pages only')
    ap.add_argument('--holes', action='store_true',
                    help='draw indicative punch-hole circles (test prints only, never for the order)')
    args = ap.parse_args()

    html, rows, total = build_html(args.pages, args.ink, args.tumble, args.holes,
                                   not args.no_instructions)
    html_path = os.path.join(HERE, f'{args.out}.html')
    pdf_path = os.path.join(HERE, f'{args.out}.pdf')
    with open(html_path, 'w') as f:
        f.write(html)
    to_pdf(html_path, pdf_path)
    msg = (f'{args.out}.pdf: {total} pages ({total - args.pages} instruction + {args.pages} scoring), '
           f'3 tables x {rows} rows, ink={args.ink}')
    if args.holes:
        msg += ', WITH punch marks (test only)'
    if args.ink == 'gray':
        gray_path = os.path.join(HERE, f'{args.out}_gray.pdf')
        to_gray(pdf_path, gray_path)
        msg += f'; grayscale copy {args.out}_gray.pdf'
    print(msg)


if __name__ == '__main__':
    main()
