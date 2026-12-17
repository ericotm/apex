// Side-view car drawings, our own artwork on a 900 x 200 sheet. Team colours only: no sponsors, no logos, no tyre branding.
// A drawing becomes an image address (data:image/svg+xml), so a car used in many rows is only drawn once.
const CAR_INK = {};
function tyre(x, y, r, ring, old) {
  const c = (rr, a) => '<circle cx="' + x + '" cy="' + y + '" r="' + rr + '" ' + a + '/>';
  const spokes = (n, r1, r2, w, col) => Array.from({ length: n }, (_, i) => { const a = i * 2 * Math.PI / n + .2; return '<path d="M' + (x + r1 * Math.cos(a)).toFixed(1) + ' ' + (y + r1 * Math.sin(a)).toFixed(1) + 'L' + (x + r2 * Math.cos(a)).toFixed(1) + ' ' + (y + r2 * Math.sin(a)).toFixed(1) + '" stroke="' + col + '" stroke-width="' + w + '"/>'; }).join('');
  let s = c(r, 'fill="url(#ty)" stroke="#8d929b" stroke-opacity=".75" stroke-width="1.6"') + c(r * .86, 'fill="none" stroke="#fff" stroke-opacity=".1" stroke-width="2"');
  if (old === 'wire') return s + c(r * .7, 'fill="#23262b" stroke="#c9ced4" stroke-width="3"') + spokes(28, r * .12, r * .68, 1.2, '#aab0b8') + c(r * .15, 'fill="#d9dde2"');
  if (old) return s + c(r * .62, 'fill="#1a1c20" stroke="#c3c8cf" stroke-width="3.5"') + spokes(8, r * .16, r * .56, 6, '#9aa0a9') + c(r * .17, 'fill="#d3d7dc"');
  s += c(r * .7, 'fill="#0b0c0e" stroke="' + (ring || '#5b6069') + '" stroke-width="' + (ring ? 5 : 2) + '"') + c(r * .6, 'fill="url(#rim)"') + spokes(9, r * .16, r * .52, 5.5, '#43474e') + c(r * .54, 'fill="none" stroke="#6a6f78" stroke-width="1.6"');
  return s + c(r * .15, 'fill="#b5bac2"') + c(r * .06, 'fill="#33363b"');
}
const CAR_DEFS = '<defs><linearGradient id="sh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".34"/><stop offset=".3" stop-color="#fff" stop-opacity=".05"/><stop offset=".62" stop-color="#000" stop-opacity=".04"/><stop offset="1" stop-color="#000" stop-opacity=".42"/></linearGradient>'
  + '<linearGradient id="cf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#43474e"/><stop offset="1" stop-color="#17191c"/></linearGradient>'
  + '<radialGradient id="ty"><stop offset=".68" stop-color="#17181b"/><stop offset=".9" stop-color="#2b2d32"/><stop offset="1" stop-color="#1b1c1f"/></radialGradient>'
  + '<radialGradient id="rim"><stop offset="0" stop-color="#2d3036"/><stop offset="1" stop-color="#141518"/></radialGradient>';
const EDGE = ' stroke="#fff" stroke-opacity=".38" stroke-width="1.4" stroke-linejoin="round"';
const part = (d, fill, more) => '<path d="' + d + '" fill="' + fill + '"' + (more === undefined ? EDGE : more) + '/>';
const line = (d, col, w, more) => '<path d="' + d + '" fill="none" stroke="' + col + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"' + (more || '') + '/>';
// A painted panel: base colour, colour patches kept inside the panel, then light from above.
const panel = (id, d, base, patches) => '<clipPath id="' + id + '"><path d="' + d + '"/></clipPath><g clip-path="url(#' + id + ')">' + part(d, base, '') + (patches || []).map((p) => part(p[1], p[0], '')).join('') + part(d, 'url(#sh)', '') + '</g>' + part(d, 'none');

// Paint: b body, p patches [colour, path], w rear wing, wl its lower half, f nose and front wing, h halo, r wheel ring, a airbox camera
function modernCar(p) {
  const C = 'url(#cf)';
  const body = 'M176 98 L188 47 C238 41 292 33 334 26 C350 23 362 23 376 23 L408 24 Q417 25 416 35 L412 56 C426 60 444 65 462 69 L474 80 L570 80 C622 81 664 87 704 98 C760 112 806 126 838 138 L800 152 L690 146 C664 142 640 136 616 130 L560 128 L520 142 L500 158 L262 158 C240 157 229 150 229 138 L229 112 Z';
  const wing = 'M11 29 L104 30 Q113 31 112 40 L108 66 Q106 75 97 77 L62 122 L38 122 C32 92 14 78 11 58 Z';
  const front = 'M776 124 C812 130 846 140 872 154 Q888 162 887 174 L886 178 L780 178 C790 160 788 142 776 124 Z';
  return line('M96 44 Q146 34 152 46 Q156 62 134 70', '#5d626b', 7) + part('M100 32 L132 30 L134 40 L104 46 Z', C) + part('M96 66 L118 60 L146 104 L118 112 Z', C) + part('M44 122 h26 v13 h-26 Z', C)
    + panel('w', wing, p.w, [[p.wl || p.w, 'M0 70 L120 64 L120 130 L0 130 Z']])
    + '<ellipse cx="662" cy="112" rx="34" ry="32" fill="#141518" stroke="#fff" stroke-opacity=".22" stroke-width="1.4"/><ellipse cx="190" cy="110" rx="30" ry="32" fill="#141518"/>'
    + line('M128 128 L232 104 M128 146 L236 146 M128 112 L222 94', '#4a4e56', 5) + line('M728 124 L616 96 M728 146 L606 138 M728 136 L622 118', '#4a4e56', 5)
    + part('M190 160 C204 166 222 158 240 156 L520 150 L622 158 L626 176 Q626 181 620 181 L260 180 C236 180 214 176 190 160 Z', C) + line('M236 170 C330 176 420 172 500 170', '#fff', 1.4, ' stroke-opacity=".2"')
    + part('M474 82 L486 62 L500 56 L572 70 L580 84 Z', '#0e0f11', '')
    + '<path d="M492 80 C488 56 500 48 513 48 C528 48 535 58 534 80 Z" fill="#e6e8ec"/><path d="M515 58 h19 l1 12 h-17 Z" fill="#23262c"/>'
    + panel('b', body, p.b, p.p)
    + part('M300 158 C380 152 430 138 462 116 C486 100 516 92 548 96 C530 104 522 116 530 130 L500 158 Z', '#000', ' fill-opacity=".16"') + line('M470 112 C490 99 516 93 544 96', '#fff', 2, ' stroke-opacity=".4"') + part('M526 100 C540 94 552 94 562 99 L556 128 L536 130 C526 120 520 108 526 100 Z', '#0c0d0f')
    + line('M236 116 C300 92 400 92 466 100', '#fff', 2.5, ' stroke-opacity=".28"') + line('M584 92 C640 94 690 104 730 116', '#fff', 2.5, ' stroke-opacity=".3"') + line('M206 60 C260 52 320 42 372 37', '#fff', 2, ' stroke-opacity=".22"')
    + part('M400 34 L414 34 L411 54 L402 52 Z', '#0c0d0f', '') + part('M382 20 L388 8 L410 8 L408 22 Z', p.a || '#24262b') + part('M380 4 L416 4 L414 11 L384 11 Z', '#24262b')
    + line('M454 72 C480 56 500 48 526 47 C546 47 560 62 576 80', '#000', 11, ' stroke-opacity=".45"') + line('M454 71 C480 55 500 47 526 46 C546 46 560 61 576 79', p.h || '#33363c', 7.5) + line('M460 66 C484 53 504 45 526 44', '#fff', 1.6, ' stroke-opacity=".45"') + line('M548 64 L552 80', p.h || '#33363c', 4)
    + part('M512 70 h18 v10 h-18 Z', '#d4d8dd', '') + line('M522 80 L530 92', '#3a3d43', 3)
    + part('M498 146 L540 122 L614 122 L612 172 Q611 178 604 178 L498 174 Z', C) + line('M510 150 L542 131 L604 131', '#fff', 1.4, ' stroke-opacity=".2"')
    + panel('f', front, p.f, p.fp) + part('M786 172 L890 172 L889 180 L784 180 Z', C) + line('M804 158 C834 158 860 162 880 170', '#000', 2, ' stroke-opacity=".3"')
    + tyre(131, 137, 61, p.r) + tyre(729, 137, 61, p.r);
}
// 1968 to 2017: wings, open cockpit. 1950 to 1967: front or mid engine, no wings.
function wingCar(a, b) {
  const C = 'url(#cf)';
  const body = 'M150 140 L162 104 C220 98 270 84 306 52 C320 34 340 26 368 26 L392 27 Q404 30 404 46 L412 84 L470 92 L560 92 C640 96 740 120 846 148 Q866 154 866 164 L700 166 L170 170 Z';
  return part('M86 60 L112 60 L150 136 L118 136 Z', C) + part('M30 36 L136 36 L136 50 L30 58 Z', b) + panel('w', 'M26 30 L120 30 Q126 31 125 38 L118 92 L46 92 Q32 80 26 56 Z', a, [[b, 'M20 74 L130 74 L130 100 L20 100 Z']])
    + line('M140 124 L232 112 M140 150 L236 150', '#4a4e56', 5) + line('M716 128 L620 112 M716 152 L610 150', '#4a4e56', 5) + part('M196 164 L640 160 L640 180 L210 180 Z', C)
    + part('M408 88 L420 70 L500 78 L508 96 Z', '#0e0f11', '') + '<path d="M424 88 C418 58 432 46 448 46 C466 46 474 58 472 88 Z" fill="#e6e8ec"/><path d="M450 58 h22 l1 13 h-20 Z" fill="#23262c"/>' + line('M478 82 Q492 72 506 92', '#9aa0a9', 3)
    + panel('b', body, a, [[b, 'M140 150 L420 136 L620 128 L880 152 L880 180 L140 180 Z']])
    + panel('s', 'M250 168 L256 122 C300 108 400 104 470 110 L498 120 L502 168 Z', a, [[b, 'M240 146 L510 140 L510 172 L240 172 Z']]) + part('M482 118 L504 120 L506 164 L490 164 Z', '#0c0d0f')
    + part('M386 34 L403 36 L405 56 L390 54 Z', '#0c0d0f', '') + line('M262 118 C320 106 400 104 464 110', '#fff', 2.5, ' stroke-opacity=".3"') + line('M540 102 C640 108 740 130 830 150', '#fff', 2.5, ' stroke-opacity=".3"')
    + part('M796 160 L886 160 Q892 161 891 170 L889 182 L786 182 Z', b) + part('M786 176 L890 176 L889 184 L784 184 Z', C) + tyre(150, 139, 58, 0, 'old') + tyre(716, 141, 56, 0, 'old');
}
function cigarCar(a, b) {
  const body = 'M60 128 C66 98 120 84 210 80 L330 74 L352 60 Q362 54 376 60 L384 84 L470 86 C620 88 760 102 834 124 Q850 130 846 142 C830 158 700 166 500 168 L160 168 C90 164 58 152 60 128 Z';
  return line('M170 126 L250 120 M716 126 L640 116 M716 150 L640 148', '#6a6f78', 5) + part('M366 86 L380 64 L470 74 L484 92 Z', '#0e0f11', '')
    + '<path d="M396 88 C388 54 402 42 420 42 C440 42 448 54 446 88 Z" fill="#e6e8ec"/><path d="M424 56 h22 v9 h-20 Z" fill="#23262c"/>' + part('M462 88 L474 64 L488 88 Z', '#cfe3ee', ' fill-opacity=".6"' + EDGE)
    + panel('b', body, a, [[b, 'M790 90 L870 90 L870 170 L778 170 Z'], [b, 'M40 128 L780 122 L780 133 L40 139 Z']])
    + [540, 562, 584, 606, 628].map((x) => line('M' + x + ' 100 l-7 16', '#000', 4, ' stroke-opacity=".45"')).join('') + line('M120 100 C240 88 320 88 380 92 L480 94 C600 96 720 106 800 120', '#fff', 3, ' stroke-opacity=".32"')
    + line('M610 146 C500 152 300 152 92 150', '#4b4f56', 11) + line('M610 144 C500 150 300 150 92 148', '#b9bfc6', 5) + part('M838 122 Q852 130 846 146 L836 148 Q842 134 832 122 Z', '#15171a')
    + tyre(170, 136, 60, 0, 'wire') + tyre(716, 138, 58, 0, 'wire');
}
// Teams racing today, in this season's colours.
const PAINT = {
  alpine: { b: '#1679d3', w: '#ff83c6', wl: '#1b1d21', f: '#ff83c6', h: '#ff83c6', p: [['#17191c', 'M170 30 L290 30 L222 112 L170 112 Z'], ['#ff83c6', 'M196 70 L246 62 L300 124 L246 158 L229 130 Z'], ['#17191c', 'M229 136 L300 170 L200 170 Z'], ['#ff83c6', 'M716 96 L860 130 L860 160 L760 160 Z']] },
  'aston-martin': { b: '#0b6b4f', w: '#0b6b4f', wl: '#17191c', f: '#3c4145', h: '#0b6b4f', a: '#17191c', p: [['#17191c', 'M378 20 L420 20 L420 46 L368 40 Z'], ['#d6e000', 'M405 20 L411 20 L408 50 L402 50 Z'], ['#12181a', 'M210 148 C300 152 400 128 520 124 L520 170 L210 170 Z'], ['#d6e000', 'M610 124 L760 138 L860 132 L860 138 L760 147 L610 132 Z']] },
  audi: { b: '#c9cacc', w: '#1c1e21', f: '#26292d', h: '#c9cacc', p: [['#17181b', 'M160 20 L373 20 L373 90 L160 130 Z'], ['#f5231b', 'M373 66 C320 76 262 92 229 104 L229 166 L373 166 Z'], ['#17181b', 'M170 90 L236 92 L229 160 L170 160 Z']], fp: [['#c9cacc', 'M770 120 L830 130 L800 146 L770 140 Z']] },
  cadillac: { b: '#1a1b1e', w: '#b9bbbe', wl: '#1c1e21', f: '#a4a7ab', r: '#eceef1', p: [['#4b4e53', 'M229 104 C290 88 350 84 420 84 C370 100 310 124 229 146 Z'], ['#85888d', 'M229 112 C262 102 300 98 340 98 C310 108 270 122 229 132 Z'], ['#d9dbde', 'M566 92 L690 100 L690 116 L566 112 Z'], ['#b9bbbe', 'M720 96 L860 130 L860 160 L740 150 Z']] },
  ferrari: { b: '#d3101c', w: '#1c1e21', f: '#4a4d52', h: '#25272b', p: [['#f3f3f3', 'M252 34 L420 18 L412 56 L476 74 L440 84 L330 84 C290 84 268 76 262 60 Z']], fp: [['#d3101c', 'M770 120 L838 132 L800 148 L770 144 Z']] },
  haas: { b: '#f1f1f2', w: '#b4b7bb', f: '#b4b7bb', h: '#f1f1f2', p: [['#e2121b', 'M268 34 L420 18 L412 50 L362 50 L330 62 L250 66 Z'], ['#17191c', 'M176 100 L210 60 L262 50 L232 76 L222 100 Z'], ['#e2121b', 'M222 92 L450 82 L450 91 L246 106 Z'], ['#17191c', 'M180 92 L240 108 L282 160 L180 160 Z'], ['#e2121b', 'M566 82 L700 94 L860 134 L860 144 L700 106 L576 92 Z'], ['#17191c', 'M566 92 L590 92 L700 106 L700 111 L600 102 Z']] },
  mclaren: { b: '#ff7f1a', w: '#ff7f1a', wl: '#1c1e21', f: '#ff7f1a', p: [['#17191c', 'M186 40 L330 24 L368 64 L408 96 L370 122 L520 130 L520 166 L282 166 L196 60 Z'], ['#2b7f9e', 'M318 20 L420 20 L412 48 L336 52 Z'], ['#17191c', 'M560 116 L700 124 L740 150 L560 150 Z']] },
  mercedes: { b: '#17191c', w: '#1c1e21', f: '#7d8287', p: [['#00d2be', 'M232 136 C320 134 360 104 470 106 L470 112 C380 112 330 146 232 146 Z'], ['#c9ccd0', 'M556 98 L690 108 L690 122 L580 116 Z'], ['#00d2be', 'M556 92 L700 102 L860 138 L860 144 L700 109 L556 98 Z']], fp: [['#00d2be', 'M770 120 L800 128 L826 140 L812 142 Z']] },
  'racing-bulls': { b: '#f2f3f5', w: '#1c1e21', f: '#f2f3f5', r: '#d9dce0', p: [['#17191c', 'M170 30 L226 40 L210 80 L170 112 Z'], ['#1446c8', 'M170 96 L236 92 L300 124 L400 130 L560 100 L560 124 L420 158 L229 166 Z'], ['#e2202c', 'M252 64 L360 24 L392 24 L330 62 Z'], ['#ffcb1f', 'M372 20 L420 20 L412 60 L356 62 Z'], ['#1446c8', 'M566 108 L700 112 L700 130 L590 128 Z']], fp: [['#e2202c', 'M770 120 L812 128 L826 142 L786 142 Z'], ['#1446c8', 'M770 158 L840 162 L800 182 L770 182 Z']] },
  'red-bull': { b: '#16236b', w: '#1a2fae', wl: '#1c1e21', f: '#22398f', r: '#2746ff', p: [['#17191c', 'M170 30 L226 40 L206 84 L170 112 Z'], ['#e2202c', 'M246 68 L360 24 L392 24 L336 64 Z'], ['#ffcb1f', 'M372 20 L420 20 L412 58 L352 62 Z'], ['#0d1647', 'M229 132 C320 138 420 120 520 112 L520 166 L229 166 Z']], fp: [['#e2202c', 'M770 120 L812 128 L826 140 L786 140 Z'], ['#ffcb1f', 'M800 126 L822 132 L834 142 L822 142 Z']] },
  williams: { b: '#1437e6', w: '#101f86', wl: '#eef0f3', f: '#3c4046', r: '#8a4fd8', p: [['#17191c', 'M320 20 L420 20 L412 50 L350 46 Z'], ['#49b9e6', 'M330 130 C380 112 450 102 560 98 L560 140 L420 142 Z'], ['#eef0f3', 'M229 134 L330 130 L440 140 L560 132 L560 166 L229 166 Z']], fp: [['#1437e6', 'M770 120 L830 130 L806 144 L770 140 Z']] },
};
function carPic(kind, a, b) {
  const key = kind + a + b;
  if (!CAR_INK[key]) {
    const art = kind === 'now' ? modernCar(PAINT[a]) : kind === 'cigar' ? cigarCar(a, b) : kind === 'wing' ? wingCar(a, b)
      : modernCar({ b: a, w: a, wl: '#1c1e21', f: b, p: [[b, 'M229 128 C320 136 400 116 520 112 L520 166 L229 166 Z'], [b, 'M700 96 L860 130 L860 160 L730 150 Z']] });
    CAR_INK[key] = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 200">' + CAR_DEFS + '</defs>' + art + '</svg>');
  }
  return CAR_INK[key];
}
