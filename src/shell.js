// Which screen is open, the Back button, and the offline copy.
// Every visited page keeps what was chosen on it and how far it was scrolled, so Back returns to the same place.
const view = document.getElementById('view');
let now = null, key = null;
const skip = ['d', 'm', 'F', 'byDriver', 'hover'];
history.scrollRestoration = 'manual';

function leave() {
  if (!now || !now.state || !now.state.d) return;
  const st = {};
  for (const k in now.state) if (!skip.includes(k)) st[k] = now.state[k];
  try { sessionStorage.setItem('apex.page.' + key, JSON.stringify({ st, y: scrollY, v: now.state.d.source })); } catch (e) {}
}
function mount() {
  const name = location.hash.replace(/^#\//, '').split('?')[0], S = SCREENS[name] || SCREENS.season;
  if (now) now.el = null;
  key = history.state && history.state.k;
  if (!key) { key = Date.now().toString(36) + Math.random().toString(36).slice(2, 6); history.replaceState({ k: key }, ''); }
  let old = null;
  try { old = JSON.parse(sessionStorage.getItem('apex.page.' + key)); } catch (e) {}
  document.title = 'APEX · ' + S.title;
  document.querySelectorAll('#tabs a').forEach((a) => { const on = a.getAttribute('href') === '#/' + (SCREENS[name] ? name : 'season'); a.classList.toggle('on', on); if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
  const c = now = new S.Component();
  c.view = S.view;
  c.el = view;
  view.replaceChildren();
  let placed = false, open = null, from = 0;
  c.drawn = () => {
    // A list that opens or closes may be off screen, above all on a phone: go to it, and back again on closing.
    const was = open;
    open = JSON.stringify((c.state || {}).open || null);
    if (placed && was !== open) {
      const box = view.querySelector('[data-drill]');
      if (box) {
        if (was === 'null') from = scrollY;
        const top = box.getBoundingClientRect().top;
        if (top < 0 || top > innerHeight * .6) scrollBy(0, top - 72);
      } else if (Math.abs(scrollY - from) > innerHeight * .6) scrollTo(0, from);
    }
    if (placed || !c.state || !(c.state.d || c.state.err)) return;
    placed = true;
    scrollTo(0, old ? old.y : 0);
  };
  getJson(DATA).then((d) => {
    document.getElementById('tag').textContent = '1950 – ' + Math.max(...d.races.filter((r) => r.res.length).map((r) => r.y)) + ' · ' + d.source.replace(/ \(.*/, '');
    if (old && old.v === d.source) c.snap = old.st;
  }).catch(() => {}).then(() => { if (c.el) c.componentDidMount(); });
  c.draw();
}
document.addEventListener('click', (e) => {
  const a = e.target.closest('a[href^="#/"]');
  if (!a || e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
  e.preventDefault();
  leave();
  history.pushState(null, '', a.getAttribute('href'));
  mount();
});
addEventListener('popstate', () => { leave(); mount(); });
addEventListener('pagehide', leave);
document.addEventListener('visibilitychange', () => { if (document.hidden) leave(); });
mount();
if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.search.includes('sw'))) navigator.serviceWorker.register('sw.js').catch(() => {});
