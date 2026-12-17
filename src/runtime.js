// A tiny renderer: screens return a tree of $h(tag, props, children); only what changed is touched.
const $t = (x) => x == null ? '' : String(x);
const $h = (tag, p, kids) => ({ tag, p, kids: kids.flat(Infinity) });
const SVG = 'http://www.w3.org/2000/svg';

function setProp(el, k, v, old) {
  if (k[0] === '@') {
    el._on = el._on || {};
    const ev = k === '@change' && el.tagName === 'INPUT' ? 'input' : k.slice(1);
    if (!(ev in el._on)) el.addEventListener(ev, (e) => { const f = el._on[ev]; if (f) f(e); });
    el._on[ev] = v;
  } else if (k === 'value') { if (el.value !== $t(v)) el.value = $t(v); if (el.tagName === 'OPTION') el.setAttribute('value', $t(v));
  } else if (k === 'disabled') { el.disabled = !!v;
  } else if (k === 'href' && !v) { el.removeAttribute(k);   // nowhere to go: plain text
  } else if (v !== old) el.setAttribute(k, v);
}
function make(v, svg) {
  if (v == null || v === false) return document.createComment('');
  if (typeof v !== 'object') return document.createTextNode(v);
  svg = svg || v.tag === 'svg';
  const el = svg ? document.createElementNS(SVG, v.tag) : document.createElement(v.tag);
  for (const k in v.p) if (k !== 'value') setProp(el, k, v.p[k]);
  for (const c of v.kids) el.appendChild(make(c, svg));
  if ('value' in v.p) setProp(el, 'value', v.p.value);   // after the options exist
  return el;
}
function patch(el, a, b, svg) {
  const A = a != null && typeof a === 'object', B = b != null && typeof b === 'object';
  if (!A && !B) {
    if (a === b) return;
    if (a != null && b != null) el.nodeValue = b; else el.replaceWith(make(b, svg));
  } else if (!A || !B || a.tag !== b.tag) el.replaceWith(make(b, svg));
  else {
    for (const k in a.p) if (!(k in b.p)) { if (k[0] === '@') setProp(el, k, null); else el.removeAttribute(k); }
    for (const k in b.p) if (k !== 'value') setProp(el, k, b.p[k], a.p[k]);
    patchKids(el, a.kids, b.kids, svg || b.tag === 'svg');
    if ('value' in b.p) setProp(el, 'value', b.p.value);
  }
}
function patchKids(el, a, b, svg) {
  const n = Math.min(a.length, b.length), nodes = Array.from(el.childNodes);
  for (let i = 0; i < n; i++) patch(nodes[i], a[i], b[i], svg);
  for (let i = n; i < a.length; i++) nodes[i].remove();
  for (let i = n; i < b.length; i++) el.appendChild(make(b[i], svg));
}

// Base for every screen: setState() and redraw.
class Screen {
  setState(o) {
    if (this.snap && o.d) { o = Object.assign({}, o, this.snap); this.snap = null; }   // coming back to this page
    this.state = Object.assign({}, this.state, o);
    if (!this.due) { this.due = true; Promise.resolve().then(() => { this.due = false; if (this.el) this.draw(); }); }
  }
  draw() {
    const tree = this.view(this.renderVals()).flat(Infinity);
    patchKids(this.el, this.tree || [], tree);
    this.tree = tree;
    if (this.drawn) this.drawn();
  }
}

// Each data file is downloaded once per visit and shared by all screens.
const files = {};
function getJson(url) {
  return files[url] = files[url] || fetch(url).then((r) => { if (!r.ok) throw new Error('could not download ' + url); return r.json(); })
    .catch((e) => { delete files[url]; throw e; });
}
