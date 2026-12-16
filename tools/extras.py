"""Extra lookups for build_data.py: engine types, car names, liveries, circuit names."""
import re

CONFIG = {'L': 'Inline-', 'F': 'Flat-', 'V': 'V', 'H': 'H', 'W': 'W'}
ASPIRATION = {'TURBOCHARGED': ' Turbo', 'TURBOCHARGED_HYBRID': ' Hybrid', 'SUPERCHARGED': ' Supercharged'}
TAIL = re.compile(r'\s([VLFHW])(\d+)((?:\s(?:T|S|H))*)$')


def engine_type(e):
    """'V12', 'V8 Turbo', 'V6 Hybrid', 'Inline-4 Supercharged'..."""
    # The layout in the engine's full name wins: F1DB lists the Ferrari 625 'L4' as L6.
    m = TAIL.search(e['fullName'])
    cfg = (m.group(1), m.group(2)) if m else (e['configuration'][0], e['configuration'][1:]) if e['configuration'] else None
    if not cfg:
        return 'Turbine'  # only the Pratt & Whitney STN76
    return CONFIG[cfg[0]] + cfg[1] + ASPIRATION.get(e['aspiration'], '')


def engine_name(e):
    return TAIL.sub('', e['fullName'])


# F1DB lists engines per team and season. Where a team raced two layouts that year, this says
# which one was used: (year, team) -> (default engine, {round: engine}). Our own research, not F1DB.
ENGINE_PICK = {
    (1950, 'kurtis-kraft'): ('Offenhauser 4.5 L4', {}),
    (1952, 'ferrari'): ('Ferrari 500 2.0 L4', {2: 'Ferrari 375 4.5 V12'}),
    (1957, 'maserati'): ('Maserati 250F1 2.5 L6', {}),
    (1961, 'cooper'): (None, {(8, 'jack-brabham'): 'Climax FWMV 1.5 V8'}),
    (1962, 'cooper'): (None, {(1, 'bruce-mclaren'): 'Climax FWMV 1.5 V8', (2, 'bruce-mclaren'): 'Climax FWMV 1.5 V8'}),
    (1962, 'porsche'): (None, {(4, 'dan-gurney'): 'Porsche 753 1.5 F8', (6, 'dan-gurney'): 'Porsche 753 1.5 F8'}),
    (1964, 'ferrari'): (None, {(6, 'john-surtees'): 'Ferrari 205B 1.5 V8', (7, 'lorenzo-bandini'): 'Ferrari 178 1.5 V6',
                               (8, 'john-surtees'): 'Ferrari 205B 1.5 V8'}),
    (1966, 'brm'): (None, {(1, 'jackie-stewart'): 'BRM P60 2.0 V8'}),
    (1966, 'ferrari'): (None, {(1, 'lorenzo-bandini'): 'Ferrari 228 2.4 V6', (2, 'john-surtees'): 'Ferrari 218 3.0 V12',
                               (3, 'lorenzo-bandini'): 'Ferrari 218 3.0 V12', (7, 'ludovico-scarfiotti'): 'Ferrari 218 3.0 V12',
                               (7, 'mike-parkes'): 'Ferrari 218 3.0 V12'}),
    (1966, 'lotus'): (None, {(8, 'jim-clark'): 'BRM P75 3.0 H16'}),
    (1967, 'lotus'): (None, {(r, d): 'Ford Cosworth DFV 3.0 V8' for r in range(3, 12) for d in ('jim-clark', 'graham-hill')}),
    (1968, 'brm'): (None, {(3, 'richard-attwood'): 'BRM P101 3.0 V12', (6, 'pedro-rodriguez'): 'BRM P101 3.0 V12'}),
    (1968, 'honda'): (None, {(4, 'john-surtees'): 'Honda RA301E 3.0 V12', (9, 'john-surtees'): 'Honda RA301E 3.0 V12'}),
    (1969, 'matra'): (None, {(r, d): 'Ford Cosworth DFV 3.0 V8' for r in range(1, 12) for d in ('jackie-stewart', 'jean-pierre-beltoise')}),
}


def pick_engine(year, rnd, team, driver, engines):
    """Narrow a team's engines for one entry down to one where we can."""
    if len({engine_type(e) for e in engines}) > 1 and (year, team) in ENGINE_PICK:
        default, special = ENGINE_PICK[(year, team)]
        name = special.get((rnd, driver)) or special.get(rnd) or default
        hit = [e for e in engines if e['fullName'] == name]
        if hit:
            return hit
    return engines


def car_label(chassis, engines, makers):
    """(chassis text, engine type, engine detail)"""
    names = sorted({c['name'] for c in chassis})
    ctext = ' / '.join(names) if len(names) <= 3 else ''
    types = sorted({engine_type(e) for e in engines})
    if len(engines) == 1:
        detail = engine_name(engines[0])
    else:
        mk = sorted({makers[e['engineManufacturerId']]['name'] for e in engines})
        caps = {e['capacity'] for e in engines}
        detail = ' / '.join(mk) + (f' {caps.pop()}' if len(caps) == 1 and None not in caps else '')
    if re.search(r' \d\.\d$', detail):
        detail += ' L'
    return ctext, ' or '.join(types), detail


# Names people use, where F1DB uses the official one.
CIRCUIT_NAMES = {
    'interlagos': 'Interlagos', 'imola': 'Imola', 'austin': 'Circuit of the Americas', 'buenos-aires': 'Buenos Aires',
    'mexico-city': 'Mexico City', 'melbourne': 'Melbourne', 'montreal': 'Montréal', 'jacarepagua': 'Jacarepaguá',
    'catalunya': 'Barcelona-Catalunya', 'marina-bay': 'Singapore', 'yas-marina': 'Abu Dhabi', 'clermont-ferrand': 'Clermont-Ferrand',
    'dallas': 'Dallas', 'east-london': 'East London', 'spielberg': 'Red Bull Ring', 'lusail': 'Qatar', 'bugatti': 'Le Mans Bugatti',
    'anderstorp': 'Anderstorp', 'porto': 'Boavista', 'madring': 'Madring (Madrid)',
}

W, K = '#F2F2F2', '#15171A'
RED, NAVY, BLUE, GOLD, YEL, GRN = '#D5001C', '#12306B', '#1B4FA8', '#C9A227', '#FFD400', '#0B5D3B'
# Simplified car colours by era: (from, to, main, accent). Our own drawing colours, no logos.
LIVERIES = {
    'ferrari': [(1950, 2006, '#D5001C', W), (2007, 2100, '#E8002D', K)],
    'mercedes': [(1954, 1955, '#C5CCD1', '#8A9299'), (2010, 2019, '#C9CED1', '#00A19B'), (2020, 2021, K, '#00D2BE'),
                 (2022, 2022, '#C0C6C9', '#00A19B'), (2023, 2100, '#1B1D20', '#27F4D2')],
    'mclaren': [(1966, 1971, '#FF8000', K), (1972, 1973, W, '#FF8000'), (1974, 1996, W, '#E4002B'), (1997, 2014, '#B9BEC3', '#D5001C'),
                (2015, 2016, '#3A3D42', '#E4002B'), (2017, 2017, '#FF8000', K), (2018, 2100, '#FF8000', '#1C2A36')],
    'lotus': [(1958, 1967, GRN, YEL), (1968, 1971, '#C8102E', W), (1972, 1978, K, GOLD), (1979, 1979, GRN, '#C8102E'),
              (1980, 1981, BLUE, '#C8102E'), (1982, 1986, K, GOLD), (1987, 1990, '#FFC800', BLUE), (1991, 1994, GRN, YEL)],
    'brabham': [(1962, 1971, '#0F6B45', YEL), (1972, 1975, W, BLUE), (1976, 1979, '#C8102E', W), (1980, 1992, W, NAVY)],
    'williams': [(1977, 1984, W, '#0B7A4B'), (1985, 1993, BLUE, YEL), (1994, 1997, NAVY, W), (1998, 1999, '#C8102E', W),
                 (2000, 2005, W, NAVY), (2006, 2013, NAVY, W), (2014, 2018, W, '#C8102E'), (2019, 2100, '#1868DB', W)],
    'renault': [(1977, 1985, '#FFD800', K), (2002, 2010, '#6CB6E4', '#FFD800'), (2011, 2100, '#FFD800', K)],
    'benetton': [(1986, 1990, '#00A651', '#E4002B'), (1991, 1993, '#FFC800', '#00A651'), (1994, 2001, '#6CB6E4', NAVY)],
    'red-bull': [(2005, 2100, '#1B2A66', '#E4002B')], 'tyrrell': [(1970, 1998, '#1C3F94', W)],
    'cooper': [(1950, 1969, '#0F5A3A', W)], 'vanwall': [(1954, 1960, '#0E5A3C', GOLD)],
    'brm': [(1951, 1969, '#0E4A33', '#F37021'), (1970, 1971, W, K), (1972, 1977, W, '#E4002B')],
    'maserati': [(1950, 1960, '#B5121B', W)], 'alfa-romeo': [(1950, 1985, '#A6192E', W), (2018, 2023, '#9B0F20', W)],
    'gordini': [(1950, 1956, '#4F8FD0', W)], 'lancia': [(1954, 1955, '#8E1B22', W)], 'porsche': [(1957, 1964, '#C3C7CB', K)],
    'honda': [(1964, 2008, W, '#D5001C')], 'eagle': [(1966, 1969, NAVY, W)], 'matra': [(1967, 1972, BLUE, W)],
    'march': [(1970, 1977, '#D9482B', W), (1981, 1992, '#3CC6C0', NAVY)], 'surtees': [(1970, 1978, W, BLUE)],
    'hesketh': [(1974, 1978, W, '#C8102E')], 'shadow': [(1973, 1980, K, W)], 'parnelli': [(1974, 1976, W, '#C8102E')],
    'penske': [(1974, 1977, W, '#C8102E')], 'ligier': [(1976, 1996, BLUE, W)], 'wolf': [(1977, 1979, '#14213D', GOLD)],
    'jordan': [(1991, 1995, '#0A8F4F', BLUE), (1996, 2005, '#F9D71C', K)], 'stewart': [(1997, 1999, W, '#C8102E')],
    'bar': [(1999, 2005, W, '#D5001C')], 'toyota': [(2002, 2009, W, '#D5001C')], 'bmw-sauber': [(2006, 2010, W, NAVY)],
    'toro-rosso': [(2006, 2016, '#1A2350', '#C8102E'), (2017, 2019, '#2451C4', '#E4002B')], 'brawn': [(2009, 2009, W, '#C6E52B')],
    'force-india': [(2008, 2016, W, '#F37021'), (2017, 2018, '#F596C8', W)], 'lotus-f1': [(2012, 2015, K, GOLD)],
    'sauber': [(1993, 2017, W, K), (2024, 2025, '#52E252', K)], 'haas': [(2016, 2100, W, '#E4002B')],
    'alphatauri': [(2020, 2023, '#20394C', W)], 'racing-point': [(2019, 2020, '#F596C8', W)], 'alpine': [(2021, 2100, '#1769C9', '#FF87BC')],
    'aston-martin': [(1959, 1960, GRN, W), (2021, 2100, '#11715C', '#CEDC00')], 'rb': [(2024, 2024, '#2451C4', W)],
    'racing-bulls': [(2025, 2100, W, '#2451C4')], 'toleman': [(1981, 1985, W, BLUE)], 'arrows': [(1978, 1981, '#C9A227', W)],
}
