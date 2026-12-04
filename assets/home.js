// Pixel-art homepage. Adapted from pixel-homepage/index.html, but loads the art
// as real files: pixel-homepage/sprites/manifest.json, its PNG sheets, and
// pixel-homepage/hotspots.json. Regenerating the art (pixel-homepage/src/build.py)
// updates those files, and this script picks the changes up as-is.
(() => {
'use strict';

// true: clicks only show a toast (for testing). false: clicks open the page.
const PREVIEW = false;
// Folder holding sprites/ and hotspots.json, relative to the homepage.
const BASE = 'pixel-homepage/';
// Never draw the scene wider than this (CSS px).
const MAX_W = 1280;

const cv = document.getElementById('c');
if (!cv) return;
const ctx = cv.getContext('2d');
const stage = document.getElementById('stage');
const tag = document.getElementById('tag'), bubble = document.getElementById('bubble');
const toast = document.getElementById('toast'), hint = document.getElementById('hint');
const isTouch = matchMedia('(hover: none)').matches;
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

let M, HOT, W, H, ABOUT;
let IMG = {}, emAlpha = null, t = 0, hover = 0, selected = 0, navHover = 0, S = 1, DPR = 1;
let navLinks = [];   // [{a, id}] Quarto navbar links that match a hotspot

async function getJSON(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(url + ': HTTP ' + r.status);
  return r.json();
}
function load(src) {
  return new Promise((res, rej) => {
    const i = new Image();
    i.onload = () => res(i);
    i.onerror = () => rej(new Error('could not load ' + src));
    i.src = src;
  });
}

function fit() {
  DPR = window.devicePixelRatio || 1;
  const header = document.getElementById('quarto-header');
  const availW = Math.min(stage.parentElement.clientWidth || document.documentElement.clientWidth, MAX_W);
  const availH = window.innerHeight - (header ? header.offsetHeight : 0) - 24;
  const sw = availW / W, sh = Math.max(availH, 0) / H;
  let s;
  if (isTouch) s = Math.min(sw, Math.max(sh, 1));
  else s = sw >= 2 ? Math.min(sw, Math.max(sh, 2)) : sw;
  const k = Math.floor(s * DPR);
  S = (k >= 1 && (s >= 2 || k / (s * DPR) >= 0.9)) ? k / DPR : s;
  cv.style.width = (W * S) + 'px';
  cv.style.height = (H * S) + 'px';
  cv.width = Math.round(W * S * DPR);
  cv.height = Math.round(H * S * DPR);
}

function hookNavbar() {
  const links = document.querySelectorAll('#quarto-header a.nav-link');
  for (const h of HOT) {
    const target = new URL(h.href, document.baseURI).href;
    for (const a of links) {
      if (a.href !== target) continue;
      navLinks.push({ a, id: h.id });
      a.addEventListener('mouseenter', () => { navHover = h.id; draw(); });
      a.addEventListener('mouseleave', () => { navHover = 0; draw(); });
    }
  }
}

async function init() {
  M = await getJSON(BASE + 'sprites/manifest.json');
  HOT = await getJSON(BASE + (M.hotspots || 'hotspots.json'));
  [W, H] = M.canvas;
  ABOUT = HOT.find(h => h.key === 'about').id;
  await Promise.all(M.draw_order.map(async k => { IMG[k] = await load(BASE + M.layers[k].file); }));

  const em = M.layers.emilio, ec = document.createElement('canvas');
  ec.width = em.w * em.frames; ec.height = em.h;
  const eg = ec.getContext('2d'); eg.drawImage(IMG.emilio, 0, 0);
  emAlpha = eg.getImageData(0, 0, ec.width, ec.height).data;

  hint.textContent = isTouch
    ? 'Tap things in the room (tap again to open), or use the menu above.'
    : ' ';
  hookNavbar();
  fit();
  addEventListener('resize', () => { fit(); draw(); });
  bindPointer();
  draw();
  if (!reduce) setInterval(() => {
    if (document.hidden) return;
    t = (t + 1) % M.loop_frames; draw();
  }, 1000 / M.fps);
}

function layer(name, f) {
  const L = M.layers[name];
  ctx.drawImage(IMG[name], f * L.w, 0, L.w, L.h, L.x, L.y, L.w, L.h);
}

function active() { return hover || selected || navHover; }

function roundRect(x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
}

function highlight(h) {
  if (!h || !h.box) return;
  const [x0, y0, x1, y1] = h.box;
  ctx.save();
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);          // draw in CSS pixels: same line weight at any size
  const x = x0 * S, y = y0 * S, w = (x1 - x0 + 1) * S, hh = (y1 - y0 + 1) * S;
  const r = Math.max(6, 2.5 * S), lw = Math.max(2.5, 0.8 * S);
  roundRect(x, y, w, hh, r);
  ctx.lineWidth = lw + 2.5; ctx.strokeStyle = 'rgba(46,34,38,.55)'; ctx.stroke();
  ctx.shadowColor = 'rgba(255,210,63,.75)'; ctx.shadowBlur = 10;
  ctx.lineWidth = lw; ctx.strokeStyle = '#ffd23f'; ctx.stroke();
  ctx.restore();
}

function pose() {
  return (active() === ABOUT ? M.schedule.emilio_wave : M.schedule.emilio_idle)[t % M.loop_frames];
}

function draw() {
  const act = active(), h = HOT.find(x => x.id === act);
  const waving = act === ABOUT;
  const k = cv.width / W;
  ctx.setTransform(k, 0, 0, k, 0, 0);
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0, 0, W, H);
  layer('room', 0);
  layer('window_view', t % M.layers.window_view.frames);
  if (h && h.behind) highlight(h);                  // the window box sits behind things standing in front of it
  ctx.setTransform(k, 0, 0, k, 0, 0); ctx.imageSmoothingEnabled = false;
  layer('static', 0);
  layer('screen', t % M.layers.screen.frames);
  layer('steam', t % M.layers.steam.frames);
  layer('emilio', M.layers.emilio.variants.indexOf(pose()));
  if (h && !h.behind) highlight(h);
  bubble.style.display = waving ? 'block' : 'none';
  for (const { a, id } of navLinks) a.classList.toggle('scene-hot', id === act);
  place(h);
}

function place(h) {
  if (!h) { tag.style.display = 'none'; return; }
  if (h.key === 'about') {
    tag.style.display = 'none';
    bubble.style.left = (159 * S) + 'px'; bubble.style.top = (73 * S) + 'px';
    return;
  }
  const [x0, y0, x1] = h.box;
  let cx = (x0 + x1 + 1) / 2 * S, cy = (y0 - 1) * S;
  tag.innerHTML = h.label + (selected && isTouch ? '<small>tap again to open</small>' : '');
  tag.style.display = 'block';
  const half = tag.offsetWidth / 2 + 4;
  cx = Math.min(Math.max(cx, half), cv.clientWidth - half);
  cy = Math.max(cy, tag.offsetHeight + 4);
  tag.style.left = cx + 'px'; tag.style.top = cy + 'px';
}

function onEmilio(x, y) {
  const em = M.layers.emilio;
  const f = em.variants.indexOf(pose()), u = x - em.x, v = y - em.y;
  if (u < 0 || v < 0 || u >= em.w || v >= em.h) return false;
  return emAlpha[(v * em.w * em.frames + f * em.w + u) * 4 + 3] > 0;
}

function at(e) {
  const r = cv.getBoundingClientRect();
  const x = Math.floor((e.clientX - r.left) / r.width * W), y = Math.floor((e.clientY - r.top) / r.height * H);
  if (x < 0 || y < 0 || x >= W || y >= H) return 0;
  if (onEmilio(x, y)) return ABOUT;
  for (const h of HOT) for (const [a, b, c, d] of h.hit) if (x >= a && x <= c && y >= b && y <= d) return h.id;
  return 0;
}

function open(h) {
  if (!PREVIEW) { location.href = h.href; return; }
  toast.textContent = '→ ' + h.label + '  (' + h.href + ')';
  toast.classList.add('show'); clearTimeout(open._t); open._t = setTimeout(() => toast.classList.remove('show'), 1800);
}

function bindPointer() {
  cv.addEventListener('pointermove', e => {
    if (e.pointerType === 'touch') return;
    const id = at(e); if (id !== hover) { hover = id; cv.classList.toggle('hot', !!id); draw(); }
  });
  cv.addEventListener('pointerleave', () => { hover = 0; cv.classList.remove('hot'); draw(); });
  cv.addEventListener('pointerdown', e => {
    const id = at(e);
    if (e.pointerType === 'touch') {          // phones: first tap labels, second tap opens
      if (id && id === selected) { selected = 0; draw(); open(HOT.find(h => h.id === id)); return; }
      selected = id;
      draw(); return;
    }
    if (id) open(HOT.find(h => h.id === id));
  });
}

init().catch(err => {
  console.error('[pixel-home]', err);
  hint.textContent = "The room couldn't load. Use the menu above to get around.";
});
})();
