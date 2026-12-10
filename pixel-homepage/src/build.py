import json, os, shutil
from PIL import Image
from art import *
from objects import *
import character as ch

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
N = 48  # frames in the master loop
FPS = 8

for d in ('layers', 'sprites'):
    if os.path.exists(os.path.join(OUT, d)):
        shutil.rmtree(os.path.join(OUT, d))
    os.makedirs(os.path.join(OUT, d), exist_ok=True)

# static layers
room = draw_room()
frame = draw_window_frame()
shelf = draw_bookshelf()
stop = draw_shelf_top()
cork = draw_corkboard()
wframe = draw_wall_frame()
rug = draw_rug()
desk = draw_desk()
plant = draw_floor_plant()
mon = draw_monitor()
kb = draw_keyboard()
mate = draw_mate()
papers, _ = draw_papers()
wbin = draw_bin()
chair = draw_chair()

static_named = [('window_frame', frame), ('bookshelf', shelf), ('shelf_plant_globe', stop), ('corkboard_cv', cork),
                ('cyclone_print', wframe), ('rug', rug), ('desk', desk), ('floor_plant', plant), ('monitor', mon),
                ('keyboard_mouse', kb), ('mate_thermos', mate), ('papers', papers), ('bin', wbin), ('chair', chair)]

static = Layer()
for _, l in static_named:
    static.paste(l)


# animated parts
def full(layer_small, x, y):
    L = Layer(); L.paste(layer_small, x, y); return L


views = [view_frame(t, N) for t in range(N)]   # 48 frames, glass-size
screens = [screen_frame(t) for t in range(12)] # 12 frames, screen-size
steams = [steam_frame(t) for t in range(24)]   # 24 frames, full-size

variants = {
    'type0': ch.body(0), 'type1': ch.body(1), 'blink': None,
    'wave0': ch.body_wave(0), 'wave1': ch.body_wave(1),
}
for k in ('type0', 'type1'):
    variants[k].sprite(ch.head_rows(False), ch.HEAD_PAL, *ch.HEAD_POS)
b = ch.body(0); b.sprite(ch.head_rows(True), ch.HEAD_PAL, *ch.HEAD_POS); variants['blink'] = b
for k in ('wave0', 'wave1'):
    variants[k].sprite(ch.FRONT, ch.HEAD_PAL, *ch.FRONT_POS)

def char_variant(t):
    if t % N == 30:
        return 'blink'
    typing = (t // 2) % 2 if (t % 16) < 12 else 0
    return 'type%d' % typing

char_schedule = [char_variant(t) for t in range(N)]
wave_schedule = ['wave%d' % ((t // 3) % 2) for t in range(N)]

def frame_image(t, wave=False):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    img.alpha_composite(room.im)
    img.alpha_composite(full(views[t % N], GLASS[0], GLASS[1]).im)
    img.alpha_composite(static.im)
    img.alpha_composite(full(screens[t % 12], SCREEN[0], SCREEN[1]).im)
    img.alpha_composite(steams[t % 24].im)
    img.alpha_composite(variants[(wave_schedule if wave else char_schedule)[t % N]].im)
    return img


# exports: stills + gif
f0 = frame_image(0)
f0.convert('RGB').save(os.path.join(OUT, 'scene.png'))
f0.convert('RGB').resize((W * 4, H * 4), Image.NEAREST).save(os.path.join(OUT, 'scene_x4.png'))

gif_frames = []
for t in range(N):
    im = frame_image(t).convert('RGB').resize((W * 3, H * 3), Image.NEAREST)
    gif_frames.append(im)
pal_src = Image.new('RGB', (W, H * 4))
for i, t in enumerate((0, 12, 30, 40)):
    pal_src.paste(frame_image(t).convert('RGB'), (0, H * i))
pal = pal_src.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
gq = [g.quantize(palette=pal, dither=Image.Dither.NONE) for g in gif_frames]
gq[0].save(os.path.join(OUT, 'preview.gif'), save_all=True, append_images=gq[1:], duration=1000 // FPS, loop=0,
           optimize=False, disposal=1)

# editable layers
order = [('00_room', room), ('01_window_view', full(views[0], GLASS[0], GLASS[1]))]
for i, (n, l) in enumerate(static_named):
    order.append(('%02d_%s' % (i + 2, n), l))
k = len(order)
order.append(('%02d_monitor_screen' % k, full(screens[0], SCREEN[0], SCREEN[1])))
order.append(('%02d_mate_steam' % (k + 1), steams[0]))
order.append(('%02d_emilio' % (k + 2), variants['type0']))
for n, l in order:
    l.im.save(os.path.join(OUT, 'layers', n + '.png'))


# sprite sheets
def bbox_union(layers):
    bx = None
    for l in layers:
        bb = l.im.getbbox()
        if bb:
            bx = bb if bx is None else (min(bx[0], bb[0]), min(bx[1], bb[1]), max(bx[2], bb[2]), max(bx[3], bb[3]))
    return bx

def sheet(name, frames, origin):
    fw, fh = frames[0].im.size
    s = Image.new('RGBA', (fw * len(frames), fh), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        s.paste(f.im, (i * fw, 0))
    s.save(os.path.join(OUT, 'sprites', name + '.png'))
    return {'file': 'sprites/%s.png' % name, 'x': origin[0], 'y': origin[1], 'w': fw, 'h': fh, 'frames': len(frames)}

def crop_frames(frames):
    bb = bbox_union(frames)
    out = []
    for f in frames:
        c = Layer(bb[2] - bb[0], bb[3] - bb[1])
        c.paste(f.im.crop(bb))
        out.append(c)
    return out, (bb[0], bb[1])

manifest = {'canvas': [W, H], 'fps': FPS, 'loop_frames': N, 'layers': {}}
manifest['layers']['room'] = {'file': 'sprites/room.png', 'x': 0, 'y': 0, 'w': W, 'h': H, 'frames': 1}
room.im.save(os.path.join(OUT, 'sprites', 'room.png'))
manifest['layers']['window_view'] = sheet('window_view', views, (GLASS[0], GLASS[1]))
static.im.save(os.path.join(OUT, 'sprites', 'static.png'))
manifest['layers']['static'] = {'file': 'sprites/static.png', 'x': 0, 'y': 0, 'w': W, 'h': H, 'frames': 1}
manifest['layers']['screen'] = sheet('monitor_screen', screens, (SCREEN[0], SCREEN[1]))
sf, so = crop_frames(steams)
manifest['layers']['steam'] = sheet('mate_steam', sf, so)
names = list(variants.keys())
cf, co = crop_frames([variants[n] for n in names])
manifest['layers']['emilio'] = sheet('emilio', cf, co)
manifest['layers']['emilio']['variants'] = names
manifest['schedule'] = {'emilio_idle': char_schedule, 'emilio_wave': wave_schedule}
manifest['draw_order'] = ['room', 'window_view', 'static', 'screen', 'steam', 'emilio']

# hotspots (simple boxes)
def bbox_of(*layers, pad=2):
    bb = bbox_union(list(layers))
    return [bb[0] - pad, bb[1] - pad, bb[2] - 1 + pad, bb[3] - 1 + pad]

def clip(b):
    return [max(0, b[0]), max(0, b[1]), min(W - 1, b[2]), min(H - 1, b[3])]

win_box = clip([WIN[0] - 6, WIN[1] - 2, WIN[2] + 6, WIN[3] + 7])
mon_only = Layer(); mon_only.paste(mon); mon_only.paste(full(screens[0], SCREEN[0], SCREEN[1]))
mate_only = draw_mate()
kb_box = bbox_of(kb, pad=1)
HOT = [
    dict(key='about', label='About me', href='about.html', box=None, hit=[], behind=False),
    dict(key='publications', label='Publications', href='publications.html', box=clip(bbox_of(papers)), behind=False),
    dict(key='contact', label='Contact', href='contact.html', box=clip(bbox_of(mate_only)), behind=False),
    dict(key='code', label='Code & software', href='code.html', box=clip(bbox_of(mon_only)), behind=False, extra=[kb_box]),
    dict(key='cv', label='CV', href='cv.html', box=clip(bbox_of(cork)), behind=False),
    dict(key='bookshelf', label='Bookshelf', href='bookshelf.html', box=clip(bbox_of(shelf, stop)), behind=False),
    dict(key='research', label='Research', href='research.html', box=win_box, behind=True),
]
hot_json = []
for i, h in enumerate(HOT, start=1):
    hit = [] if h['box'] is None else [h['box']] + h.get('extra', [])
    hot_json.append({'id': i, 'key': h['key'], 'label': h['label'], 'href': h['href'], 'box': h['box'],
                     'hit': hit, 'behind': h['behind']})
json.dump(hot_json, open(os.path.join(OUT, 'hotspots.json'), 'w'), indent=2)
if os.path.exists(os.path.join(OUT, 'idmap.png')):
    os.remove(os.path.join(OUT, 'idmap.png'))
manifest['hotspots'] = 'hotspots.json'
json.dump(manifest, open(os.path.join(OUT, 'sprites', 'manifest.json'), 'w'), indent=2)
print('built', OUT)
for r, ds, fs in os.walk(OUT):
    if 'src' in r: continue
    for f in sorted(fs):
        p = os.path.join(r, f)
        print('%-60s %8.1f KB' % (os.path.relpath(p, OUT), os.path.getsize(p) / 1024))
