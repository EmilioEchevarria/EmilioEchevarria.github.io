"""Write a self-contained index.html preview (all images embedded as base64)."""
import base64, json, os

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
man = json.load(open(os.path.join(OUT, 'sprites', 'manifest.json')))
hot = json.load(open(os.path.join(OUT, 'hotspots.json')))

def b64(rel):
    return 'data:image/png;base64,' + base64.b64encode(open(os.path.join(OUT, rel), 'rb').read()).decode()

assets = {k: b64(v['file']) for k, v in man['layers'].items()}

TEMPLATE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Emilio Echevarria · physical oceanographer</title>
<style>
  :root { --bg:#1e2431; --panel:#2e2226; --ink:#f4efe6; --muted:#a9b2c3; --accent:#ffd23f; }
  * { box-sizing: border-box; }
  html, body { margin: 0; background: var(--bg); color: var(--ink);
    font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
  header { max-width: 1280px; margin: 0 auto; padding: 14px 16px 10px; display: flex; flex-wrap: wrap;
    align-items: baseline; justify-content: space-between; gap: 6px 18px; }
  .name { font-weight: 700; font-size: 18px; letter-spacing: .01em; }
  .name small { display: block; font-weight: 400; font-size: 13px; color: var(--muted); margin-top: 2px; }
  nav { display: flex; flex-wrap: wrap; gap: 4px 14px; }
  nav a { color: var(--muted); text-decoration: none; font-size: 14px; padding: 2px 0; border-bottom: 2px solid transparent; }
  nav a:hover, nav a.on { color: var(--accent); border-bottom-color: var(--accent); }
  .stage-wrap { width: 100%; display: flex; justify-content: center; }
  .stage { position: relative; line-height: 0; }
  canvas { display: block; cursor: default; touch-action: manipulation; }
  canvas.hot { cursor: pointer; }
  .tag { position: absolute; z-index: 3; pointer-events: none; transform: translate(-50%, -100%); display: none;
    background: var(--panel); color: #fff6dc; border: 2px solid #fff6dc; border-radius: 8px; padding: 6px 10px 5px; line-height: 1;
    font: 700 13px ui-monospace, Menlo, Consolas, monospace; letter-spacing: .08em; text-transform: uppercase;
    white-space: nowrap; box-shadow: 3px 3px 0 rgba(0,0,0,.35); }
  .tag small { display: block; margin-top: 4px; font-size: 10px; letter-spacing: .04em; color: var(--muted); text-transform: none; }
  .bubble { position: absolute; z-index: 3; pointer-events: none; display: none; transform: translate(0, -100%);
    background: #fffaf0; color: #2e2226; border: 3px solid #2e2226; border-radius: 18px;
    padding: .42em .85em .38em; line-height: 1.1; white-space: nowrap;
    font: 800 clamp(16px, 1.8vw, 24px) ui-rounded, "SF Pro Rounded", "Nunito", "Segoe UI", system-ui, sans-serif;
    box-shadow: 3px 3px 0 rgba(0,0,0,.25); }
  .bubble::before { content: ""; position: absolute; left: 14px; bottom: -16px; border-style: solid;
    border-width: 16px 16px 0 0; border-color: #2e2226 transparent transparent transparent; }
  .bubble::after { content: ""; position: absolute; left: 17px; bottom: -9px; border-style: solid;
    border-width: 10px 10px 0 0; border-color: #fffaf0 transparent transparent transparent; }
  .hint { text-align: center; color: var(--muted); font-size: 13px; margin: 12px 16px 28px; }
  .toast { position: fixed; left: 50%; bottom: 22px; transform: translateX(-50%); background: var(--panel); color: #fff6dc;
    border: 2px solid #fff6dc; border-radius: 8px; padding: 10px 14px; font: 600 13px ui-monospace, Menlo, Consolas, monospace;
    box-shadow: 3px 3px 0 rgba(0,0,0,.35); opacity: 0; transition: opacity .2s; pointer-events: none; max-width: 90vw; }
  .toast.show { opacity: 1; }
</style>
</head>
<body>
<header>
  <div class="name">Emilio Echevarria<small>Physical oceanographer · Hobart, Tasmania</small></div>
  <nav id="nav"></nav>
</header>
<div class="stage-wrap"><div class="stage" id="stage">
  <canvas id="c" role="img"
    aria-label="Pixel-art study: Emilio at his desk by a window looking out over Tasmanian sea cliffs and kunanyi, with a bookshelf, corkboard, pile of papers and a mate."></canvas>
  <div class="tag" id="tag"></div>
  <div class="bubble" id="bubble">¡Hola!</div>
</div></div>
<p class="hint" id="hint">Hover over things in the room, or use the links above.</p>
<div class="toast" id="toast"></div>
<script>
// Set PREVIEW = false once the linked pages exist; clicks will then navigate.
const PREVIEW = true;
const A = __ASSETS__;
const M = __MANIFEST__;
const HOT = __HOT__;

const W = M.canvas[0], H = M.canvas[1];
const cv = document.getElementById('c'), ctx = cv.getContext('2d');
const tag = document.getElementById('tag'), bubble = document.getElementById('bubble');
const toast = document.getElementById('toast');
const isTouch = matchMedia('(hover: none)').matches;
if (isTouch) document.getElementById('hint').textContent = 'Tap things in the room (tap again to open), or use the links above.';
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const ABOUT = HOT.find(h => h.key === 'about').id;

function load(src) { return new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = src; }); }

let IMG = {}, emAlpha = null, t = 0, hover = 0, selected = 0, navHover = 0, S = 1, DPR = 1;

function fit() {
  const avail = Math.min(document.documentElement.clientWidth, 1280);
  S = avail / W;
  if (S >= 2) S = Math.floor(S);              // whole-number scale on big screens keeps pixels crisp
  DPR = window.devicePixelRatio || 1;
  cv.style.width = Math.round(W * S) + 'px';
  cv.style.height = Math.round(H * S) + 'px';
  cv.width = Math.round(W * S * DPR);
  cv.height = Math.round(H * S * DPR);
}

async function init() {
  for (const k of Object.keys(A)) IMG[k] = await load(A[k]);
  // alpha of every Emilio pose, for pixel-accurate hovering on him
  const em = M.layers.emilio, ec = document.createElement('canvas');
  ec.width = em.w * em.frames; ec.height = em.h;
  const eg = ec.getContext('2d'); eg.drawImage(IMG.emilio, 0, 0);
  emAlpha = eg.getImageData(0, 0, ec.width, ec.height).data;
  // nav
  const nav = document.getElementById('nav');
  for (const key of ['about', 'research', 'publications', 'cv', 'code', 'bookshelf', 'contact']) {
    const h = HOT.find(x => x.key === key);
    const a = document.createElement('a'); a.href = h.href; a.textContent = h.label; a.dataset.id = h.id;
    a.addEventListener('mouseenter', () => { navHover = h.id; draw(); });
    a.addEventListener('mouseleave', () => { navHover = 0; draw(); });
    a.addEventListener('click', e => { if (PREVIEW) { e.preventDefault(); open(h); } });
    nav.appendChild(a);
  }
  fit(); addEventListener('resize', () => { fit(); draw(); });
  draw();
  if (!reduce) setInterval(() => { t = (t + 1) % M.loop_frames; draw(); }, 1000 / M.fps);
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
  const pose = (waving ? M.schedule.emilio_wave : M.schedule.emilio_idle)[t % M.loop_frames];
  const em = M.layers.emilio;
  layer('emilio', em.variants.indexOf(pose));
  if (h && !h.behind) highlight(h);
  bubble.style.display = waving ? 'block' : 'none';
  document.querySelectorAll('nav a').forEach(a => a.classList.toggle('on', +a.dataset.id === act));
  place(h);
}

function place(h) {
  if (!h) { tag.style.display = 'none'; return; }
  if (h.key === 'about') {
    tag.style.display = 'none';
    bubble.style.left = (159 * S) + 'px'; bubble.style.top = (73 * S) + 'px';
    return;
  }
  const [x0, y0, x1, y1] = h.box;
  let cx = (x0 + x1 + 1) / 2 * S, cy = (y0 - 1) * S;
  tag.innerHTML = h.label + (selected && isTouch ? '<small>tap again to open</small>' : '');
  tag.style.display = 'block';
  const half = tag.offsetWidth / 2 + 4;
  cx = Math.min(Math.max(cx, half), cv.clientWidth - half);
  cy = Math.max(cy, tag.offsetHeight + 4);
  if (h.key === 'research') cy = Math.max(cy, tag.offsetHeight + 4);
  tag.style.left = cx + 'px'; tag.style.top = cy + 'px';
}

function onEmilio(x, y) {
  const em = M.layers.emilio;
  const pose = ((active() === ABOUT) ? M.schedule.emilio_wave : M.schedule.emilio_idle)[t % M.loop_frames];
  const f = em.variants.indexOf(pose), u = x - em.x, v = y - em.y;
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
  toast.textContent = '→ ' + h.label + '  (' + h.href + ', not built yet)';
  toast.classList.add('show'); clearTimeout(open._t); open._t = setTimeout(() => toast.classList.remove('show'), 1800);
}

cv.addEventListener('pointermove', e => {
  if (e.pointerType === 'touch') return;
  const id = at(e); if (id !== hover) { hover = id; cv.classList.toggle('hot', !!id); draw(); }
});
cv.addEventListener('pointerleave', () => { hover = 0; cv.classList.remove('hot'); draw(); });
cv.addEventListener('pointerdown', e => {
  const id = at(e);
  if (e.pointerType === 'touch') {
    if (id && id === selected) { open(HOT.find(h => h.id === id)); selected = 0; }
    else selected = id;
    draw(); return;
  }
  if (id) open(HOT.find(h => h.id === id));
});

init();
</script>
</body>
</html>
'''

html = TEMPLATE.replace('__ASSETS__', json.dumps(assets)).replace('__MANIFEST__', json.dumps(man)).replace('__HOT__', json.dumps(hot))
open(os.path.join(OUT, 'index.html'), 'w').write(html)
print('index.html', round(len(html) / 1024, 1), 'KB')
