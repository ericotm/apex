"""Build the APEX web app into _site/.

Usage: python -I tools/build_app.py [folder with f1.json and maps.json]

src/*.html are the screens (a small template plus a script), src/shared.js is shared by all of them.
Each template is compiled into a plain JavaScript render function, so the app needs no framework.

  {{x.y}}                  a value               onClick="{{x.go}}"   an event handler
  <sc-if value="{{x}}">    show when true        <sc-for list="{{xs}}" as="x">  repeat
  <!--CAR:x.car:120-->     car drawing from carArt(), 120px wide
  <!--FACE:x.f:css-->      driver photo (or helmet) with that css; FACEIF hides it when x.f is empty
  <!--HEAD:x.f:x.col:40--> small head on the team colour; HEADIF shows a colour bar when x.f is empty
  <!--LOGO:x.lg-->         team logo, if there is one for that season
  <!--MARK:x.mk:30-->      small white team logo from PICS.marks, see marks() in shared.js
"""
import hashlib
import json
import pathlib
import re
import shutil
import sys
from html.parser import HTMLParser

root = pathlib.Path(__file__).resolve().parent.parent
out = root / '_site'
LAST = 9999  # "still in use"
LOGO_FILES = [  # team, first season, last season, file
    ('McLaren', 2002, LAST, 'mclaren'), ('Mercedes', 2012, LAST, 'mercedes'), ('Alpine', 2021, LAST, 'alpine'),
    ('Audi', 2026, LAST, 'audi'), ('Cadillac', 2026, LAST, 'cadillac'), ('Haas', 2023, 2025, 'haas'),
    ('Red Bull', 2005, 2012, 'redbull'),
]
SCREENS = [  # address, source file, page title
    ('season', 'Main', 'Season'), ('race', 'Race', 'Race'), ('tracks', 'Tracks', 'Tracks'), ('drivers', 'Driver', 'Drivers'), ('teams', 'Team', 'Teams'),
    ('records', 'Records', 'Records'), ('compare', 'Compare', 'Compare'), ('credits', 'Credits', 'Photo credits'),
]
LINKS = {f'{f}.dc.html': f'#/{a}' for a, f, _ in SCREENS}


# ---- shared pieces of markup ----
def car(m):
    c, w = m[1], int(m[2])
    return (f'<svg class="carart" viewBox="0 0 220 56" style="width: {w}px; height: {round(w * 56 / 220)}px; flex: none" aria-hidden="true">'
            f'<image href="{{{{{c}.pic}}}}" x="0" y="2" width="220" height="52"></image>'
            f'<path d="{{{{{c}.dark}}}}" fill="#2a2d33" stroke="rgba(255,255,255,.35)" stroke-width="1"></path>'
            f'<path d="{{{{{c}.head}}}}" fill="#e9e9ee"></path>'
            f'<path d="{{{{{c}.body}}}}" fill="{{{{{c}.c1}}}}" stroke="rgba(255,255,255,.4)" stroke-width="1"></path>'
            f'<path d="{{{{{c}.acc}}}}" fill="{{{{{c}.c2}}}}"></path>'
            f'<path d="{{{{{c}.wheels}}}}" fill="#101114" stroke="rgba(255,255,255,.45)" stroke-width="1.5"></path>'
            f'<path d="{{{{{c}.rims}}}}" fill="#8b8f98"></path></svg>')


HELMET = ('<svg viewBox="0 0 64 60" style="{}" aria-hidden="true"><path d="M6 36C6 16 20 5 36 5c15 0 23 11 23 25v8H36l-4 9H12C8 47 6 42 6 36Z" '
          'fill="rgba(0,0,0,.78)" stroke="rgba(255,255,255,.45)" stroke-width="1.5"></path><path d="M35 20h23v12H37z" fill="rgba(255,255,255,.75)"></path></svg>')


def if_(v, body):
    return f'<sc-if value="{{{{{v}}}}}">{body}</sc-if>'


def photo(m):
    f, css = m[2], m[3]
    h = int(re.search(r'height: (\d+)px', css)[1])
    box = f'{css}; width: {round(h * .8)}px; flex: none'
    return (if_(f + '.on', f'<span class="face" style="display: block; {box}; {{{{{f}.big}}}}" aria-hidden="true"></span>')
            + if_(f + '.off', f'<span class="face" style="display: flex; align-items: flex-end; justify-content: center; {box}" aria-hidden="true">{HELMET.format("width: 62%; margin-bottom: 8%")}</span>'))


def head(m):
    f, col, w = m[2], m[3], m[4]
    box = f'width: {w}px; height: {w}px; border-radius: 6px; flex: none; overflow: hidden; background-color: {{{{{col}}}}}'
    s = (if_(f + '.on', f'<span style="display: block; {box}; {{{{{f}.head}}}}" aria-hidden="true"></span>')
         + if_(f + '.off', f'<span style="display: flex; align-items: center; justify-content: center; {box}" aria-hidden="true">{HELMET.format("width: 68%")}</span>'))
    if m[1]:
        s += if_(f.split('.')[0] + '.team', f'<span style="width: 4px; height: 30px; border-radius: 2px; flex: none; background: {{{{{col}}}}}"></span>')
    return s


def logo(m):
    return if_(m[1] + '.on', f'<img src="{{{{{m[1]}.src}}}}" alt="" style="height: 24px; max-width: 78px; object-fit: contain; flex: none; background: #f2f2f5; border-radius: 4px; padding: 3px 6px; box-sizing: border-box">')


def mark(m):
    k, w = m[1], m[2]
    return if_(k + '.slot', f'<span style="width: {w}px; height: {w}px; flex: none; display: block">'
               + if_(k + '.on', f'<img src="{{{{{k}.src}}}}" alt="" style="width: {w}px; height: {w}px; display: block">') + '</span>')


# ---- template -> JavaScript ----
VOID = {'input', 'img', 'br', 'hr'}
CASE = {'viewbox': 'viewBox', 'preserveaspectratio': 'preserveAspectRatio'}
EVENTS = {'onclick': 'click', 'onchange': 'change', 'onmouseenter': 'mouseenter'}
js = lambda s: json.dumps(s, ensure_ascii=False)


class Template(HTMLParser):
    def __init__(self, name):
        super().__init__()
        self.name, self.root = name, ('root', {}, [])
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = (tag, dict(attrs), [])
        self.stack[-1][2].append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1][2].append((tag, dict(attrs), []))

    def handle_endtag(self, tag):
        top = self.stack.pop()
        if top[0] != tag:
            raise SystemExit(f'{self.name}: <{top[0]}> closed by </{tag}> at line {self.getpos()[0]}')

    def handle_data(self, data):
        self.stack[-1][2].append(data)


def ref(path, scope):
    parts = path.strip().split('.')
    return '?.'.join(parts if parts[0] in scope else ['v'] + parts)


def text(s, scope):
    """'a {{b}} c' -> JavaScript string expression"""
    bits = re.split(r'\{\{(.*?)\}\}', s)
    parts = [js(b) if i % 2 == 0 else f'$t({ref(b, scope)})' for i, b in enumerate(bits) if i % 2 or b]
    return '+'.join(parts) or '""'


def compile_kids(kids, scope):
    res = []
    for k in kids:
        if isinstance(k, str):
            if k.strip() or '\n' not in k:
                res.append(text(re.sub(r'\s+', ' ', k), scope))
            continue
        tag, at, sub = k
        if tag == 'sc-if':
            # always one slot, so what follows keeps its place when this appears or goes
            res.append(f'({ref(at["value"][2:-2], scope)})?{group(sub, scope)}:null')
        elif tag == 'sc-for':
            res.append(f'({ref(at["list"][2:-2], scope)}||[]).map({at["as"]}=>{group(sub, scope | {at["as"]})})')
        else:
            props = []
            for a, v in at.items():
                v = v or ''
                if a in EVENTS:
                    props.append(f'{js("@" + EVENTS[a])}:{ref(v[2:-2], scope)}')
                elif a in ('value', 'disabled'):
                    props.append(f'{js(a)}:{ref(v[2:-2], scope) if v.startswith("{{") else js(v)}')
                else:
                    props.append(f'{js(CASE.get(a, a))}:{text(LINKS.get(v, v) if a == "href" else v, scope)}')
            res.append(f'$h({js(tag)},{{{",".join(props)}}},[{",".join(compile_kids(sub, scope))}])')
    return res


def group(sub, scope):
    c = compile_kids(sub, scope)
    return c[0] if len(c) == 1 else '[' + ','.join(c) + ']'


def screen(address, name, title):
    s = (root / 'src' / f'{name}.html').read_text(encoding='utf-8')
    html = re.search(r'<template>(.*)</template>', s, re.S)[1]
    html = re.sub(r'<!--CAR:([\w.]+):(\d+)-->', car, html)
    html = re.sub(r'<!--FACE(IF)?:([\w.]+):([^>]+?)-->', photo, html)
    html = re.sub(r'<!--HEAD(IF)?:([\w.]+):([\w.]+):(\d+)-->', head, html)
    html = re.sub(r'<!--LOGO:([\w.]+)-->', logo, html)
    html = re.sub(r'<!--MARK:([\w.]+):(\d+)-->', mark, html)
    t = Template(name)
    t.feed(html)
    t.close()
    if len(t.stack) != 1:
        raise SystemExit(f'{name}: <{t.stack[-1][0]}> is never closed')
    code = re.search(r'<script>(.*)</script>', s, re.S)[1]
    return (f'SCREENS[{js(address)}] = (() => {{{code}\nreturn {{ title: {js(title)}, Component, '
            f'view: v => [{",".join(compile_kids(t.root[2], frozenset()))}] }};\n}})();\n')


# ---- put it together ----
if out.exists():
    shutil.rmtree(out)
shutil.copytree(root / 'web', out)
read = lambda p: (root / p).read_text(encoding='utf-8')
sheets = ['img/heads.webp'] + [f'img/big-{i}.webp' for i in range(len(list((root / 'web/img').glob('big-*.webp'))))]
logos = {}
for team, a, b, f in LOGO_FILES:
    logos.setdefault(team, []).append([a, b, f'img/logo-{f}.png'])
credit = ', '.join(logos) + ', all from Wikimedia Commons (public domain; Cadillac CC0)'
shared = (read('src/shared.js').replace('const SHEETS = []', 'const SHEETS = ' + js(sheets))
          .replace('const LOGOS = {}', 'const LOGOS = ' + js(logos)).replace("const LOGO_CREDIT = ''", 'const LOGO_CREDIT = ' + js(credit)))
app = read('src/runtime.js') + '\n' + shared + '\nconst SCREENS = {};\n' + ''.join(screen(*x) for x in SCREENS) + read('src/shell.js')
(out / 'app.js').write_text(app, encoding='utf-8', newline='\n')
for p in (pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root.parent / 'build',):
    for f in ('f1.json', 'maps.json'):
        shutil.copy(p / f, out / 'data' / f)

# The offline copy: a new name whenever anything changes, pictures kept separately because they rarely do.
digest = lambda fs: hashlib.sha256(b''.join(f.read_bytes() for f in sorted(fs))).hexdigest()[:10]
pics = sorted((out / 'img').iterdir())
sw = (out / 'sw.js').read_text(encoding='utf-8')
sw = sw.replace("'PICTURES'", js('apex-img-' + digest(pics))).replace("['PICTURE_LIST']", js(['img/' + p.name for p in pics]))
(out / 'sw.js').write_text(sw, encoding='utf-8', newline='\n')
print('built', len(SCREENS), 'screens;', round(sum(f.stat().st_size for f in out.rglob('*') if f.is_file()) / 1e6, 1), 'MB')
