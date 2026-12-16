"""Last check before new data goes live: python -I tools/check_data.py <folder with f1.json and maps.json>"""
import json
import pathlib
import sys

p = pathlib.Path(sys.argv[1])
d = json.loads((p / 'f1.json').read_text(encoding='utf-8'))
maps = json.loads((p / 'maps.json').read_text(encoding='utf-8'))
run = [r for r in d['races'] if r['res']]
assert len(run) >= 1172, f'only {len(run)} races with results'
assert len(maps) >= 150, f'only {len(maps)} circuit maps'
assert all(str(y) in d['seasons'] for y in range(1950, max(r['y'] for r in run) + 1)), 'a season is missing'
assert all(r['ds'] for r in run[-3:]), 'the newest races have no championship standings'
print('ok:', len(run), 'races, latest', run[-1]['y'], run[-1]['gp'], '|', d['source'])
