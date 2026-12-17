// Optional pictures: cars by 'team-id year', small white logos by team id as [first season, file]. Empty here: the drawings in cars.js are used.
const PICS = { cars: {}, marks: {} };
const CAR_NOTE = 'teams racing today are shown with their current car';
// Teams racing today keep their current car for every season, until there is better material for the older ones. Others are drawn by era.
function carArt(d, ti, y) {
  const id = d.teams[ti].id, own = id + ' ', last = Object.keys(PICS.cars).filter((k) => k.startsWith(own)).sort().pop();
  const pic = PICS.cars[own + y] || PICS.cars[last];
  if (pic) return { pic };
  if (PAINT[id]) return { pic: carPic('now', id, '') };
  const l = (d.liv[ti] || []).find(z => y >= z[0] && y <= z[1]);
  return { pic: carPic(y < 1968 ? 'cigar' : y < 2018 ? 'wing' : 'halo', l ? l[2] : d.teams[ti].col, l ? l[3] : '#F2F2F2') };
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
const oneLogo = (m, l) => m.on ? { on: false, src: '', bg: '' } : l;   // never both kinds for the same team
function logo(F, team, y) { const l = (LOGOS[team] || []).find(z => y >= z[0] && y <= z[1]); return l ? { on: true, src: l[2], bg: l[3] || '#f2f2f5' } : { on: false, src: '', bg: '' }; }
