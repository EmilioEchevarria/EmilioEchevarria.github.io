// Books map: every book on the shelf, placed by where its author is from.
//
// Data: books.csv (country, author, title, note), in the same folder as this
// script. Row order matters: in the pop-up and in the list, authors appear in the
// order they first show up in the file, and each author's books in the order
// listed. A note (optional) is shown as a small tag next to the author's name.
// Country names are matched to the map by name; see ALIASES for other spellings.
// check_books.py, in the same folder, summarises the file and flags mistakes.
//
//
// Needs d3 v7 and topojson-client, loaded before this script.
(() => {
'use strict';

// ---- Settings ------------------------------------------------------------

// sudestada, from cmargentina: 33 evenly spaced samples of the colormap.
const SUDESTADA = [
  '#073050', '#063a6d', '#09468a', '#19569e', '#1f68af', '#2079c0', '#258ccd', '#2c9ed5',
  '#2fafdb', '#29c0dc', '#38cfda', '#5adad4', '#6fe5cb', '#7eefc0', '#93f5af', '#b2f69f',
  '#d0f58d', '#edf07b', '#fce172', '#f8cb66', '#f8b554', '#f89f40', '#f68932', '#f5732d',
  '#ee5d2b', '#e24930', '#d43638', '#c2273e', '#ac1f42', '#961944', '#811344', '#6b1043',
  '#590d40',
];
// Stretch of the colormap in use: one book sits at RANGE[0], the country with the
// most books at RANGE[1], on a log scale in between. The near-black navy at the
// very start is skipped so that one-book countries don't look heavy.
const RANGE = [0.22, 0.96];
const EMPTY = '#e5e1d8';          // countries with no books yet

// Other ways of writing a country, mapped to the Natural Earth name. Plain JSON
// between the markers (double quotes, no trailing comma): check_books.py reads it.
const ALIASES = /* aliases-start */ {
  "united states": "United States of America",
  "usa": "United States of America",
  "us": "United States of America",
  "uk": "United Kingdom",
  "england": "United Kingdom",
  "scotland": "United Kingdom",
  "wales": "United Kingdom",
  "northern ireland": "United Kingdom",
  "great britain": "United Kingdom",
  "czech republic": "Czechia",
  "dominican republic": "Dominican Rep.",
  "bosnia and herzegovina": "Bosnia and Herz.",
  "democratic republic of the congo": "Dem. Rep. Congo",
  "central african republic": "Central African Rep.",
  "south sudan": "S. Sudan",
  "ivory coast": "Côte d'Ivoire",
  "north macedonia": "Macedonia",
  "eswatini": "eSwatini",
  "equatorial guinea": "Eq. Guinea",
  "east timor": "Timor-Leste",
  "solomon islands": "Solomon Is.",
  "western sahara": "W. Sahara"
} /* aliases-end */;
// Shorter names for hovering countries with no books yet.
const SHORT = { 'United States of America': 'United States', 'French overseas territories': 'France (overseas)' };

const W = 960;                    // drawing width in SVG units; the SVG scales to fit
const LAT = [84, -57];            // northernmost / southernmost latitude shown

// ---- Setup ----------------------------------------------------------------

const root = document.getElementById('books-map');
if (!root) return;
const here = document.currentScript ? document.currentScript.src : location.href;
const mapEl = root.querySelector('.bm-map');
const legendEl = root.querySelector('.bm-legend');
const statsEl = root.querySelector('.bm-stats');
const dockEl = root.querySelector('.bm-dock');
const listEl = document.getElementById('books-list');
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;

function fail(err) {
  console.error('[books-map]', err);
  mapEl.innerHTML = '<p class="bm-error">The map couldn\'t load. ' +
    '<a href="' + new URL('books.csv', here).href + '">Here is the list of books</a> instead.</p>';
}
if (!window.d3 || !window.topojson) { fail('d3 or topojson-client did not load'); return; }

Promise.all([d3.csv(new URL('books.csv', here).href), d3.json(new URL('world.json', here).href)])
  .then(([rows, world]) => build(rows, world))
  .catch(fail);

const plural = (n, word) => n + ' ' + word + (n === 1 ? '' : 's');
function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
}

// ---- Build ----------------------------------------------------------------

function build(rows, world) {
  const features = topojson.feature(world, world.objects.countries).features;
  const fkey = f => f.id || f.properties.name;
  const byName = new Map(features.map(f => [f.properties.name.toLowerCase(), f]));

  // Group the books: one group per map shape, authors and titles in file order.
  const groups = new Map();
  for (const r of rows) {
    const country = (r.country || '').trim(), author = (r.author || '').trim(), title = (r.title || '').trim();
    const note = (r.note || '').trim();
    if (!country || !title) continue;
    const lc = country.toLowerCase();
    const f = byName.get((ALIASES[lc] || country).toLowerCase());
    if (!f) console.warn('[books-map] no map shape for "' + country + '"; it is listed but not drawn');
    const key = f ? fkey(f) : 'name:' + lc;
    let g = groups.get(key);
    if (!g) groups.set(key, g = { key, feature: f, names: new Set(), authors: new Map(), n: 0 });
    g.names.add(country);
    g.n += 1;
    if (!g.authors.has(author)) g.authors.set(author, { titles: [], note: '' });
    const a = g.authors.get(author);
    a.titles.push(title);
    if (note && !a.note) a.note = note;
  }
  for (const g of groups.values()) {
    // One spelling in the file: use it. Mixed (say England and Scotland): use the map's name.
    g.name = g.names.size === 1 || !g.feature ? [...g.names][0] : g.feature.properties.name;
  }
  const all = [...groups.values()].sort((a, b) => b.n - a.n || a.name.localeCompare(b.name));
  const max = all.length ? all[0].n : 1;

  const cmap = d3.piecewise(d3.interpolateRgb, SUDESTADA);
  const pos = n => (max > 1 ? Math.log(n) / Math.log(max) : 0);          // 0..1, log scale
  const colorAt = p => cmap(RANGE[0] + (RANGE[1] - RANGE[0]) * p);
  for (const g of all) g.color = colorAt(pos(g.n));

  stats(all);
  const map = drawMap(features, fkey, groups, all);
  const legend = drawLegend(max, pos, colorAt);
  interact(map, legend, groups, fkey, pos);
  drawList(all);
}

function stats(all) {
  if (!statsEl) return;
  const books = d3.sum(all, g => g.n);
  const authors = new Set(all.flatMap(g => [...g.authors.keys()])).size;
  statsEl.replaceChildren();
  for (const [n, label] of [[books, 'books'], [authors, 'authors'], [all.length, 'countries']]) {
    const s = el('span', 'bm-stat');
    s.append(el('strong', null, n), ' ' + label);
    statsEl.append(s);
  }
}

function drawMap(features, fkey, groups, all) {
  const projection = d3.geoEqualEarth().rotate([-11, 0]).fitWidth(W, { type: 'Sphere' });
  const path = d3.geoPath(projection);
  const top = projection([0, LAT[0]])[1], bottom = projection([0, LAT[1]])[1];
  const H = bottom - top;

  const svg = d3.select(mapEl).append('svg')
    .attr('viewBox', [0, top, W, H].join(' '))
    .attr('role', 'group')
    .attr('aria-label', 'World map. Countries are coloured by how many of my books were written by authors from there; ' +
      'countries with books can be focused with the Tab key to list them.');

  // Ocean and graticule, fading out where the map is cropped at the top and bottom.
  const defs = svg.append('defs');
  const fade = defs.append('linearGradient').attr('id', 'bm-fade').attr('x1', 0).attr('x2', 0).attr('y1', 0).attr('y2', 1);
  for (const [o, a] of [[0, 0], [0.07, 1], [0.86, 1], [1, 0]]) {
    fade.append('stop').attr('offset', o).attr('stop-color', '#fff').attr('stop-opacity', a);
  }
  defs.append('mask').attr('id', 'bm-fade-mask')
    .append('rect').attr('x', 0).attr('y', top).attr('width', W).attr('height', H).attr('fill', 'url(#bm-fade)');
  const sea = svg.append('g').attr('mask', 'url(#bm-fade-mask)');
  sea.append('path').attr('class', 'bm-sphere').attr('d', path({ type: 'Sphere' }));
  sea.append('path').attr('class', 'bm-graticule').attr('d', path(d3.geoGraticule10()));

  const owned = f => groups.get(fkey(f));
  const empty = features.filter(f => !owned(f));
  // Countries with books go last (drawn on top, tabbed through), most books first.
  const full = features.filter(owned).sort((a, b) => owned(b).n - owned(a).n);

  const layer = svg.append('g').attr('class', 'bm-countries');
  layer.selectAll('path.bm-empty').data(empty).join('path')
    .attr('class', 'bm-country bm-empty')
    .attr('d', path)
    .attr('fill', EMPTY);

  const paths = layer.selectAll('path.bm-full').data(full).join('path')
    .attr('class', 'bm-country bm-full')
    .attr('d', path)
    .attr('tabindex', 0)
    .attr('aria-label', f => owned(f).name + ': ' + plural(owned(f).n, 'book'))
    .attr('fill', f => owned(f).color);

  if (!reduceMotion) {
    // Fill the countries in, fewest books first, when the map scrolls into view.
    paths.attr('fill', EMPTY);
    const order = [...full].sort((a, b) => owned(a).n - owned(b).n);
    const reveal = () => paths.transition()
      .delay(f => 120 + order.indexOf(f) * 35)
      .duration(500)
      .attr('fill', f => owned(f).color);
    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver(entries => {
        if (entries.some(e => e.isIntersecting)) { io.disconnect(); reveal(); }
      }, { threshold: 0.25 });
      io.observe(mapEl);
    } else reveal();
  }

  // Small countries get a larger invisible target so they are easy to hover.
  const tiny = full.filter(f => path.area(f) < 60);
  svg.append('g').attr('class', 'bm-hits').selectAll('circle').data(tiny).join('circle')
    .attr('cx', f => path.centroid(f)[0])
    .attr('cy', f => path.centroid(f)[1])
    .attr('r', 7);

  const outline = svg.append('path').attr('class', 'bm-outline');
  return { svg, path, top, outline, layer };
}

function drawLegend(max, pos, colorAt) {
  if (!legendEl) return null;
  legendEl.replaceChildren();
  legendEl.append(el('span', 'bm-legend-title', 'Books per country'));

  const scale = el('div', 'bm-scale');
  const bar = el('div', 'bm-bar');
  bar.style.background = 'linear-gradient(to right, ' +
    d3.range(0, 1.0001, 0.05).map(p => colorAt(p) + ' ' + (p * 100).toFixed(0) + '%').join(', ') + ')';
  scale.append(bar);

  const nice = [1, 2, 5, 10, 20, 50, 100, 200, 500].filter(v => v < max && pos(max) - pos(v) > 0.15);
  const ticks = el('div', 'bm-ticks');
  for (const v of (max > 1 ? [...nice, max] : [1])) {
    const t = el('span', null, v);
    t.style.left = (pos(v) * 100) + '%';
    ticks.append(t);
  }
  scale.append(ticks);
  const marker = el('div', 'bm-marker');
  scale.append(marker);
  legendEl.append(scale);

  const none = el('span', 'bm-none');
  const sw = el('i');
  sw.style.background = EMPTY;
  none.append(sw, 'None yet');
  legendEl.append(none);
  return { marker };
}

// ---- Pop-up ---------------------------------------------------------------

function fillTip(box, g, name) {
  box.replaceChildren();
  const head = el('div', 'bm-tip-head');
  if (!g) {
    box.classList.add('is-empty');
    head.append(el('span', 'bm-tip-name', name), el('span', 'bm-tip-count', 'no books yet'));
    box.append(head);
    return;
  }
  box.classList.remove('is-empty');
  const sw = el('span', 'bm-tip-swatch');
  sw.style.background = g.color;
  head.append(sw, el('span', 'bm-tip-name', g.name), el('span', 'bm-tip-count', plural(g.n, 'book')));
  const body = el('div', 'bm-tip-body');
  const lines = g.authors.size + g.n + Math.floor(d3.sum(g.authors.values(), a => a.titles.join('').length) / 60);
  const cols = lines > 30 ? 3 : lines > 12 ? 2 : 1;
  body.style.columnCount = cols;
  box.style.setProperty('--cols', cols);
  for (const [author, { titles, note }] of g.authors) {
    const a = el('div', 'bm-tip-author');
    const au = el('span', 'bm-tip-au', author);
    if (note) au.append(' ', el('span', 'bm-note', note));
    a.append(au);
    for (const t of titles) a.append(el('span', 'bm-tip-ti', t));
    body.append(a);
  }
  box.append(head, body);
}

function interact(map, legend, groups, fkey, pos) {
  const tip = el('div', 'bm-tip');
  tip.setAttribute('aria-hidden', 'true');      // the same text is in the list below and the aria-labels
  document.body.append(tip);
  let current = null;

  function place(x, y) {
    const pad = 12, gap = 18, r = tip.getBoundingClientRect();
    let left = x + gap, top = y + gap;
    if (left + r.width > innerWidth - pad) left = x - gap - r.width;
    if (top + r.height > innerHeight - pad) top = y - gap - r.height;
    tip.style.left = Math.max(pad, Math.min(left, innerWidth - pad - r.width)) + 'px';
    tip.style.top = Math.max(pad, Math.min(top, innerHeight - pad - r.height)) + 'px';
  }

  function activate(f, how, x, y) {
    const g = groups.get(fkey(f));
    if (current !== f) {
      current = f;
      map.outline.attr('d', map.path(f)).classed('is-empty', !g);
      if (legend) {
        legend.marker.classList.toggle('show', !!g);
        if (g) {
          legend.marker.style.left = (pos(g.n) * 100) + '%';
          legend.marker.textContent = g.n;
        }
      }
      const name = SHORT[f.properties.name] || f.properties.name;
      if (how === 'touch') {
        if (dockEl) { fillTip(dockEl, g, name); dockEl.classList.add('show'); }
      } else fillTip(tip, g, name);
    }
    if (how === 'touch') { tip.classList.remove('show'); return; }
    tip.classList.add('show');
    place(x, y);
  }

  function clear() {
    current = null;
    map.outline.attr('d', null);
    tip.classList.remove('show');
    if (legend) legend.marker.classList.remove('show');
  }

  const target = e => {
    const node = e.target.closest('.bm-country, .bm-hits circle');
    return node ? d3.select(node).datum() : null;
  };

  map.svg.on('pointermove', e => {
    if (e.pointerType === 'touch') return;
    const f = target(e);
    if (f) activate(f, 'mouse', e.clientX, e.clientY); else if (current) clear();
  });
  map.svg.on('pointerleave', e => { if (e.pointerType !== 'touch') clear(); });
  map.svg.on('pointerdown', e => {
    if (e.pointerType === 'mouse') return;
    const f = target(e);
    if (f) activate(f, 'touch'); else { clear(); if (dockEl) dockEl.classList.remove('show'); }
  });

  // Keyboard: Tab through the countries with books; the pop-up opens beside each one.
  map.layer.selectAll('path.bm-full')
    .on('focus', (e, f) => {
      if (!e.target.matches(':focus-visible')) return;     // focus from a click or tap: handled above
      const box = map.svg.node().getBoundingClientRect(), k = box.width / W;
      const b = map.path.bounds(f);
      current = null;
      activate(f, 'keyboard', box.left + b[1][0] * k, box.top + (b[0][1] - map.top) * k);
    })
    .on('blur', clear);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') clear(); });
  addEventListener('scroll', () => { if (current && tip.classList.contains('show')) clear(); }, { passive: true });
}

// ---- The full list --------------------------------------------------------

function drawList(all) {
  if (!listEl) return;
  const summary = listEl.closest('details') && listEl.closest('details').querySelector('summary');
  if (summary) summary.dataset.count = plural(d3.sum(all, g => g.n), 'book');
  listEl.replaceChildren();
  for (const g of all) {
    const sec = el('section', 'bm-country-block' + (g.n <= 8 ? ' bm-keep' : ''));
    const h = el('h3');
    const sw = el('span', 'bm-swatch');
    sw.style.background = g.color;
    h.append(sw, g.name + ' ', el('span', 'bm-n', g.n));
    const ul = el('ul');
    for (const [author, { titles, note }] of g.authors) {
      const li = el('li');
      const au = el('span', 'bm-au', author);
      if (note) au.append(' ', el('span', 'bm-note', note));
      li.append(au);
      titles.forEach((t, i) => {
        if (i) li.append(el('span', 'bm-sep', ' · '));
        li.append(el('cite', null, t));
      });
      ul.append(li);
    }
    sec.append(h, ul);
    listEl.append(sec);
  }
}
})();
