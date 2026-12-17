"""
Instruction content for the scorebook (used by make_book.py):

  REFERENCE_HTML   page 1: how to score, on one page
  EXAMPLE          page 2: a worked game drawn in pencil on a real scoring page,
                   half-innings alternating down the columns
  FIGURES          page 3: single situations, each on a few rows, with captions

Row and runner data use make_example.py's format:
  rows:    (batter, pitches, plate, {base_col: text}, inning_end)
           base_col 1-3 = 1B-3B, 4 = HOME
           pitches: . ball (top track), / ' strike, - foul (bottom track),
                    x contact (on the line), = a foul after strike two drawn on the top track
  runners: on = row the batter reached base; to = base reached (default 1B);
           moves = [row, to_col, label, 'out' | 'join'?]; through = stranded: hold down to the last new batter at or before that row
  at_bats: (first row, last row)
  summary: (row, text, runs) written in the changeover row after that row; runs boxed in HOME
"""

from make_example import changeover_row, circ
from make_readme_figures import FIGURES as README_FIGURES


def rename(half, names):
    """Copy a half-inning, swapping batter names (old -> new)."""
    rows = [(names.get(r[0], r[0]),) + tuple(r[1:]) for r in half['rows']]
    return dict(half, rows=rows)


# ── Worked example game: Comets (away) at Hornets (home) ──────────────────────
# Each half-inning is followed by one changeover row (summary, next pitcher), and
# its name (T1, B1, ...) is written in the margin beside its first row.
# Column 1: T1, B1.  Column 2: T2, B2, start of T3.  Column 3: rest of T3, B3, T4, B4.
# T3 runs off the bottom of column 2 and carries on at the top of column 3.

TOP1 = {
    'rows': [
        ('Ava #7', "./x",   'x1',        {},                 False),  # 0
        ('Bea #4', "..'..", '',          {},                 False),  # 1  Ava steals 2nd
        ('',       '',      'BB',        {},                 False),  # 2
        ('Cat #6', ".-/x",  '',          {},                 False),  # 3  passed ball
        ('',       '',      'x1',        {4: 'R1'},          False),  # 4
        ('Deb #8', "./.x",  '',          {4: 'R2'},          False),  # 5  wild pitch
        ('',       '',      circ('F8'),  {},                 False),  # 6
        ('Eve #2', "''/",   circ('K'),   {},                 False),  # 7
        ('Fay #5', ".x",    '',          {1: circ('6-3')},   True),   # 8  Cat stranded
    ],
    'runners': [
        {'on': 0, 'moves': [[1, 2, 's'], [3, 3, 'p'], [4, 4]]},
        {'on': 2, 'moves': [[3, 2, 'p'], [4, 3], [5, 4, 'w']]},
        {'on': 4, 'moves': [[5, 2, 'w']], 'through': 8},
    ],
    'at_bats': [(0, 0), (1, 2), (3, 4), (5, 6), (7, 7), (8, 8)],
    'summary': (8, 'O:3 H:2/2', '2'),
}

BOT1 = {
    'rows': [
        ('Ivy #1', "....",   'BB',       {},               False),  # 0
        ('Jo #2',  "..'..",  'BB',       {},               False),  # 1
        ('Kim #3', ".-...",  'BB',       {},               False),  # 2
        ('Lu #4',  "....",   'BB',       {4: 'R1'},        False),  # 3  run forced in
        ('Mae #5', "./'x",   '',         {4: 'R2'},        False),  # 4  Jo steals home
        ('',       '',       circ('F7'), {},               False),  # 5
        ('Nia #6', "..'/=/", '',         {},               False),  # 6  passed ball
        ('',       '',       '',         {4: 'R3'},        False),  # 7  wild pitch
        ('',       '',       circ('K'),  {},               False),  # 8
        ('Ola #7', "x",      '',         {1: circ('4-3')}, True),   # 9  Lu stranded
    ],
    'runners': [
        {'on': 0, 'moves': [[1, 2], [2, 3], [3, 4]]},
        {'on': 1, 'moves': [[2, 2], [3, 3], [4, 4, 's']]},
        {'on': 2, 'moves': [[3, 2], [6, 3, 'p'], [7, 4, 'w']]},
        {'on': 3, 'moves': [[6, 2, 'p'], [7, 3, 'w']], 'through': 9},
    ],
    'at_bats': [(0, 0), (1, 1), (2, 2), (3, 3), (4, 5), (6, 8), (9, 9)],
    'summary': (9, 'O:3 H:0/0', '3'),
}

TOP2 = {
    'rows': [
        ('Gia #9',  "....", 'BB',       {},               False),  # 0
        ('Hal #3',  ".'.x", '',         {2: circ('CS')},  False),  # 1  Gia caught stealing
        ('',        '',     'x2',       {},               False),  # 2
        ('Ida #1', "./x",  'x1',       {},               False),  # 3
        ('Joy #0', ".x",   circ('F9'), {4: 'R1'},        False),  # 4  Hal tags and scores
        ('Ava #7',  "/x",   'FC',       {2: circ('6-4')}, True),   # 5  Ida forced at 2B
    ],
    'runners': [
        {'on': 0, 'moves': [[1, 2, 's', 'out']]},
        {'on': 2, 'to': 2, 'moves': [[3, 3], [4, 4, 'sf']]},
        {'on': 3, 'moves': [[5, 2, '', 'out']]},
        {'on': 5, 'moves': [], 'through': 5},
    ],
    'at_bats': [(0, 0), (1, 2), (3, 3), (4, 4), (5, 5)],
    'summary': (5, 'O:3 H:2/4', '1'),
}

BOT2 = dict(rename(README_FIGURES['medium_inning'],
                   {'Ava #7': 'Pam #8', 'Bea #4': 'Qi #9', 'Cat #6': 'Rae #0',
                    'Deb #8': 'Ivy #1', 'Eve #2': 'Jo #2'}),
            summary=(8, 'O:0 H:3/3 RUN LIMIT', '4'))

TOP3 = {   # starts at the bottom of column 2 ...
    'rows': [
        ('Bea #4', "..'//", 'K d3',     {},               False),  # 0
        ('Cat #6', "....",  'BB',       {},               False),  # 1
        ('Deb #8', "./x",   circ('F8'), {},               False),  # 2
        ('Eve #2', "../'/", circ('K'),  {},               False),  # 3
    ],
    'runners': [
        {'on': 0, 'moves': [[1, 2]], 'through': 3},
        {'on': 1, 'moves': [], 'through': 3},
    ],
    'at_bats': [(0, 0), (1, 1), (2, 2), (3, 3)],
    'continues': True,   # no changeover: the half-inning carries on in the next column
}

TOP3_CONT = {   # ... and finishes at the top of column 3, runners carried over with dots
    'rows': [
        ('Fay #5', "./x",   '',         {1: circ('4-3')}, True),   # 0
    ],
    'runners': [
        {'carry': 2, 'on': 0, 'moves': [], 'through': 0},
        {'carry': 1, 'on': 0, 'moves': [], 'through': 0},
    ],
    'at_bats': [(0, 0)],
    'summary': (0, 'O:3 H:0/4', '0'),
}

BOT3 = {
    'rows': [
        ('Jo #2',  ".x",    'x1',      {},                                False),  # 0
        ('Kim #3', "....",  'BB',      {},                                False),  # 1
        ('Lu #4',  "/x",    'x4',      {4: 'R1-3'},                       False),  # 2  home run
        ('Mae #5', "....",  'BB',      {},                                False),  # 3
        ('Nia #6', ".'x",   '',        {1: circ('6-3'), 2: circ('1-6')}, False),  # 4  double play
        ('Ola #7', ".'/='", circ('K'), {},                                True),   # 5
    ],
    'runners': [
        {'on': 0, 'moves': [[1, 2], [2, 2, '', 'join']]},
        {'on': 1, 'moves': [[2, 1, '', 'join']]},
        {'on': 2, 'to': 4, 'moves': []},
        {'on': 3, 'moves': [[4, 2, '', 'out']]},
    ],
    'at_bats': [(0, 0), (1, 1), (2, 2), (3, 3), (4, 4), (5, 5)],
    'summary': (5, 'O:3 H:2/5', '3'),
}

BOT4 = {
    'rows': [
        ('Pam #8', "'/'",  circ('K'),  {},               False),
        ('Qi #9',  ".x",   circ('F6'), {},               False),
        ('Rae #0', "./x",  '',         {1: circ('5-3')}, True),
    ],
    'runners': [],
    'at_bats': [(0, 0), (1, 1), (2, 2)],
    'summary': (2, 'O:3 H:0/5', '0'),
}

TOP4 = {
    'rows': [
        ('Gia #9',  ".x",    'x2',       {},               False),  # 0
        ('Hal #3',  "./...", '',         {2: circ('LE')},  False),  # 1  Gia leaves early
        ('',        '',      'BB',       {},               False),  # 2
        ('Ida #1', "..'x",  '',         {},               False),  # 3  Hal steals 2nd
        ('',        '',      'x3',       {4: 'R1'},        False),  # 4
        ('Joy #0', "...'x", '',         {4: circ('2-1')}, False),  # 5  Ida out at home
        ('',        '',      circ('F9'), {},               True),   # 6
    ],
    'runners': [
        {'on': 0, 'to': 2, 'moves': [[1, 2, '', 'out']]},
        {'on': 2, 'moves': [[3, 2, 's'], [4, 4]]},
        {'on': 4, 'to': 3, 'moves': [[5, 4, 'w', 'out']]},
    ],
    'at_bats': [(0, 0), (1, 2), (3, 4), (5, 6)],
    'summary': (6, 'O:3 H:2/6', '1'),
}

# Pitcher for the next half-inning, written in each changeover row (P:Hal).
# Comets pitch Hal #3 throughout; the Hornets change from Kim #3 to Mae #5 for the 3rd.
# The header holds the home starter (pitching the top of the 1st); the away
# starter goes in the first changeover row. Hornets change to Mae #5 for the 3rd.
for half, p in ((TOP1, 'Hal'), (BOT1, 'Kim'), (TOP2, 'Hal'), (BOT2, 'Mae'),
                (TOP3_CONT, 'Hal'), (BOT3, 'Mae'), (TOP4, 'Hal'), (BOT4, 'Mae')):
    half['next_pitcher'] = p
for half, name in ((TOP1, 'T1'), (BOT1, 'B1'), (TOP2, 'T2'), (BOT2, 'B2'), (TOP3, 'T3'),
                   (BOT3, 'B3'), (TOP4, 'T4'), (BOT4, 'B4')):
    half['name'] = name

EXAMPLE = {
    'columns': [[TOP1, BOT1], [TOP2, BOT2, TOP3], [TOP3_CONT, BOT3, TOP4, BOT4]],
    'header': {'date': '5/16', 'away': 'Comets', 'home': 'Hornets', 'home_p': 'Kim',
               'field': 'Field 3', 'page': '1'},
    'box': {'away': ['2', '1', '0', '1', '', '', ''], 'home': ['3', '4', '3', '0', '', '', '']},
}


# ── The same game, compressed ─────────────────────────────────────────────────
# Runner moves during an at-bat are drawn inside the batter's own row, in order
# from top to bottom (a passed ball high in the row, the hit's advances low in it).
# A second row only when it gets wild: Jo's at-bat in B2, with two passed balls
# that each score a run.
M, LO = 0.5, 0.88   # arrival heights: first move of a row, then the batter's play

C_TOP1 = {
    'rows': [
        ('Ava #7', "./x",   'x1',       {},               False),  # 0
        ('Bea #4', "..'..", 'BB',       {},               False),  # 1  Ava steals 2nd
        ('Cat #6', ".-/x",  'x1',       {4: 'R1'},        False),  # 2  passed ball, then single
        ('Deb #8', "./.x",  circ('F8'), {4: 'R2'},        False),  # 3  wild pitch, then fly out
        ('Eve #2', "''/",   circ('K'),  {},               False),  # 4
        ('Fay #5', ".x",    '',         {1: circ('6-3')}, True),   # 5
    ],
    'runners': [
        {'on': 0, 'moves': [[1, 2, 's'], [2, 3, 'p', '', M], [2, 4, '', '', LO]]},
        {'on': 1, 'moves': [[2, 2, 'p', '', M], [2, 3, '', '', LO], [3, 4, 'w']]},
        {'on': 2, 'at': LO, 'moves': [[3, 2, 'w']], 'through': 5},
    ],
    'at_bats': [(i, i) for i in range(6)],
    'summary': (5, 'O:3 H:2/2', '2'),
}

C_BOT1 = {
    'rows': [
        ('Ivy #1', "....",   'BB',       {},               False),  # 0
        ('Jo #2',  "..'..",  'BB',       {},               False),  # 1
        ('Kim #3', ".-...",  'BB',       {},               False),  # 2
        ('Lu #4',  "....",   'BB',       {4: 'R1'},        False),  # 3
        ('Mae #5', "./'x",   circ('F7'), {4: 'R2'},        False),  # 4  Jo steals home
        ('Nia #6', "..'/=/", circ('K'),  {4: 'R3'},        False),  # 5  passed ball, wild pitch
        ('Ola #7', "x",      '',         {1: circ('4-3')}, True),   # 6
    ],
    'runners': [
        {'on': 0, 'moves': [[1, 2], [2, 3], [3, 4]]},
        {'on': 1, 'moves': [[2, 2], [3, 3], [4, 4, 's']]},
        {'on': 2, 'moves': [[3, 2], [5, 3, 'p', '', M], [5, 4, 'w', '', LO]]},
        {'on': 3, 'moves': [[5, 2, 'p', '', M], [5, 3, 'w', '', LO]], 'through': 6},
    ],
    'at_bats': [(i, i) for i in range(7)],
    'summary': (6, 'O:3 H:0/0', '3'),
}

C_TOP2 = {
    'rows': [
        ('Gia #9', "....",  'BB',       {},               False),  # 0
        ('Hal #3', ".'.x",  'x2',       {2: circ('CS')},  False),  # 1  Gia caught stealing, then double
        ('Ida #1', "./x",   'x1',       {},               False),  # 2
        ('Joy #0', ".x",    circ('F9'), {4: 'R1'},        False),  # 3  sac fly
        ('Ava #7', "/x",    'FC',       {2: circ('6-4')}, True),   # 4
    ],
    'runners': [
        {'on': 0, 'moves': [[1, 2, 's', 'out', M]]},
        {'on': 1, 'to': 2, 'at': LO, 'moves': [[2, 3], [3, 4, 'sf']]},
        {'on': 2, 'moves': [[4, 2, '', 'out']]},
        {'on': 4, 'moves': [], 'through': 4},
    ],
    'at_bats': [(i, i) for i in range(5)],
    'summary': (4, 'O:3 H:2/4', '1'),
}

C_BOT2 = {
    'rows': [
        ('Pam #8', "./x",    'x1', {},        False),  # 0
        ('Qi #9',  "../'..", 'BB', {},        False),  # 1  Pam steals 2nd
        ('Rae #0', ".-/x",   'x1', {4: 'R1'}, False),  # 2  passed ball, then single
        ('Ivy #1', "./x",    'x2', {4: 'R2'}, False),  # 3  passed ball, then double
        ('Jo #2',  "..",     '',   {4: 'R3'}, False),  # 4  passed ball...
        ('',       '',       '',   {4: 'R4'}, True),   # 5  ...and another: wild, so a second row
    ],
    'runners': [
        {'on': 0, 'moves': [[1, 2, 's'], [2, 3, 'p', '', M], [2, 4, '', '', LO]]},
        {'on': 1, 'moves': [[2, 2, 'p', '', M], [3, 3, 'p', '', M], [3, 4, '', '', LO]]},
        {'on': 2, 'at': LO, 'moves': [[3, 2, 'p', '', M], [3, 3, '', '', LO], [4, 4, 'p']]},
        {'on': 3, 'to': 2, 'at': LO, 'moves': [[4, 3, 'p'], [5, 4, 'p']]},
    ],
    'at_bats': [(0, 0), (1, 1), (2, 2), (3, 3), (4, 5)],
    'summary': (5, 'O:0 H:3/3 RUN LIMIT', '4'),
}

C_TOP4 = {   # Gia doubles at the bottom of column 2 ...
    'rows': [('Gia #9', ".x", 'x2', {}, False)],
    'runners': [{'on': 0, 'to': 2, 'moves': [], 'through': 0}],
    'at_bats': [(0, 0)],
    'continues': True,
}

C_TOP4_CONT = {   # ... and the half-inning carries on at the top of column 3
    'rows': [
        ('Hal #3', "./...", 'BB',       {2: circ('LE')},  False),  # 0  Gia out leaving early
        ('Ida #1', "..'x",  'x3',       {4: 'R1'},        False),  # 1  Hal steals 2nd, then triple
        ('Joy #0', "...'x", circ('F9'), {4: circ('2-1')}, True),   # 2  Ida out at home on a wild pitch
    ],
    'runners': [
        {'carry': 2, 'on': 0, 'moves': [[0, 2, '', 'out', M]]},
        {'on': 0, 'at': LO, 'moves': [[1, 2, 's', '', M], [1, 4, '', '', LO]]},
        {'on': 1, 'to': 3, 'at': LO, 'moves': [[2, 4, 'w', 'out']]},
    ],
    'at_bats': [(0, 0), (1, 1), (2, 2)],
    'summary': (2, 'O:3 H:2/6', '1'),
}

for half, p in ((C_TOP1, 'Hal'), (C_BOT1, 'Kim'), (C_TOP2, 'Hal'), (C_BOT2, 'Mae'),
                (C_TOP4_CONT, 'Hal')):
    half['next_pitcher'] = p
for half, name in ((C_TOP1, 'T1'), (C_BOT1, 'B1'), (C_TOP2, 'T2'), (C_BOT2, 'B2'), (C_TOP4, 'T4')):
    half['name'] = name
# T3, B3 and B4 have no runner actions mid at-bat, so they are the same as above.
# Copies, so the compressed page can carry its own pitcher notes and names.
C_TOP3 = dict(TOP3, continues=False, summary=(4, 'O:3 H:0/4', '0'), next_pitcher='Hal',
              rows=TOP3['rows'] + TOP3_CONT['rows'],
              runners=[{'on': 0, 'moves': [[1, 2]], 'through': 4}, {'on': 1, 'moves': [], 'through': 4}],
              at_bats=[(i, i) for i in range(5)])
C_BOT3, C_BOT4 = dict(BOT3), dict(BOT4)

EXAMPLE_COMPRESSED = {
    'columns': [[C_TOP1, C_BOT1, C_TOP2], [C_BOT2, C_TOP3, C_BOT3, C_TOP4], [C_TOP4_CONT, C_BOT4]],
    'header': EXAMPLE['header'],
    'box': {'away': ['2', '1', '0', '1', '', '', '4'], 'home': ['3', '4', '3', '0', '', '', '10']},
    'label': ('Compressed: the same game, with runner moves drawn inside the batter\'s own row, in order '
              'from top to bottom. A second row only when it gets wild (Jo, B2). Game called on time.'),
}
EXAMPLE['label'] = ('Worked example: one row per action. Half-innings alternate down the columns, '
                    'separated by changeover rows. Pencil marks are the scorer\'s.')


def stack(halves):
    """Join half-innings down one column, shifting their row numbers. Each is
    followed by its changeover row, unless it continues in the next column."""
    rows, runners, at_bats, sums, breaks, labels = [], [], [], [], [], []
    for h in halves:
        off = len(rows)
        rows += h['rows']
        if 'name' in h:
            labels.append([off, h['name']])
        if not h.get('continues'):
            rows.append(changeover_row(h.get('next_pitcher', '')))
            breaks.append(len(rows) - 1)
        for rn in h['runners']:
            r = dict(rn, on=rn['on'] + off, moves=[[m[0] + off] + list(m[1:]) for m in rn['moves']])
            if 'through' in rn:
                r['through'] = rn['through'] + off
            runners.append(r)
        at_bats += [(a + off, b + off) for a, b in h['at_bats']]
        if 'summary' in h:
            sums.append([h['summary'][0] + off, *h['summary'][1:]])
    return rows, {'runners': runners, 'at_bats': at_bats, 'summaries': sums,
                  'breaks': breaks, 'labels': labels}


# ── Situation figures (page 3) ────────────────────────────────────────────────
# (README figure name, title, caption). Laid out in three columns, in order.
FIGURES = [
    [
        ('passed_balls', 'Runners move during an at-bat',
         'Ava walks. Bea comes up: two passed balls (<b>p</b>) move Ava to 3B, each on its own row. '
         'Bea singles and Ava scores (R1). All of Bea\'s pitches stay on her first row; the '
         '<b>L</b> marks the rows that belong to her at-bat.'),
        ('dropped_third', 'Dropped third strike',
         '<b>K d3</b>. Circled if the batter is put out (Bea), not circled if she reaches. Cat is thrown '
         'out at first: circled 2-3 in 1B. Ava reaches safely.'),
        ('out_at_home', 'Out at home on a wild pitch',
         'Ava runs on a wild pitch (<b>w</b>) and is tagged out by the pitcher covering: circled '
         '2-1 in HOME. Eve keeps batting and flies out.'),
    ],
    [
        ('chaos_inning', 'Overthrows: one hit, four runs',
         'Three walks load the bases. Deb singles (R1), then each wild throw is its own row with the '
         'fielder\'s error on the runner lines: <b>e8</b>, <b>e4</b>, <b>e1</b>. Run limit.'),
        ('home_run', 'Home run',
         'The batter\'s line runs from Plate to HOME. Runners on base drop into it inside their own '
         'column, like streams joining a river. <b>R1-3</b> = three runs.'),
        ('sac_fly', 'Sacrifice fly',
         'Bea\'s fly out is circled in Plate; Ava tags from 3B and scores on the same row (<b>sf</b>).'),
    ],
    [
        ('steal_caught', 'Steal, then caught stealing',
         'Ava steals 2B (<b>s</b>) during Bea\'s at-bat, then is caught stealing 3B: circled '
         '<b>CS</b> at the base she was running to, and her line stops.'),
        ('leaving_early', 'Leaving early',
         'Circled <b>LE</b> in the base Ava left. "No pitch": that pitch is not written, so Bea\'s count '
         'is unchanged.'),
        ('double_play', 'Double play',
         'Each out circled where it happened: Ava at 2B (1-6), then the batter at 1B (6-3).'),
        ('fielders_choice', 'Fielder\'s choice',
         '<b>FC</b> in Plate: Bea reaches 1B while Ava is forced out at 2B (circled 6-4).'),
        (None, 'Pitches: read the count like the umpire',
         'Balls on the top track, strikes and fouls underneath, <b>x</b> on the line. '
         'Two balls over two strikes is 2-2. A foul after '
         'strike two changes nothing, so put it on whichever track has room.'),
    ],
]


# ── Reference page (page 1) ───────────────────────────────────────────────────
# Fielding-positions diagram for page 1: (number, label, x, y) in a 220x190 box, home at the bottom.
FIELD_SPOTS = [(1, 'P', 110, 112), (2, 'C', 110, 176), (3, '1B', 160, 112), (4, '2B', 140, 72),
               (5, '3B', 60, 112), (6, 'SS', 80, 72), (7, 'LF', 42, 52), (8, 'CF', 110, 22),
               (9, 'RF', 178, 52)]
FIELD_MARKS = ''.join(
    f'<circle cx="{x}" cy="{y}" r="9" class="pf-dot"/>'
    f'<text x="{x}" y="{y + 4.5}" class="pf-n">{n}</text>'
    f'<text x="{x + (13 if right else -13)}" y="{y + 4}" class="pf-l" '
    f'text-anchor="{"start" if right else "end"}">{lbl}</text>'
    for n, lbl, x, y in FIELD_SPOTS
    for right in [(x >= 110) != (lbl in ('LF', 'RF'))])     # corner outfielders: label inside the fence

REFERENCE_HTML = '''
<div class="ref-title">
  <h1>10U Softball Scorebook</h1>
  <p>One row for every action that changes the game. Read the game top to bottom like a timeline.</p>
</div>
<div class="ref-cols">
<div class="ref-col">
  <h2>The page</h2>
  <p><b>Half-innings alternate down each column</b>: Away 1st, Home 1st, Away 2nd&hellip;, with a
  changeover row between them. When a column fills, carry straight on at the top of the next one,
  with a dot on each occupied base.</p>
  <table class="ref">
    <tr><th>Batter</th><td>Name and number, on the first row of the at-bat only.</td></tr>
    <tr><th>Pitches</th><td>Every pitch of the at-bat, on its first row.</td></tr>
    <tr><th>Plate</th><td>The batter\'s own result.</td></tr>
    <tr><th>1B 2B 3B</th><td>Runner lines. Outs at a base are circled in that column.</td></tr>
    <tr><th>HOME</th><td>Runs, numbered through the half-inning: R1, R2&hellip;</td></tr>
  </table>
  <h2>Pitches</h2>
  <!--PDEMO-->
  <p class="pdemo-cap">Ball, ball, strike looking, strike swinging, foul, contact: 2-2 when she hit it.</p>
  <table class="ref">
    <tr><th class="k">.</th><td>Ball &mdash; top track</td></tr>
    <tr><th class="k">\'</th><td>Strike looking &mdash; bottom track</td></tr>
    <tr><th class="k">/</th><td>Strike swinging &mdash; bottom track</td></tr>
    <tr><th class="k">-</th><td>Foul &mdash; bottom track; after strike two, either track</td></tr>
    <tr><th class="k">x</th><td>Contact &mdash; on the line</td></tr>
  </table>
  <p>Left to right in the order thrown, one slot each. Count = top track, then bottom: balls&ndash;strikes,
  the way the umpire calls it.</p>
</div>
<div class="ref-col">
  <h2>Plate</h2>
  <table class="ref">
    <tr><th class="k">x1 x2 x3 x4</th><td>Single, double, triple, home run</td></tr>
    <tr><th class="k">BB &nbsp;HBP</th><td>Walk, hit by pitch</td></tr>
    <tr><th class="k">FC</th><td>Fielder\'s choice</td></tr>
    <tr><th class="k">K d3</th><td>Dropped third strike (circled if out)</td></tr>
    <tr><th class="k">&#9711;</th><td><b>A circle always means an out</b></td></tr>
  </table>
  <h2>Outs: write them where they happened</h2>
  <table class="ref">
    <tr><th class="k">F8 L3</th><td>Fly or liner caught &mdash; Plate</td></tr>
    <tr><th class="k">K</th><td>Strikeout &mdash; Plate</td></tr>
    <tr><th class="k">6-3 4-3</th><td>Ground out at first &mdash; 1B</td></tr>
    <tr><th class="k">1-6, 6-3</th><td>Double play &mdash; each at its base</td></tr>
    <tr><th class="k">CS</th><td>Caught stealing &mdash; base she ran to</td></tr>
    <tr><th class="k">LE</th><td>Left early &mdash; base she left</td></tr>
  </table>
  <h2>Fielding positions: numbers for outs</h2>
  <div class="posfig">
  <svg viewBox="0 0 220 190" width="100%">
    <path d="M10,70 Q110,-60 210,70" class="pf-line" fill="none"/>
    <path d="M110,160 L170,100 L110,40 L50,100 Z" class="pf-line pf-in"/>
    <path d="M110,160 L10,60 M110,160 L210,60" class="pf-line" fill="none"/>
    ''' + FIELD_MARKS + '''
  </svg>
  <p>1 pitcher, 2 catcher, 3 first, 4 second, 5 third, 6 shortstop, 7 left, 8 center,
  9 right. Write the fielders in the order they touch the ball: <b>6-3</b> is short to first.</p>
  </div>
</div>
<div class="ref-col">
  <h2>Runners</h2>
  <ul>
    <li>A move leaves a base near the <b>top</b> of its row and arrives near the <b>bottom</b>.</li>
    <li>Holding is a straight line down the column, drawn only to the next batter: dot each occupied base as she comes up. No new batter, no line.</li>
    <li>An out ends the line at a circled play. A run ends it in HOME.</li>
  </ul>
  <table class="ref">
    <tr><th class="k">p</th><td>Passed ball</td></tr>
    <tr><th class="k">w</th><td>Wild pitch</td></tr>
    <tr><th class="k">s</th><td>Steal</td></tr>
    <tr><th class="k">bk</th><td>Balk: everyone moves up</td></tr>
    <tr><th class="k">e#</th><td>Error / overthrow by fielder #</td></tr>
    <tr><th class="k">sf</th><td>Scored on a sacrifice fly</td></tr>
    <tr><th class="k">&nbsp;</th><td>No label: forced, or on the batter\'s play</td></tr>
  </table>
  <h2>Runner moves during an at-bat</h2>
  <p><b>Compressed:</b> draw them inside the batter\'s row, in order from top to bottom. Use a second
  row only when it gets wild. <b>Full:</b> give each runner action its own row. Either way, extra rows
  of one at-bat get an <b>L</b> down the Batter|Pitches border.</p>
  <h2>End of a half-inning</h2>
  <p>Use the next row as the changeover: trace the printed lines above and below it, and add three
  short strokes at each end, out past the table. In it box the inning\'s runs in HOME, write
  <span class="k">O:3 H:2/5</span> (outs; hits this inning / game) beside it, and the next
  half-inning\'s pitcher in the Batter box: <span class="k">P:Ava</span>. Name the next half-inning
  (<span class="k">B1</span>, <span class="k">T2</span>&hellip;) in the margin just under it.</p>
  <p>The header P is the home starter, who pitches the top of the 1st; the away starter goes in the
  first changeover. Mid-inning change: <span class="k">PC: Name#</span> in the Batter box.</p>
</div>
</div>
'''
