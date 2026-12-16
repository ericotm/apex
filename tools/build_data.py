"""Build compact JSON extracts of F1DB for the app.

Usage: python -I build_data.py <f1db.json> <circuits-white dir> <out dir>
Writes f1.json (all seasons, races, results, drivers, teams) and maps.json
(circuit layout id -> SVG path data). Source: F1DB (CC BY 4.0).
"""
import json, os, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extras

src, mapdir, out = sys.argv[1:4]
d = json.load(open(src, encoding='utf-8'))

# Team colours: our own picks (not official assets). Fallback: hashed palette.
TEAM_COLOURS = {
    'ferrari': '#E8002D', 'mercedes': '#27F4D2', 'red-bull': '#3671C6', 'mclaren': '#FF8000',
    'williams': '#1868DB', 'aston-martin': '#229971', 'alpine': '#FF87BC', 'renault': '#FFD800',
    'haas': '#DEE1E2', 'racing-bulls': '#6692FF', 'rb': '#6692FF', 'alphatauri': '#5E8FAA',
    'toro-rosso': '#469BFF', 'sauber': '#52E252', 'kick-sauber': '#52E252', 'audi': '#FF5A36',
    'alfa-romeo': '#B12039', 'cadillac': '#C9A227', 'racing-point': '#F596C8', 'force-india': '#FF5F0F',
    'lotus': '#FFB800', 'lotus-f1': '#FFB800', 'team-lotus': '#2E6B3A', 'brabham': '#1E5AA8',
    'tyrrell': '#1C3F94', 'cooper': '#2E7D32', 'brm': '#1B5E20', 'vanwall': '#00695C',
    'maserati': '#C62828', 'matra': '#1565C0', 'ligier': '#1E88E5', 'march': '#F57C00',
    'jordan': '#F9D71C', 'benetton': '#00A651', 'toyota': '#CC0000', 'honda': '#F2F2F2',
    'bar': '#E0E0E0', 'jaguar': '#0B6B3A', 'minardi': '#2B2B2B', 'arrows': '#F28C28',
    'stewart': '#FFFFFF', 'prost': '#1A3D8F', 'super-aguri': '#D32F2F', 'spyker': '#F57F17',
    'midland': '#B71C1C', 'bmw-sauber': '#4F8CC9', 'brawn': '#D4F542', 'virgin': '#C62828',
    'marussia': '#8B0000', 'manor': '#E53935', 'caterham': '#0B6E3A', 'hrt': '#A68A3A',
    'shadow': '#455A64', 'wolf': '#212121', 'hesketh': '#ECEFF1', 'surtees': '#D32F2F',
    'eagle': '#1565C0', 'porsche': '#BDBDBD', 'mercedes-benz': '#BDBDBD', 'gordini': '#1E88E5',
    'talbot-lago': '#1976D2', 'lancia': '#C62828', 'osca': '#C62828', 'connaught': '#2E7D32',
    'kurtis-kraft': '#90A4AE', 'watson': '#90A4AE', 'epperly': '#90A4AE', 'toleman': '#1E88E5', 'leyton-house': '#00BFA5', 'lola': '#8D6E63',
}
FALLBACK = ['#8E99A6', '#A1887F', '#7986CB', '#4DB6AC', '#BA68C8', '#E57373', '#FFB74D', '#81C784']

countries = {c['id']: c for c in d['countries']}
gps = {g['id']: g for g in d['grandsPrix']}
circuits = {c['id']: c for c in d['circuits']}

drivers = d['drivers']
dix = {x['id']: i for i, x in enumerate(drivers)}
teams = d['constructors']
tix = {x['id']: i for i, x in enumerate(teams)}

def colour(tid):
    if tid in TEAM_COLOURS:
        return TEAM_COLOURS[tid]
    return FALLBACK[sum(map(ord, tid)) % len(FALLBACK)]

def cty(cid):
    c = countries.get(cid)
    return [c['alpha3Code'], c['name'], c['alpha2Code']] if c else ['', '', '']

def status(r):
    """Finishing time/gap text for a race result row."""
    if r.get('time') and r['positionNumber'] == 1:
        return r['time']
    if r.get('gap'):
        return r['gap'] if r['gap'].startswith('+') else '+' + r['gap']
    if r.get('gapLaps'):
        n = r['gapLaps']
        return f"+{n} lap{'s' if n != 1 else ''}"
    if r.get('reasonRetired'):
        return r['reasonRetired']
    return r.get('time') or ''

engines = {e['id']: e for e in d['engines']}
chassis = {c['id']: c for c in d['chassis']}
makers = {m['id']: m for m in d['engineManufacturers']}
# (year, round, driver, team, engine maker) -> chassis and engine ids entered
entries = defaultdict(lambda: (set(), set()))
for s in d['seasons']:
    for en in s['entrants']:
        for k in en['constructors']:
            for dr in k['drivers']:
                for rnd in dr['rounds'] or []:
                    e = entries[(s['year'], rnd, dr['driverId'], k['constructorId'], k['engineManufacturerId'])]
                    e[0].update(x['chassisId'] for x in k['chassis'] or [])
                    e[1].update(x['engineId'] for x in k['engines'] or [])
cars_out, car_ix = [], {}

def car(race, r):
    """Index into cars_out: [chassis, engine type, engine detail] for one result row."""
    ch, en = entries.get((race['year'], race['round'], r['driverId'], r['constructorId'], r['engineManufacturerId']), ((), ()))
    if not en:
        return None
    es = extras.pick_engine(race['year'], race['round'], r['constructorId'], r['driverId'], [engines[i] for i in sorted(en)])
    key = extras.car_label([chassis[i] for i in ch], es, makers)
    if key not in car_ix:
        car_ix[key] = len(cars_out)
        cars_out.append(list(key))
    return car_ix[key]

races_out = []
season_races = defaultdict(list)
drv_team_season = defaultdict(Counter)  # (driverIdx, year) -> Counter(teamIdx)
for race in d['races']:
    res = race.get('raceResults') or []
    if not res:
        # scheduled race not yet run: keep it in the calendar
        pass
    rows = []
    for r in res:
        di, ti = dix[r['driverId']], tix[r['constructorId']]
        drv_team_season[(di, race['year'])][ti] += 1
        rows.append([di, ti, r['positionText'], r.get('gridPositionNumber'), r.get('laps'),
                     status(r), r.get('points') or 0, 1 if r.get('fastestLap') else 0, car(race, r)])
    fl = race.get('fastestLaps') or []
    fl0 = [dix[fl[0]['driverId']], fl[0].get('time'), fl[0].get('lap'), fl[0].get('timeMillis')] if fl else None
    # Pole sitter by F1DB's own flag, with that driver's own best qualifying time
    # (after a grid penalty the fastest qualifier is someone else).
    pr = next((r for r in res if r.get('polePosition')), None)
    pole = dix[pr['driverId']] if pr else None
    qtime = qms = None
    if pr:
        q0 = next((x for x in race.get('qualifyingResults') or [] if x['driverId'] == pr['driverId']), None)
        for k in ('time', 'q3', 'q2', 'q1'):
            if q0 and q0.get(k):
                qtime, qms = q0[k], q0[k + 'Millis']
                break
    pits = race.get('pitStops') or []
    pit_count = Counter(dix[p['driverId']] for p in pits)
    gp = gps[race['grandPrixId']]
    c = circuits[race['circuitId']]
    races_out.append({
        'y': race['year'], 'r': race['round'], 'date': race['date'],
        'gp': gp['fullName'], 'gpShort': gp['name'], 'abbr': gp.get('abbreviation'),
        'cty': cty(gp['countryId'] if race['circuitId'] not in circuits else c['countryId']),
        'c': race['circuitId'], 'lay': race.get('circuitLayoutId'),
        'laps': race.get('laps'), 'km': race.get('distance'), 'len': race.get('courseLength'),
        'sprint': bool(race.get('sprintRaceResults')),
        'dDecider': race.get('driversChampionshipDecider'),
        'res': rows, 'fl': fl0, 'pole': pole, 'qtime': qtime, 'qms': qms,
        'pits': {str(k): v for k, v in pit_count.items()} if pits else None,
        # championship points after this round (includes sprint points)
        'ds': [[dix[x['driverId']], x['points']] for x in (race.get('driverStandings') or [])],
    })
    season_races[race['year']].append(len(races_out) - 1)

seasons_out = {}
for s in d['seasons']:
    y = s['year']
    ds = [[dix[x['driverId']], x['positionText'], x['points'], 1 if x.get('championshipWon') else 0,
           (drv_team_season[(dix[x['driverId']], y)].most_common(1) or [[None]])[0][0]]
          for x in (s.get('driverStandings') or [])]
    cs = [[tix[x['constructorId']], x['positionText'], x['points'], 1 if x.get('championshipWon') else 0]
          for x in (s.get('constructorStandings') or [])]
    seasons_out[y] = {'races': season_races[y], 'ds': ds, 'cs': cs}

# Best championship finish. F1DB leaves the running season out; count it only once the title is decided.
best = {x['id']: x.get('bestChampionshipPosition') for x in drivers}
for s in d['seasons']:
    for x in s.get('driverStandings') or []:
        if x.get('championshipWon'):
            best[x['driverId']] = 1

drivers_out = []
for i, x in enumerate(drivers):
    drivers_out.append({
        'id': x['id'], 'n': x['name'], 'f': x['firstName'], 'l': x['lastName'], 'ab': x.get('abbreviation'),
        'no': x.get('permanentNumber'), 'nat': cty(x.get('nationalityCountryId')), 'dob': x.get('dateOfBirth'),
        'dod': x.get('dateOfDeath'), 'pob': x.get('placeOfBirth'),
        't': x.get('totalChampionshipWins') or 0, 'st': x.get('totalRaceStarts') or 0,
        'w': x.get('totalRaceWins') or 0, 'p': x.get('totalPodiums') or 0, 'pp': x.get('totalPolePositions') or 0,
        'fl': x.get('totalFastestLaps') or 0, 'pts': x.get('totalPoints') or 0, 'gs': x.get('totalGrandSlams') or 0,
        'best': best[x['id']],
    })
teams_out = []
for x in teams:
    teams_out.append({
        'id': x['id'], 'n': x['name'], 'full': x.get('fullName'), 'nat': cty(x.get('countryId')), 'col': colour(x['id']),
        't': x.get('totalChampionshipWins') or 0, 'st': x.get('totalRaceStarts') or 0, 'w': x.get('totalRaceWins') or 0,
        'p': x.get('totalPodiums') or 0, 'pp': x.get('totalPolePositions') or 0, 'pts': x.get('totalPoints') or 0,
    })
circ_out = {c['id']: {'n': c['name'], 'nick': extras.CIRCUIT_NAMES.get(c['id'], c['name']), 'full': c['fullName'], 'place': c['placeName'], 'cty': cty(c['countryId']),
                      'type': c['type'], 'dir': c['direction'], 'len': c['length'], 'turns': c['turns'],
                      'held': c['totalRacesHeld']} for c in d['circuits']}

data = {'source': 'F1DB ' + os.path.basename(os.path.dirname(os.path.abspath(src))).replace('f1db-', '') + ' (CC BY 4.0)',
        'drivers': drivers_out, 'teams': teams_out, 'circuits': circ_out, 'races': races_out,
        'seasons': seasons_out, 'cars': cars_out,
        'liv': {tix[k]: v for k, v in extras.LIVERIES.items()}}
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'f1.json'), 'w', encoding='utf-8') as f:
    json.dump(data, f, separators=(',', ':'), ensure_ascii=False)

maps = {}
for fn in sorted(os.listdir(mapdir)):
    if fn.endswith('.svg'):
        svg = open(os.path.join(mapdir, fn), encoding='utf-8').read()
        ds_ = re.findall(r'\sd="([^"]+)"', svg)
        if ds_:
            maps[fn[:-4]] = ' '.join(ds_)
with open(os.path.join(out, 'maps.json'), 'w', encoding='utf-8') as f:
    json.dump(maps, f, separators=(',', ':'))

print('races', len(races_out), 'with results', sum(1 for r in races_out if r['res']),
      '| drivers', len(drivers_out), '| teams', len(teams_out), '| maps', len(maps))
print('sizes', {fn: os.path.getsize(os.path.join(out, fn)) for fn in ('f1.json', 'maps.json')})
missing = sorted({r['lay'] for r in races_out if r['lay'] and r['lay'] not in maps})
print('layouts without map:', missing)

# Self-check: every count the app derives from result rows must equal F1DB's own totals.
NOT_STARTED = {'DNS', 'DNQ', 'DNPQ', 'DNP', 'EX'}
tot = {k: Counter() for k in ('w', 'p', 'pp', 'fl', 'st')}
for r in races_out:
    hit = defaultdict(set)
    for x in r['res']:
        if x[2] == '1': hit['w'].add(x[0])
        if x[2] in ('1', '2', '3'): hit['p'].add(x[0])
        if x[7]: hit['fl'].add(x[0])
        if x[2] not in NOT_STARTED: hit['st'].add(x[0])
    if r['pole'] is not None: hit['pp'].add(r['pole'])
    for k, v in hit.items(): tot[k].update(v)
bad = [(x['n'], k, x[k], tot[k][i]) for i, x in enumerate(drivers_out) for k in tot if x[k] != tot[k][i]]
assert not bad, bad[:10]
key_rows = [(r, x) for r in races_out for x in r['res'] if x[2] == '1' or x[7] or x[0] == r['pole']]
unclear = [(r['y'], r['r'], drivers_out[x[0]]['n'], cars_out[x[8]][1] if x[8] is not None else None)
           for r, x in key_rows if x[8] is None or ' or ' in cars_out[x[8]][1]]
print('totals match F1DB; cars', len(cars_out), '| winner/pole/fastest rows', len(key_rows), 'with unclear engine:', unclear)
