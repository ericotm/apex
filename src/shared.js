// Side-view car drawings (our own shapes), coloured by team and era. No logos.
const CARS = {
  cigar: { body: 'M14 40 Q16 30 44 28 L84 26 L118 26 Q176 27 206 38 Q210 41 206 44 Q180 50 60 50 Q18 50 14 40 Z', acc: 'M30 40 L204 40 L200 45 L40 45 Z', dark: 'M84 27 Q90 18 98 20 L116 27 Z M58 50 L64 47 L120 47 L116 50 Z', head: 'M92 18 a6 6 0 1 1 12 0 a6 6 0 1 1 -12 0 Z', r: 14 },
  wing: { body: 'M24 46 L24 36 Q52 33 70 24 Q78 10 90 9 L98 9 Q102 20 108 25 L136 28 Q178 34 212 43 L212 47 L28 49 Z', acc: 'M62 48 L66 36 L104 33 L134 36 L146 48 Z', dark: 'M4 10 h26 v6 h-26 Z M14 16 h6 l8 22 h-8 Z M188 47 h30 v4 h-30 Z M4 8 h3 v18 h-3 Z', head: 'M106 22 a6 6 0 1 1 12 0 a6 6 0 1 1 -12 0 Z', r: 13 },
  halo: { body: 'M20 45 L22 36 Q52 32 72 21 Q82 10 94 10 L100 11 Q106 22 112 27 L140 29 Q184 35 214 44 L214 47 L24 49 Z', acc: 'M56 48 Q62 35 92 33 L132 35 L150 48 Z', dark: 'M4 9 h28 v5 h-28 Z M4 8 h4 v20 h-4 Z M14 14 h6 l8 22 h-8 Z M184 47 h35 v4 h-35 Z M102 15 Q118 10 132 20 L138 29 L134 29 L129 22 Q118 14 104 18 Z', head: 'M107 23 a5.5 5.5 0 1 1 11 0 a5.5 5.5 0 1 1 -11 0 Z', r: 14 },
};
function disc(x, cy, r) { return 'M' + (x - r) + ' ' + cy + ' a' + r + ' ' + r + ' 0 1 1 ' + 2 * r + ' 0 a' + r + ' ' + r + ' 0 1 1 ' + -2 * r + ' 0 Z '; }
// Optional pictures: cars by 'team-id year', small white logos by team id as [first season, file]. Empty here: the drawings are used.
const PICS = { cars: {}, marks: {} };
const CAR_NOTE = Object.keys(PICS.cars).length ? 'teams racing today are shown with their current car' : '';
// A team with a picture keeps it for every season, until there are pictures of the older cars (an exact year wins).
function carArt(d, ti, y) {
  const own = d.teams[ti].id + ' ', last = Object.keys(PICS.cars).filter((k) => k.startsWith(own)).sort().pop();
  const pic = PICS.cars[own + y] || PICS.cars[last];
  if (pic) return { pic, body: '', acc: '', dark: '', head: '', wheels: '', rims: '', c1: 'none', c2: 'none' };
  const s = y < 1968 ? CARS.cigar : y < 2018 ? CARS.wing : CARS.halo;
  const l = (d.liv[ti] || []).find(z => y >= z[0] && y <= z[1]);
  return { body: s.body, acc: s.acc, dark: s.dark, head: s.head, wheels: disc(44, 54 - s.r, s.r) + disc(174, 54 - s.r, s.r), rims: disc(44, 54 - s.r, 5) + disc(174, 54 - s.r, 5), c1: l ? l[2] : d.teams[ti].col, c2: l ? l[3] : '#F2F2F2' };
}
// Pass a choice to another screen. If the browser blocks storage, that screen opens on its default.
function handOff(k, v) { try { localStorage.setItem('apex.' + k, String(v)); } catch (e) {} }
function takeOver(k) { try { const v = localStorage.getItem('apex.' + k); localStorage.removeItem('apex.' + k); return v; } catch (e) { return null; } }
// Every driver and team has an address of its own: #/drivers?id=ayrton-senna, #/teams?id=lotus
const driverUrl = (x) => '#/drivers?id=' + x.id, teamUrl = (x) => '#/teams?id=' + x.id;
const askedId = () => new URLSearchParams(location.hash.split('?')[1] || '').get('id');
function showId(url) { history.replaceState(history.state, '', url); }
// Several names in a row, each with its own link: "Senna, Prost".
const links = (list, name, url, sep) => list.map((x, i) => ({ sep: i ? sep || ', ' : '', n: name(x), href: url(x) }));
// Accent-insensitive search: "raikkonen" finds Räikkönen.
function plain(s) { return String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); }
const NOSTART = ['DNS', 'DNQ', 'DNPQ', 'DNP', 'EX'];
// Driver photos: image sheets listed in FACES. A driver without a photo gets the helmet drawing.
const DATA = 'data/f1.json', MAPS = 'data/maps.json', FACES = 'data/faces.json';
const SHEETS = [];
function loadFaces() { return getJson(FACES).catch(() => null); }
function face(F, id) {
  const e = F && F.ids[id];
  if (!e) return { on: false, off: true, big: '', head: '', edge: '0' };
  const at = (url, c, cols, rows) => 'background-image: url(' + url + '); background-repeat: no-repeat; background-size: ' + cols * 100 + '% ' + rows * 100 + '%; background-position: ' + (c % cols) / Math.max(1, cols - 1) * 100 + '% ' + Math.floor(c / cols) / Math.max(1, rows - 1) * 100 + '%';
  return { on: true, off: false, big: at(SHEETS[e[0] + 1], e[1], F.n, F.n), head: at(SHEETS[0], e[2], F.hc, F.hr) };
}
// Team logos, each only for the seasons it belongs to.
const LOGOS = {};
const LOGO_CREDIT = '';
// Small logos for a list of teams. If any team in it has one, the others get an empty space so the names line up.
function marks(list, y) {
  const ms = list.map((t) => { const m = PICS.marks[t.id]; return m && y >= m[0] ? m[1] : ''; }), slot = ms.some(Boolean);
  return ms.map((src) => ({ slot, on: !!src, src }));
}
const oneLogo = (m, l) => m.on ? { on: false, src: '' } : l;   // never both kinds for the same team
function logo(F, team, y) { const l = (LOGOS[team] || []).find(z => y >= z[0] && y <= z[1]); return l ? { on: true, src: l[2] } : { on: false, src: '' }; }
