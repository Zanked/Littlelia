# Minecraft-style (blocky) versions of the ads that had round characters and shapes. Loaded by ads_more.py.
import math, random
from pkit import *
from paintings_v3 import cat_head, crisp, CAT_PAL

@crisp
def mochi_cat_food(p, r, f=0):
    p.fill(rgb('f8cdd8'))
    for i in range(0, 64, 8):
        for j in range(0, 64, 8):
            if (i // 8 + j // 8) % 2 == 0: pblock(p, i, j, 8, 8, 'fbe0e8')
    sunburst(p, 0.5, 0.62, 18, 'ffffff', 0.12)
    pblock(p, 12, 48, 40, 16, '26262c'); pblock(p, 12, 48, 40, 2, '3a3a42')            # body
    cat_head(p, 18, 20, 24, 8, black=True)
    pblock(p, 18, 50, 28, 14, 'c8d0d8'); pblock(p, 18, 52, 28, 9, '3a6ac8')           # tin
    pix(p, 26, 54, ['.OOOO.O', 'OOOOOOO', '.OOOO.O'], {'O': 'ffb45a'}, 2)
    pblock(p, 14, 48, 6, 4, '26262c'); pblock(p, 44, 48, 6, 4, '26262c')              # paws
    ribbon(p, 0.5, 0.11, 0.62, 0.15, 'c8304e', '8a1a34', 'MOCHI', size=8)
    pix(p, 46, 20, ['..YYYY..', '.YYYYYY.', 'YYYYYYYY', 'YYYYYYYY', '.YYYYYY.', '..YYYY..'], {'Y': 'ffd23a'}, 2)
    title(p, 'NEW!', 'Archivo Black', 5.5, 0.84, 0.47, 'c8304e', maxw=0.2)

@crisp
def bees_knees(p, r, f=0):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('ffe7a0')), (1, rgb('f2b43a'))]))
    for i in range(0, 64, 8):          # honeycomb as blocky hexes
        for j in range(0, 96, 8):
            ox = 4 if (j // 8) % 2 else 0
            pix(p, i + ox, j, ['.HH.', 'H..H', 'H..H', '.HH.'], {'H': 'e0a030'}, 1)
    for i in range(0, 64, 4):          # honey dripping from the top
        l = [3, 7, 2, 9, 4, 6, 2, 8, 3, 5, 2, 7, 4, 3, 6, 2][i // 4]
        pblock(p, i, 0, 4, 3, 'd8801a'); pblock(p, i + 1, 3, 2, l, 'e8901a'); pblock(p, i + 1, 3 + l, 2, 2, 'f0a030')
    pblock(p, 12, 44, 40, 42, 'f2a22a'); pblock(p, 12, 44, 6, 42, 'ffc84a'); pblock(p, 46, 44, 6, 42, 'b8620e')     # jar
    pblock(p, 10, 38, 44, 7, 'fbf6ea')
    for i in range(10, 54, 4): pblock(p, i, 38, 2, 7, 'c8302e')
    pblock(p, 18, 56, 28, 16, 'fff6e2'); pblock(p, 18, 56, 28, 1, '8a4a10'); pblock(p, 18, 71, 28, 1, '8a4a10')
    title(p, 'HONEY', 'Archivo Black', 6, 0.5, 0.71, 'b8620e', maxw=0.4)
    bx = 41 + [0, 1, 2, 1][f]; by = 6 + [0, -1, 0, 1][f]             # a box-shaped bee
    bee = ['..ww.ww...', '..ww.ww...', 'YYKKYYKKYE', 'YYKKYYKKEE', 'YYKKYYKKYY', '.YKKYYKKY.']
    pix(p, bx, by, bee, {'w': 'ffffff', 'Y': 'f8c82a', 'K': '2a2018', 'E': '2a2018'}, 2)
    for k_ in range(5): pblock(p, bx - 6 - k_ * 6, by + 10 + (k_ % 2) * 2, 2, 2, '7a4a10')
    for (x, y) in [(4, 86), (54, 88)]:
        pix(p, x, y, ['.W.', 'WYW', '.W.'], {'W': 'ffffff', 'Y': 'f2b43a'}, 2)
    title(p, "BEE'S", 'Archivo Black', 10, 0.36, 0.22, 'fff6e2', outline='7a3a10', ow=0.7, maxw=0.5)
    title(p, 'KNEES', 'Archivo Black', 10, 0.40, 0.33, 'fff6e2', outline='7a3a10', ow=0.7, maxw=0.55)

@crisp
def cloud_nine(p, r, f=0):
    W_ = tw(p)
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('4a8fd8')), (0.65, rgb('a8d4f2')), (1, rgb('ffe2c0'))]))
    square_sun(p, 100, 52, 14, 'fff3c8', 'ffd9a0')
    for (x, y, w) in [(62, 6, 14), (110, 26, 12), (4, 18, 10)]: block_cloud(p, x, y, w, col='eef6fc', under='b8d0e6')
    px = 6 + f * 6
    for k_ in range(10): pblock(p, px - 12 + k_ * 3, 40 - k_, 3, 2, 'ffffff', 1.0)                 # contrail
    plane = ['.......RR..............', '......RRR..............', '.....RRRR....WWWWWWWB...', 'WWWWWWWWWWWWWWWWWWWWWWB', 'RRRRRRRRRRRRRRRRRRRRRR.',
             '.WWWWWWWWWWWWWWWWWWWW..', '...........RRRRR.......', '..........RRRRR........', '.........RRRR..........']
    pix(p, px + 10, 22, plane, {'R': 'c83a4a', 'W': 'f4f8fc', 'B': '3a5a8a'}, 2)
    for k_ in range(6): pblock(p, px + 26 + k_ * 4, 28, 2, 2, '3a5a8a')
    for (x, w) in [(0, 30), (34, 36), (76, 28), (106, 26)]: block_cloud(p, x, 54, w, 8)
    title(p, 'CLOUD NINE', 'Archivo Black', 13, 0.73, 0.36, 'ffffff', outline='1e3a6a', ow=0.7, shadow=(0.8, 1.0, '1e3a6a', 0.6), maxw=0.48)
    ribbon(p, 0.73, 0.55, 0.34, 0.15, 'c83a4a', '8a2030', 'AIRLINES', size=6)

@crisp
def carrot_juice(p, r, f=0):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('1a1438')), (1, rgb('3a2160'))]))
    rnd = random.Random(3)
    for i in range(40): pblock(p, rnd.randint(0, 95), rnd.randint(0, 63), 1, 1, 'fff3c0', rnd.uniform(0.5, 1.0))
    pblock(p, 80, 6, 10, 10, 'f0d78a'); pblock(p, 83, 6, 7, 7, '241a48')                     # square moon
    p.rect(0.05, 0.2, 0.42, 0.75, p.rad(0.26, 0.56, 0.22, [(0, rgb('ffcf5a', 0.7)), (1, rgb('ffcf5a', 0))]))
    carrot = ['.....GG', '....GG.', '...OOG.', '..OOOO.', '.OOoO..', 'OOOO...', 'OoO....', 'OO.....']
    for (x, y) in [(4, 10), (30, 10)]:
        pix(p, x, y, carrot if x < 20 else [row[::-1] for row in carrot], {'G': '5ab84a', 'O': 'f2c43a', 'o': 'fff09a'}, 2)
    glass = ['W..........W', 'W..........W', 'WJJJJJJJJJJW', 'WJjJJJJJJJJW', 'WJjJJJJJJJJW', 'WJjJJJJJJJJW', 'WJJJJJJJJJJW', 'WJJJJJJJJJJW',
             'WJJJJJJJJJJW', 'WJJJJJJJJJJW', 'WJJJJJJJJJJW', 'WWWWWWWWWWWW']
    pix(p, 14, 26, glass, {'W': 'fff6e0', 'J': 'f08a1e', 'j': 'ffd07a'}, 2)
    for k_ in range(8): pblock(p, 27 + k_ // 2 * 1, 16 + k_ * 2, 2, 2, 'ff5a6a')
    title(p, 'GOLDEN', 'Archivo Black', 11, 0.73, 0.34, 'f6c84a', outline='4a2a10', ow=0.6, shadow=(0.7, 0.9, '120a24'), maxw=0.46)
    title(p, 'CARROT', 'Archivo Black', 11, 0.73, 0.58, 'f6c84a', outline='4a2a10', ow=0.6, shadow=(0.7, 0.9, '120a24'), maxw=0.46)
    ribbon(p, 0.73, 0.76, 0.36, 0.16, 'f07a1e', 'a8461a', 'JUICE', size=7)

@crisp
def diamond_dentist(p, r, f=0):
    p.fill(p.lin(0, 0, 1, 1, [(0, rgb('e6fbf8')), (1, rgb('8ed8d8'))]))
    sunburst(p, 0.25, 0.5, 16, 'ffffff', 0.35, rot=0.1)
    tooth = ['..WWWW..WWWW..', '.WWWWWWWWWWWWs', 'WWWWWWWWWWWWWs', 'WWWWWWWWWWWWWs', 'WWEWWWWWWEWWWs', 'WWEWWWWWWEWWWs', 'WWWWWWWWWWWWWs',
             'WPWWMWWWWMWWPs', 'WWWWWMMMMWWWWs', 'WWWWWWWWWWWWWs', '.WWWWWWWWWWWss', '.WWWWW..WWWWs.', '.WWWW....WWWs.', '..WWW....WWs..', '..WW......Ws..']
    pix(p, 10, 6, tooth, {'W': 'fbfdff', 's': 'b8ccd8', 'E': '2a3a4a', 'P': 'f8a8b8', 'M': '2a3a4a'}, 2)
    pix(p, 30, 8, ['.CCC.', 'CcCCC', 'CCCCd', '.CCd.', '..d..'], {'C': '5ae0f0', 'c': 'd8ffff', 'd': '1aa0c0'}, 2)   # gem
    for (x, y) in [(4, 4), (40, 30), (2, 46)]: pix(p, x, y, ['.W.', 'WWW', '.W.'], {'W': 'ffffff'})
    title(p, 'DIAMOND', 'Archivo Black', 11, 0.72, 0.36, '1e6a80', outline='ffffff', ow=0.7, shadow=(0.6, 0.8, '1e4a5a', 0.4), maxw=0.48)
    ribbon(p, 0.72, 0.56, 0.38, 0.16, '1e8a9a', '125a68', 'DENTIST', size=6.5)
    for i in range(5): pix(p, 56 + i * 6, 49, ['.Y.', 'YYY', '.Y.'], {'Y': 'f2c43a'})

@crisp
def pixel_pizza(p, r, f=0):
    p.fill(p.rad(0.33, 0.55, 0.8, [(0, rgb('e2463c')), (1, rgb('8e1e1e'))]))
    for i in range(0, 96, 8):
        for j in range(0, 64, 8):
            if (i // 8 + j // 8) % 2 == 0: pblock(p, i, j, 8, 8, 'ffffff', 1.0)
    p.rect(0, 0, 1, 1, rgb('c8342e', 0.75))
    slice_ = ['CCCCCCCCCCCC', 'ccccccccccccC', '.YYRRYYYYYYc', '.YRRRYYYGYY.', '..YRYYYYYY..', '..YYYYRRYY..', '...YGYRRY...', '...YYYYYY...',
              '....YRRY....', '....YRRY....', '.....YY.....', '.....YY.....', '......D.....', '......D.....']
    pix(p, 6, 4, slice_, {'C': 'e8a050', 'c': 'a85a1e', 'Y': 'ffd25a', 'R': 'c8302a', 'G': '2f8a3a', 'D': 'ffd25a'}, 4)
    pblock(p, 54, 6, 38, 52, 'fff3dc')
    for i in range(54, 92, 4): pblock(p, i, 6, 2, 4, '2f8a3a' if (i // 4) % 2 else 'c8302a')
    title(p, 'PIXEL', 'Archivo Black', 10, 0.76, 0.42, '2f7a3a', maxw=0.32)
    title(p, 'PIZZA', 'Anton', 18, 0.76, 0.72, 'ffc23a', outline='5a1a0e', ow=0.9, shadow=(0.8, 0.8, '5a1a0e'), maxw=0.34)
    pix(p, 44, 46, ['.YYY.', 'YYoYY', 'YoYYY', 'YYYYY', '.YYY.'], {'Y': 'e8b83a', 'o': 'fff0a0'}, 2)

@crisp
def littlelia_news(p, r, f):
    p.fill(p.lin(0, 0, 1, 1, [(0, rgb('16305a')), (1, rgb('2a5a9a'))]))
    pblock(p, 0, 0, 128, 13, 'c8303a'); pblock(p, 0, 11, 128, 2, '8a1a24')
    title(p, 'LITTLELIA NEWS', 'Archivo Black', 7, 0.42, 0.15, 'ffffff', maxw=0.62)
    if f % 2 == 0:
        pblock(p, 102, 3, 20, 7, 'ffffff'); title(p, 'LIVE', 'Archivo Black', 4.5, 0.875, 0.135, 'c8202a', maxw=0.12)
    pblock(p, 6, 17, 54, 29, 'ffffff', 1.0); p.rect(0.047, 0.265, 0.42, 0.455, rgb('16305a', 0.85))
    sx, sy = 20, 31
    for k_ in range(8):
        a0 = k_ * PI / 4 + (PI / 8 if f % 2 else 0)
        pblock(p, sx + round(math.cos(a0) * 10) - 1, sy + round(math.sin(a0) * 10) - 1, 3, 3, 'ffd23a')
    pblock(p, sx - 6, sy - 6, 12, 12, 'ffc22a'); pblock(p, sx - 5, sy - 5, 10, 10, 'fff2a0')
    title(p, '22°', 'Archivo Black', 13, 0.36, 0.60, 'ffffff', maxw=0.18)
    title(p, 'SUNNY', 'Archivo Black', 10, 0.74, 0.44, 'ffe86a', maxw=0.40)
    title(p, 'WEEKEND', 'Archivo Black', 7, 0.74, 0.62, 'ffffff', maxw=0.40)
    pblock(p, 0, 50, 128, 14, 'fbf2dc')
    msg = 'MOCHI THE CAT FOUND SAFE  ·  CAFÉ LUMIÈRE IS HIRING  ·  JAZZ NIGHT SATURDAY  ·  '
    p.c.save(); p.c.rectangle(p.u(0.2), p.v(0.78), p.W, p.H); p.c.clip()
    p.text(msg * 2, 'Archivo Black', 5.5, 0.22 - f * 0.25, 0.96, rgb('1e2a4a'), anchor='l')
    p.c.restore()
    pblock(p, 0, 50, 26, 14, 'ffc22a'); title(p, 'NEWS', 'Archivo Black', 5.5, 0.10, 0.96, '1e2a4a', maxw=0.17)
