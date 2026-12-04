from art import *

HEAD_POS = (128, 74)

# 3/4 view, facing right (17 x 21)
HEAD = [
    # friendly 3/4 view facing right (16 x 20), built from the front-view face
    # 0         1
    # 0123456789012345
    ".....OO..OOO....",  # 0
    "...OOhhOOhhhOO..",  # 1
    "..OhHHHHiHHHiHO.",  # 2
    ".OhHHHiHHHHiHHHO",  # 3
    ".OhHHHHiHHHHHiHO",  # 4
    ".OhHHHHHiHHHHHHO",  # 5
    ".OhhHHHHHHiHHlSO",  # 6
    ".OhhHHHlSSlSSSSO",  # 7
    ".OhhHHSBBBSSBBBO",  # 8
    ".OhhHsSSSSSSSSSO",  # 9
    ".OhOrSSSeSSSSeSO",  # 10
    ".OhOrRSSeSSSSeSO",  # 11
    ".OhOrSSlSSSSsSSO",  # 12
    "..OOsSSSSSSssSSO",  # 13
    "...OsSSSSbbbbSSO",  # 14
    "...OsSSSmttttmSO",  # 15
    "....OsSSbssssbO.",  # 16
    ".....ObbSSSSbbO.",  # 17
    "......ObbbbbbO..",  # 18
    ".......OOOOOO...",  # 19
]

# front view for the hover "hello" (16 x 21)
FRONT = [
    "......OO..OOO...",  # 0
    "....OOhhOOhhhOO.",  # 1
    "...OhHHHHiHHHiHO",  # 2
    "..OhHHHiHHHHiHHO",  # 3
    "..OhHHHHiHHHHHhO",  # 4
    "..OhHHHHHiHHHHhO",  # 5
    "..OhHlHHHHHiHlhO",  # 6
    "..OhSlSSlSSSlShO",  # 7
    "..OhBBBSSSBBBShO",  # 8
    "..OsSSSSSSSSSSsO",  # 9
    ".OrSSeSSSSSeSSrO",  # 10
    ".ORSSeSSSSSeSSRO",  # 11
    ".ORSlSSSsSSSlSRO",  # 12
    ".OrsSSSsdsSSSsrO",  # 13
    "..OsSSbbbbbSSsO.",  # 14
    "...OsmtttttmsO..",  # 15
    "...ObsssssssbO..",  # 16
    "....ObbSSSbbO...",  # 17
    ".....ObbbbbO....",  # 18
    "......OOOOO.....",  # 19
    "................",  # 20
]
assert all(len(r) == 16 for r in HEAD), [len(r) for r in HEAD]
assert all(len(r) == 16 for r in FRONT), [len(r) for r in FRONT]
FRONT_POS = (128, 74)

def head_rows(blink=False):
    rows = [list(r) for r in HEAD]
    if blink:
        for r, rep in ((10, 'S'), (11, 'd')):
            for c, ch in enumerate(rows[r]):
                if ch == 'e':
                    rows[r][c] = rep
    return [''.join(r) for r in rows]

HEAD_PAL = {'O': 'out', 'h': 'hair_dk', 'H': 'hair', 'i': 'hair_hi', 'l': 'skin_hi', 'S': 'skin', 's': 'skin_sh',
            'r': 'skin_sh', 'R': 'skin_dk', 'd': 'skin_dk', 'B': 'brow', 'w': 'eyew', 'e': 'eye', 'k': 'blush',
            'b': 'stub', 'm': 'mouth', 't': 'teeth'}

def fill_poly(L, pts, c):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    n = len(pts)
    for y in range(min(ys), max(ys) + 1):
        for x in range(min(xs), max(xs) + 1):
            px_, py_ = x + 0.5, y + 0.5
            inside = False
            for i in range(n):
                x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
                if (y1 > py_) != (y2 > py_):
                    xi = x1 + (py_ - y1) * (x2 - x1) / (y2 - y1)
                    if px_ < xi:
                        inside = not inside
            if inside:
                L.px(x, y, c)

def outline(L, col='out'):
    pts = []
    for y in range(L.h):
        for x in range(L.w):
            if L.get(x, y)[3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < L.w and 0 <= yy < L.h and L.get(xx, yy)[3]:
                        pts.append((x, y)); break
    for p in pts:
        L.px(*p, col)

def legs_torso(L):
    # far leg
    fill_poly(L, [(150, 120), (162, 120), (165, 124), (164, 128), (150, 128)], 'jean_dk')
    fill_poly(L, [(157, 125), (164, 125), (165, 160), (159, 160)], 'jean_dk')
    fill_poly(L, [(158, 159), (165, 159), (170, 161), (171, 165), (158, 165)], 'shoe_sh')
    L.hline(158, 171, 165, 'sole')
    # near thigh
    fill_poly(L, [(129, 122), (159, 122), (163, 125), (163, 130), (129, 130)], 'jean')
    L.hline(138, 160, 122, 'jean_hi')
    L.hline(130, 162, 130, 'jean_dk')
    # near lower leg
    fill_poly(L, [(153, 128), (162, 128), (161, 162), (154, 162)], 'jean')
    L.vline(160, 129, 161, 'jean_hi')
    L.vline(154, 131, 161, 'jean_dk')
    L.hline(154, 161, 157, 'jean_dk')
    L.hline(154, 161, 158, 'jean_hi')
    fill_poly(L, [(152, 161), (161, 161), (166, 163), (167, 167), (152, 167)], 'shoe')
    L.hline(152, 167, 167, 'sole')
    L.hline(153, 160, 162, 'shoe_sh')
    L.px(162, 163, 'shoe_sh'); L.px(163, 164, 'shoe_sh')

def torso(L):
    fill_poly(L, [(131, 96), (141, 96), (145, 99), (146, 104), (146, 127), (129, 127), (128, 104), (129, 99)], 'jum')
    for y in range(99, 127):
        L.px(129, y, 'jum_dk')
        if y > 101:
            L.px(145, y, 'jum_hi')
    for x in range(130, 145):
        if x % 2 == 0:
            L.px(x, 125, 'jum_dk')
        L.px(x, 126, 'jum_dk')
    # neck + collar
    L.rect(133, 92, 138, 96, 'skin_sh')
    L.hline(134, 138, 95, 'skin_dk')
    L.hline(132, 140, 96, 'tee')
    L.hline(131, 141, 97, 'tee_dk')

def near_arm(L):
    arm = Layer()
    fill_poly(arm, [(128, 99), (133, 98), (136, 114), (131, 116)], 'jum')
    fill_poly(arm, [(131, 111), (152, 104), (152, 109), (134, 117)], 'jum')
    for y in range(100, 114):
        arm.px(129 + (y - 100) * 2 // 14, y, 'jum_dk')
    for x in range(135, 151):
        y = round(111 - (x - 132) * 6.5 / 20)
        arm.px(x, y, 'jum_hi')
    for x in range(134, 151):
        y = round(116 - (x - 134) * 7 / 18)
        arm.px(x, y, 'jum_dk')
    outline(arm, 'jum_dk')
    L.paste(arm)

def body(typing=0):
    L = Layer()
    legs_torso(L)
    # far arm (behind torso)
    fill_poly(L, [(141, 99), (146, 99), (150, 111), (146, 113)], 'jum')
    fill_poly(L, [(146, 109), (150, 108), (164, 104), (164, 108)], 'jum')
    for x in range(151, 163):
        L.px(x, round(108 - (x - 150) * 4 / 14), 'jum_hi')
    torso(L)
    near_arm(L)
    ny = 0 if typing == 0 else -1
    fy = -1 if typing == 0 else 0
    L.sprite([".SSSs.", "SSSSSs", "sSsSs."], {'S': 'skin', 's': 'skin_sh'}, 151, 105 + ny)
    L.sprite([".SSs.", "SSSSs", "sSsS."], {'S': 'skin', 's': 'skin_sh'}, 163, 104 + fy)
    outline(L, 'out')
    return L

def body_wave(phase=0):
    L = Layer()
    legs_torso(L)
    torso(L)
    arm = Layer()
    fill_poly(arm, [(141, 99), (146, 98), (152, 90), (148, 87)], 'jum')
    sx = 1 if phase else 0
    fill_poly(arm, [(147, 89), (153, 90), (155 + sx, 79), (150 + sx, 78)], 'jum')
    arm.hline(149 + sx, 154 + sx, 80, 'jum_dk')
    hand = ["..S.S.", ".SSSSS", "SSSSSs", ".SSSs.", ".sSs.."] if not phase else \
           [".S.S..", ".SSSSS", "SSSSSs", ".SSSs.", "..sS.."]
    arm.sprite(hand, {'S': 'skin', 's': 'skin_sh'}, 150 + sx, 73)
    outline(arm, 'out')
    L.paste(arm)
    near_arm(L)
    L.sprite([".SSSs.", "SSSSSs", "sSsSs."], {'S': 'skin', 's': 'skin_sh'}, 151, 105)
    outline(L, 'out')
    return L

def draw_character(t=0):
    typing = (t // 2) % 2 if (t % 16) < 12 else 0
    blink = (t % 48) == 30
    L = body(typing)
    L.sprite(head_rows(blink), HEAD_PAL, *HEAD_POS)
    return L

def draw_character_wave(t=0):
    L = body_wave((t // 3) % 2)
    L.sprite(FRONT, HEAD_PAL, *FRONT_POS)
    return L
