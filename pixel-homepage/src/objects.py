import math, random
from art import *

BOOKS = [('bk_teal', 'bk_teal_d'), ('bk_must', 'bk_must_d'), ('bk_red', 'bk_red_d'), ('bk_navy', 'bk_navy_d'),
         ('bk_cream', 'bk_cream_d'), ('bk_green', 'bk_green_d'), ('bk_plum', 'bk_plum_d'), ('bk_orng', 'bk_orng_d'),
         ('bk_grey', 'bk_grey_d')]

def book(L, x, y_bottom, w, h, cols, rng, band=True):
    base, dk = cols
    y0 = y_bottom - h + 1
    L.rect(x, y0, x + w - 1, y_bottom, base)
    L.vline(x + w - 1, y0, y_bottom, dk)
    L.hline(x, x + w - 1, y0, dk if base == 'bk_cream' else base)
    if w >= 3:
        L.vline(x, y0, y_bottom, base)
    if band and h > 9:
        by = y0 + 2 + rng.randint(0, 2)
        bc = 'bk_gold' if base not in ('bk_must', 'bk_cream') else 'bk_navy'
        L.hline(x, x + w - 2, by, bc)
        if rng.random() < 0.5:
            L.hline(x, x + w - 2, y_bottom - 2, bc)
    # outline top
    L.hline(x, x + w - 1, y0 - 1, None)

def leaning_book(L, x, y_bottom, w, h, cols):
    """Book leaning to the right by ~1px per 3 rows."""
    base, dk = cols
    for j in range(h):
        y = y_bottom - j
        shift = j // 3
        L.hline(x + shift, x + shift + w - 2, y, base)
        L.px(x + shift + w - 1, y, dk)
    return x + (h - 1) // 3 + w

def book_row(L, x0, x1, y_bottom, hmax, rng, gap_chance=0.08):
    x = x0
    while x <= x1 - 2:
        w = rng.choice([2, 3, 3, 3, 4, 4])
        if x + w - 1 > x1:
            break
        h = rng.randint(max(9, hmax - 6), hmax)
        cols = rng.choice(BOOKS)
        book(L, x, y_bottom, w, h, cols, rng)
        x += w
        if rng.random() < gap_chance:
            x += 1
    return x

def draw_bookshelf():
    L = Layer()
    x0, y0, x1, y1 = 6, 30, 61, 151
    rng = random.Random(21)
    # back panel
    L.rect(x0 + 3, y0 + 3, x1 - 3, 143, 'fw_back')
    for y in range(y0 + 3, 144):
        if y % 6 == 0:
            L.hline(x0 + 3, x1 - 3, y, 'fw_vdk')
    # sides
    L.rect(x0, y0, x0 + 2, y1, 'fw')
    L.vline(x0 + 1, y0, y1, 'fw_hi')
    L.rect(x1 - 2, y0, x1, y1, 'fw')
    L.vline(x1 - 1, y0, y1, 'fw_mid')
    L.vline(x1, y0, y1, 'fw_dk')
    # top board w/ overhang
    L.hline(x0 - 1, x1 + 1, y0, 'fw_hi')
    L.hline(x0 - 1, x1 + 1, y0 + 1, 'fw')
    L.hline(x0 - 1, x1 + 1, y0 + 2, 'fw_dk')
    # shelves
    shelves = [54, 78, 102, 126]
    comps = [(y0 + 3, 53), (57, 77), (81, 101), (105, 125), (129, 143)]
    for s in shelves:
        # shadow under shelf on back panel
        L.hline(x0 + 3, x1 - 3, s + 3, 'fw_vdk')
        L.hline(x0 + 3, x1 - 3, s, 'fw_hi')
        L.hline(x0 + 3, x1 - 3, s + 1, 'fw')
        L.hline(x0 + 3, x1 - 3, s + 2, 'fw_dk')
    L.hline(x0 + 3, x1 - 3, y0 + 3, 'fw_vdk')
    # base / kick
    L.hline(x0, x1, 144, 'fw_hi')
    L.rect(x0, 145, x1, 150, 'fw_mid')
    L.hline(x0, x1, 151, 'fw_vdk')
    L.rect(x0 + 4, 146, x1 - 4, 149, 'fw_dk')
    L.hline(x0 + 4, x1 - 4, 146, 'fw_vdk')

    xl, xr = x0 + 3, x1 - 3   # 9..58
    # --- compartment 1: books + framed photo + shell
    yb = comps[0][1]
    x = book_row(L, xl + 1, xl + 27, yb, 17, rng)
    x = leaning_book(L, x, yb, 3, 15, ('bk_red', 'bk_red_d'))
    # framed photo (seaside) at right
    fx, fy = 44, 39
    L.rect(fx, fy, fx + 10, fy + 13, 'fw_vdk')
    L.rect(fx + 1, fy + 1, fx + 9, fy + 12, 'pa')
    L.rect(fx + 2, fy + 2, fx + 8, fy + 6, 'sky2')
    L.rect(fx + 2, fy + 7, fx + 8, fy + 10, 'sea2')
    L.hline(fx + 2, fx + 8, fy + 7, 'sea0')
    L.px(fx + 4, fy + 6, 'hl'); L.px(fx + 5, fy + 6, 'hl'); L.px(fx + 5, fy + 5, 'hl')
    L.hline(fx + 2, fx + 8, fy + 11, 'bk_cream')
    L.px(fx + 6, fy + 9, 'glint'); L.px(fx + 3, fy + 8, 'glint2')
    # --- compartment 2: full row + leaning
    yb = comps[1][1]
    x = book_row(L, xl + 1, xr - 7, yb, 18, rng)
    leaning_book(L, x, yb, 3, 16, ('bk_teal', 'bk_teal_d'))
    # --- compartment 3: books + flat stack + ship in a bottle
    yb = comps[2][1]
    x = book_row(L, xl + 1, xl + 30, yb, 18, rng)
    sx = 42
    stack = [('bk_navy', 'bk_navy_d', 15), ('bk_must', 'bk_must_d', 13), ('bk_green', 'bk_green_d', 14), ('bk_red', 'bk_red_d', 12)]
    yy = yb
    for i, (b, d, w) in enumerate(stack):
        xx = sx + (i % 2)
        L.rect(xx, yy - 2, xx + w - 1, yy, b)
        L.hline(xx, xx + w - 1, yy, d)
        L.px(xx, yy - 1, 'pa_sh'); L.px(xx + w - 1, yy - 1, d)
        yy -= 3
    # bottle with a tiny ship on top of the stack
    by = yy
    L.rect(sx + 1, by - 4, sx + 11, by, 'glint2')
    L.hline(sx + 1, sx + 11, by - 5, 'glint')
    L.rect(sx + 12, by - 3, sx + 14, by - 1, 'glint2')
    L.px(sx + 15, by - 2, 'fw_dk')
    L.hline(sx + 3, sx + 9, by - 1, 'hull_red')
    L.px(sx + 6, by - 4, 'pa'); L.px(sx + 6, by - 3, 'pa'); L.px(sx + 5, by - 2, 'pa'); L.px(sx + 6, by - 2, 'pa'); L.px(sx + 7, by - 2, 'pa')
    L.hline(sx + 1, sx + 11, by, 'sea2')
    # --- compartment 4: full row
    yb = comps[3][1]
    x = book_row(L, xl + 1, xr - 1, yb, 18, rng)
    # --- compartment 5: two woven baskets
    yb = comps[4][1]
    for bx in (xl + 2, xl + 26):
        L.rect(bx, yb - 10, bx + 21, yb, 'bk_must_d')
        for yy in range(yb - 10, yb + 1):
            for xx in range(bx, bx + 22):
                if (xx + yy) % 4 == 0 or (xx - yy) % 4 == 0:
                    L.px(xx, yy, 'bk_must')
        L.hline(bx, bx + 21, yb - 10, 'fw_vdk')
        L.hline(bx, bx + 21, yb - 9, 'bk_must')
        L.rect(bx + 8, yb - 7, bx + 13, yb - 6, 'fw_vdk')
    # outline
    for y in range(y0, y1 + 1):
        L.px(x0 - 1, y, 'out'); L.px(x1 + 1, y, 'out')
    L.px(x0 - 2, y0, 'out'); L.px(x0 - 2, y0 + 1, 'out'); L.px(x0 - 2, y0 + 2, 'out')
    L.px(x1 + 2, y0, 'out'); L.px(x1 + 2, y0 + 1, 'out'); L.px(x1 + 2, y0 + 2, 'out')
    L.hline(x0 - 1, x1 + 1, y0 - 1, 'out')
    return L

def draw_shelf_top():
    """Pothos plant + globe on top of the bookshelf."""
    L = Layer()
    # globe
    gx, gy = 47, 21   # center
    L.hline(gx - 4, gx + 4, 29, 'brass_dk')
    L.hline(gx - 3, gx + 3, 28, 'brass')
    L.vline(gx, 26, 27, 'brass_dk')
    r = 5
    for y in range(gy - r, gy + r + 1):
        for x in range(gx - r, gx + r + 1):
            if (x - gx) ** 2 + (y - gy) ** 2 <= r * r + 1:
                c = 'gl_sea'
                if (x - gx + 2) ** 2 + (y - gy + 2) ** 2 <= 3:
                    c = 'gl_sea_hi'
                L.px(x, y, c)
    land = [(gx - 3, gy - 2), (gx - 2, gy - 2), (gx - 2, gy - 1), (gx - 1, gy - 1), (gx - 1, gy), (gx + 2, gy - 3), (gx + 3, gy - 2),
            (gx + 2, gy - 2), (gx + 1, gy + 1), (gx + 2, gy + 1), (gx + 2, gy + 2), (gx + 1, gy + 2), (gx + 1, gy + 3), (gx - 3, gy + 2)]
    for p in land:
        L.px(*p, 'gl_land')
    L.px(gx + 2, gy + 3, 'gl_land_dk')
    # meridian arc
    for y in range(gy - r - 1, gy + r + 2):
        L.px(gx + r + 1 if abs(y - gy) < 4 else gx + r, y, 'brass')
    L.px(gx, gy - r - 1, 'brass_dk')
    # pot
    px0, py0 = 12, 22
    pot = [
        "ohhhhhhhhhho",
        "oPPPPPPPPPPo",
        ".oPpppppppo.",
        ".oPpppppddo.",
        ".oPppppdddo.",
        "..oppppddo..",
        "..oooooooo..",
    ]
    L.sprite(pot, {'o': 'out', 'h': 'pot_hi', 'P': 'pot_hi', 'p': 'pot', 'd': 'pot_dk'}, px0, py0)
    # leaves on top
    leaves = [(13, 20), (15, 18), (17, 19), (19, 17), (21, 19), (16, 21), (20, 21), (12, 21), (22, 21), (18, 16)]
    for (x, y) in leaves:
        L.px(x, y, 'lf'); L.px(x + 1, y, 'lf_hi'); L.px(x, y + 1, 'lf_dk'); L.px(x + 1, y + 1, 'lf')
    # trailing vines down the left side of the shelf
    vine = [(12, 29), (11, 31), (10, 33), (10, 35), (9, 37), (9, 39), (10, 41), (10, 43), (9, 45), (9, 47), (8, 49), (8, 51), (9, 53),
            (9, 55), (8, 57), (8, 59), (9, 61), (9, 63), (8, 65)]
    for i, (x, y) in enumerate(vine):
        L.px(x, y, 'lf_vdk'); L.px(x, y + 1, 'lf_vdk')
        if i % 2 == 0:
            side = 1 if (i // 2) % 2 == 0 else -2
            L.px(x + side, y, 'lf'); L.px(x + side + 1, y, 'lf_hi'); L.px(x + side, y + 1, 'lf_dk'); L.px(x + side + 1, y + 1, 'lf')
    vine2 = [(21, 29), (22, 31), (22, 33), (23, 35)]
    for i, (x, y) in enumerate(vine2):
        L.px(x, y, 'lf_vdk'); L.px(x, y + 1, 'lf_vdk')
        L.px(x + 1, y + 1, 'lf'); L.px(x + 2, y + 1, 'lf_hi')
    return L

def draw_corkboard():
    L = Layer()
    x0, y0, x1, y1 = 70, 24, 104, 56
    # wall shadow
    L.vline(x1 + 1, y0 + 1, y1 + 1, 'wall_sh')
    L.hline(x0 + 1, x1 + 1, y1 + 1, 'wall_sh')
    L.rect(x0, y0, x1, y1, 'fw_mid')
    L.hline(x0, x1, y0, 'fw_hi'); L.vline(x0, y0, y1, 'fw_hi')
    L.hline(x0, x1, y1, 'fw_dk'); L.vline(x1, y0, y1, 'fw_dk')
    L.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, 'cork')
    rng = random.Random(4)
    for _ in range(70):
        L.px(rng.randint(x0 + 2, x1 - 2), rng.randint(y0 + 2, y1 - 2), rng.choice(['cork_dk', 'cork_dk', 'cork_hi']))
    L.hline(x0 + 2, x1 - 2, y0 + 2, 'cork_dk')
    L.vline(x0 + 2, y0 + 2, y1 - 2, 'cork_dk')
    # CV page
    cx, cy = 74, 29
    L.rect(cx + 1, cy + 1, cx + 12, cy + 17, 'cork_dk')  # shadow
    L.rect(cx, cy, cx + 11, cy + 16, 'pa')
    L.hline(cx + 2, cx + 6, cy + 3, 'ink2')
    L.hline(cx + 2, cx + 9, cy + 5, 'ink')
    for yy in (cy + 8, cy + 10, cy + 12, cy + 14):
        L.hline(cx + 2, cx + 9 - (yy % 3), yy, 'ink')
    L.px(cx + 9, cy + 2, 'sky1'); L.px(cx + 9, cy + 3, 'sky1'); L.px(cx + 8, cy + 2, 'sky1'); L.px(cx + 8, cy + 3, 'sky1')
    L.px(cx + 5, cy - 1, 'pin_r'); L.px(cx + 6, cy - 1, 'pin_r'); L.px(cx + 5, cy, 'pin_r'); L.px(cx + 6, cy, 'pin_hi')
    # map of Tasmania
    mx, my = 89, 28
    L.rect(mx + 1, my + 1, mx + 12, my + 11, 'cork_dk')
    L.rect(mx, my, mx + 11, my + 10, 'pa')
    L.rect(mx + 1, my + 1, mx + 10, my + 9, 'map_sea')
    tas = ["x....xx.", "xxxxxxxx", "xxxxxxxx", ".xxxxxxx", ".xxxxxx.", "..xxxxx.", "...xxx..", "....x..."]
    L.sprite(tas, {'x': 'map_land'}, mx + 2, my + 1)
    L.px(mx + 7, my + 6, 'pin_r')
    L.px(mx + 5, my - 1, 'pin_b'); L.px(mx + 6, my - 1, 'pin_b'); L.px(mx + 5, my, 'pin_b'); L.px(mx + 6, my, 'glint')
    # polaroid
    qx, qy = 89, 42
    L.rect(qx + 1, qy + 1, qx + 9, qy + 11, 'cork_dk')
    L.rect(qx, qy, qx + 8, qy + 10, 'pa')
    L.rect(qx + 1, qy + 1, qx + 7, qy + 4, 'sky1')
    L.rect(qx + 1, qy + 5, qx + 7, qy + 7, 'sea1')
    L.px(qx + 3, qy + 4, 'hl'); L.px(qx + 4, qy + 3, 'hl'); L.px(qx + 4, qy + 4, 'hl'); L.px(qx + 5, qy + 4, 'hl')
    L.px(qx + 4, qy - 1, 'pin_r'); L.px(qx + 4, qy, 'pin_r')
    # sticky notes
    sx, sy = 76, 47
    L.rect(sx + 1, sy + 1, sx + 8, sy + 7, 'cork_dk')
    L.rect(sx, sy, sx + 7, sy + 6, 'st_y')
    L.hline(sx, sx + 7, sy, 'st_y_dk')
    L.hline(sx + 1, sx + 5, sy + 3, 'st_y_dk')
    L.hline(sx + 1, sx + 4, sy + 5, 'st_y_dk')
    L.rect(99, 44, 102, 49, 'st_p')
    L.hline(99, 102, 44, 'st_p_dk')
    # outline
    for x in range(x0, x1 + 1):
        L.px(x, y0 - 1, 'out'); L.px(x, y1 + 1, 'out')
    for y in range(y0, y1 + 1):
        L.px(x0 - 1, y, 'out'); L.px(x1 + 1, y, 'out')
    return L

def draw_wall_frame():
    """Framed satellite image of a Southern Hemisphere tropical cyclone (clockwise spiral, clear eye)."""
    L = Layer()
    x0, y0, x1, y1 = 289, 20, 315, 56
    L.vline(x1 + 1, y0 + 1, y1 + 1, 'wall_sh'); L.hline(x0 + 1, x1 + 1, y1 + 1, 'wall_sh')
    L.rect(x0, y0, x1, y1, 'out')
    L.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, 'fw_dk')
    L.hline(x0 + 1, x1 - 1, y0 + 1, 'fw_mid'); L.vline(x0 + 1, y0 + 1, y1 - 1, 'fw_mid')
    L.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, 'pa')
    ix0, iy0, ix1, iy1 = x0 + 4, y0 + 4, x1 - 4, y1 - 8
    L.rect(ix0 - 1, iy0 - 1, ix1 + 1, iy1 + 1, 'pa_dk')
    cx, cy = (ix0 + ix1 + 1) / 2 + 1.0, (iy0 + iy1 + 1) / 2 + 0.5
    ocean, ocean2 = C('17345f'), C('1c3d6d')
    land, land2 = C('8a8a52'), C('6f7a45')
    cl = [C('ffffff'), C('e6ecf2'), C('c3cfdb'), C('94a7bb')]
    for y in range(iy0, iy1 + 1):
        for x in range(ix0, ix1 + 1):
            dx, dyu = x + 0.5 - cx, -(y + 0.5 - cy)
            r = math.hypot(dx, dyu)
            th = math.atan2(dyu, dx)
            u, v = x - ix0, y - iy0
            c = ocean if (x * 7 + y * 3) % 9 else ocean2
            # a bit of coastline (top-left corner)
            if u + 0.6 * v < 6 + 1.3 * math.sin(v * 1.1):
                c = land if (u + v) % 3 else land2
            # cloud amount: dense core + clockwise-inward spiral bands (Southern Hemisphere)
            core = 1.0 if r < 3.6 else max(0.0, 1.0 - (r - 3.6) / 1.6)
            ph = th - math.log(max(r, 0.5) / 1.2) / 0.38
            band = max(0.0, math.cos(2 * ph)) ** 1.6
            fall = 1.0 if r < 6.5 else max(0.0, 1.0 - (r - 6.5) / 6.0)
            amt = max(core, band * fall * (0.95 if r < 9 else 0.75))
            if r < 1.1:
                amt = 0.0   # the eye
            if amt > 0.78:
                c = cl[0]
            elif amt > 0.55:
                c = cl[1]
            elif amt > 0.34:
                c = cl[2]
            elif amt > 0.2 and (x + y) % 2 == 0:
                c = cl[3]
            L.px(x, y, c)
    # eye
    L.px(int(cx), int(cy), C('0f2547'))
    # caption on the mat
    L.hline(ix0 + 3, ix1 - 3, y1 - 5, 'pa_dk')
    L.hline(ix0 + 6, ix1 - 6, y1 - 4, 'pa_sh')
    return L

def draw_floor_plant():
    L = Layer()
    # pot (cream ceramic)
    pot = [
        "oooooooooooooooooooo",
        "ohhhhhhhhhhhhhhhhhho",
        "oppppppppppppppppsso",
        ".opppppppppppppppso.",
        ".opppppppppppppppso.",
        ".oppppppppppppppsdo.",
        ".oppppppppppppppsdo.",
        "..opppppppppppppsd o",
        "..oppppppppppppssdo.",
        "..oppppppppppppsddo.",
        "..oppppppppppppsddo.",
        "...opppppppppppsdo..",
        "...opppppppppppsdo..",
        "...oppppppppppssdo..",
        "...oooooooooooooo...",
    ]
    pot = [r.replace(' ', 'd') for r in pot]
    px0, py0 = 76, 137
    # stems
    stems = [(86, 136, 80, 112), (87, 136, 92, 104), (88, 136, 98, 118), (85, 136, 73, 122), (87, 136, 86, 100)]
    for (x0, y0, x1, y1) in stems:
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n + 1):
            x = round(x0 + (x1 - x0) * i / n)
            y = round(y0 + (y1 - y0) * i / n)
            L.px(x, y, 'lf_vdk')
    # monstera-ish leaves: (cx, cy, rx, ry, tilt)
    leaves = [(78, 108, 8, 6, -0.5), (93, 100, 8, 6, 0.4), (100, 116, 7, 5, 0.6), (72, 121, 7, 5, -0.7), (86, 96, 6, 5, 0.0),
              (88, 116, 6, 4, 0.2)]
    for (cx, cy, rx, ry, tilt) in leaves:
        ct, st = math.cos(tilt), math.sin(tilt)
        for y in range(cy - ry - 3, cy + ry + 4):
            for x in range(cx - rx - 3, cx + rx + 4):
                u = (x - cx) * ct + (y - cy) * st
                v = -(x - cx) * st + (y - cy) * ct
                d = (u / rx) ** 2 + (v / ry) ** 2
                if d <= 1.0:
                    c = 'lf'
                    if v < -ry * 0.35:
                        c = 'lf_hi'
                    if v > ry * 0.45:
                        c = 'lf_dk'
                    # splits
                    if abs(v) > ry * 0.25 and int(u + 20) % 4 == 0 and d > 0.35:
                        c = None
                    if abs(v) < 0.6:
                        c = 'lf_dk'
                    if c:
                        L.px(x, y, c)
                elif d <= 1.35:
                    if L.get(x, y)[3] == 0:
                        L.px(x, y, 'lf_vdk')
    L.sprite(pot, {'o': 'out', 'h': 'pot2', 'p': 'pot2', 's': 'pot2_sh', 'd': 'pot2_dk'}, px0, py0)
    L.hline(px0 + 1, px0 + 18, py0 + 1, 'pot2')
    # soil
    L.hline(px0 + 2, px0 + 17, py0 + 1, 'fw_vdk')
    # shadow on floor
    L.hline(px0 + 2, px0 + 18, 152, 'floor_dk')
    return L

DESK_FRONT = 110   # y of the front edge of the desk top
DESK_FLOOR = 158   # y where the front legs meet the floor

def draw_desk():
    L = Layer()
    x0, x1 = 110, 314
    yt, yf = DESK_TOP, DESK_FRONT
    SH = (20, 12, 8, 70)
    # wall + floor in shadow underneath (behind the desk)
    L.rect(x0 + 2, yf + 4, x1 - 2, 143, 'wall_sh')
    L.rect(x0 + 2, yf + 4, x1 - 2, yf + 7, 'wall_vsh')
    L.rect(x0 + 2, 144, x1 - 2, 151, 'bb_sh')
    for y in range(152, DESK_FLOOR + 1):
        for x in range(x0 + 1, x1):
            L.px(x, y, SH)
    # back-left leg (stands at the wall line, partly hidden)
    L.rect(x0 + 10, yf + 4, x0 + 12, 151, 'fw_dk')
    L.vline(x0 + 9, yf + 4, 151, 'out'); L.vline(x0 + 13, yf + 4, 151, 'out')
    # top surface, seen slightly from above
    L.hline(x0, x1, yt - 1, 'out')
    L.rect(x0, yt, x1, yf, 'fw_hi')
    L.hline(x0, x1, yt, 'fw')
    rng = random.Random(9)
    for _ in range(26):
        gx, gy = rng.randint(x0 + 2, x1 - 12), rng.randint(yt + 2, yf - 1)
        L.hline(gx, gx + rng.randint(4, 10), gy, 'fw')
    # front edge
    L.rect(x0, yf + 1, x1, yf + 3, 'fw_mid')
    L.hline(x0, x1, yf + 3, 'fw_dk')
    L.hline(x0, x1, yf + 4, 'out')
    L.vline(x0 - 1, yt - 1, yf + 4, 'out'); L.vline(x1 + 1, yt - 1, yf + 4, 'out')
    # front-left leg, down to the floor
    lx = x0 + 2
    L.rect(lx, yf + 5, lx + 4, DESK_FLOOR, 'fw')
    L.vline(lx, yf + 5, DESK_FLOOR, 'out'); L.vline(lx + 4, yf + 5, DESK_FLOOR, 'out')
    L.vline(lx + 1, yf + 5, DESK_FLOOR, 'fw_hi'); L.vline(lx + 3, yf + 5, DESK_FLOOR, 'fw_dk')
    L.hline(lx, lx + 4, DESK_FLOOR, 'out')
    # drawer unit, down to the floor
    dx0, dx1 = 262, 311
    L.rect(dx0, yf + 5, dx1, DESK_FLOOR, 'fw')
    L.vline(dx0, yf + 5, DESK_FLOOR, 'out'); L.vline(dx1, yf + 5, DESK_FLOOR, 'out')
    L.vline(dx0 + 1, yf + 5, DESK_FLOOR, 'fw_hi'); L.vline(dx1 - 1, yf + 5, DESK_FLOOR, 'fw_dk')
    top, bot = yf + 7, DESK_FLOOR - 2
    hgt = (bot - top - 4) // 3
    for d in range(3):
        a = top + d * (hgt + 2)
        b = a + hgt
        L.rect(dx0 + 3, a, dx1 - 3, b, 'fw_mid')
        L.hline(dx0 + 3, dx1 - 3, a, 'fw_hi'); L.hline(dx0 + 3, dx1 - 3, b, 'fw_dk')
        L.vline(dx0 + 3, a, b, 'fw_hi')
        hy = (a + b) // 2
        L.hline((dx0 + dx1) // 2 - 3, (dx0 + dx1) // 2 + 3, hy, 'out')
        L.hline((dx0 + dx1) // 2 - 2, (dx0 + dx1) // 2 + 2, hy - 1, 'brass')
    L.hline(dx0, dx1, DESK_FLOOR, 'out')
    # contact shadows on the floor
    for x in range(lx - 1, lx + 7):
        L.px(x, DESK_FLOOR + 1, (20, 12, 8, 90))
    for x in range(dx0 - 1, dx1 + 3):
        L.px(x, DESK_FLOOR + 1, (20, 12, 8, 90))
    return L

def draw_monitor():
    L = Layer()
    x0, y0, x1, y1 = SCREEN[0] - 3, SCREEN[1] - 3, SCREEN[2] + 3, SCREEN[3] + 4
    L.rect(x0, y0, x1, y1, 'mon')
    L.hline(x0 + 1, x1 - 1, y0 + 1, 'mon_hi')
    L.vline(x0 + 1, y0 + 1, y1 - 1, 'mon_hi')
    L.hline(x0 + 1, x1 - 1, y1 - 1, 'mon_dk')
    L.px(x1 - 4, y1 - 2, 'led')
    for x in range(x0, x1 + 1):
        L.px(x, y0 - 1, 'out'); L.px(x, y1 + 1, 'out')
    for y in range(y0, y1 + 1):
        L.px(x0 - 1, y, 'out'); L.px(x1 + 1, y, 'out')
    # screen hole (filled by animated layer)
    for y in range(SCREEN[1], SCREEN[3] + 1):
        for x in range(SCREEN[0], SCREEN[2] + 1):
            L.clear(x, y)
    # neck + base
    cx = (x0 + x1) // 2
    L.rect(cx - 4, y1 + 2, cx + 4, DESK_TOP - 1, 'mon')
    L.vline(cx - 5, y1 + 2, DESK_TOP - 1, 'out'); L.vline(cx + 5, y1 + 2, DESK_TOP - 1, 'out')
    L.vline(cx - 3, y1 + 2, DESK_TOP - 1, 'mon_hi')
    L.rect(cx - 12, DESK_TOP, cx + 12, DESK_TOP + 1, 'mon')
    L.hline(cx - 12, cx + 12, DESK_TOP - 1, 'out')
    L.hline(cx - 11, cx - 5, DESK_TOP, 'mon_hi')
    L.hline(cx - 13, cx + 13, DESK_TOP + 2, 'out')
    L.px(cx - 13, DESK_TOP, 'out'); L.px(cx - 13, DESK_TOP + 1, 'out'); L.px(cx + 13, DESK_TOP, 'out'); L.px(cx + 13, DESK_TOP + 1, 'out')
    return L

OCEAN_CM = ['16365f', '1c4f84', '2468a3', '3486bb', '56a6cc', '8fcbd9', 'd4ecdf']

def screen_frame(t):
    """Monitor content: wave-model map + scrolling time series (loops every 12 frames)."""
    L = Layer(SW, SH)
    bg = C('131b2b')
    L.rect(0, 0, SW - 1, SH - 1, bg)
    # title bar
    L.rect(0, 0, SW - 1, 2, C('c9ccd6'))
    L.px(1, 1, C('e0645a')); L.px(3, 1, C('e8c15a')); L.px(5, 1, C('6fc96f'))
    L.hline(14, 30, 1, C('9ea2b0'))
    cm = [C(c) for c in OCEAN_CM]
    # map panel
    mx0, my0, mx1, my1 = 2, 5, 33, 19
    for y in range(my0, my1 + 1):
        for x in range(mx0, mx1 + 1):
            u, v = x - mx0, y - my0
            coast = 22 + 2.2 * math.sin(v * 0.7) - v * 0.35
            if u > coast:
                L.px(x, y, C('5b7356') if (u * 3 + v) % 7 else C('4f6649'))
                continue
            if u > coast - 1:
                L.px(x, y, cm[-1])
                continue
            # swell crests travelling towards the coast
            ph = 2 * math.pi * t / 12
            val = 0.55 + 0.22 * math.sin(0.7 * u - 0.25 * v - ph) + 0.18 * (u / 30.0) - 0.1 * (v / 14.0)
            k = max(0, min(len(cm) - 2, int(val * (len(cm) - 1))))
            L.px(x, y, cm[k])
    # panel border
    L.hline(mx0 - 1, mx1 + 1, my0 - 1, C('3a4256')); L.hline(mx0 - 1, mx1 + 1, my1 + 1, C('3a4256'))
    L.vline(mx0 - 1, my0 - 1, my1 + 1, C('3a4256')); L.vline(mx1 + 1, my0 - 1, my1 + 1, C('3a4256'))
    # colorbar
    for i, y in enumerate(range(my0, my1 + 1)):
        k = len(cm) - 1 - int(i * len(cm) / (my1 - my0 + 1))
        L.hline(36, 38, y, cm[k])
    for y in range(my0, my1 + 1, 4):
        L.px(40, y, C('8b90a0'))
    # time-series panel (scrolling)
    tx0, ty0, tx1, ty1 = 2, 22, 41, 28
    L.hline(tx0, tx1, ty1, C('3a4256'))
    for x in range(tx0, tx1 + 1):
        u = x - tx0 + t * 2
        yv = ty0 + 3 - 2.2 * math.sin(2 * math.pi * u / 24) - 0.8 * math.sin(2 * math.pi * u / 8)
        L.px(x, int(round(yv)), C('f2c14e'))
    L.vline(tx1 - 6, ty0, ty1 - 1, C('3a4256'))
    return L

def draw_keyboard():
    L = Layer()
    x0, x1, y = 150, 176, DESK_FRONT - 1
    L.hline(x0 + 1, x1 - 1, y - 3, 'out')
    L.hline(x0, x1, y - 2, 'kb')
    for x in range(x0 + 1, x1, 2):
        L.px(x, y - 2, 'kb_key')
    L.hline(x0, x1, y - 1, 'kb')
    for x in range(x0 + 1, x1, 2):
        L.px(x, y - 1, 'kb_key_sh')
    L.hline(x0, x1, y, 'kb_key_sh')
    L.hline(x0, x1, y + 1, 'out')
    for yy in (y - 2, y - 1, y):
        L.px(x0 - 1, yy, 'out'); L.px(x1 + 1, yy, 'out')
    m = [".oo.", "okko", "okks", "osso"]
    L.sprite(m, {'o': 'out', 'k': 'kb_key', 's': 'kb_key_sh'}, 180, y - 2)
    return L

THERMOS = [
    "...oooo....",
    "..occCCo...",
    "..occcCo...",
    ".oHHHHHHo..",
    ".occcccCo..",
    ".oCCCCCCo..",
    ".oGgggggdooo",
    ".oGgggggdo.o",
    ".oGgggggdo.o",
    ".oGgllgddo.o",
    ".oGgllgddo.o",
    ".oGgggggdo.o",
    ".oGgggggdo.o",
    ".oGgggggdooo",
    ".oGgggggdo..",
    ".oGgggggdo..",
    ".oGgggggdo..",
    ".oGgggggdo..",
    ".occcccCCo..",
    ".oGgggggdo..",
    ".oGgggggdo..",
    ".oCCCCCCCo..",
    "..ooooooo...",
]
MATE = [
    ".......b.",
    "......bB.",
    "......b..",
    ".....bB..",
    ".ooo.b.o.",
    "ovvvvbvvo",
    "oVyyybyVo",
    ".oVYYYVo.",
    "oGggggggo",
    "oGgggggdo",
    "oGgggggdo",
    "ogggggddo",
    ".oggggdo.",
    "..odddo..",
    "...ooo...",
]
TH_POS = (232, 82)
MATE_POS = (240, 95)

def draw_mate():
    L = Layer()
    L.sprite(THERMOS, {'o': 'out', 'c': 'th_cap', 'C': 'th_cap_dk', 'H': 'th_cap_hi', 'G': 'th_hi', 'g': 'th', 'd': 'th_dk',
                       'l': 'th_cap_hi'}, *TH_POS)
    L.sprite(MATE, {'o': 'out', 'b': 'bomb', 'B': 'bomb_dk', 'v': 'vir', 'V': 'vir_dk', 'y': 'yerba', 'Y': 'yerba_dk',
                    'G': 'gourd_hi', 'g': 'gourd', 'd': 'gourd_dk'}, *MATE_POS)
    # shadows on desk
    L.hline(TH_POS[0] + 2, TH_POS[0] + 10, DESK_TOP + 1, 'fw_mid')
    L.hline(MATE_POS[0] + 1, MATE_POS[0] + 8, MATE_POS[1] + 15, 'fw_mid')
    return L

def steam_frame(t):
    L = Layer()
    sx, sy = MATE_POS[0] + 4, MATE_POS[1] + 4
    for k in range(4):
        age = (t - k * 6) % 24
        if age >= 18:
            continue
        y = sy - 2 - age
        x = sx + int(round(1.6 * math.sin(age * 0.45 + k * 1.7)))
        col = 'steam' if age < 10 else 'steam2'
        L.px(x, y, col)
        if age < 13:
            L.px(x, y - 1, col)
        if 4 < age < 12:
            L.px(x + (1 if k % 2 else -1), y, 'steam2')
    return L

def draw_papers():
    L = Layer()
    x0, yb = 266, DESK_TOP + 1
    rng = random.Random(8)
    # binder at the bottom
    L.rect(x0, yb - 4, x0 + 30, yb, 'bk_red')
    L.hline(x0, x0 + 30, yb - 4, 'bk_red_d')
    L.hline(x0, x0 + 30, yb, 'bk_red_d')
    L.rect(x0 + 2, yb - 3, x0 + 6, yb - 1, 'pa')
    for x in (x0 - 1, x0 + 31):
        L.vline(x, yb - 4, yb, 'out')
    y = yb - 5
    # stack of sheets with occasional journals
    layers = 18
    for i in range(layers):
        off = rng.choice([0, 0, 1, -1, 1, 2]) if i % 4 else 0
        kind = rng.random()
        if i in (6, 13):
            col, dk = ('bk_teal', 'bk_teal_d') if i == 6 else ('bk_must', 'bk_must_d')
            L.rect(x0 + 1 + off, y - 1, x0 + 29 + off, y, col)
            L.hline(x0 + 1 + off, x0 + 29 + off, y, dk)
            L.px(x0 + off, y - 1, 'out'); L.px(x0 + off, y, 'out'); L.px(x0 + 30 + off, y - 1, 'out'); L.px(x0 + 30 + off, y, 'out')
            y -= 2
            continue
        L.hline(x0 + 1 + off, x0 + 28 + off, y, 'pa' if i % 2 else 'pa_sh')
        L.px(x0 + off, y, 'out'); L.px(x0 + 29 + off, y, 'out')
        y -= 1
    # top sheet (seen slightly from above) with text + clip
    top = y
    L.hline(x0 + 1, x0 + 28, top, 'out')
    L.hline(x0 + 2, x0 + 27, top + 1, 'pa')
    L.rect(x0 + 18, top - 2, x0 + 19, top + 1, 'bomb')
    L.px(x0 + 18, top - 2, 'bomb_dk')
    # a sheet sticking out
    L.hline(x0 - 4, x0 + 3, yb - 11, 'pa')
    L.hline(x0 - 4, x0 + 3, yb - 10, 'pa_sh')
    L.px(x0 - 5, yb - 11, 'out'); L.px(x0 - 5, yb - 10, 'out')
    # pen on top
    L.hline(x0 + 4, x0 + 14, top - 1, 'bk_navy')
    L.px(x0 + 15, top - 1, 'bk_gold')
    L.px(x0 + 3, top - 1, 'out')
    return L, top

def draw_rug():
    L = Layer()
    x0, x1, y0, y1 = 100, 246, 161, 175
    L.rect(x0, y0, x1, y1, 'rug')
    L.hline(x0, x1, y0, 'rug_dk'); L.hline(x0, x1, y1, 'rug_dk')
    L.rect(x0, y0 + 2, x1, y0 + 3, 'rug_cr')
    L.rect(x0, y1 - 3, x1, y1 - 2, 'rug_cr')
    for x in range(x0, x1 + 1):
        k = x % 8
        yy = y0 + 6 + (k if k < 4 else 8 - k)
        L.px(x, yy, 'rug_cr')
        L.px(x, yy - 1, 'rug_bk' if k % 4 == 0 else 'rug')
        if k in (0, 4):
            L.px(x, y0 + 2, 'rug_bk')
            L.px(x, y1 - 2, 'rug_bk')
    for y in range(y0, y1 + 1, 2):
        L.hline(x0 - 3, x0 - 1, y, 'rug_cr')
        L.hline(x1 + 1, x1 + 3, y, 'rug_cr')
    return L

CHAIR_DY = 16

def draw_chair():
    L = Layer()
    d = CHAIR_DY
    back = [
        "..oooooo..",
        ".oHHHHHHo.",
        "oHhhhhhhho",
    ] + ["oHhhhhhhdo"] * 15 + [
        ".oHhhhhhdo",
        ".oHhhhhhdo",
        ".oHhhhhddo",
        "..ohhhhddo",
        "...ooooooo",
    ]
    L.sprite(back, {'o': 'out', 'H': 'ch_hi', 'h': 'ch', 'd': 'ch_dk'}, 116, 78 + d)
    L.rect(123, 100 + d, 125, 116 + d, 'metal_dk')
    L.vline(122, 100 + d, 116 + d, 'out')
    seat = [
        ".ooooooooooooooooooooooooooo.",
        "oHHHHHHHHHHHHHHHHHHHHHHHHHHHo",
        "ohhhhhhhhhhhhhhhhhhhhhhhhhhho",
        "odddddddddddddddddddddddddddo",
        ".ooooooooooooooooooooooooooo.",
    ]
    L.sprite(seat, {'o': 'out', 'H': 'ch_hi', 'h': 'ch', 'd': 'ch_dk'}, 122, 113 + d)
    L.rect(134, 118 + d, 137, 138 + d, 'metal')
    L.vline(133, 118 + d, 138 + d, 'out'); L.vline(138, 118 + d, 138 + d, 'out')
    L.vline(137, 118 + d, 138 + d, 'metal_dk')
    L.hline(121, 151, 139 + d, 'out')
    L.hline(121, 151, 140 + d, 'ch_dk')
    L.hline(121, 151, 141 + d, 'out')
    for wx in (121, 135, 149):
        L.rect(wx, 142 + d, wx + 3, 146 + d, 'ch_dk')
        L.hline(wx, wx + 3, 147 + d, 'out')
        L.vline(wx - 1, 142 + d, 146 + d, 'out'); L.vline(wx + 4, 142 + d, 146 + d, 'out')
        L.hline(wx + 1, wx + 2, 143 + d, 'metal_dk')
    for x in range(118, 156):
        L.px(x, 148 + d, (20, 12, 8, 80))
    return L

def draw_bin():
    L = Layer()
    x0, y0, x1, y1 = 240, 139, 254, 156
    for y in range(y0, y1 + 1):
        inset = (y - y0) // 6
        for x in range(x0 + inset, x1 - inset + 1):
            c = 'metal_dk' if (x + y) % 3 == 0 or y in (y0, y1) else None
            if x in (x0 + inset, x1 - inset):
                c = 'metal'
            if c:
                L.px(x, y, c)
    L.hline(x0 - 1, x1 + 1, y0, 'metal')
    L.hline(x0 - 1, x1 + 1, y0 - 1, 'out')
    for (cx, cy) in [(244, 136), (250, 137), (247, 134)]:
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 4:
                    L.px(cx + dx, cy + dy, 'pa' if (dx + dy) % 2 else 'pa_sh')
        L.px(cx + 1, cy + 1, 'pa_dk'); L.px(cx - 1, cy, 'pa_dk')
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            L.px(232 + dx, 155 + dy, 'pa' if (dx + dy) % 2 else 'pa_sh')
    L.px(233, 156, 'pa_dk')
    return L


