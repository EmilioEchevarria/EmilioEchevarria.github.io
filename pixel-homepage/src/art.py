import math, random
from PIL import Image

W, H = 320, 180

def C(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

P = {k: C(v) for k, v in dict(
    out='2e2226',
    # wall
    wall='a3b49a', wall_pat='98aa8f', wall_sh='889a80', wall_vsh='73846c', wall_top='8d9e85',
    bb_hi='efe9dc', bb='ddd5c4', bb_sh='b9b09e',
    # floor
    floor='7a5236', floor_hi='8e6142', floor_dk='65432c', floor_line='4c3221',
    # furniture
    fw_hi='d9a46c', fw='c08a55', fw_mid='a37244', fw_dk='7f5633', fw_vdk='5c3d24', fw_back='4d321e',
    # window frame
    wf_hi='f7f3ea', wf='e7e0d1', wf_sh='c3baa8', wf_dk='9a917f',
    # sky / sea
    sky0='5fa3d8', sky1='79b5e2', sky2='97c7ea', sky3='b8d9f0', sky4='d6eaf5',
    cl='ffffff', cl_sh='dbe8f3', cl_sh2='c2d6e8',
    mt='8ba7c0', mt_dk='7a96b0', mt_hi='a3bccf',
    hl='4f7a5a', hl_hi='6a9468', hl_dk='3c5e46', rock='8a8178', rock_dk='6b635c',
    lh='f4f1ea', lh_red='c8463c', lh_dk='c9c2b6', lh_glow='ffe58a',
    sea0='5a9fcf', sea1='4589bc', sea2='3676aa', sea3='2b6496', glint='e4f5fd', glint2='a6d4ee',
    tr='3f6b45', tr_hi='56854f', tr_dk='2f5236',
    hull='3a3f4a', hull_red='b8473d', sail='fbfbf7', sail_sh='d5dbe2', mast='5a4a3a',
    gull='f7f7f7', gull_dk='56606b',
    kun='86a1b8', kun_dk='7390a8', kun_hi='a9bfd0', kun_for='6a879e', kun_for_dk='5b778f',
    pipes='bcc7cf', pipes_dk='a0afbb', city='f1f4f6', city2='c9d3dc',
    dol='9c8c76', dol_hi='bcae93', dol_dk='6f6357', heath='58784f', heath_hi='72945f', heath_dk='445f40',
    euc='627c5c', euc_hi='8aa473', euc_dk='485f49', euc_bl='72928b', bark='e9e3d6', bark_sh='bdb4a5', branch='6d5d4d',
    ship_or='e3672e', ship_or_dk='b54e22', ship_wh='f6f6f2',
    # books
    bk_teal='3f807b', bk_teal_d='2e605c', bk_must='d1a040', bk_must_d='a87d2b',
    bk_red='b0473b', bk_red_d='86342b', bk_navy='36507e', bk_navy_d='263a5c',
    bk_cream='e6dbc0', bk_cream_d='bfb293', bk_green='5b8a4c', bk_green_d='436838',
    bk_plum='6e5a8a', bk_plum_d='524268', bk_orng='d07a3e', bk_orng_d='a65c2b',
    bk_grey='7c8ea0', bk_grey_d='5d6d7e', bk_gold='e9c46a',
    # cork
    cork='c99a63', cork_dk='b3854f', cork_hi='d9ad78',
    pa='f6f3ec', pa_sh='dcd6ca', pa_dk='b8b0a2', ink='9a9dab', ink2='5d6273',
    pin_r='d2473f', pin_b='3f6fc8', pin_hi='f3b0a8',
    st_y='f2d86b', st_y_dk='d9bd50', st_p='f0a3ad', st_p_dk='d8858f',
    map_sea='bfe0f0', map_land='7fb069',
    # monitor / keyboard
    mon='2b2d38', mon_hi='4a4e5e', mon_dk='1c1d25', led='6fe08a',
    kb='3a3d4a', kb_key='d9dbe2', kb_key_sh='a9adb8',
    # mate + thermos
    gourd='7d5236', gourd_hi='a06c46', gourd_dk='5c3b26', vir='dfe2e6', vir_dk='9ea3ab',
    yerba='86a043', yerba_dk='64792f', bomb='cfd3d9', bomb_dk='8f949c',
    th='4f7a52', th_hi='6e9a6c', th_dk='3a5c3e', th_cap='aab1b9', th_cap_dk='767c84', th_cap_hi='d6dbe0',
    steam='f4f7fa', steam2='dfe6ec',
    # rug
    rug='a8483f', rug_dk='86362f', rug_cr='e8d8b8', rug_bk='3b2a2a',
    # plants
    lf='5e9a52', lf_hi='86bd6a', lf_dk='3f7440', lf_vdk='2f5a33',
    pot='c2673f', pot_hi='d9845a', pot_dk='97492c',
    pot2='ece6da', pot2_sh='cfc6b5', pot2_dk='a89e8b',
    # globe
    gl_sea='4a86c0', gl_sea_hi='6aa3d6', gl_land='7fb069', gl_land_dk='5e8f4f', brass='c9a24a', brass_dk='9a7a33',
    # chair
    ch='3e4656', ch_hi='58637a', ch_dk='2b313d', metal='8d939c', metal_dk='5e636b',
    # character
    skin='e8b894', skin_sh='cf9a78', skin_dk='b47e62', skin_hi='f5cfaf', blush='e8a088',
    stub='c2967a', stub_dk='a87e66',
    hair='3e2a1f', hair_dk='281a13', hair_hi='5f4231',
    eye='2a1d1b', eyew='f4efe8', brow='37231a', mouth='9c4a42', teeth='fbf6ee',
    jum='344466', jum_dk='25314d', jum_hi='4a5d87', tee='a7bba4', tee_dk='86a084',
    jean='7392c0', jean_dk='5873a0', jean_hi='8fabd4',
    shoe='ece7dd', shoe_sh='c4bcae', sole='9b9384',
).items()}

class Layer:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        self.p = self.im.load()

    def px(self, x, y, c):
        if c is None:
            return
        if isinstance(c, str):
            c = P[c]
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[x, y] = c if len(c) == 4 else c + (255,)

    def get(self, x, y):
        return self.p[x, y]

    def clear(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[x, y] = (0, 0, 0, 0)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def hline(self, x0, x1, y, c):
        self.rect(x0, y, x1, y, c)

    def vline(self, x, y0, y1, c):
        self.rect(x, y0, x, y1, c)

    def sprite(self, rows, pal, x, y):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in '. ':
                    continue
                self.px(x + i, y + j, pal[ch])

    def paste(self, other, x=0, y=0):
        tmp = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        tmp.paste(other.im if isinstance(other, Layer) else other, (x, y))
        self.im.alpha_composite(tmp)
        self.p = self.im.load()


def compose(layers):
    base = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    for l in layers:
        base.alpha_composite(l.im if isinstance(l, Layer) else l)
    return base


# geometry
WIN = (168, 10, 284, 90)      # window outer frame
GLASS = (172, 14, 280, 86)    # glass area
GW, GH = GLASS[2] - GLASS[0] + 1, GLASS[3] - GLASS[1] + 1
MULL = 226                    # mullion x
DESK_TOP = 104
SCREEN = (179, 65, 223, 94)   # monitor screen area
SW, SH = SCREEN[2] - SCREEN[0] + 1, SCREEN[3] - SCREEN[1] + 1


# room
def draw_room():
    L = Layer()
    L.rect(0, 0, W - 1, 143, 'wall')
    # subtle wallpaper dots
    for y in range(7, 140, 9):
        off = 0 if (y // 9) % 2 else 6
        for x in range(off + 2, W, 12):
            L.px(x, y, 'wall_pat')
            L.px(x + 1, y, 'wall_pat')
    # ceiling shadow
    L.hline(0, W - 1, 0, 'wall_vsh')
    L.hline(0, W - 1, 1, 'wall_top')
    for x in range(W):
        if x % 2 == 0:
            L.px(x, 2, 'wall_top')
    # baseboard
    L.hline(0, W - 1, 144, 'bb_hi')
    L.rect(0, 145, W - 1, 149, 'bb')
    L.rect(0, 150, W - 1, 151, 'bb_sh')
    # floor planks
    L.rect(0, 152, W - 1, H - 1, 'floor')
    L.hline(0, W - 1, 152, 'floor_dk')
    rng = random.Random(3)
    for r, y0 in enumerate(range(153, H, 7)):
        L.hline(0, W - 1, y0, 'floor_line')
        L.hline(0, W - 1, y0 + 1, 'floor_hi')
        x = -rng.randint(0, 40)
        while x < W:
            ln = rng.randint(38, 64)
            x += ln
            L.vline(x, y0 + 1, min(y0 + 6, H - 1), 'floor_line')
            # grain specks
        for _ in range(26):
            gx, gy = rng.randint(0, W - 1), rng.randint(y0 + 2, min(y0 + 6, H - 1))
            L.px(gx, gy, 'floor_dk')
            L.px(gx + 1, gy, 'floor_dk')
    return L

def draw_window_frame():
    L = Layer()
    x0, y0, x1, y1 = WIN
    gx0, gy0, gx1, gy1 = GLASS
    # wall shadow right/bottom of frame
    L.vline(x1 + 1, y0 + 2, y1 + 1, 'wall_sh')
    L.rect(x0, y0, x1, y1, 'wf')
    # outer outline
    for x in range(x0, x1 + 1):
        L.px(x, y0, 'wf_dk'); L.px(x, y1, 'wf_dk')
    for y in range(y0, y1 + 1):
        L.px(x0, y, 'wf_dk'); L.px(x1, y, 'wf_dk')
    L.hline(x0 + 1, x1 - 1, y0 + 1, 'wf_hi')
    L.vline(x0 + 1, y0 + 1, y1 - 1, 'wf_hi')
    # inner bevel (frame shadow on inner edge)
    L.hline(gx0 - 1, gx1 + 1, gy0 - 1, 'wf_sh')
    L.vline(gx0 - 1, gy0 - 1, gy1 + 1, 'wf_sh')
    L.hline(gx0 - 1, gx1 + 1, gy1 + 1, 'wf_hi')
    L.vline(gx1 + 1, gy0 - 1, gy1 + 1, 'wf_hi')
    # glass hole
    for y in range(gy0, gy1 + 1):
        for x in range(gx0, gx1 + 1):
            L.clear(x, y)
    # mullion
    L.vline(MULL - 1, gy0, gy1, 'wf_dk')
    L.vline(MULL, gy0, gy1, 'wf_hi')
    L.vline(MULL + 1, gy0, gy1, 'wf')
    L.vline(MULL + 2, gy0, gy1, 'wf_sh')
    # little latch
    L.rect(MULL - 1, 48, MULL + 2, 51, 'wf_dk')
    L.rect(MULL, 49, MULL + 1, 50, 'brass')
    # sill
    L.hline(x0 - 4, x1 + 4, y1 + 1, 'wf_hi')
    L.hline(x0 - 4, x1 + 4, y1 + 2, 'wf')
    L.hline(x0 - 4, x1 + 4, y1 + 3, 'wf_sh')
    L.hline(x0 - 4, x1 + 4, y1 + 4, 'wf_dk')
    L.px(x0 - 5, y1 + 2, 'wf_dk'); L.px(x0 - 5, y1 + 3, 'wf_dk'); L.px(x0 - 5, y1 + 1, 'wf_dk')
    L.px(x1 + 5, y1 + 2, 'wf_dk'); L.px(x1 + 5, y1 + 3, 'wf_dk'); L.px(x1 + 5, y1 + 1, 'wf_dk')
    L.hline(x0 - 3, x1 + 5, y1 + 5, 'wall_sh')
    return L


CLOUD_A = [
    "......ooooo..........",
    "....oooooooo..oooo...",
    "...oooooooooooooooo..",
    ".ooooooooooooooooooo.",
    "oooooooooooooooooooooo",
    ".sssooooosssssooossss.",
    "...ssssssssSSsssss....",
]
CLOUD_B = [
    "....oooo.....",
    "..oooooooo...",
    ".ooooooooooo.",
    "oooooooooooooo",
    ".sssssoossss..",
    "...SSsssSS....",
]
CLOUD_C = [
    "..ooo.....",
    ".oooooooo.",
    "oooooooooo",
    ".sssSSss..",
]


def view_static():
    """Tasman Peninsula view """
    L = Layer(GW, GH)
    hz = 42
    bands = [(0, 'sky0'), (9, 'sky1'), (17, 'sky2'), (25, 'sky3'), (34, 'sky4')]
    for gy in range(hz):
        idx = max(i for i, (s_, _) in enumerate(bands) if gy >= s_)
        col = bands[idx][1]
        prev = bands[idx - 1][1] if idx > 0 else col
        for gx in range(GW):
            c = col
            if gy == bands[idx][0] and idx > 0 and (gx + gy) % 2 == 0:
                c = prev
            if gy == bands[idx][0] + 1 and idx > 0 and gx % 4 == (gy % 2) * 2:
                c = prev
            L.px(gx, gy, c)
    cpal = {'o': 'cl', 's': 'cl_sh', 'S': 'cl_sh2'}
    L.sprite(CLOUD_A, cpal, 2, 4)
    L.sprite(CLOUD_B, cpal, 58, 1)
    L.sprite(CLOUD_C, cpal, 30, 12)

    # low hills on the far shore 
    for gx in range(44, GW):
        far = hz - int(round(3.5 + 2.6 * math.sin(gx * 0.085 + 0.4) + 1.4 * math.sin(gx * 0.27 + 1.1)))
        for gy in range(far, hz):
            c = 'mt_hi' if gy == far else ('mt' if gy < hz - 2 else 'mt_dk')
            L.px(gx, gy, c)
    for gx in range(58, GW):
        near = hz - int(round(1.6 + 1.6 * math.sin(gx * 0.16 + 2.0)))
        for gy in range(near, hz):
            c = 'kun_for' if gy == near else 'kun_for_dk'
            L.px(gx, gy, c)
    L.sprite(CLOUD_C, {'o': 'cl', 's': 'cl_sh', 'S': 'cl_sh2'}, 70, 22)

    # sea cliff (left) with lighthouse + sea stacks
    def ctop(gx):
        t = 21 + (1 if gx in (5, 6, 7) else 0) - (1 if gx in (14, 15) else 0)
        if gx >= 24:
            t = {24: 22, 25: 23, 26: 25, 27: 27, 28: 30, 29: 33}.get(gx, 36)
        return t
    for gx in range(0, 31):
        top = ctop(gx)
        for gy in range(top, hz):
            d = gy - top
            if d <= 2 and gx < 26:
                c = ('heath_hi', 'heath', 'heath_dk')[d]
            else:
                k = gx % 3
                c = ('dol_dk', 'dol_hi', 'dol')[k]
                if (gx * 5 + gy * 7) % 23 == 0:
                    c = 'dol_dk'
                if gy >= hz - 2:
                    c = 'dol_dk'
            L.px(gx, gy, c)
    # stacks: "totem pole" + "candlestick"
    for gy in range(27, hz):
        L.px(34, gy, 'dol_hi'); L.px(35, gy, 'dol_dk')
    for gy in range(31, hz):
        L.px(38, gy, 'dol_hi'); L.px(39, gy, 'dol'); L.px(40, gy, 'dol'); L.px(41, gy, 'dol_dk')
    L.hline(38, 41, 31, 'heath')
    # lighthouse + keepers' cottages on top
    lx = 9
    L.px(lx + 1, 12, 'lh_red')
    L.hline(lx, lx + 2, 13, 'rock_dk')
    L.px(lx + 1, 13, 'lh_glow')
    L.hline(lx - 1, lx + 3, 14, 'rock_dk')
    for gy in range(15, 21):
        L.px(lx, gy, 'lh'); L.px(lx + 1, gy, 'lh'); L.px(lx + 2, gy, 'lh_dk')
    for cx in (14, 18):
        L.hline(cx, cx + 2, 18, 'lh_red')
        L.hline(cx, cx + 2, 19, 'lh'); L.hline(cx, cx + 2, 20, 'lh')
        L.px(cx + 1, 20, 'rock_dk')

    # sea
    sb = [(hz, 'sea0'), (hz + 3, 'sea1'), (hz + 9, 'sea2'), (hz + 17, 'sea3')]
    for gy in range(hz, GH):
        idx = max(i for i, (s_, _) in enumerate(sb) if gy >= s_)
        col = sb[idx][1]
        prev = sb[idx - 1][1] if idx > 0 else col
        for gx in range(GW):
            c = col
            if gy == sb[idx][0] and idx > 0 and (gx + gy) % 2 == 0:
                c = prev
            L.px(gx, gy, c)
    for gx in range(42, GW):
        L.px(gx, hz, 'sky4' if gx % 3 else 'sea0')

    # orange icebreaker heading out
    ship = [".....w...", "...wwww..", "OOOOOOOOO", ".ooooooo."]
    L.sprite(ship, {'w': 'ship_wh', 'O': 'ship_or', 'o': 'ship_or_dk'}, 90, 39)

    # gum trees in the foreground (bottom)
    for gx in range(GW):
        bump = 2.4 * math.sin(gx * 0.29) + 1.5 * math.sin(gx * 0.83 + 0.7)
        top = GH - int(5 + max(0, bump))
        for gy in range(top, GH):
            c = 'euc'
            if gy == top or (gy == top + 1 and (gx * 5) % 3 == 0):
                c = 'euc_hi'
            elif (gx * 7 + gy * 3) % 5 == 0:
                c = 'euc_dk'
            elif (gx + gy * 2) % 7 == 0:
                c = 'euc_bl'
            L.px(gx, gy, c)
    for tx in (3, 58, 85):
        for gy in range(GH - 4, GH):
            L.px(tx, gy, 'bark'); L.px(tx + 1, gy, 'bark_sh')
    return L


def gum_branch(L, t):
    """Eucalyptus branch drooping into the top-right corner """
    sway = 1 if (t % 24) >= 12 else 0
    pts = [(108, 1), (104, 2), (100, 3), (96, 4), (92, 5), (88, 6)]
    for (x, y) in pts:
        L.px(x, y, 'branch'); L.px(x - 1, y, 'branch')
    for (x, y) in [(99, 4), (98, 6), (97, 8)]:
        L.px(x, y, 'branch')
    rng = random.Random(31)
    clusters = [(89, 7, 5), (95, 6, 6), (101, 4, 6), (106, 3, 5), (98, 9, 4)]
    for (cx, cy, n) in clusters:
        for k in range(n):
            x = cx + rng.randint(-3, 3)
            y0 = cy + rng.randint(0, 2)
            ln = rng.randint(3, 5)
            col = rng.choice(['euc', 'euc', 'euc_hi', 'euc_dk', 'euc_bl'])
            lean = rng.choice([0, 0, 1])
            for j in range(ln):
                xx = x + (j // 2 if lean else 0) + (sway if j >= 2 else 0)
                L.px(xx, y0 + j, col)

def view_frame(t, N=48):
    """Window view at animation frame t."""
    L = Layer(GW, GH)
    L.paste(view_static())
    hz = 42
    rng = random.Random(5)
    # drifting wave dashes (loop period 24)
    for i in range(46):
        gy = rng.randint(hz + 2, GH - 9)
        depth = (gy - hz) / (GH - hz)
        ln = 2 + int(depth * 5) + rng.randint(0, 1)
        gx = rng.randint(-3, GW)
        ph = rng.random() * 2 * math.pi
        amp = 1 + depth * 2
        dx = int(round(amp * math.sin(2 * math.pi * t / 24 + ph)))
        col = 'glint2' if depth < 0.5 or i % 3 else 'glint'
        for k in range(ln):
            L.px(gx + dx + k, gy, col)
    # twinkles (period 12)
    for i in range(14):
        gx, gy = rng.randint(2, GW - 3), rng.randint(hz + 2, GH - 10)
        ph = rng.randint(0, 11)
        s = (t + ph) % 12
        if s < 2:
            L.px(gx, gy, 'glint')
        elif s == 2:
            L.px(gx, gy, 'glint'); L.px(gx - 1, gy, 'glint2'); L.px(gx + 1, gy, 'glint2')
    # sailboat (bobs, period 24)
    bx, by = 66, 45 + (1 if (t % 24) >= 12 else 0)
    boat = [
        "...m.....",
        "...ms....",
        "...mss...",
        "..Smsss..",
        ".SSmssss.",
        "SSSmsssss",
        "...m.....",
        "hhhhhhhhh",
        ".hhhhhhh.",
    ]
    L.sprite(boat, {'m': 'mast', 's': 'sail', 'S': 'sail_sh', 'h': 'hull'}, bx, by)
    L.hline(bx - 1, bx + 1, by + 9, 'glint2')
    L.hline(bx + 8, bx + 10, by + 9, 'glint2')
    # gulls gliding on a loop
    for k, (cx, cy, rx, ry, ph) in enumerate([(62, 11, 9, 3, 0.0), (44, 20, 6, 2, 2.4)]):
        a = 2 * math.pi * t / N + ph
        gx = int(round(cx + rx * math.cos(a)))
        gy = int(round(cy + ry * math.sin(a)))
        up = ((t + k * 2) // 3) % 2 == 0
        if up:
            g = ["x...x", ".x.x.", "..x.."]
        else:
            g = [".....", "xx.xx", "..x.."]
        L.sprite(g, {'x': 'gull_dk'}, gx - 2, gy - 1)
    # surf at the foot of the cliffs and stacks (period 8)
    for gx in list(range(0, 31)) + [33, 34, 35, 36, 37, 38, 39, 40, 41, 42]:
        if (gx * 5 + t) % 8 < 3:
            L.px(gx, hz, 'glint')
        if (gx * 3 + t + 4) % 8 < 2:
            L.px(gx, hz + 1, 'glint2')
    gum_branch(L, t)
    # glass reflections (static, subtle)
    for gy in range(GH):
        for gx in range(GW):
            d = gx + gy
            if 26 <= d <= 28 or 32 <= d <= 32 or 104 <= d <= 106:
                if abs(gx - (MULL - GLASS[0])) > 2:
                    r, g, b, a = L.get(gx, gy)
                    if a:
                        L.p[gx, gy] = (min(255, int(r + (255 - r) * 0.28)), min(255, int(g + (255 - g) * 0.28)),
                                       min(255, int(b + (255 - b) * 0.28)), 255)
    # frame shadow on the glass top/left
    for gx in range(GW):
        r, g, b, a = L.get(gx, 0)
        L.p[gx, 0] = (int(r * 0.8), int(g * 0.8), int(b * 0.8), 255)
    for gy in range(GH):
        r, g, b, a = L.get(0, gy)
        L.p[0, gy] = (int(r * 0.8), int(g * 0.8), int(b * 0.8), 255)
    return L
