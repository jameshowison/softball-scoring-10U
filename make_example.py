#!/usr/bin/env python3
"""
Build the worked example for the tracks layout: a filled-in sheet with one
inning per team, drawn in "pen" over the real generated scoresheet.

Usage:
    python3 make_example.py            # writes example_tracks.html and example_tracks.png

The PNG is rendered with headless Chrome (path below); if Chrome isn't found,
open example_tracks.html in a browser instead.

Drawing conventions shown (see README, "Tracks variant"):
  - All of a batter's pitches go on their first row: balls above the dashed
    line, strikes and fouls below (read top then bottom: the umpire's 3-2).
    Contact `x` sits on the dashed line. A foul after strike two may go on
    either track (written `=` in the data to put it on the top track).
  - Plate holds only the batter's own result (x1, BB, circled outs).
    Runner actions (p, w, s) are written on the runner's line.
  - A runner leaves a base near the TOP of a row and arrives near the BOTTOM,
    so each move is a diagonal inside the row where it happened. Holding a base
    is a straight vertical line.
  - A dot marks each occupied base at the start of a new at-bat.
  - An L marks the continuation rows of an at-bat that runs over several rows.
"""

import json
import os
import re
import subprocess

import generate_scoresheet as g

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_HTML = os.path.join(HERE, 'example_tracks.html')
OUT_PNG = os.path.join(HERE, 'example_tracks.png')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
INK = '#1a3fa0'
STRIKES = set("/'-")   # lower track; everything else but x and = is a ball (top track)


def changeover_row(pitcher=''):
    """The empty row after a half-inning. The scorer marks it with three short
    strokes at each end, writes the summary at the HOME end and the next
    half-inning's pitcher in the Batter box (P:Ava)."""
    return (f'P:{pitcher}' if pitcher else '', '', '', {}, 'chg')


def changeover(rows, pitchers=()):
    """Insert a changeover row after each half-inning's last row (inning_end True)."""
    out, nxt = [], iter(pitchers)
    for r in rows:
        out.append(r)
        if r[4] is True:
            out.append(changeover_row(next(nxt, '')))
    return out


def breaks(rows):
    """Row indices of the changeover rows."""
    return [i for i, r in enumerate(rows) if r[4] == 'chg']


def circ(text):
    """An out: circled."""
    return f'<span class="circ">{text}</span>'


# ── The game ──────────────────────────────────────────────────────────────────
# Each row: (batter, pitches, plate, {base_col: text}, inning_end)
#   batter/pitches only on an at-bat's first row; base_col 1-3 = 1B-3B, 4 = HOME.
# Each runner: on = row they reached 1B from Plate;
#   moves = [row, to_col, label, 'out' | 'join' | '', arrive?]; through = last row to keep them on base.
#   arrive (0-1) sets how far down the row a move lands, so several moves can share one
#   row in order (compressed style); the batter's own line can use 'at' the same way.
#   'join' ends the move inside column to_col, merging into the batter's line (home runs).
# at_bats = (first row, last row).

AWAY = {
    'rows': [
        ('Ava #7', "./x",   'x1',        {},                 False),  # 0
        ('Bea #4', "..'..", '',          {},                 False),  # 1  Ava steals 2nd
        ('',       '',      'BB',        {},                 False),  # 2
        ('Cat #6', ".-/x",  '',          {},                 False),  # 3  passed ball
        ('',       '',      'x1',        {4: 'R1'},          False),  # 4
        ('Deb #8', "./.x",  '',          {4: 'R2'},          False),  # 5  wild pitch
        ('',       '',      circ('F8'),  {},                 False),  # 6
        ('Eve #2', "''/",   '',          {},                 False),  # 7  Cat steals 3rd
        ('',       '',      circ('K'),   {},                 False),  # 8
        ('Fay #5', ".x",    '',          {1: circ('6-3')},   True),   # 9  Cat stranded
        changeover_row(),                                             # 10 changeover
        ('Gia #9', "....",  'BB',        {},                 False),  # 11
        ('Hal #3', ".'.",   '',          {2: circ('CS')},    False),  # 12 Gia caught stealing
    ],
    'runners': [
        {'on': 0,  'moves': [[1, 2, 's'], [3, 3, 'p'], [4, 4]]},              # Ava
        {'on': 2,  'moves': [[3, 2, 'p'], [4, 3], [5, 4, 'w']]},              # Bea
        {'on': 4,  'moves': [[5, 2, 'w'], [7, 3, 's']], 'through': 9},        # Cat
        {'on': 11, 'moves': [[12, 2, 's', 'out']]},                           # Gia
    ],
    'at_bats': [(0, 0), (1, 2), (3, 4), (5, 6), (7, 8), (9, 9), (11, 11), (12, 12)],
    'summary': [9, 'O:3 H:2/2', '2'],
}

HOME = {
    'rows': [
        ('Ivy #1', "....",  'BB',        {},                 False),  # 0
        ('Jo #2',  "..'..", 'BB',        {},                 False),  # 1
        ('Kim #3', ".-...", 'BB',        {},                 False),  # 2
        ('Lu #4',  "....",  'BB',        {4: 'R1'},          False),  # 3  run forced in
        ('Mae #5', "./'x",  '',          {4: 'R2'},          False),  # 4  Jo steals home
        ('',       '',      circ('F7'),  {},                 False),  # 5
        ('Nia #6', "..'//", '',          {},                 False),  # 6  passed ball
        ('',       '',      '',          {4: 'R3'},          False),  # 7  wild pitch
        ('',       '',      circ('K'),   {},                 False),  # 8
        ('Ola #7', "x",     '',          {1: circ('4-3')},   True),   # 9  Lu stranded
    ],
    'runners': [
        {'on': 0, 'moves': [[1, 2], [2, 3], [3, 4]]},                         # Ivy (forced home)
        {'on': 1, 'moves': [[2, 2], [3, 3], [4, 4, 's']]},                    # Jo (steals home)
        {'on': 2, 'moves': [[3, 2], [6, 3, 'p'], [7, 4, 'w']]},               # Kim
        {'on': 3, 'moves': [[6, 2, 'p'], [7, 3, 'w']], 'through': 9},         # Lu (stranded)
    ],
    'at_bats': [(0, 0), (1, 1), (2, 2), (3, 3), (4, 5), (6, 8), (9, 9)],
    'summary': [9, 'O:3 H:0/0', '3'],
}


# ── HTML for filled rows ──────────────────────────────────────────────────────
def pitches_cell(seq):
    def slots(pick):
        return ''.join(f'<i>{pick(c) or "&nbsp;"}</i>' for c in seq)
    top = slots(lambda c: '-' if c == '=' else (c if c not in STRIKES and c != 'x' else ''))
    bot = slots(lambda c: c if c in STRIKES else '')
    on_line = slots(lambda c: c if c == 'x' else '')
    return (f'<td class="col-p"><div class="trk trk-top ink">{top}</div>'
            f'<div class="trk trk-bot ink">{bot}</div>'
            f'<div class="trk-x ink">{on_line}</div></td>')


def row_html(batter, seq, plate, marks, end):
    tds = [f'<td class="col-ab"><div class="ink name">{batter}</div></td>',  # P:Ava on a changeover
           pitches_cell(seq),
           f'<td class="col-plate"><div class="ink mk">{plate}</div></td>']
    for i, cls in enumerate(['col-b1', 'col-b2', 'col-b3', 'col-home'], start=1):
        tds.append(f'<td class="{cls}"><div class="ink mk">{marks.get(i, "")}</div></td>')
    attr = ' class="chg"' if end == 'chg' else ''
    return f'        <tr{attr}>{"".join(tds)}</tr>'


def fill_zone(html, zone_index, rows):
    """Replace the first len(rows) body rows of the given scoring table."""
    starts = [m.end() for m in re.finditer(r'      <tbody>\n', html)]
    i = starts[zone_index]
    lines = html[i:].split('\n')
    for n, r in enumerate(rows):
        lines[n] = row_html(*r)
    return html[:i] + '\n'.join(lines)


CSS = f'''
  .ink {{ font-family: "Bradley Hand", "Comic Sans MS", cursive; color: {INK}; font-size: 10.5pt; font-weight: bold; }}
  .name {{ padding-left: 4px; }}
  .mk   {{ padding-left: 5px; }}
  td.col-home .mk {{ padding-left: 40%; }}
  td.col-b1 .mk, td.col-b2 .mk {{ padding-left: 22%; }}
  .trk.ink {{ padding-left: 4px; font-size: 12pt; line-height: {g.TRACKS_ROW_PX // 2}px; }}
  .trk i, .trk-x i {{ display: inline-block; width: 10px; font-style: normal; text-align: center; }}
  td.col-p {{ position: relative; }}
  td.col-p .trk-x {{ position: absolute; left: 0; top: 0; height: {g.TRACKS_ROW_PX}px; padding-left: 4px;
                     font-size: 12pt; line-height: {g.TRACKS_ROW_PX}px; transform: translateY(-2px); }}
  .circ {{ border: 1.2pt solid {INK}; border-radius: 50%; padding: 0 4px; line-height: 14px;
           display: inline-block; background: #fff; position: relative; z-index: 3; }}
  svg text.cause {{ font-family: "Bradley Hand", cursive; font-weight: bold; font-size: 10.5pt; fill: {INK};
                    paint-order: stroke; stroke: #fff; stroke-width: 3px; }}
  svg text.summary {{ font-size: 9.5pt; stroke-width: 5px; }}
  svg text.hlabel {{ font-size: 8.5pt; stroke-width: 0; }}
  svg text.runs {{ font-size: 11pt; stroke-width: 0; }}
  svg.overlay {{ position: absolute; left: 0; top: 0; pointer-events: none; overflow: visible; }}
  tr.chg td.col-ab .name {{ padding-left: 13px; }}  /* clear of the break strokes */
'''

# Pen strokes are drawn in the browser from the real cell positions.
DRAW_JS = r'''
function drawZones(ROOT, ZONES) {
const COLS = ["col-plate", "col-b1", "col-b2", "col-b3", "col-home"];
const TOP = 0.28, LOW = 0.72;   // leave a base near the top of a row, arrive near the bottom
const svgns = 'http://www.w3.org/2000/svg';
const svg = document.createElementNS(svgns, 'svg');
svg.setAttribute('class', 'overlay');
svg.setAttribute('width', ROOT.scrollWidth);
svg.setAttribute('height', ROOT.scrollHeight);
svg.innerHTML = '<defs><marker id="ah" markerUnits="userSpaceOnUse" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">'
  + '<path d="M0,0 L7,3.5 L0,7 z" fill="' + INK + '"/></marker></defs>';
ROOT.appendChild(svg);
const rr = ROOT.getBoundingClientRect(), sx = -rr.left, sy = -rr.top;
function el(tag, attrs) {
  const e = document.createElementNS(svgns, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  svg.appendChild(e); return e;
}
const tbodies = ROOT.querySelectorAll('.zone tbody');
ZONES.forEach((z, zi) => {
  const trs = tbodies[zi].children;
  const pt = (r, col, frac) => {
    const d = trs[r].querySelector('td.' + COLS[col]).getBoundingClientRect();
    const x = col === 0 ? d.right - 6 : d.left + d.width * (col === 4 ? 0.25 : 0.5);
    return [x + sx, d.top + d.height * frac + sy];
  };
  const line = ([x1, y1], [x2, y2], arrow) => el('line', Object.assign(
    { x1, y1, x2, y2, stroke: INK, 'stroke-width': 1.5 }, arrow ? { 'marker-end': 'url(#ah)' } : {}));
  const starts = new Set(z.at_bats.map(([a]) => a));
  // L on the continuation rows of multi-row at-bats
  const pc = trs[0].querySelector('td.col-p').getBoundingClientRect();
  z.at_bats.filter(([a, b]) => b > a).forEach(([a, b]) => {
    const top = trs[a + 1].getBoundingClientRect().top + 3 + sy;
    const bot = trs[b].getBoundingClientRect().bottom - 2 + sy;
    const x0 = pc.left + 1 + sx, x1 = pc.left + pc.width * 0.6 + sx;
    el('polyline', { points: `${x0},${top} ${x0},${bot} ${x1},${bot}`, fill: 'none',
                     stroke: INK, 'stroke-width': 1.8, 'stroke-linecap': 'round' });
  });
  z.runners.forEach(rn => {
    let row = rn.on, col = rn.carry || rn.to || 1, cur;
    if (rn.carry) {                                 // carried over from the previous column:
      cur = pt(row, col, 0);                        // enters at the top, dotted at the new at-bat
      const nxt = pt(row, col, TOP);
      line(cur, nxt, false);
      el('circle', { cx: nxt[0], cy: nxt[1], r: 3.2, fill: INK });
      cur = nxt;
    } else {
      cur = pt(row, col, rn.at || LOW);             // 'at': arrival height, for compressed rows
      line(pt(row, 0, rn.at || LOW), cur, true);    // batter reaches base (1B unless 'to')
    }
    const holdTo = r => {                           // stay on base down to row r
      for (let rr = row + 1; rr <= r; rr++) {
        const nxt = pt(rr, col, TOP);
        line(cur, nxt, false);
        if (starts.has(rr)) el('circle', { cx: nxt[0], cy: nxt[1], r: 3.2, fill: INK });
        cur = nxt;
      }
      row = r;
    };
    rn.moves.forEach(([r, c, lbl, out, frac]) => {  // frac: arrival height in the row (compressed
      holdTo(r);                                    // rows stack several moves top to bottom)
      let to = pt(r, c, frac || LOW);
      if (out === 'join') {                         // merge into the batter's line inside column c
        const d = trs[r].querySelector('td.' + COLS[c]).getBoundingClientRect();
        to = [d.left + d.width * 0.9 + sx, to[1]];
      }
      line(cur, to, !out);
      if (lbl) el('text', { x: (cur[0] + to[0]) / 2 + 4, y: (cur[1] + to[1]) / 2 - 3, class: 'cause' })
                 .textContent = lbl;
      cur = to; col = c;
    });
    if (rn.through) {                               // stranded: hold only down to the last new
      let last = row;                               // batter who came up while she was on base;
      for (let rr = row + 1; rr <= rn.through; rr++) if (starts.has(rr)) last = rr;
      holdTo(last);                                 // no new batter, no line
    }
  });
  (z.summaries || (z.summary ? [z.summary] : [])).forEach(([r, txt, runs]) => {
    const d = trs[r].getBoundingClientRect();     // inning summary, in the changeover row below r:
    const h = trs[r].querySelector('td.col-home').getBoundingClientRect();
    const cy = d.bottom + d.height * 0.5 + sy;    // O and H to the left of HOME,
    el('text', { x: h.left - 5 + sx, y: cy + 4, 'text-anchor': 'end', class: 'cause summary' })
      .textContent = txt;
    if (runs !== undefined) {                     // the inning's runs boxed in HOME
      const cx = h.left + h.width * 0.42 + sx, s = 17;
      el('rect', { x: cx - s / 2, y: cy - s / 2, width: s, height: s, fill: 'none',
                   stroke: INK, 'stroke-width': 1.4 });
      el('text', { x: cx, y: cy + 5, 'text-anchor': 'middle', class: 'cause runs' }).textContent = runs;
    }
  });
  (z.labels || []).forEach(([r, txt]) => {          // half-inning name (T2, B2) in the margin
    const d = trs[r].getBoundingClientRect();
    el('text', { x: d.left - 3 + sx, y: d.top + 12 + sy, 'text-anchor': 'end', class: 'cause hlabel' })
      .textContent = txt;
  });
  (z.breaks || []).forEach(r => {                   // changeover: trace the printed rules above and
    const d = trs[r].getBoundingClientRect();       // below the row, then three short strokes at each
    [d.top, d.bottom].forEach(y =>                  // end, reaching into the margin / column gap
      el('line', { x1: d.left + sx, y1: y + sy, x2: d.right + sx, y2: y + sy,
                   stroke: INK, 'stroke-width': 3.2, 'stroke-linecap': 'square' }));
    [0.3, 0.5, 0.7].forEach(f => {
      const y = d.top + d.height * f + sy;
      line([d.left - 6 + sx, y], [d.left + 9 + sx, y]);
      line([d.right - 9 + sx, y], [d.right + 6 + sx, y]);
    });
  });
});
}
'''


def build():
    html, _ = g.build_html('letter', 'landscape', 0.4, g.TRACKS_ROW_PX, 'tracks')
    html = fill_zone(html, 0, AWAY['rows'])
    home_rows = changeover(HOME['rows'])
    html = fill_zone(html, 1, home_rows)
    zones = [dict({k: z[k] for k in ('runners', 'at_bats', 'summary') if k in z}, breaks=breaks(rows))
             for z, rows in ((AWAY, AWAY['rows']), (HOME, home_rows))]
    script = (f'<script>\nconst INK = "{INK}";\nconst ZONES = {json.dumps(zones)};\n'
              f'{DRAW_JS}drawZones(document.body, ZONES);\n</script>\n')
    html = html.replace('</style>', CSS + '</style>', 1).replace('</body>', script + '</body>', 1)
    with open(OUT_HTML, 'w') as f:
        f.write(html)
    print(f'Wrote {os.path.basename(OUT_HTML)}')

    if os.path.exists(CHROME):
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                        '--window-size=1056,560', '--force-device-scale-factor=2',
                        f'--screenshot={OUT_PNG}', f'file://{OUT_HTML}'],
                       check=True, capture_output=True)
        print(f'Wrote {os.path.basename(OUT_PNG)}')
    else:
        print('Chrome not found; open example_tracks.html in a browser to view.')


if __name__ == '__main__':
    build()
