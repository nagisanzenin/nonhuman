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
DURATION = 21
# Condensed from the local h09 cli.jsonl and rollout.jsonl. The first field
# is a model-call ordinal, shared by both terminals. Verbs are editorial.
# Shell snippets omit paths and flags, and diff lines abbreviate type hints.
# The first batch used "cat .../mock_infobase.py | head -320" vs
# grep -nE 'ILIKE|ilike|class MockSite|def things|import re' on the same file.
TIMES = {1:0, 2:3.55, 5:4.6, 9:5.4, 10:5.9, 12:8.0, 13:9.1, 14:9.8,
         15:10.9, 16:12.1, 20:12.85, 21:13.45, 30:14.45, 31:15.2,
         36:15.95, 37:16.85}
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
        (1, 1.64, 'code', '  …'),
        (1, 1.8, 'code', ' 21  class MockSite:'),
        (1, 1.96, 'code', '  …'),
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
    p = charts.THEME[theme]
    ink, muted, signal = (p[k] for k in ('t1', 'muted', 'brand'))
    blue, red, success = (('#91C5FF', '#FFA28E', '#6CE4AC') if theme=='dark'
                          else ('#1559A0', '#B73020', '#086C46'))
    body, css = [], []
    add = body.append

    def text(x, y, label, size=23, color=ink, bold=500, align='start', mono=True):
        font = charts.MONO if mono else charts.FONT
        add(f'<text x="{x}" y="{y}" fill="{color}" font-family="{font}" font-size="{size}" '
            f'font-weight="{bold}" text-anchor="{align}" letter-spacing="{-size*.03:.2f}" '
            f'xml:space="preserve">{escape(str(label))}</text>')

    def anim(name, prop, frames, ease='ease-in-out'):
        if still:
            return
        keys = ''.join(f'{t/DURATION*100:.4f}%{{{prop}:{val}}}' for t,val in frames)
        css.append(f'@keyframes {name}{{{keys}}}.{name}{{animation:{name} {DURATION}s {ease} infinite both}}')

    def wrap(name, visible=False):
        add(f'<g class="{name}" opacity="{int(visible)}">')

    def end():
        add('</g>')

    def reveal(name, t, until=DURATION):
        anim(name, 'opacity', [(0,0),(t,0),(t+.17,1),(until-.32,1),(until,0)])

    def rule(x1, x2, y):
        add(f'<path d="M{x1} {y}H{x2}" stroke="{p["border"]}" stroke-width="2"/>')

    def row(kind, label, y, color, index, t):
        if kind in ('Read','Search','Edit','Run'):
            add(f'<circle cx="29" cy="{y-8}" r="6" fill="{color}"/>')
            text(48, y, kind, 24, color, 700)
            text(61+len(kind)*14, y, label, 23, ink)
        elif kind in ('cmd','add','del'):
            c = {'cmd':blue,'add':success,'del':red}[kind]
            if kind!='cmd':
                add(f'<rect x="16" y="{y-25}" width="474" height="32" fill="{c}" opacity=".09" rx="4"/>')
            text(24,y,{'cmd':'$','add':'+','del':'−'}[kind],23,c,650)
            if kind=='cmd' and not still:
                limit=min(.38,len(label)*.021)
                width=round(len(label)*13.25,1)
                anim('type'+index,'transform',[(0,'translateX(0px)'),(t,'translateX(0px)'),
                     (t+limit,f'translateX({width}px)'),(DURATION,f'translateX({width}px)')],f'steps({len(label)},end)')
                add(f'<clipPath id="clip{index}"><rect class="type{index}" x="-405" y="{y-26}" width="454" height="34"/></clipPath>')
                anim('blink'+index,'opacity',[(0,0),(t,1),(t+limit+.08,1),(t+limit+.17,0),(DURATION,0)])
                wrap('blink'+index)
                add(f'<rect class="type{index}" x="50" y="{y-19}" width="10" height="22" fill="{blue}"/>')
                end()
                add(f'<g clip-path="url(#clip{index})">')
                text(49, y, label, 23, ink)
                end()
            else:
                text(49,y,label,23,c if kind!='cmd' else ink)
        elif kind=='code':
            text(48,y,label,22,p['t2'] if 'class ' in label or 'def ' in label else muted)
        elif kind in ('grade','done'):
            text(22,y,'✓',26,color,700,mono=False)
            text(51,y,label,24,color,700)
        else:
            c={'ok':success,'warn':red,'result':color}[kind]
            add(f'<path d="M29 {y-17}v10h10" fill="none" stroke="{muted}" stroke-width="2"/>')
            text(51,y,label,23,c,600)

    add(f'<rect width="1080" height="608" rx="17" fill="{p["canvas"]}"/>')
    text(23,52,'›',38,signal,700)
    text(58,51,'Fix author matching in Open Library',31,ink,650,mono=False)
    text(1055,48,'h09',24,muted,500,'end')
    for col, arm in enumerate(ARMS):
        c = signal if col else ink
        totals, cost = runs[arm]
        last = len(totals)
        finish = TIMES[last]
        add(f'<g transform="translate({22+524*col} 78)">')
        add(f'<rect width="512" height="444" rx="15" fill="{p["tile"]}" stroke="{p["border"]}" stroke-width="2"/>')
        rule(0,512,64)
        rule(0,512,380)
        add(f'<path d="M23 23l11 10-11 10m18 0h13" stroke="{c}" stroke-width="3.5" fill="none" stroke-linecap="round"/>')
        text(70,44,arm,31,c,700)
        if not still:
            anim(f'live{col}','opacity',[(0,1),(finish-.16,1),(finish,0),(20.6,0),(21,1)])
            wrap(f'live{col}')
            text(486,41,'working',21,muted,500,'end')
            add(f'<circle cx="383" cy="33" r="6" fill="{blue}" class="pulse"/>')
            end()
            reveal('done'+arm,finish)
        wrap('done'+arm,True)
        text(486,41,'done',22,c,650,'end')
        end()

        rows = ACTIONS[arm]
        add(f'<clipPath id="view{col}"><rect x="12" y="74" width="488" height="296"/></clipPath>')
        add(f'<g clip-path="url(#view{col})">')
        offset=max(0,len(rows)-8)*37
        scroll=[(0,'translateY(0px)')]
        anim('track'+arm,'opacity',[(0,1),(20.58,1),(21,0)])
        wrap('track'+arm,True)
        add(f'<g class="scroll{col}" transform="translate(0 {-offset})">')
        for i,(call,delay,kind,label) in enumerate(rows):
            if still and i < len(rows)-8:
                continue
            t = TIMES[call]+delay
            index=f'{col}x{i}'
            y = 103+i*37
            if i>=8:
                start=max(t-.06,scroll[-1][0]+.001)
                duration=min(.29,TIMES[rows[i+1][0]]+rows[i+1][1]-t-.01) if i+1<len(rows) else .29
                scroll.extend([(start,scroll[-1][1]),(start+duration,f'translateY({-37*(i-7)}px)')])
            if i < 8:
                reveal('line'+index,t)
            wrap('line'+index,True)
            row(kind,label,y,c,index,t)
            end()
        scroll.append((DURATION,scroll[-1][1]))
        anim(f'scroll{col}','transform',scroll)
        end()
        end()
        end()
        # Cumulative estimates at milestones only. No interpolation of observed values.
        marks=[k for k in TIMES if k<=last]
        for i,call in enumerate(marks):
            if still and call!=last:
                continue
            name=f'bill{col}x{i}'
            start=TIMES[call]
            stop=TIMES[marks[i+1]] if i+1<len(marks) else DURATION
            keys=([(0,0)] if start else [])+[(start,1),(stop,0)]
            anim(name,'opacity',keys,'step-end')
            wrap(name,call==last)
            text(23,422,f'{call} call'+('s' if call!=1 else ''),26,c,650)
            text(486,422,f'est. ${totals[call-1]:.2f}',26,c,650,'end')
            end()
        end()
    anim('pulse','opacity',[(i*.5,1 if i%2==0 else .25) for i in range(43)])
    captions=[(.32,5.93,'Same file. 320 lines vs 2 matching lines.'),
              (5.93,9.62,'nonhuman starts editing while baseline reads more code.'),
              (9.62,12.1,'Baseline adds regression tests before editing.'),
              (12.1,17.35,'nonhuman stops at 16 calls. Baseline keeps testing.'),
              (17.35,20.95,f'8/8 tests passed on both sides · {saving:.1f}% lower estimated cost')]
    for i,(start,stop,label) in enumerate(captions):
        if still and i!=4:
            continue
        name=f'cap{i}'
        reveal(name,start,stop)
        wrap(name,i==4)
        text(540,579,label,31,signal if i==4 else p['t2'],620,'middle',False)
        end()
    style='<style>@media (prefers-reduced-motion:no-preference){'+''.join(css)+'}</style>' if css else ''
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 608" width="1080" height="608" role="img">\n'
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
