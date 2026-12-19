"""Build the h09 README replay. Run from repo root with Python 3.10+."""
import argparse
import csv
import json
from html import escape
from pathlib import Path
from xml.etree import ElementTree

import charts

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'results/real_gpt_astra'
ARMS = ('baseline', 'nonhuman')
DURATION = 22
# Condensed from the local h09 cli.jsonl and rollout.jsonl. The first field
# is a model-call ordinal, shared by both terminals. Verbs are editorial.
# Shell snippets omit paths and flags, and diff lines abbreviate type hints.
# The first batch used "cat .../mock_infobase.py | head -320" vs
# grep -nE 'ILIKE|ilike|class MockSite|def things|import re' on the same file.
TIMES = {1:0, 2:3.55, 5:4.6, 9:5.4, 10:5.9, 12:8.0, 13:9.1, 14:9.8,
         15:10.9, 16:12.1, 20:13.85, 21:14.45, 30:15.45, 31:16.2,
         36:16.95, 37:17.85}
COMMON = [
    (2, .0, 'Read', 'load_book.py'),
    (2, .46, 'code', '134  def find_author(name):'),
]
PATCH = [
    (.0, 'Edit', 'load_book.py'),
    (.34, 'del', 'def find_author(name):'),
    (.57, 'add', 'def find_author(author: dict) …'),
]
ACTIONS = {
    'baseline': [
        (1, .08, 'Read', 'mock_infobase.py'),
        (1, .52, 'cmd', 'cat … | head -320'),
        (1, 1.13, 'code', '  4  import datetime'),
        (1, 1.8, 'code', ' 21  class MockSite:'),
        (1, 2.1, 'code', '167  def things(self, query):'),
        (1, 2.46, 'result', '320 lines returned'),
        *COMMON,
        (5, .0, 'cmd', 'python -m pytest -q …'),
        (5, .47, 'ok', '20 passed'),
        (9, .0, 'Read', 'connection.py'),
        (9, .38, 'cmd', 'cat … | head -240'),
        (10, .46, 'Read', 'dbstore.py'),
        (10, .92, 'cmd', "sed -n '650,751p' …"),
        (12, .0, 'Read', 'add_book/__init__.py'),
        (12, .44, 'cmd', "sed -n '655,700p;940,985p' …"),
        (14, .0, 'Edit', 'test_load_book.py'),
        (14, .3, 'cmd', 'python -m pytest -q …'),
        (14, .78, 'warn', '9 failed, 28 passed'),
        *((15, dt, kind, label) for dt,kind,label in PATCH),
        (15, .89, 'ok', '37 focused tests passed'),
        (20, .0, 'cmd', 'python -m pytest . …'),
        (21, .0, 'warn', '2 network errors'),
        (30, .0, 'Run', 'Offline tests'),
        (30, .35, 'cmd', 'python -m pytest . --ignore=…'),
        (31, .0, 'ok', '1,868 passed offline'),
        (36, .0, 'cmd', 'git diff --check'),
        (37, .0, 'done', 'Fix submitted'),
        (37, .48, 'grade', '8/8 grading tests passed'),
    ],
    'nonhuman': [
        (1, .08, 'Search', 'mock_infobase.py'),
        (1, .52, 'cmd', 'grep -nE …'),
        (1, 1.13, 'code', ' 21  class MockSite:'),
        (1, 1.38, 'code', '167  def things(self, query):'),
        (1, 1.68, 'result', '2 lines returned'),
        *COMMON,
        (5, .0, 'cmd', 'git grep -inE … | head …'),
        (9, .0, 'Read', 'dbstore.py'),
        *((10, dt, kind, label) for dt,kind,label in PATCH),
        (10, .94, 'cmd', 'pytest -q …'),
        (10, 1.44, 'ok', '25 focused tests passed'),
        (12, .0, 'cmd', 'make test'),
        (12, .62, 'warn', '2 network errors'),
        (13, .0, 'cmd', 'npm run test'),
        (13, .57, 'cmd', 'make test-i18n'),
        (14, .37, 'ok', 'JS and translations passed'),
        (15, .0, 'cmd', 'git status --short'),
        (15, .47, 'code', 'M  …/load_book.py'),
        (16, .0, 'done', 'Fix submitted'),
        (16, .48, 'grade', '8/8 grading tests passed'),
    ],
}


def load():
    def records(name):
        with (RESULTS / name).open() as f:
            return [r for r in csv.DictReader(f) if r['task'] == 'h09']

    audit = json.loads((RESULTS / 'audit.json').read_text())
    grades = [json.loads(s) for s in (RESULTS / 'grades_astra.jsonl').read_text().splitlines()]
    assert len({r['prompt'] for r in audit['runs'] if r['task'] == 'h09'}) == 1
    rates = audit['standard_usd_per_million']
    runs = {}
    for arm in ARMS:
        grade, = [g for g in grades if g['arm'] == arm and g['task'] == 'h09']
        assert grade['resolved'] and grade['f2p'] == grade['p2p'] == [4, 4]
        calls = [c for c in records('billed_calls.csv') if c['arm'] == arm]
        run, = [r for r in records('billed_runs.csv') if r['arm'] == arm]
        assert len(calls) == int(run['calls']) == ACTIONS[arm][-1][0]
        assert [int(r['call']) for r in calls] == list(range(1, len(calls)+1))
        for key in ('in', 'cr', 'out'):
            assert int(run[key]) == sum(int(c[key]) for c in calls)
        cost = sum(int(run[k]) * rates[r] for k, r in
                   [('in','fresh'), ('cr','cached'), ('out','output')]) / 1e6
        totals = []
        for call in calls:
            subtotal = sum(int(call[k]) * rates[r] for k,r in
                           [('in','fresh'), ('cr','cached'), ('out','output')]) / 1e6
            totals.append(subtotal + (totals[-1] if totals else 0))
        assert abs(totals[-1] - cost) < 1e-8
        runs[arm] = (totals, cost)
    ratios = [(v['nonhuman'], model, k)
              for model, _, _, d, _ in charts.hero_specs(charts.THEME['dark'])
              for k, v in d['per_task'].items()]
    ratio = runs['nonhuman'][1] / runs['baseline'][1]
    best, model, task = min(ratios)
    assert len(ratios) == 80 and (model, task) == ('astra', 'h09') and abs(best-ratio)<1e-8
    assert round((1-ratio)*100, 1) == 73.6
    return runs, (1-ratio)*100


def draw(theme, runs, saving, still=False):
    """Two terminal streams with one shared editorial playhead."""
    p = charts.THEME[theme]
    dark = theme == 'dark'
    ink, muted, lime = (p[k] for k in ('t1', 'muted', 'brand'))
    base, chrome, divider, secondary, cool, error, ok, cursor = (
        ('#0d0f12', '#15181c', '#2c3036', '#c6ccd4', '#9cc7fb', '#ff9d93', '#83deb8', '#dadde2')
        if dark else
        ('#ffffff', '#f6f7f8', '#d9dde1', '#3a424e', '#225c9b', '#b23d39', '#167451', '#35475b')
    )
    body, css = [], []
    add = body.append

    def text(x, y, label, size=22, color=ink, weight=400, align='start', mono=True):
        font = 'SFMono-Regular, Menlo, Consolas, monospace' if mono else charts.FONT
        spacing = -.023 * size
        add(f'<text x="{x}" y="{y}" fill="{color}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{align}" letter-spacing="{spacing:.2f}" '
            f'xml:space="preserve">{escape(str(label))}</text>')

    def anim(name, prop, frames, ease='ease-in-out'):
        if still:
            return
        assert all(0 <= t <= DURATION for t, _ in frames), name
        assert all(a[0] <= b[0] for a, b in zip(frames,frames[1:])), name
        keys = ''.join(f'{t/DURATION*100:.4f}%{{{prop}:{val}}}' for t,val in frames)
        css.append(f'@keyframes {name}{{{keys}}}.{name}{{animation:{name} {DURATION}s {ease} infinite both}}')

    def wrap(name, visible=True):
        add(f'<g class="{name}" opacity="{int(visible)}">')

    def close():
        add('</g>')

    def reveal(name, t, until=DURATION):
        anim(name, 'opacity', [(0,0),(t,0),(t+.17,1),(until-.25,1),(until,0)])

    def path(d, color, width=2):
        add(f'<path d="{d}" stroke="{color}" stroke-linejoin="round" stroke-linecap="round" '
            f'stroke-width="{width}" fill="none"/>')

    def dot(x, y, r, color):
        add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

    def row(kind, label, y, index, t, main):
        symbols = {
            'Read': 'M3 1H14L20 7V22H3ZM14 1V7H20M7 12H16M7 16H14',
            'Search': 'M17 10A7.5 7.5 0 1 1 2 10A7.5 7.5 0 1 1 17 10M15 16L21 22',
            'Edit': 'M2 21L4 15L17 2Q18 1 19 2L21 4Q22 5 21 6L8 19ZM14 5L18 9',
            'Run': 'M5 2L21 12L5 22Z',
        }
        if kind in symbols:
            add(f'<g transform="translate(32 {y-20}) scale(.88)">')
            path(symbols[kind], main, 2)
            close()
            text(68, y, kind, 23, main, 600, mono=False)
            text(68+dict(Read=66, Edit=51, Search=82, Run=55)[kind], y, label, 21, secondary)
        elif kind == 'cmd':
            text(33,y,'$',22,cool,500)
            if not still:
                n = len(label)
                duration = min(.37,n*.018)
                width = round(n*12.85,1)
                anim('type'+index, 'transform', [(0,'translateX(0px)'), (t,'translateX(0px)'),
                     (t+duration,f'translateX({width}px)'),(DURATION,f'translateX({width}px)')],f'steps({n},end)')
                add(f'<clipPath id="clip{index}"><rect class="type{index}" x="-412" y="{y-24}" width="480" height="33"/></clipPath>')
                anim('cursor'+index,'opacity',[(0,0),(t,0),(t+.03,1),(t+duration+.07,1),(t+duration+.16,0),(DURATION,0)])
                wrap('cursor'+index,False)
                add(f'<rect class="type{index}" x="69" y="{y-18}" width="9" height="22" fill="{cursor}"/>')
                close()
                add(f'<g clip-path="url(#clip{index})">')
            text(68, y, label, 22)
            if not still:
                close()
        elif kind in ('add','del'):
            color = ok if kind=='add' else error
            add(f'<rect x="20" y="{y-27}" width="520" height="38" rx="5" fill="{color}" opacity=".085"/>')
            text(33,y,'+' if kind=='add' else '−',23,color)
            text(68,y,label,22,color)
        elif kind == 'code':
            if label[:3].strip().isdigit():
                text(92,y,label[:3].strip(),19,muted,400,'end')
                text(112,y,label[5:],21,secondary)
            else:
                text(68,y,label,21,secondary)
        elif kind == 'done':
            path(f'M34 {y-16}l8 8 -8 8m12 0h7',muted,2)
            text(68,y,label,22,secondary)
        elif kind == 'grade':
            path(f'M34 {y-8}l5 5 12 -13',main,2.5)
            text(68,y,label,23,main,550,mono=False)
        else:
            color = {'ok':ok, 'warn':error, 'result':main}[kind]
            path(f'M38 {y-16}v5q0 5 5 5h7',muted,1.7)
            text(68,y,label,22,color,500)

    # The two progress bars share an ordinal clock. Each denominator is
    # the observed number of calls in that run. Space skipped commands
    # evenly between retained actions, with a reading pause at call 16.
    clock = dict(TIMES)
    clock[17] = 13.32
    anchors = sorted(clock)
    for a, b in zip(anchors, anchors[1:]):
        for k in range(a+1, b):
            clock[k] = clock[a] + (clock[b] - clock[a]) * (k-a) / (b-a)

    add('<defs><clipPath id="shell"><rect width="1120" height="620" rx="22"/></clipPath></defs>')
    add('<g clip-path="url(#shell)">')
    add(f'<rect width="1120" height="620" fill="{base}"/>')
    add('<g id="task">')
    add(f'<rect width="1120" height="79" fill="{chrome}"/>')
    for x,y in ((44,30),(35,46),(53,46)):
        dot(x,y,5.4,lime)
    text(85,49,'Open Library',26,ink,620,mono=False)
    path('M252 30l8 9 -8 9',muted,2)
    text(284,49,'Fix author matching',26,secondary,450,mono=False)
    text(1084,47,'H09',21,muted,500,'end')
    path('M0 79H1120 M560 79V544 M0 544H1120',divider,1.5)
    close()
    for col,arm in enumerate(ARMS):
        main = lime if col else ink
        totals, _ = runs[arm]
        last = len(totals)
        finish = TIMES[last]+.25
        add(f'<g id="pane-{arm}" transform="translate({560*col} 0)">')
        text(32,136,arm,32,main,600,mono=False)
        if not still:
            anim('live'+arm,'opacity',[(0,1),(finish-.18,1),(finish,0),(DURATION-.25,0),(DURATION,1)])
            wrap('live'+arm,False)
            add('<g transform="translate(433 127)"><g class="spin">')
            path('M0 -9A9 9 0 1 1 -9 0',secondary,2.5)
            close()
            close()
            text(528,134,'Running',20,secondary,450,'end',False)
            close()
            reveal('done'+arm,finish)
        wrap('done'+arm)
        path('M452 126l5 5 11 -12',main,2.4)
        text(528,134,'Done',21,main,550,'end',False)
        close()
        path('M32 162H528 M32 430H528',divider,1.4)

        rows = ACTIONS[arm]
        add(f'<clipPath id="view{col}"><rect x="12" y="170" width="536" height="252"/></clipPath>')
        add(f'<g clip-path="url(#view{col})">')
        offset = (len(rows)-6)*42
        scroll=[(0,'translateY(0px)')]
        anim('track'+arm,'opacity',[(0,1),(DURATION-.33,1),(DURATION,0)])
        wrap('track'+arm)
        add(f'<g class="scroll{col}" transform="translate(0 {-offset})">')
        for i,(call,delay,kind,label) in enumerate(rows):
            if still and i < len(rows)-6:
                continue
            t = TIMES[call]+delay
            index=f'{col}x{i}'
            if i>=6:
                start = t-.075
                duration = .31
                if i+1<len(rows):
                    duration = min(duration,TIMES[rows[i+1][0]]+rows[i+1][1]-t-.005)
                scroll.extend([(start,scroll[-1][1]),(start+duration,f'translateY({-42*(i-5)}px)')])
            else:
                reveal('line'+index,t)
            wrap('line'+index)
            row(kind,label,199+i*42,index,t,main)
            close()
        scroll.append((DURATION,scroll[-1][1]))
        anim(f'scroll{col}','transform',scroll,'cubic-bezier(.22,.61,.36,1)')
        close()
        close()
        close()

        # Prices are cumulative, read directly at each logged model call.
        text(32,481,'Model calls',21,muted,450,mono=False)
        text(302,481,'Est. cost',21,muted,450,mono=False)
        track = '#31363d' if dark else '#e1e5e8'
        fill = lime if col else ('#c6cdd6' if dark else '#525d6d')
        path('M35 510H525',track,7)
        advances = [(0, 'scaleX(0)')]
        for call in range(1,last+1):
            start=clock[call]
            stop=clock[call+1] if call<last else DURATION
            duration=min(.25, (stop-start)*.95)
            if call>1:
                advances.append((start,advances[-1][1]))
            advances.append((start+duration,f'scaleX({call/last:.6f})'))
            if still and call!=last:
                continue
            name=f'bill{col}x{call}'
            anim(name,'opacity',([(0,0)] if start else [])+[(start,1),(stop,0)],'step-end')
            wrap(name,call==last)
            text(149,483,f'{call}/{last}',26,main,550)
            text(528,483,f'${totals[call-1]:.2f}',28,ink,550,'end')
            close()
        anim('fill'+arm, 'transform', advances + [(DURATION,'scaleX(1)')], 'cubic-bezier(.35,0,.3,1)')
        add(f'<g transform="translate(35 510)"><g class="fill{arm}">')
        path('M0 0H490',fill,7)
        close()
        close()
        close()

    anim('spin','transform',[(0,'rotate(0deg)'),(DURATION,'rotate(7920deg)')],'linear')
    captions=[(.12,5.88,'Same file. 320 lines returned vs 2.'),
              (5.88,9.68,'nonhuman edits the function first.'),
              (9.68,12.36,'Baseline writes regression tests first.'),
              (12.36,18.55,'nonhuman finished in 16 calls. Baseline continues testing.'),
              (18.55,DURATION,f'Same 8 tests passed. Estimated cost fell {saving:.1f}%.')]
    add('<g id="captions">')
    for i,(start,stop,label) in enumerate(captions):
        if still and i!=4:
            continue
        name=f'cap{i}'
        reveal(name,start,stop)
        wrap(name,i==4)
        text(560,591,label,26,ink if i==4 else secondary,550,'middle',False)
        close()

    close()
    close()
    add(f'<rect x="1" y="1" width="1118" height="618" rx="21" fill="none" stroke="{divider}" stroke-width="2"/>')
    style='<style>@media (prefers-reduced-motion:no-preference){'+''.join(css)+'}</style>' if css else ''
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 620" width="1120" height="620" role="img">\n'
            '<title>Open Library h09 · two Codex sessions</title>\n'
            '<desc>Selected commands and edits from two runs. Baseline used 37 model calls, nonhuman used 16. '
            'Both passed all eight grading tests. Estimated costs were $1.75 and $0.46.</desc>\n'
            f'{style}\n'+'\n'.join(body)+'\n</svg>\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    runs,saving=load()
    for theme in ('dark','light'):
        svg=draw(theme,runs,saving)
        still = draw(theme, runs, saving, still=True)
        ElementTree.fromstring(svg)
        ElementTree.fromstring(still)
        for variant, content in [('replay', svg), ('still', still)]:
            target = ROOT / f'assets/h09-{variant}-{theme}.svg'
            if args.check:
                if not target.is_file() or target.read_text() != content:
                    raise SystemExit(f'Out of date: {target}')
            else:
                target.write_text(content)
