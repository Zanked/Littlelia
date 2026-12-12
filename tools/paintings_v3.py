# Minecraft-style (blocky) versions: cube heads, pixel sprites on the texture grid, square sun, block clouds and trees.
# Loaded after paintings_v2.py; these replace the functions of the same name.
import math, random
from pkit import *
from paintings_v2 import paper, tape

CRISP = 0.12   # little blur so the pixel cells stay sharp

def crisp(fn):
    fn.blur = CRISP
    return fn

def pellipse(p, cx, cy, rx, ry, colour, cell=1):
    nx, ny = int(rx) + 1, int(ry) + 1
    for j in range(-ny, ny + 1):
        for i in range(-nx, nx + 1):
            d = math.hypot((i + 0.5) / rx, (j + 0.5) / ry)
            if d > 1: continue
            col = colour(i, j, d)
            if col is None: continue
            p.c.rectangle(p.k(cx + i * cell), p.k(cy + j * cell), p.k(cell), p.k(cell)); p.src(rgb(col) if isinstance(col, str) else col); p.c.fill()

def citrus_px(p, cx, cy, R, rind, pith, flesh, seg):
    def col(i, j, d):
        if d > R - 1: return rind
        if d > R - 2: return pith
        a = (math.atan2(j + 0.5, i + 0.5) + PI) / (2 * PI) * 8
        if abs(a - round(a)) < 0.12 or d < 0.8: return pith
        return flesh if (i + j) % 3 else seg
    pdisc(p, cx, cy, R, col)

def lemon_px(p, cx, cy, rx, ry, base='f5c82a', light='fff09a', dark='c8901a'):
    def col(i, j, d):
        if d > 0.86: return dark if (i + j) > 0 else base
        if i < -rx * 0.3 and j < -ry * 0.2 and d > 0.4: return light
        return base
    pellipse(p, cx, cy, rx, ry, col)
    pblock(p, cx - rx - 1, cy - 1, 1, 2, dark); pblock(p, cx + rx, cy - 1, 1, 2, dark)   # pointed ends
    pix(p, cx - 3, cy - ry - 3, ['..gG', '.gGG', 'gGG.'], {'g': '2f7a34', 'G': '55a040'})

CAT_PAL = {'O': 'e8963a', 's': 'b8661e', 'G': '6ab86a', 'E': '141414', 'W': 'fbf6ea', 'P': 'f29ab0', 'o': 'c8782a', 'K': '26262c',
           'k': '3a3a42', 'Y': 'f4d24a'}

def cat_head(p, tx, ty, F, D, black=False):
    if black:
        front = ['KKKKKKKK', 'KKKKKKKK', 'KYEKKYEK', 'KKKKKKKK', 'KKWPPWKK', 'KKWWWWKK', 'KKKKKKKK', 'kKKKKKKk']
        side = ['kkkkkk'] * 8; top = ['kKkKkK'] * 6
        ear = 'K'
    else:
        front = ['OOsOOsOO', 'OOOOOOOO', 'OGEOOGEO', 'OOOOOOOO', 'OOWPPWOO', 'OOWWWWOO', 'OOOOOOOO', 'oOOOOOOo']
        side = ['OsOOsO', 'OOOOOO', 'OsOOsO', 'OOOOOO', 'OOOOOO', 'OsOOsO', 'OOOOOO', 'OOOOOO']; top = ['OOsOOs', 'OOOOOO', 'sOOsOO', 'OOOOOO', 'OOsOOs', 'OOOOOO']
        ear = 'O'
    c_ = F // 8
    cube_head(p, tx, ty, F, D, front, side, top, CAT_PAL)
    for ex in (0, 6):     # ears: little blocks standing on the front top edge
        pix(p, tx + ex * c_, ty - 2 * c_, [ear * 2, ear + 'P'] if ex == 0 else [ear * 2, 'P' + ear], CAT_PAL, c_)
    for j in range(2):    # whiskers
        pblock(p, tx - 4, ty + F * 5 // 8 + j * 2, 4, 1, 'fbf6ea'); pblock(p, tx + F, ty + F * 5 // 8 + j * 2, 4, 1, 'fbf6ea', 0.8)

# ---------------------------------------------------------------- portraits & posters
@crisp
def cat_portrait(p, r):
    W_, H_ = tw(p), th(p)
    p.fill(p.rad(0.4, 0.35, 0.8, [(0, rgb('5a3a4a')), (1, rgb('1e1218'))]))
    pblock(p, 8, 46, 48, 18, '8a1e2e'); pblock(p, 8, 46, 48, 2, 'b8384a')
    for i in range(12): pblock(p, 10 + i * 4, 42 + (i % 2), 4, 5, 'fbf6ea', 0.9 + 0.1 * (i % 2))     # ruff
    pblock(p, 30, 48, 4, 4, 'e8c24a'); pblock(p, 31, 49, 2, 2, 'c83a3a')
    pix(p, 21, 8, ['Y.Y.Y.Y.Y', 'YYYYYYYYY', 'YRYYBYYRY', 'YYYYYYYYY', 'YYYYYYYYY'], {'Y': 'f2c84a', 'R': 'c83a5a', 'B': '3a6ad8'}, 2)   # crown, behind the ears
    cat_head(p, 18, 20, 24, 10)

@crisp
def missing_cat(p, r):
    paper(p, r, 'fbf6ea', stains=False)
    pblock(p, 0, 0, 64, 19, 'd8343e'); pblock(p, 0, 17, 64, 2, 'a82830')
    title(p, 'MISSING', 'Archivo Black', 11, 0.5, 0.155, 'ffffff', maxw=0.86)
    pblock(p, 13, 25, 40, 42, 'c8c0b0'); pblock(p, 12, 24, 40, 42, 'ffffff')
    pblock(p, 15, 27, 34, 28, 'a8d0e8'); pblock(p, 15, 47, 34, 8, 'c8b890')
    cat_head(p, 20, 32, 16, 8, black=True)
    pblock(p, 16, 22, 12, 4, 'f4ecd0', 0.95); pblock(p, 40, 22, 12, 4, 'f4ecd0', 0.95)
    title(p, 'MOCHI', 'Archivo Black', 10, 0.5, 0.79, '26262c', maxw=0.7)
    for i in range(7):
        x = 4 + i * 8
        pblock(p, x, 82, 7, 14, 'fffaf0'); pblock(p, x, 82, 1, 14, 'b8b0a0'); pblock(p, x + 3, 85, 2, 8, '3a3a40', 0.9)
    for (x, y) in [(6, 60), (56, 50)]:
        pblock(p, x, y, 3, 3, 'd8343e'); pblock(p, x - 2, y - 3, 2, 2, 'd8343e'); pblock(p, x + 1, y - 4, 2, 2, 'd8343e'); pblock(p, x + 4, y - 3, 2, 2, 'd8343e')

@crisp
def wanted(p, r):
    paper(p, r, 'efdcb2'); ink = '3a2414'
    title(p, 'WANTED', 'Bitter', 15, 0.5, 0.16, ink, weight=B, maxw=0.86, shadow=(0.4, 0.4, 'a8865a', 0.6))
    pblock(p, 6, 20, 52, 1, ink); pblock(p, 6, 22, 52, 1, ink)
    pblock(p, 10, 25, 44, 40, 'e2c898'); pblock(p, 10, 25, 44, 1, ink); pblock(p, 10, 64, 44, 1, ink); pblock(p, 10, 25, 1, 40, ink); pblock(p, 53, 25, 1, 40, ink)
    pal = {'S': 'd8a878', 's': 'b8885a', 'B': '3a2414', 'E': '1a1008', 'W': 'f4e8d0', 'R': 'a82a22', 'r': 'f0d0a0', 'H': '4a2e1a'}
    front = ['HHHHHHHH', 'SSSSSSSS', 'SBBSSBBS', 'SWESSWES', 'SSSSSSSS', 'RRRRRRRR', 'RrRRrRRr', 'RRRRRRRR']
    cube_head(p, 20, 36, 20, 8, front, ['ssssss', 'ssssss', 'ssssss', 'ssssss', 'ssssss', 'RRRRRR', 'RRRRRR', 'RRRRRR'], None, pal)
    pblock(p, 15, 33, 32, 3, '3a2414'); pblock(p, 21, 25, 22, 8, '5a3a22'); pblock(p, 21, 30, 22, 2, 'a8865a')   # hat
    pblock(p, 16, 56, 34, 8, '6a4a2e')   # shoulders
    ribbon(p, 0.5, 0.75, 0.62, 0.075, '7a2a1a', '4a1a10', 'REWARD', font='Bitter', size=5.2)
    title(p, '$500', 'Bitter', 13, 0.5, 0.94, '8a2a1a', weight=B, maxw=0.7, shadow=(0.4, 0.4, 'a8865a', 0.6))
    pblock(p, 48, 28, 2, 2, '2a1a10')

# ---------------------------------------------------------------- fruit & food
@crisp
def lemons_pop(p, r, variant=0):
    p.fill(rgb('a8e4dc' if variant == 0 else 'bfe2f2'))
    for i in range(0, 64, 8):
        for j in range(0, 64, 8):
            if (i + j) % 16 == 0: pblock(p, i + 3, j + 3, 2, 2, 'ffffff', 1.0)
    if variant == 0:
        lemon_px(p, 18, 20, 11, 8); lemon_px(p, 46, 16, 9, 7); lemon_px(p, 40, 40, 8, 6)
        citrus_px(p, 14, 50, 9, 'f5c82a', 'fffbe8', 'fff09a', 'f6dc6a'); citrus_px(p, 56, 54, 8, 'f5c82a', 'fffbe8', 'fff09a', 'f6dc6a')
    else:
        lemon_px(p, 26, 24, 16, 13, 'f3d23a', 'fff3a0', 'c8901a')
        citrus_px(p, 50, 46, 11, 'f08a5a', 'fff0e0', 'f6a888', 'e87a6a'); citrus_px(p, 16, 56, 8, 'f08a5a', 'fff0e0', 'f6a888', 'e87a6a')

@crisp
def ice_cream_ad(p, r):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('ffd6e2')), (1, rgb('c4ecf4'))]))
    for i in range(0, 64, 8):
        for j in range(0, 96, 8):
            if (i // 8 + j // 8) % 2 == 0: pblock(p, i, j, 8, 8, 'ffffff', 1.0)
    p.rect(0, 0, 1, 1, rgb('ffd6e2', 0.55))
    cone = ['CcCcCcCcCcCcCcCc', '.cCcCcCcCcCcCcC.', '.CcCcCcCcCcCcCc.', '..cCcCcCcCcCcC..', '..CcCcCcCcCcCc..', '...cCcCcCcCcC...',
            '...CcCcCcCcCc...', '....cCcCcCcC....', '....CcCcCcCc....', '.....cCcCcC.....', '.....CcCcCc.....', '......cCcC......', '.......Cc.......']
    pix(p, 16, 52, cone, {'C': 'e8a858', 'c': 'b8742e'}, 2)
    for (x, y, col, dk) in [(22, 44, 'a8e0c0', '7ab894'), (42, 44, 'fff0d0', 'd8c8a0'), (32, 30, 'f6a0bc', 'c8708a')]:
        pdisc(p, x, y, 8.5, lambda i, j, d, col=col, dk=dk: (dk if (i + j) > 6 or d > 7.8 else ('ffffff' if i < -3 and j < -3 and d > 3 else col)))
    rnd = random.Random(2)
    for k_ in range(14): pblock(p, rnd.randint(24, 42), rnd.randint(24, 40), 2, 1, rnd.choice(['e84a5f', '3a8ae8', 'f2c43a', '6ac84a']))
    pblock(p, 31, 18, 4, 4, 'd8243a'); pblock(p, 31, 18, 2, 2, 'f06070'); pblock(p, 34, 15, 1, 3, '3a6a2a')
    title(p, 'GELATO', 'Archivo Black', 10, 0.5, 0.135, 'ffffff', outline='c8485e', ow=0.7, maxw=0.74)
    ribbon(p, 0.5, 0.94, 0.70, 0.07, 'c8485e', '8a2a40', '2 SCOOPS', size=5)

@crisp
def bakery_ad(p, r):
    p.fill(p.rad(0.5, 0.65, 0.8, [(0, rgb('fbe8c8')), (1, rgb('e8b880'))]))
    sunburst(p, 0.5, 0.70, 20, 'ffffff', 0.15)
    for i in range(0, 96, 8): pblock(p, i, 0, 4, 8, 'c8483a'); pblock(p, i + 4, 0, 4, 8, 'fbf6ea')
    for i in range(0, 96, 8): pblock(p, i, 8, 4, 2, 'c8483a'); pblock(p, i + 4, 8, 4, 2, 'fbf6ea')
    pblock(p, 14, 52, 68, 8, '8a5a2a'); pblock(p, 14, 52, 68, 2, 'c8945a')                   # basket
    for i in range(16, 82, 4): pblock(p, i, 54, 2, 6, 'a8743a')
    loaf = ['...LLLLLLLLLL...', '..LlLLlLLLlLLL..', '.LLLlLLLlLLLlLL.', 'LLLLLLLLLLLLLLLL', 'DLLLLLLLLLLLLLLD', '.DDDDDDDDDDDDDD.']
    pal = {'L': 'd8963a', 'l': 'f8dca8', 'D': '8a4a1a'}
    pix(p, 18, 40, loaf, pal, 2); pix(p, 46, 38, loaf, pal, 2)
    for sx in (6, 88):
        for k_ in range(5): pblock(p, sx, 26 + k_ * 5, 3, 2, 'd8a24a'); pblock(p, sx + 1, 24 + k_ * 5, 1, 4, 'b8862a')
    title(p, 'FRESH', 'Archivo Black', 10, 0.5, 0.36, '8a3a22', outline='fbf0dc', ow=0.6, maxw=0.5)
    ribbon(p, 0.5, 0.48, 0.50, 0.12, 'c8483a', '8a2a22', 'BREAD', size=6.5)

# ---------------------------------------------------------------- landscapes
@crisp
def sunset_minimal(p, r):
    p.fill(p.lin(0, 0, 0, 0.6, [(0, rgb('f8d2b0')), (1, rgb('f09070'))]))
    square_sun(p, 32, 30, 18)
    rnd = random.Random(4)
    for layer, (base, col) in enumerate([(36, 'c86a7a'), (42, 'a04e70'), (49, '6e3a64'), (56, '3e2650')]):
        h = base
        for x in range(0, 64, 2):
            h += rnd.choice([-2, 0, 0, 2]); h = max(base - 4, min(base + 4, h))
            pblock(p, x, h, 2, 64 - h, col)
    for (x, y) in [(14, 12), (20, 9), (46, 14)]: pix(p, x, y, ['B.B', '.B.'], {'B': '3e2650'})

@crisp
def travel_poster(p, r):
    p.fill(p.lin(0, 0, 0, 0.55, [(0, rgb('f4a878')), (1, rgb('fde6b8'))]))
    square_sun(p, 32, 42, 20, 'fff3c0', 'ffcf7a')
    for (y, col) in [(48, '3aa0b8'), (53, '2a88a8'), (58, '1e7098')]:
        pblock(p, 0, y, 64, 6, col)
        for x in range(2, 64, 9): pblock(p, x + (y % 3), y + 1, 4, 1, 'ffffff', 1.0)
    pix(p, 42, 41, ['..W...', '..WW..', '..WWW.', 'BBBBBB', '.BBBB.'], {'W': 'fbf6ea', 'B': 'c8483a'})     # sailboat
    pblock(p, 0, 64, 64, 32, 'f2dcae'); pblock(p, 0, 64, 64, 2, 'e8c890')
    for k_ in range(9): pblock(p, 10 + (k_ % 3 == 0) * (1 if k_ < 5 else -1), 40 + k_ * 4, 4, 4, '7a5432', 1.0 - 0.05 * (k_ % 2))   # palm trunk
    pix(p, 0, 30, ['....LL....LL..', '..LLlLL..LlLL.', '.LL...LLLL..LL', 'L.....lLLl...L', '.....LL..LL...', '....L......L..'],
        {'L': '2f8a4a', 'l': '55b060'}, 2)
    pblock(p, 44, 74, 2, 12, '6a4a2a'); pix(p, 34, 70, ['..RRRRRRRR..', '.RWRRWRRWRR.', 'RRRRRRRRRRRR'], {'R': 'e86a5a', 'W': 'fbf6ea'}, 2)
    title(p, 'VISIT', 'Archivo Black', 8, 0.5, 0.14, 'ffffff', outline='c85a3a', ow=0.6, maxw=0.5)
    pblock(p, 0, 81, 64, 15, 'c85a3a')
    title(p, 'LITTLELIA', 'Archivo Black', 9, 0.5, 0.955, 'fff3dc', maxw=0.88)

@crisp
def mountain_lake(p, r):
    p.fill(p.lin(0, 0, 0, 0.55, [(0, rgb('6aa0d8')), (0.7, rgb('f6d6b0')), (1, rgb('f8c8a0'))]))
    block_cloud(p, 10, 6, 14); block_cloud(p, 58, 4, 18); block_cloud(p, 80, 10, 10)
    for (cx, peak, col) in [(24, 12, 'a8a8c8'), (70, 10, '9898b8'), (48, 18, '7a86a8')]:
        for x in range(0, 96, 2):
            top = peak + abs(x - cx) * 0.9
            if top >= 38: continue
            top = int(top) // 2 * 2
            pblock(p, x, top, 2, 38 - top, col, 0.85 if x > cx else 1.0)
            if top < peak + 7: pblock(p, x, top, 2, 2, 'ffffff')
    pblock(p, 0, 38, 96, 26, '5a8ab0'); pblock(p, 0, 50, 96, 14, '3a6a8a')
    for x in range(4, 96, 11): pblock(p, x, 42 + (x % 4) * 4, 6, 1, 'ffffff', 1.0)
    for x in [0, 8, 14, 76, 84, 90]: spruce(p, x, 22 + (x % 3) * 2, 2)
    pix(p, 44, 50, ['..W..', '..WW.', 'BBBBB', '.BBB.'], {'W': 'fbf4ee', 'B': '8a4a2a'})

@crisp
def misty_forest(p, r):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('e8ece0')), (1, rgb('b0c0ac'))]))
    for k_ in range(4): p.poly([(0.15 + k_ * 0.06, 0), (0.22 + k_ * 0.06, 0), (0.55 + k_ * 0.12, 1), (0.45 + k_ * 0.12, 1)], rgb('fff8e0', 0.12))
    rnd = random.Random(7)
    for layer, (col, col2, y0, s) in enumerate([('b8c8b4', 'c8d4c0', 8, 1), ('8aa890', '9ab8a0', 16, 2), ('5a7e66', '6a8e76', 24, 2), ('2f4a3c', '3a5a48', 32, 3)]):
        x = -4
        while x < 96:
            spruce(p, x, y0 + rnd.randint(-2, 2), s, col, col2, col); x += 5 * s - 1
        pblock(p, 0, y0 + 6 * s, 96, 64, col)
    pix(p, 62, 52, ['...A.A', '....AH', 'BBBBBH', 'BBBBB.', 'L.L.L.', 'L.L.L.'], {'A': '1e2e26', 'H': '1e2e26', 'B': '1e2e26', 'L': '1e2e26'}, 1)

@crisp
def cherry_scroll(p, r):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('f6eedc')), (1, rgb('ecdcc0'))]))
    square_sun(p, 40, 34, 26, 'f06a5a', 'e8584a', rays=False)
    trunk = [(6, 120), (8, 112), (10, 104), (12, 96), (16, 88), (20, 80), (24, 72), (28, 64), (34, 58), (40, 52), (46, 48)]
    for (x, y) in trunk: pblock(p, x, y, 6, 8, '4a3226'); pblock(p, x, y, 2, 8, '5e4232')
    for (x, y) in [(26, 66), (32, 68), (38, 70), (44, 72)]: pblock(p, x, y, 4, 4, '4a3226')
    rnd = random.Random(9)
    for (cx, cy, n) in [(46, 40, 14), (30, 52, 10), (52, 62, 10), (18, 70, 7), (40, 26, 8)]:
        for k_ in range(n):
            x = cx + rnd.randint(-10, 8) // 3 * 3; y = cy + rnd.randint(-8, 6) // 3 * 3
            pblock(p, x, y, 6, 6, 'f290b0'); pblock(p, x, y, 6, 2, 'f8b8d0'); pblock(p, x + 4, y + 2, 2, 4, 'd8708a')
    for k_ in range(16): pblock(p, rnd.randint(4, 58), rnd.randint(80, 124), 2, 1, 'f290b0')
    pix(p, 14, 88, ['.BB.', 'BBBO', 'WBB.'], {'B': '5a6a8a', 'O': 'e8a83a', 'W': 'f0d8c0'}, 2)
    pblock(p, 50, 108, 8, 10, 'c83a3a')

@crisp
def help_wanted(p, r):
    p.fill(rgb('caa274'))
    for i in range(0, 64, 4): pblock(p, 0, i, 64, 1, '8a6a40', 1.0) if i % 8 == 0 else None
    p.rect(0, 0, 1, 1, rgb('caa274', 0.6))
    sunburst(p, 0.5, 0.55, 16, 'fff3dc', 0.12)
    cup = ['....WWWWWWWW....', '..WWccccccccWW..', '.WccCCCCCCCCccW.', 'WcCCCCCfCCCCCCcW', 'WcCCCCfffCCCCCcWWW', 'WcCCCfffffCCCCcW.W',
           'WcCCCCfffCCCCCcW.W', 'WcCCCCCfCCCCCCcWWW', '.WccCCCCCCCCccW.', '..WWccccccccWW..', '....WWWWWWWW....']
    pix(p, 15, 20, cup, {'W': 'fbf6ea', 'c': '8a5a3a', 'C': 'a8683e', 'f': 'f6e6cc'}, 2)
    ribbon(p, 0.5, 0.14, 0.74, 0.16, 'b8303a', '7a1a24', 'HELP WANTED', size=6.5)
    pblock(p, 9, 52, 46, 9, '2a2a2e')
    title(p, 'BARISTA', 'Archivo Black', 7, 0.5, 0.925, 'fff3dc', maxw=0.66)
