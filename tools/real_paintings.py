"""All paintings in the MiniaTuria-like realistic manner (natural shapes, real materials, soft light, shrunk like a photo).
Run from the repo root: python3 tools/real_paintings.py [--sheet out.png]"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cairocffi as cairo
from PIL import Image
from real import R, hexc, blur, value_noise, streak_noise, impasto, SS
import pkit
import paintings as old          # for the old masters (already painterly) and the list of ids/sizes/frames
from real_samples import cat_portrait_natural

B = cairo.FONT_WEIGHT_BOLD

# ---------------------------------------------------------------- shared surfaces
def paper_bg(cv, col='efdcb2', seed=1, aged=True):
    cv.fill(cv.mat(col, scale=6, seed=seed, contrast=0.35))
    fib = streak_noise(cv.H, cv.W, seed + 5, 20, 8, 1)
    cv.img *= (0.97 + 0.06 * fib)[..., None]
    if aged:
        xx, yy = cv.grid()
        e = np.clip(np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) * 12, 0, 1)
        cv.img *= (0.78 + 0.22 * e)[..., None]
        st = cv.ell(0.75, 0.7, 0.09) * 0.10
        cv.img *= (1 - st)[..., None]

def lemon(cv, x, y, rx, ry, rot=0.0, col='f2c22a', seed=0):
    m = cv.ell(x, y, rx, ry, rot)
    tips = cv.ell(x + math.cos(rot) * rx * 0.95, y + math.sin(rot) * rx * 0.95 * cv.W / cv.H, rx * 0.18, ry * 0.32, rot)
    tips = np.maximum(tips, cv.ell(x - math.cos(rot) * rx * 0.95, y - math.sin(rot) * rx * 0.95 * cv.W / cv.H, rx * 0.16, ry * 0.3, rot))
    m = np.maximum(m, tips)
    dimples = value_noise(cv.H, cv.W, 0.6 * SS, seed, 2)
    cv.put(m, cv.mat(col, 'c8901a', 'fff2a0', scale=2, seed=seed, extra=(dimples - 0.5) * 0.3), light=0.55, soft=cv.s(5), ao=0.35, shadow=(2, 3, 3, 0.45))
    cv.paint(cv.ell(x - rx * 0.35, y - ry * 0.45 * cv.W / cv.H, rx * 0.22, ry * 0.12, rot - 0.4) * 0.6, hexc('fffbe0'))

def citrus_slice(cv, x, y, r, rind='f2c22a', flesh='f6dc5a', seed=0):
    cv.put(cv.ell(x, y, r), cv.mat(rind, scale=2, seed=seed), light=0.4, soft=cv.s(2), shadow=(1.5, 2, 2, 0.4))
    cv.paint(cv.ell(x, y, r * 0.88), hexc('fbf4dc'))
    xx, yy = cv.grid()
    ang = np.arctan2((yy - y) * cv.H / cv.W, xx - x); d = np.hypot(xx - x, (yy - y) * cv.H / cv.W)
    seg = (np.abs(((ang + np.pi) / (2 * np.pi) * 10) % 1 - 0.5) > 0.06) & (d < r * 0.8) & (d > r * 0.06)
    pulp = cv.mat(flesh, scale=0.8, seed=seed + 1, contrast=1.4)
    cv.paint(seg.astype(np.float32), pulp)
    cv.paint(cv.ell(x - r * 0.3, y - r * 0.3 * cv.W / cv.H, r * 0.25, r * 0.12, -0.6) * 0.35, hexc('ffffff'))

def leaf(cv, x, y, l, w, rot, col='3f7a2a', seed=0):
    m = cv.ell(x, y, l, w, rot)
    cv.put(m, cv.mat(col, scale=3, seed=seed), light=0.45, soft=cv.s(2), ao=0.2, shadow=(1, 1.5, 1.5, 0.35))
    vein = cv.line([(x - math.cos(rot) * l * 0.9, y - math.sin(rot) * l * 0.9 * cv.W / cv.H), (x + math.cos(rot) * l * 0.9, y + math.sin(rot) * l * 0.9 * cv.W / cv.H)], 0.4)
    cv.paint(vein * 0.5, hexc('a8d080'))

# ---------------------------------------------------------------- fruit, food, still life
def lemons(cv, variant=0):
    cv.fill(cv.grad([(0, 'b8e6de' if variant == 0 else 'c8e4f0'), (1, '8ccfc6' if variant == 0 else 'a0cce0')], x0=0, y0=0, x1=1, y1=1))
    cv.img *= (0.97 + 0.05 * value_noise(cv.H, cv.W, 2 * SS, 3, 2))[..., None]
    if variant == 0:
        for (x, y, l, rot) in [(0.18, 0.12, 0.12, 0.5), (0.62, 0.10, 0.10, -0.4), (0.84, 0.50, 0.10, 1.2)]: leaf(cv, x, y, l, 0.045, rot, seed=int(x * 100))
        lemon(cv, 0.32, 0.34, 0.20, 0.15, 0.3, seed=1); lemon(cv, 0.74, 0.30, 0.17, 0.13, -0.5, seed=2); lemon(cv, 0.60, 0.68, 0.15, 0.115, 0.1, seed=3)
        citrus_slice(cv, 0.20, 0.80, 0.14, seed=4); citrus_slice(cv, 0.90, 0.84, 0.12, seed=5)
    else:
        leaf(cv, 0.20, 0.10, 0.14, 0.05, 0.4, seed=6); leaf(cv, 0.40, 0.06, 0.12, 0.045, -0.2, seed=7)
        lemon(cv, 0.42, 0.40, 0.30, 0.26, 0.15, col='f0cc3a', seed=8)
        citrus_slice(cv, 0.82, 0.74, 0.18, 'e8804a', 'f08a6a', seed=9); citrus_slice(cv, 0.40, 0.92, 0.13, 'e8804a', 'f08a6a', seed=10)

def cocktail(cv):
    cv.fill(cv.grad([(0, 'a8dcf0'), (0.55, 'c4b8f0'), (1, 'b0a0e0')]))
    cv.glow(0.5, 0.35, 0.5, 'ffffff', 0.35)
    cv.put(cv.ell(0.5, 0.93, 0.26, 0.03), hexc('8a7ab0'), light=0)
    cv.img = cv.img  # table shadow done
    bowl = cv.poly([(0.16, 0.24), (0.84, 0.24), (0.5, 0.56)])
    drink = cv.poly([(0.23, 0.30), (0.77, 0.30), (0.5, 0.545)])
    cv.paint(bowl * 0.35, hexc('ffffff'))
    cv.paint(drink * 0.9, cv.grad([(0, 'd8f8a0'), (1, '8ac84a')], x0=0.3, y0=0.3, x1=0.7, y1=0.55))
    for (x, y) in [(0.42, 0.36), (0.52, 0.40), (0.47, 0.33)]:
        cv.put(cv.rect(x, y, 0.07, 0.045, 0.01) * 0.85, hexc('f4fcff'), light=0.5, soft=cv.s(1))
    rnd = random.Random(1)
    for k_ in range(10): cv.paint(cv.ell(rnd.uniform(0.38, 0.62), rnd.uniform(0.34, 0.5), 0.008) * 0.8, hexc('ffffff'))
    rim = cv.line([(0.16, 0.24), (0.84, 0.24)], 0.7); cv.paint(rim * 0.9, hexc('ffffff'))
    edge = cv.line([(0.16, 0.24), (0.5, 0.56), (0.84, 0.24)], 0.5); cv.paint(edge * 0.6, hexc('ffffff'))
    stem = cv.rect(0.49, 0.56, 0.02, 0.31); cv.put(stem * 0.8, hexc('f0f8ff'), light=0.4)
    foot = cv.ell(0.5, 0.88, 0.15, 0.025); cv.put(foot * 0.8, hexc('f0f8ff'), light=0.4)
    straw = cv.line([(0.58, 0.47), (0.70, 0.14), (0.82, 0.11)], 1.2); cv.put(straw, hexc('f0a830'), light=0.4, shadow=(0.6, 0.8, 1, 0.3))
    citrus_slice(cv, 0.25, 0.23, 0.13, seed=3)
    citrus_slice(cv, 0.26, 0.86, 0.11, '6ab840', 'a8e070', seed=4)
    o = cv.ell(0.72, 0.84, 0.11); cv.put(o, cv.mat('f0924a', 'b8601a', 'ffc890', scale=1, seed=5), light=0.6, soft=cv.s(5), shadow=(2, 3, 3))
    leaf(cv, 0.70, 0.73, 0.06, 0.025, -0.6, seed=6)

def still_life(cv):
    cv.fill(cv.mat('3a2c1e', '120c08', '5a4630', scale=30, seed=1))
    cv.glow(0.3, 0.25, 0.6, '8a6a40', 0.35)
    cv.put(cv.rect(0, 0.70, 1, 0.30), cv.mat('5a3a1e', '2a1a0c', '7a5430', scale=4, seed=2), light=0)
    cloth = cv.shape(lambda c, W, H: (c.move_to(0, 0.68 * H), c.curve_to(0.3 * W, 0.66 * H, 0.5 * W, 0.72 * H, 0.62 * W, 0.70 * H),
                                      c.line_to(0.58 * W, H), c.line_to(0, H), c.close_path(), c.fill()))
    cv.put(cloth, cv.mat('e8e0cc', '9a9080', 'fffaf0', scale=6, seed=3), light=0.3, soft=cv.s(6))
    jug = cv.shape(lambda c, W, H: (c.move_to(0.70 * W, 0.72 * H), c.curve_to(0.66 * W, 0.55 * H, 0.70 * W, 0.42 * H, 0.74 * W, 0.32 * H),
                                    c.line_to(0.86 * W, 0.30 * H), c.curve_to(0.90 * W, 0.42 * H, 0.92 * W, 0.58 * H, 0.88 * W, 0.72 * H), c.close_path(), c.fill()))
    cv.put(jug, cv.grad([(0, '2a2a30'), (0.35, 'c8ccd4'), (0.5, '6a6e78'), (1, '1e1e24')], x0=0.66, y0=0, x1=0.92, y1=0), light=0.3, shadow=(3, 2, 4, 0.5))
    handle = cv.line([(0.89, 0.38), (0.96, 0.45), (0.89, 0.58)], 2.0); cv.put(handle, hexc('5a5e68'), light=0.4)
    cv.put(cv.ell(0.36, 0.66, 0.24, 0.05), cv.mat('8a6a40', '4a3018', 'b8925a', scale=3, seed=4), light=0.4, shadow=(2, 3, 4, 0.5))
    fruits = [(0.25, 0.57, 0.075, 'd8a030', 'f8d878'), (0.37, 0.54, 0.085, 'b8302a', 'f07a5a'), (0.48, 0.58, 0.07, 'e0c040', 'fff0a0'), (0.31, 0.47, 0.06, '8a2a3a', 'c8607a')]
    for i, (x, y, r, c1, c2) in enumerate(fruits):
        cv.put(cv.ell(x, y, r), cv.mat(c1, None, c2, scale=2, seed=10 + i), light=0.6, soft=cv.s(6), ao=0.4, shadow=(2, 2, 3, 0.5))
        cv.paint(cv.ell(x - r * 0.35, y - r * 0.5, r * 0.18, r * 0.1) * 0.7, hexc('ffffff'))
    rnd = random.Random(2)
    for i in range(20):
        x = 0.50 + rnd.uniform(-0.03, 0.05) + i * 0.004; y = 0.62 + i * 0.011
        cv.put(cv.ell(x, y, 0.02), cv.mat('5a4a8a', '1e1430', '9a8ac8', scale=1, seed=20 + i), light=0.7, soft=cv.s(2), ao=0.3)
        cv.paint(cv.ell(x - 0.006, y - 0.01, 0.005) * 0.7, hexc('ffffff'))
    lemon(cv, 0.15, 0.76, 0.07, 0.05, 0.2, seed=30)
    peel = cv.line([(0.19, 0.78), (0.23, 0.86), (0.18, 0.92), (0.24, 0.97)], 2.2); cv.put(peel, hexc('e8c040'), light=0.4)

def bread(cv, x, y, w, h, rot, seed):
    m = cv.ell(x, y, w, h, rot)
    cv.put(m, cv.mat('d0883a', '8a4a1a', 'f2c078', scale=1.5, seed=seed, contrast=1.2), light=0.6, soft=cv.s(5), ao=0.4, shadow=(2, 3, 4, 0.5))
    for k_ in range(4):
        dx = (k_ - 1.5) * w * 0.45
        cut = cv.line([(x + dx - 0.02, y - h * 0.6), (x + dx + 0.02, y + h * 0.2)], 1.2)
        cv.paint(cut * 0.9, hexc('f8dca8'))

def bakery(cv):
    cv.fill(cv.mat('f0dcb8', 'c8a878', 'fff4e0', scale=10, seed=1, contrast=0.4))
    cv.glow(0.5, 0.7, 0.6, 'fff6e0', 0.4)
    xx, yy = cv.grid()
    aw = ((np.floor(xx * 12) % 2) == 0)[..., None]
    awn = cv.shape(lambda c, W, H: ([c.arc((i + 0.5) / 12 * W, 0.13 * H, W / 24, 0, math.pi) for i in range(12)], c.rectangle(0, 0, W, 0.13 * H), c.fill()))
    cv.put(awn, np.where(aw, hexc('c8483a'), hexc('f6eee0')) * (0.95 + 0.08 * value_noise(cv.H, cv.W, 2 * SS, 2, 2))[..., None], light=0.25, shadow=(0, 2, 3, 0.4))
    basket = cv.shape(lambda c, W, H: (c.move_to(0.12 * W, 0.66 * H), c.line_to(0.88 * W, 0.66 * H), c.line_to(0.82 * W, 0.94 * H), c.line_to(0.18 * W, 0.94 * H), c.close_path(), c.fill()))
    weave = ((np.sin(xx * 160) * np.sin(yy * 80)) > 0)
    cv.put(basket, np.where(weave[..., None], hexc('b8823e'), hexc('8a5a28')), light=0.35, soft=cv.s(5), shadow=(2, 3, 4))
    bread(cv, 0.34, 0.62, 0.20, 0.08, -0.15, 3); bread(cv, 0.66, 0.62, 0.20, 0.08, 0.15, 4); bread(cv, 0.5, 0.57, 0.22, 0.09, 0.0, 5)
    for sx in (0.06, 0.94):
        for k_ in range(5):
            cv.put(cv.ell(sx, 0.50 - k_ * 0.055, 0.012, 0.006, 0.6 if sx < 0.5 else -0.6), hexc('d8a24a'), light=0.4, soft=cv.s(1))
        cv.paint(cv.line([(sx, 0.56), (sx, 0.22)], 0.5), hexc('b8862a'))
    cv.text('FRESH', 'Archivo Black', 11, 0.5, 0.36, '8a3a22', maxw=48, outline='fbf0dc')
    cv.ribbon(0.5, 0.45, 0.48, 0.11, 'c8483a', 'BREAD', size=6.5)

def ice_cream(cv):
    cv.fill(cv.grad([(0, 'ffd8e4'), (1, 'c8ecf4')]))
    rnd = random.Random(2)
    for k_ in range(26): cv.paint(cv.ell(rnd.random(), rnd.random(), 0.02) * 0.5, hexc('ffffff'))
    cv.glow(0.5, 0.42, 0.45, 'ffffff', 0.4)
    cone = cv.poly([(0.30, 0.52), (0.70, 0.52), (0.5, 0.92)])
    xx, yy = cv.grid()
    waffle = (np.abs(np.sin((xx + yy * 0.67) * 50)) < 0.25) | (np.abs(np.sin((xx - yy * 0.67) * 50)) < 0.25)
    cv.put(cone, np.where(waffle[..., None], hexc('b87430'), hexc('e8aa60')), light=0.4, soft=cv.s(4), shadow=(2, 3, 4))
    for i, (x, y, r, c1, c2) in enumerate([(0.38, 0.47, 0.15, 'a8e0c0', 'd8f8e8'), (0.62, 0.45, 0.15, 'fff0d0', 'ffffff'), (0.5, 0.30, 0.16, 'f6a0bc', 'ffd0e0')]):
        sc = cv.ell(x, y, r)
        sc = np.maximum(sc, cv.shape(lambda c, W, H, x=x, y=y, r=r: ([c.arc((x - r * 0.7 + k * r * 0.45) * W, y * H + r * W * 0.8, r * W * 0.22, 0, 2 * math.pi) for k in range(4)], c.fill())))
        cv.put(sc, cv.mat(c1, None, c2, scale=1.5, seed=i, contrast=1.1), light=0.55, soft=cv.s(6), ao=0.35, shadow=(2, 3, 4, 0.4))
    for k_ in range(16):
        x, y = rnd.uniform(0.38, 0.62), rnd.uniform(0.22, 0.46)
        cv.put(cv.ell(x, y, 0.012, 0.005, rnd.uniform(0, 3)), hexc(rnd.choice(['e84a5f', '3a8ae8', 'f2c43a', '6ac84a'])), light=0.3, soft=cv.s(0.5), ao=0)
    ch = cv.ell(0.52, 0.17, 0.045); cv.put(ch, cv.mat('c8142a', '6a0a14', 'f05a6a', scale=1, seed=9), light=0.7, soft=cv.s(3), shadow=(1, 1.5, 2))
    cv.paint(cv.ell(0.505, 0.155, 0.012) * 0.8, hexc('ffffff'))
    cv.paint(cv.line([(0.52, 0.14), (0.56, 0.06)], 0.7), hexc('3a6a2a'))
    cv.text('GELATO', 'Archivo Black', 11, 0.5, 0.115, 'ffffff', maxw=48, outline='c8485e')
    cv.ribbon(0.5, 0.95, 0.66, 0.06, 'c8485e', '2 SCOOPS', size=5)

def coffee_top(cv):
    cv.fill(cv.mat('b08a60', '6a4a28', 'd8b88a', scale=20, seed=1))
    xx, yy = cv.grid()
    cv.img *= (0.94 + 0.08 * np.sin(yy * 60 + value_noise(cv.H, cv.W, 30 * SS, 2, 2) * 6))[..., None]   # wood grain
    sauc = cv.ell(0.5, 0.55, 0.36); cv.put(sauc, hexc('f4efe6'), light=0.4, soft=cv.s(10), shadow=(3, 4, 6, 0.5))
    cup = cv.ell(0.5, 0.55, 0.27); cv.put(cup, hexc('fbf8f2'), light=0.5, soft=cv.s(6), shadow=(2, 3, 3, 0.4))
    handle = cv.rect(0.74, 0.52, 0.12, 0.07, 0.03); cv.put(handle, hexc('fbf8f2'), light=0.4, shadow=(1, 2, 2, 0.4))
    coffee = cv.ell(0.5, 0.55, 0.22)
    cv.paint(coffee, cv.grad([(0, 'c8925a'), (0.7, '8a5228'), (1, '4a2810')], axis='r', x0=0.5, y0=0.55, x1=0.22))
    art = cv.shape(lambda c, W, H: (c.move_to(0.5 * W, 0.40 * H), c.curve_to(0.62 * W, 0.46 * H, 0.60 * W, 0.62 * H, 0.5 * W, 0.70 * H),
                                    c.curve_to(0.40 * W, 0.62 * H, 0.38 * W, 0.46 * H, 0.5 * W, 0.40 * H), c.close_path(), c.fill()))
    cv.paint(blur(art, cv.s(1.2)) * 0.9, hexc('f6e6cc'))
    cv.paint(cv.line([(0.5, 0.42), (0.5, 0.72)], 1.0) * 0.8, hexc('c8925a'))
    spoon = cv.rect(0.16, 0.60, 0.16, 0.03, 0.015); cv.put(spoon, cv.grad([(0, 'e8eaee'), (1, '8a8e96')], x0=0, y0=0.6, x1=0, y1=0.63), light=0.4, shadow=(1, 1.5, 1.5))
    cv.ribbon(0.5, 0.12, 0.76, 0.15, 'b8303a', 'HELP WANTED', size=6.5)
    cv.put(cv.rect(0.12, 0.84, 0.76, 0.12, 0.01), cv.mat('2a2a2e', '161618', '3a3a40', scale=4, seed=4), light=0.2, shadow=(1, 1.5, 2))
    cv.text('BARISTA', 'Archivo Black', 7, 0.5, 0.935, 'fff3dc', maxw=44, shadow=None, light=0.1)

def for_rent(cv):
    cv.fill(cv.mat('a8a49c', '6a6660', 'd8d4cc', scale=6, seed=1))     # concrete wall
    sign = cv.rect(0.08, 0.08, 0.84, 0.84, 0.03)
    cv.put(sign, cv.mat('c8303a', '8a1a22', 'e8545a', scale=4, seed=2, contrast=0.5), light=0.3, soft=cv.s(5), shadow=(2, 3, 4, 0.5))
    inner = cv.rect(0.12, 0.12, 0.76, 0.76, 0.02) - cv.rect(0.135, 0.135, 0.73, 0.73, 0.02)
    cv.paint(np.clip(inner, 0, 1), hexc('fbf0e8'))
    for (x, y) in [(0.14, 0.14), (0.86, 0.14), (0.14, 0.86), (0.86, 0.86)]:
        cv.put(cv.ell(x, y, 0.018), cv.grad([(0, 'f0f0f0'), (1, '7a7a80')], x0=x - 0.02, y0=y - 0.02, x1=x + 0.02, y1=y + 0.02), light=0.5, soft=cv.s(0.6))
    cv.text('FOR', 'Archivo Black', 9, 0.5, 0.30, 'fbf6ea', maxw=40)
    cv.text('RENT', 'Archivo Black', 14, 0.5, 0.54, 'fbf6ea', maxw=46)
    house = cv.poly([(0.30, 0.82), (0.30, 0.67), (0.5, 0.57), (0.70, 0.67), (0.70, 0.82)])
    cv.put(house, hexc('fbf6ea'), light=0.3, shadow=(0.6, 0.8, 0.8, 0.4))
    cv.paint(cv.rect(0.455, 0.71, 0.09, 0.11), hexc('c8303a'))
    for wx in (0.35, 0.59): cv.paint(cv.rect(wx, 0.69, 0.06, 0.05), hexc('8ac0e8'))

# ---------------------------------------------------------------- portraits
def pearl_girl(cv):
    cv.fill(cv.mat('2a2822', '0c0b09', '3a3830', scale=40, seed=1))
    cv.vignette(0.4)
    jacket = cv.shape(lambda c, W, H: (c.move_to(0.12 * W, H), c.curve_to(0.18 * W, 0.80 * H, 0.35 * W, 0.72 * H, 0.55 * W, 0.70 * H),
                                       c.curve_to(0.75 * W, 0.70 * H, 0.86 * W, 0.80 * H, 0.92 * W, H), c.close_path(), c.fill()))
    cv.put(jacket, cv.mat('a8823e', '5e4420', 'd0aa60', scale=6, seed=2), light=0.4, soft=cv.s(8))
    collar = cv.poly([(0.38, 0.73), (0.56, 0.70), (0.50, 0.84)]); cv.put(collar, hexc('f2ece0'), light=0.4, soft=cv.s(4))
    neck = cv.rect(0.42, 0.58, 0.16, 0.16, 0.03); cv.put(neck, cv.mat('d8a888', 'a87458', 'f0c8a8', scale=6, seed=3), light=0.4, soft=cv.s(6))
    face = cv.shape(lambda c, W, H: (c.move_to(0.52 * W, 0.28 * H), c.curve_to(0.70 * W, 0.28 * H, 0.74 * W, 0.45 * H, 0.70 * W, 0.56 * H),
                                     c.curve_to(0.66 * W, 0.66 * H, 0.56 * W, 0.70 * H, 0.50 * W, 0.69 * H), c.curve_to(0.40 * W, 0.67 * H, 0.33 * W, 0.58 * H, 0.33 * W, 0.46 * H),
                                     c.curve_to(0.33 * W, 0.34 * H, 0.40 * W, 0.28 * H, 0.52 * W, 0.28 * H), c.close_path(), c.fill()))
    skin = cv.mat('f0caa8', 'b88468', 'fff0e0', scale=10, seed=4, contrast=0.6)
    cv.put(face, skin, light=0.65, soft=cv.s(10), ao=0.45, shadow=(2, 2, 6, 0.5))
    for (x, y, rx) in [(0.45, 0.47, 0.045), (0.62, 0.47, 0.04)]:
        cv.paint(cv.ell(x, y, rx, rx * 0.55), hexc('f6f0ea'))
        cv.paint(cv.ell(x - 0.008, y, rx * 0.5), hexc('4a3020')); cv.paint(cv.ell(x - 0.008, y, rx * 0.22), hexc('120a06'))
        cv.paint(cv.ell(x - 0.018, y - 0.008, rx * 0.12), hexc('ffffff'))
        cv.paint(cv.line([(x - rx, y - 0.025), (x + rx, y - 0.03)], 0.7) * 0.6, hexc('6a4030'))
    nose = cv.line([(0.54, 0.48), (0.555, 0.57), (0.53, 0.59)], 0.8); cv.paint(nose * 0.5, hexc('b07a60'))
    lips = cv.ell(0.53, 0.635, 0.05, 0.022); cv.put(lips, cv.mat('c8524a', '8a2a22', 'f08a7a', scale=2, seed=5), light=0.5, soft=cv.s(2))
    cv.paint(cv.ell(0.52, 0.628, 0.02, 0.006) * 0.7, hexc('ffd0c0'))
    cv.paint(cv.ell(0.39, 0.55, 0.05, 0.03) * 0.25, hexc('e88a7a'))
    turban = cv.shape(lambda c, W, H: (c.move_to(0.30 * W, 0.46 * H), c.curve_to(0.28 * W, 0.26 * H, 0.42 * W, 0.15 * H, 0.56 * W, 0.15 * H),
                                       c.curve_to(0.70 * W, 0.15 * H, 0.78 * W, 0.24 * H, 0.76 * W, 0.34 * H), c.curve_to(0.66 * W, 0.32 * H, 0.50 * W, 0.34 * H, 0.38 * W, 0.40 * H),
                                       c.close_path(), c.fill()))
    cv.put(turban, cv.mat('3a5ea8', '1e3466', '8ab0e8', scale=3, seed=6, contrast=1.1), light=0.55, soft=cv.s(6), ao=0.35)
    top = cv.ell(0.62, 0.12, 0.13, 0.06, -0.2); cv.put(top, cv.mat('e8c870', 'a88a3a', 'fff0b0', scale=3, seed=7), light=0.5, soft=cv.s(4))
    cloth = cv.shape(lambda c, W, H: (c.move_to(0.72 * W, 0.14 * H), c.curve_to(0.86 * W, 0.20 * H, 0.90 * W, 0.40 * H, 0.86 * W, 0.66 * H),
                                      c.line_to(0.78 * W, 0.68 * H), c.curve_to(0.80 * W, 0.44 * H, 0.78 * W, 0.28 * H, 0.70 * W, 0.24 * H), c.close_path(), c.fill()))
    cv.put(cloth, cv.mat('f0d47a', 'a88a3a', 'fff6c0', scale=3, seed=8), light=0.5, soft=cv.s(5), ao=0.3)
    pearl = cv.ell(0.355, 0.645, 0.028, 0.032)
    cv.put(pearl, cv.grad([(0, 'ffffff'), (0.5, 'c8ccd2'), (1, '5a5e66')], axis='r', x0=0.345, y0=0.635, x1=0.04), light=0.3, soft=cv.s(1), shadow=(0.6, 0.8, 1, 0.5))
    cv.paint(cv.ell(0.346, 0.634, 0.007) * 0.9, hexc('ffffff'))

# ---------------------------------------------------------------- landscapes
def sunset(cv):
    cv.fill(cv.grad([(0, '8a9ac8'), (0.35, 'f8c8a8'), (0.62, 'f8a070'), (1, 'e0705a')]))
    cv.glow(0.5, 0.56, 0.35, 'fff2c0', 0.7)
    cv.put(cv.ell(0.5, 0.56, 0.14), cv.grad([(0, 'fffbe8'), (1, 'ffd890')], x0=0, y0=0.42, x1=0, y1=0.70), light=0)
    for i, (y, col, amp) in enumerate([(0.60, 'c87a8a', 0.04), (0.68, 'a0587a', 0.05), (0.78, '6e3a64', 0.06), (0.90, '3a2448', 0.05)]):
        m = cv.shape(lambda c, W, H, y=y, amp=amp, i=i: (c.move_to(0, y * H), [c.line_to(x / 20 * W, (y - amp * math.sin(x * 0.5 + i * 2) - amp * 0.4 * math.sin(x * 1.7)) * H) for x in range(21)],
                                                       c.line_to(W, H), c.line_to(0, H), c.close_path(), c.fill()))
        cv.put(m, cv.mat(col, scale=10, seed=i, contrast=0.5), light=0.15, soft=cv.s(6), ao=0.1)
        cv.img = cv.img * (1 - 0.15 * blur(m, cv.s(8))[..., None] * (i < 2)) + hexc('f8c0a0') * 0.15 * blur(m, cv.s(8))[..., None] * (i < 2)
    for (x, y) in [(0.25, 0.22), (0.32, 0.18), (0.70, 0.26)]:
        cv.paint(cv.line([(x - 0.025, y), (x, y + 0.01), (x + 0.025, y)], 0.7) * 0.8, hexc('3a2448'))

def mountain_lake(cv):
    cv.fill(cv.grad([(0, '5a8ed0'), (0.45, 'c8dcf0'), (0.58, 'f6d8b8')]))
    rnd = random.Random(3)
    for k_ in range(5):   # soft clouds
        x, y = rnd.uniform(0.1, 0.9), rnd.uniform(0.06, 0.25)
        for j in range(6): cv.paint(blur(cv.ell(x + rnd.uniform(-0.06, 0.06), y + rnd.uniform(-0.02, 0.02), rnd.uniform(0.03, 0.06)), cv.s(2)) * 0.8, hexc('fbf6f2'))
    peaks = [(0.25, 0.20, 0.30, '9ca0c4'), (0.72, 0.16, 0.34, '8c90b4'), (0.50, 0.28, 0.28, '6a789c')]
    for i, (x, top, w, col) in enumerate(peaks):
        m = cv.shape(lambda c, W, H, x=x, top=top, w=w: (c.move_to((x - w) * W, 0.60 * H), [c.line_to((x - w + 2 * w * t / 16) * W, (top + (0.60 - top) * abs(t / 8 - 1) ** 0.9 + 0.012 * math.sin(t * 3.1)) * H) for t in range(17)],
                                                         c.line_to((x + w) * W, 0.60 * H), c.close_path(), c.fill()))
        rock = cv.mat(col, scale=3, seed=10 + i, contrast=1.2)
        cv.put(m, rock, light=0.6, soft=cv.s(4), ao=0.2)
        snow = m * (cv.grid()[1] < top + 0.09) * (value_noise(cv.H, cv.W, 1.5 * SS, 20 + i, 2) > 0.35)
        cv.paint(blur(snow, cv.s(0.5)), hexc('fbfbff'))
    water = cv.rect(0, 0.60, 1, 0.40)
    refl = np.flipud(cv.img[int(cv.H * 0.20):int(cv.H * 0.60)].copy())
    pad = cv.img.copy(); pad[int(cv.H * 0.60):int(cv.H * 0.60) + refl.shape[0]] = refl[:cv.H - int(cv.H * 0.60)]
    from PIL import Image as _I, ImageFilter as _F
    pad = np.asarray(_I.fromarray(np.clip(pad, 0, 255).astype(np.uint8)).filter(_F.GaussianBlur(cv.s(1.2))), np.float32)
    cv.paint(water, pad * 0.45 + hexc('2a5a7a') * 0.55)
    xx, yy = cv.grid()
    cv.img *= np.where(yy[..., None] > 0.6, 0.96 + 0.06 * np.sin(yy * 300 + value_noise(cv.H, cv.W, 6 * SS, 5, 2) * 8)[..., None], 1)
    for side in (0, 1):
        for i in range(10):
            x = rnd.uniform(-0.02, 0.24) if side == 0 else rnd.uniform(0.76, 1.02); base = rnd.uniform(0.64, 0.76); h = rnd.uniform(0.18, 0.32)
            tree = cv.shape(lambda c, W, H, x=x, base=base, h=h: (c.move_to(x * W, (base - h) * H), [c.line_to((x + (0.045 * h / 0.3) * (k / 6) * (1 if k % 2 else 0.6)) * W, (base - h + h * k / 6) * H) for k in range(1, 7)],
                                                                   c.line_to(x * W, base * H), [c.line_to((x - (0.045 * h / 0.3) * (k / 6) * (1 if k % 2 else 0.6)) * W, (base - h * k / 6) * H) for k in range(6, 0, -1)], c.close_path(), c.fill()))
            cv.put(tree, cv.mat('24503a', '102a1c', '3a6a48', scale=1.5, seed=30 + i + side * 10), light=0.35, soft=cv.s(1.5), ao=0.15)
    boat = cv.shape(lambda c, W, H: (c.move_to(0.45 * W, 0.84 * H), c.line_to(0.56 * W, 0.84 * H), c.line_to(0.54 * W, 0.87 * H), c.line_to(0.47 * W, 0.87 * H), c.close_path(), c.fill()))
    cv.put(boat, hexc('8a4a2a'), light=0.3); cv.paint(cv.poly([(0.505, 0.76), (0.505, 0.83), (0.55, 0.83)]), hexc('fbf4ee'))

def misty_forest(cv):
    cv.fill(cv.grad([(0, 'e8ece2'), (1, 'b8c8b4')]))
    rnd = random.Random(7)
    for layer, (col, y0, n, hmin) in enumerate([('b8c8b4', 0.36, 18, 0.20), ('8aa890', 0.46, 16, 0.24), ('5a7e66', 0.58, 14, 0.28), ('2f4a3c', 0.72, 11, 0.32)]):
        for i in range(n):
            x = rnd.uniform(-0.05, 1.05); h = rnd.uniform(hmin, hmin + 0.14); base = y0 + 0.30; w = 0.035 + layer * 0.006
            tree = cv.shape(lambda c, W, H, x=x, h=h, base=base, w=w: (c.move_to(x * W, (base - h) * H), [c.line_to((x + w * (k / 7) * (1 if k % 2 else 0.55)) * W, (base - h + h * k / 7) * H) for k in range(1, 8)],
                                                                       [c.line_to((x - w * (k / 7) * (1 if k % 2 else 0.55)) * W, (base - h + h * k / 7) * H) for k in range(7, 0, -1)], c.close_path(), c.fill()))
            cv.paint(tree, cv.mat(col, scale=2, seed=layer * 50 + i, contrast=0.5))
        cv.paint(cv.rect(0, y0 + 0.29, 1, 1), cv.mat(col, scale=6, seed=layer, contrast=0.3))
        xx, yy = cv.grid()
        mist = np.clip(1 - np.abs(yy - (y0 + 0.24)) / 0.08, 0, 1) * 0.35 * value_noise(cv.H, cv.W, 30 * SS, 60 + layer, 3)
        cv.img = cv.img * (1 - mist[..., None]) + hexc('f4f6f0') * mist[..., None]
    for k_ in range(4):
        ray = cv.poly([(0.15 + k_ * 0.07, 0), (0.20 + k_ * 0.07, 0), (0.55 + k_ * 0.12, 1), (0.47 + k_ * 0.12, 1)])
        cv.paint(blur(ray, cv.s(3)) * 0.12, hexc('fff8e0'))
    deer = cv.shape(lambda c, W, H: (c.save(), c.translate(0.68 * W, 0.86 * H), c.scale(W / 100, H / 100),
                                     c.move_to(-5, 0), c.curve_to(-5, -3, 3, -4, 5, -2), c.line_to(6, -8), c.line_to(8, -9), c.line_to(8, -7), c.line_to(7, -1), c.line_to(6, 5), c.line_to(5, 5),
                                     c.line_to(4, 1), c.line_to(-3, 1), c.line_to(-4, 5), c.line_to(-5, 5), c.close_path(), c.restore(), c.fill()))
    cv.paint(deer, hexc('1e2e26'))

def cherry(cv):
    cv.fill(cv.mat('f4ecd8', 'e0d0b0', 'fffaf0', scale=4, seed=1, contrast=0.3))
    silk = streak_noise(cv.H, cv.W, 3, 0, 20, 1); cv.img *= (0.97 + 0.05 * silk)[..., None]
    cv.put(cv.ell(0.62, 0.28, 0.30), cv.mat('e8584a', 'c83a30', 'f07a6a', scale=10, seed=2, contrast=0.4), light=0)
    branch = cv.line([(0.05, 1.0), (0.22, 0.80), (0.38, 0.58), (0.52, 0.40), (0.92, 0.18)], 4.5)
    branch = np.maximum(branch, cv.line([(0.38, 0.58), (0.66, 0.52), (0.90, 0.58)], 2.6))
    branch = np.maximum(branch, cv.line([(0.52, 0.40), (0.44, 0.20), (0.50, 0.07)], 2.0))
    cv.put(branch, cv.mat('4a3226', '2a1a10', '6a4a36', scale=1.5, seed=3, contrast=1.2), light=0.45, soft=cv.s(2), shadow=(1, 1.5, 2, 0.35))
    rnd = random.Random(4)
    for i in range(55):
        x, y = rnd.uniform(0.15, 0.98), rnd.uniform(0.04, 0.68)
        fl = np.zeros((cv.H, cv.W), np.float32)
        for j in range(5):
            a = j / 5 * 2 * math.pi + rnd.uniform(0, 1)
            fl = np.maximum(fl, cv.ell(x + math.cos(a) * 0.022, y + math.sin(a) * 0.011, 0.018, 0.013, a))
        cv.put(fl, cv.mat(rnd.choice(['f6a8c0', 'f290b0', 'fbc8d8']), scale=1, seed=10 + i), light=0.4, soft=cv.s(1), ao=0.1)
        cv.paint(cv.ell(x, y, 0.007), hexc('b8305a'))
    for k_ in range(14): cv.put(cv.ell(rnd.uniform(0.05, 0.95), rnd.uniform(0.70, 0.97), 0.012, 0.007, rnd.uniform(0, 3)), hexc('f6a8c0'), light=0.2, soft=cv.s(0.5), ao=0)
    bird = cv.shape(lambda c, W, H: (c.save(), c.translate(0.34 * W, 0.60 * H), c.scale(W / 100, W / 100), c.arc(0, 0, 5, 0, 6.3), c.restore(), c.fill()))
    cv.put(bird, cv.mat('6a7a9a', '3a4a6a', '9aaac8', scale=1, seed=5), light=0.5, soft=cv.s(1.5), shadow=(0.6, 0.8, 1))
    cv.put(cv.ell(0.365, 0.585, 0.025), hexc('6a7a9a'), light=0.5, soft=cv.s(1)); cv.paint(cv.ell(0.33, 0.615, 0.03, 0.015), hexc('f0d8c0'))
    cv.paint(cv.poly([(0.385, 0.585), (0.41, 0.59), (0.385, 0.595)]), hexc('e8a83a'))
    cv.put(cv.rect(0.08, 0.86, 0.09, 0.055, 0.005), cv.mat('c83a3a', scale=1, seed=6), light=0.2)

# ---------------------------------------------------------------- abstract & minimal (printed / painted on real surfaces)
def bauhaus(cv):
    cv.fill(cv.mat('f1e9da', 'd8ccb4', 'fffaf0', scale=3, seed=1, contrast=0.3))
    for m, col in ((cv.ell(0.36, 0.40, 0.22), 'd95a3a'), (cv.rect(0.52, 0.12, 0.30, 0.42), '2f5a8a'),
                   (cv.shape(lambda c, W, H: (c.move_to(0.12 * W, 0.92 * H), c.arc(0.40 * W, 0.92 * H, 0.28 * W, math.pi, 2 * math.pi), c.close_path(), c.fill())), 'f0b83a'),
                   (cv.rect(0.66, 0.62, 0.02, 0.30), '1e1e22'), (cv.rect(0.58, 0.70, 0.22, 0.02), '1e1e22'), (cv.ell(0.80, 0.82, 0.06), '1e1e22')):
        cv.paint(m, cv.mat(col, scale=1.2, seed=int(col, 16) % 100, contrast=0.35))   # screen-printed: slightly uneven ink
    cv.img *= (0.97 + 0.05 * value_noise(cv.H, cv.W, 0.8 * SS, 9, 2))[..., None]

def line_art(cv, which):
    cv.fill(cv.mat('fbf8f2', 'e8e2d6', 'ffffff', scale=3, seed=1, contrast=0.3))
    ink = hexc('22222a')
    def L(pts, w=0.9): cv.paint(cv.line(pts, w) * 0.92, ink)
    if which == 'apple':
        L([(0.0, 0.48), (0.18, 0.46), (0.30, 0.50)])
        L([(0.30, 0.50), (0.22, 0.62), (0.28, 0.80), (0.5, 0.84), (0.72, 0.80), (0.78, 0.60), (0.68, 0.47), (0.5, 0.52), (0.38, 0.47), (0.30, 0.50)])
        L([(0.5, 0.52), (0.52, 0.38), (0.57, 0.32)]); L([(0.53, 0.42), (0.68, 0.34), (0.78, 0.38), (0.64, 0.44), (0.53, 0.42)])
        L([(0.78, 0.60), (0.9, 0.52), (1.0, 0.52)])
    elif which == 'lemon':
        L([(0.0, 0.30), (0.30, 0.26), (0.48, 0.20)])
        for (x, y) in [(0.40, 0.48), (0.64, 0.42), (0.52, 0.70)]:
            L([(x, y - 0.11), (x + 0.12, y - 0.05), (x + 0.12, y + 0.07), (x, y + 0.12), (x - 0.12, y + 0.05), (x - 0.11, y - 0.07), (x, y - 0.11)])
        L([(0.48, 0.20), (0.52, 0.32), (0.64, 0.31)]); L([(0.64, 0.31), (0.85, 0.28), (1.0, 0.30)])
    else:
        L([(0.0, 0.42), (0.2, 0.42), (0.30, 0.44)])
        for (x, y) in [(0.40, 0.56), (0.62, 0.52)]:
            L([(x - 0.11, y - 0.07), (x + 0.11, y - 0.07), (x + 0.09, y + 0.09), (x, y + 0.16), (x - 0.09, y + 0.09), (x - 0.11, y - 0.07)])
            L([(x - 0.10, y - 0.07), (x - 0.06, y - 0.10), (x - 0.03, y - 0.075), (x, y - 0.105), (x + 0.03, y - 0.075), (x + 0.06, y - 0.10), (x + 0.10, y - 0.07)])
            L([(x, y - 0.10), (x + 0.01, y - 0.15)])
        L([(0.72, 0.60), (0.86, 0.50), (1.0, 0.50)])
    cv.paint(blur(cv.ell(0.78, 0.86, 0.05), cv.s(1)) * 0.5, hexc('f2c8a8'))   # a watercolour dot

# ---------------------------------------------------------------- roleplay posters
def wanted(cv):
    paper_bg(cv, 'efdcb2', 2)
    ink = '3a2414'
    cv.text('WANTED', 'Bitter', 15, 0.5, 0.16, ink, maxw=55, shadow=None, light=0.05)
    cv.paint(cv.rect(0.10, 0.20, 0.80, 0.008) + cv.rect(0.10, 0.215, 0.80, 0.004), hexc(ink))
    frame_ = cv.rect(0.16, 0.25, 0.68, 0.42)
    cv.paint(frame_, cv.mat('e2c898', 'b89a68', 'f2dcb0', scale=4, seed=3, contrast=0.4))
    cv.paint(np.clip(cv.rect(0.16, 0.25, 0.68, 0.42) - cv.rect(0.17, 0.255, 0.66, 0.41), 0, 1), hexc(ink))
    # engraved portrait in sepia ink
    sep = lambda base, seed, sc=3: cv.mat(base, '4a3018', 'f2dcb0', scale=sc, seed=seed, contrast=0.7)
    coat = cv.shape(lambda c, W, H: (c.move_to(0.22 * W, 0.67 * H), c.curve_to(0.28 * W, 0.57 * H, 0.72 * W, 0.57 * H, 0.78 * W, 0.67 * H), c.close_path(), c.fill()))
    cv.put(coat, sep('6a4a2e', 4), light=0.3, soft=cv.s(3))
    face = cv.shape(lambda c, W, H: (c.move_to(0.5 * W, 0.35 * H), c.curve_to(0.62 * W, 0.35 * H, 0.64 * W, 0.45 * H, 0.62 * W, 0.53 * H),
                                     c.curve_to(0.60 * W, 0.60 * H, 0.54 * W, 0.62 * H, 0.5 * W, 0.62 * H), c.curve_to(0.46 * W, 0.62 * H, 0.40 * W, 0.60 * H, 0.38 * W, 0.53 * H),
                                     c.curve_to(0.36 * W, 0.45 * H, 0.38 * W, 0.35 * H, 0.5 * W, 0.35 * H), c.close_path(), c.fill()))
    cv.put(face, sep('d8b088', 5, 6), light=0.6, soft=cv.s(4), ao=0.35)
    band = cv.shape(lambda c, W, H: (c.move_to(0.37 * W, 0.51 * H), c.curve_to(0.45 * W, 0.535 * H, 0.55 * W, 0.535 * H, 0.63 * W, 0.51 * H),
                                     c.line_to(0.62 * W, 0.57 * H), c.curve_to(0.56 * W, 0.63 * H, 0.44 * W, 0.63 * H, 0.38 * W, 0.57 * H), c.close_path(), c.fill()))
    cv.put(band, sep('8a3a22', 6, 2), light=0.4, soft=cv.s(2))
    for k_ in range(4): cv.paint(cv.ell(0.42 + k_ * 0.055, 0.565, 0.008), hexc('f0d8b0'))
    for ex in (0.455, 0.545):
        cv.paint(cv.ell(ex, 0.455, 0.022, 0.011), hexc('f4e4c8')); cv.paint(cv.ell(ex, 0.455, 0.009), hexc('1a1008'))
    cv.paint(cv.line([(0.42, 0.425), (0.48, 0.432)], 0.9) + cv.line([(0.52, 0.432), (0.58, 0.425)], 0.9), hexc('2a1a10'))
    cv.paint(cv.line([(0.5, 0.46), (0.51, 0.50), (0.495, 0.505)], 0.6) * 0.7, hexc('6a4020'))
    hat = cv.shape(lambda c, W, H: (c.move_to(0.22 * W, 0.385 * H), c.curve_to(0.36 * W, 0.355 * H, 0.64 * W, 0.355 * H, 0.78 * W, 0.385 * H),
                                    c.curve_to(0.70 * W, 0.37 * H, 0.66 * W, 0.36 * H, 0.65 * W, 0.34 * H), c.curve_to(0.65 * W, 0.27 * H, 0.35 * W, 0.27 * H, 0.35 * W, 0.34 * H),
                                    c.curve_to(0.34 * W, 0.36 * H, 0.30 * W, 0.37 * H, 0.22 * W, 0.385 * H), c.close_path(), c.fill()))
    cv.put(hat, sep('4a2e1a', 7), light=0.5, soft=cv.s(3), shadow=(0.6, 1, 1.5, 0.4))
    cv.paint(cv.rect(0.35, 0.325, 0.30, 0.015), hexc('a8865a'))
    xx, yy = cv.grid()
    hatch = ((np.sin((xx + yy) * 260) > 0.6) * frame_ * 0.12)
    cv.img *= (1 - hatch)[..., None]
    cv.ribbon(0.5, 0.75, 0.62, 0.075, '7a2a1a', 'REWARD', font='Bitter', size=5.2)
    cv.text('$500', 'Bitter', 13, 0.5, 0.94, '8a2a1a', maxw=44, shadow=None, light=0.05)
    cv.put(cv.ell(0.82, 0.30, 0.02), hexc('2a1a10'), light=0, shadow=(0, 0, 1.5, 0.4))

def missing_cat(cv):
    paper_bg(cv, 'fbf6ea', 3, aged=False)
    cv.put(cv.rect(0, 0, 1, 0.20), cv.mat('d8343e', '9a1e26', 'f05a60', scale=6, seed=4, contrast=0.4), light=0.1)
    cv.text('MISSING', 'Archivo Black', 11, 0.5, 0.155, 'ffffff', maxw=54, shadow=(0.3, 0.4, 0.4, 0.3))
    photo = cv.rect(0.14, 0.24, 0.72, 0.46)
    cv.put(photo, hexc('fbfbf8'), light=0.1, shadow=(1.2, 1.6, 2, 0.45))
    pic = cv.rect(0.19, 0.27, 0.62, 0.32)
    cv.paint(pic, cv.grad([(0, 'b0c8d8'), (0.6, 'd8d0c0'), (1, 'b8a888')]))
    body = cv.ell(0.50, 0.58, 0.20, 0.10); cv.paint(body * pic, hexc('1e1e22'))
    head = cv.ell(0.50, 0.44, 0.13, 0.11)
    ears = np.maximum(cv.poly([(0.39, 0.44), (0.40, 0.31), (0.47, 0.37)]), cv.poly([(0.61, 0.44), (0.60, 0.31), (0.53, 0.37)]))
    cat = np.clip(head + ears, 0, 1) * pic
    fur = streak_noise(cv.H, cv.W, 9, 90, 8, 1)
    cv.put(cat, cv.material(hexc('24242a'), hexc('0e0e10'), hexc('4a4a54'), fur), light=0.45, soft=cv.s(3), ao=0.3)
    for ex in (0.455, 0.545):
        cv.paint(cv.ell(ex, 0.43, 0.025, 0.018), hexc('e8c83a')); cv.paint(cv.ell(ex, 0.43, 0.006, 0.016), hexc('0a0a0a')); cv.paint(cv.ell(ex - 0.008, 0.424, 0.006), hexc('ffffff'))
    cv.paint(blur(cv.ell(0.5, 0.49, 0.045, 0.03), cv.s(1)), hexc('f4f0ea')); cv.paint(cv.poly([(0.49, 0.47), (0.51, 0.47), (0.5, 0.48)]), hexc('e88a9a'))
    for (x, r) in ((0.30, -0.3), (0.70, 0.25)):
        t = cv.shape(lambda c, W, H, x=x, r=r: (c.save(), c.translate(x * W, 0.245 * H), c.rotate(r), c.rectangle(-0.09 * W, -0.018 * H, 0.18 * W, 0.036 * H), c.restore(), c.fill()))
        cv.paint(t * 0.75, hexc('f4ecd0'))
    cv.text('MOCHI', 'Archivo Black', 9, 0.5, 0.785, '26262c', maxw=40, shadow=None, light=0.05)
    for i in range(7):
        x = 0.05 + i * 0.13
        tab = cv.rect(x, 0.83, 0.11, 0.17); cv.put(tab, hexc('fffaf0'), light=0.1, shadow=(0.3, 0.4, 0.6, 0.3))
        cv.paint(cv.rect(x + 0.045, 0.86, 0.025, 0.11) * 0.8, hexc('3a3a40'))

def jazz(cv):
    paper_bg(cv, '1a2236', 4, aged=False)
    for k_ in range(9):
        arc = cv.shape(lambda c, W, H, k_=k_: (c.set_line_width(1.0 * SS), c.arc(0.5 * W, 0.42 * H, (0.12 + k_ * 0.05) * W, math.pi, 2 * math.pi), c.stroke()))
        cv.paint(arc * (0.6 - k_ * 0.05), hexc('e8b84a'))
    cv.put(cv.ell(0.5, 0.42, 0.10), cv.mat('e8b84a', 'a87a2a', 'fff0a0', scale=3, seed=2), light=0.3)
    brass = cv.mat('d8a83a', '7a5a14', 'fff0b0', scale=1.2, seed=3, contrast=1.3)
    sax = cv.line([(0.40, 0.12), (0.43, 0.20), (0.47, 0.40), (0.48, 0.60), (0.44, 0.70), (0.56, 0.74), (0.64, 0.62)], 4.2)
    bell = cv.ell(0.66, 0.58, 0.07, 0.05, -0.7)
    cv.put(np.maximum(sax, bell), brass, light=0.7, soft=cv.s(2.5), ao=0.3, shadow=(1, 1.5, 2, 0.5))
    cv.paint(cv.ell(0.66, 0.58, 0.04, 0.025, -0.7), hexc('2a1a0a'))
    for k_ in range(6): cv.put(cv.ell(0.485 - k_ * 0.003, 0.30 + k_ * 0.06, 0.013), hexc('f2e2b0'), light=0.5, soft=cv.s(0.6))
    for (x, y) in [(0.20, 0.20), (0.80, 0.26), (0.24, 0.52), (0.78, 0.50)]:
        cv.paint(cv.ell(x, y, 0.025, 0.018, -0.3) + cv.rect(x + 0.018, y - 0.10, 0.008, 0.10), hexc('e8b84a'))
    cv.text('JAZZ', 'Anton', 22, 0.5, 0.88, 'f6e6c0', maxw=46, weight=cairo.FONT_WEIGHT_NORMAL)
    cv.ribbon(0.5, 0.94, 0.62, 0.06, 'b8303a', 'SATURDAY', size=4.5)

def travel(cv):
    paper_bg(cv, 'fde6b8', 5, aged=False)
    cv.paint(cv.rect(0, 0, 1, 0.5), cv.grad([(0, 'f4a878'), (1, 'fde6b8')], x0=0, y0=0, x1=0, y1=0.5))
    cv.glow(0.5, 0.45, 0.35, 'fff6d0', 0.6)
    cv.put(cv.ell(0.5, 0.45, 0.20), cv.grad([(0, 'fff3c0'), (1, 'ffc870')], x0=0, y0=0.3, x1=0, y1=0.55), light=0)
    for i, (y, col) in enumerate([(0.50, '3aa0b8'), (0.56, '2a88a8'), (0.62, '1e7098')]):
        cv.paint(cv.rect(0, y, 1, 0.07), cv.mat(col, scale=3, seed=10 + i, contrast=0.5))
    xx, yy = cv.grid()
    sparkle = (value_noise(cv.H, cv.W, 1 * SS, 7, 1) > 0.78) * (yy > 0.5) * (yy < 0.69) * (np.abs(xx - 0.5) < 0.2)
    cv.paint(sparkle.astype(np.float32) * 0.6, hexc('fff6d0'))
    sail = cv.poly([(0.66, 0.52), (0.66, 0.41), (0.72, 0.51)]); cv.put(sail, hexc('fbf6ea'), light=0.3)
    cv.put(cv.poly([(0.62, 0.52), (0.74, 0.52), (0.72, 0.55), (0.64, 0.55)]), hexc('8a4a2a'), light=0.2)
    sand = cv.rect(0, 0.68, 1, 0.32); cv.put(sand, cv.mat('f2dcae', 'd8b880', 'fff0d0', scale=1, seed=12, contrast=0.8), light=0)
    trunk = cv.line([(0.20, 0.96), (0.17, 0.76), (0.24, 0.52)], 3.0)
    cv.put(trunk, cv.mat('7a5432', '4a3018', 'a8805a', scale=1, seed=13, contrast=1.2), light=0.5, soft=cv.s(1.5), shadow=(1.5, 1, 2, 0.35))
    for j in range(7):
        a = -math.pi + j * 0.5
        fr = cv.line([(0.24, 0.52), (0.24 + math.cos(a) * 0.12, 0.52 + math.sin(a) * 0.05 + 0.02), (0.24 + math.cos(a) * 0.20, 0.57 + abs(math.sin(a)) * 0.03)], 2.4)
        cv.put(fr, cv.mat('2f8a4a', '1a5a2a', '5ab060', scale=1, seed=20 + j), light=0.4, soft=cv.s(1))
    pole = cv.rect(0.737, 0.70, 0.008, 0.14); cv.put(pole, hexc('6a4a2a'), light=0.2)
    umb = cv.shape(lambda c, W, H: (c.move_to(0.60 * W, 0.72 * H), c.curve_to(0.64 * W, 0.62 * H, 0.84 * W, 0.62 * H, 0.88 * W, 0.72 * H), c.close_path(), c.fill()))
    stripes = ((np.floor((xx - 0.6) * 30) % 2) == 0)[..., None]
    cv.put(umb, np.where(stripes, hexc('e86a5a'), hexc('fbf6ea')), light=0.4, soft=cv.s(3), shadow=(1, 2, 3, 0.35))
    cv.text('VISIT', 'Archivo Black', 8, 0.5, 0.14, 'ffffff', maxw=32, outline='c85a3a')
    cv.put(cv.rect(0, 0.84, 1, 0.16), cv.mat('c85a3a', scale=4, seed=30, contrast=0.4), light=0)
    cv.text('LITTLELIA', 'Archivo Black', 9, 0.5, 0.955, 'fff3dc', maxw=56, shadow=(0.3, 0.4, 0.4, 0.3))

def movie(cv):
    cv.fill(cv.grad([(0, '1e0a18'), (1, '4a1422')]))
    xx, yy = cv.grid()
    for sx in (0, 1):
        x0 = 0.0 if sx == 0 else 0.80
        cur = cv.rect(x0, 0, 0.20, 1)
        folds = 0.55 + 0.45 * np.cos((xx - x0) * 2 * math.pi * 5) ** 2
        cv.paint(cur, cv.mat('a8203a', '3a0810', 'e0506a', scale=4, seed=sx, contrast=0.5) * folds[..., None])
    for k_ in range(2):
        x = 0.3 + k_ * 0.4
        beam = cv.poly([(x, 0), (x + 0.06, 0), (0.5 + (k_ - 0.5) * 0.3, 0.75), (0.5 + (k_ - 0.5) * 0.1, 0.75)])
        cv.paint(blur(beam, cv.s(3)) * 0.14, hexc('fff0c0'))
    rim = cv.ell(0.5, 0.34, 0.28); cv.put(rim, cv.mat('d8a83a', '7a5a14', 'fff0a0', scale=1.5, seed=3, contrast=1.3), light=0.6, soft=cv.s(5), shadow=(2, 3, 4, 0.5))
    face = cv.ell(0.5, 0.34, 0.24); cv.put(face, cv.mat('f8eed4', 'd8ccb0', 'ffffff', scale=4, seed=4, contrast=0.4), light=0.3, soft=cv.s(8), ao=0.35)
    for t in range(12):
        a = t / 12 * 2 * math.pi
        cv.paint(cv.line([(0.5 + math.cos(a) * 0.19, 0.34 + math.sin(a) * 0.19 * cv.W / cv.H), (0.5 + math.cos(a) * 0.22, 0.34 + math.sin(a) * 0.22 * cv.W / cv.H)], 1.0), hexc('3a1a1a'))
    hands = np.maximum(cv.line([(0.5, 0.34), (0.5, 0.21)], 1.6), cv.line([(0.5, 0.34), (0.60, 0.39)], 1.6))
    cv.put(hands, hexc('2a1010'), light=0, shadow=(0.4, 0.6, 0.6, 0.4))
    for x in (0.40, 0.60):
        cv.paint(cv.ell(x, 0.64, 0.045) + cv.poly([(x - 0.08, 0.82), (x - 0.05, 0.68), (x + 0.05, 0.68), (x + 0.08, 0.82)]), hexc('0c0408'))
    cv.text('VELVET', 'Bitter', 9, 0.5, 0.855, 'f2d28a', maxw=38)
    cv.text('CLOCK', 'Bitter', 9, 0.5, 0.93, 'f2d28a', maxw=38)

def chalk_menu(cv):
    cv.fill(cv.mat('2a3a32', '1a2620', '3a4a40', scale=10, seed=1, contrast=0.5))
    dust = value_noise(cv.H, cv.W, 20 * SS, 2, 3) * 0.12
    cv.img = cv.img * (1 - dust[..., None]) + hexc('c8d0c8') * dust[..., None]
    chalk = hexc('eeebe2')
    grain = (value_noise(cv.H, cv.W, 0.4 * SS, 3, 1) > 0.3).astype(np.float32)
    def C(m, col=chalk, a=0.92): cv.paint(m * grain * a, col)
    C(cv.text_mask('Menu', 'TeX Gyre Chorus', 13, 0.5 * cv.tw, 0.25 * cv.th, weight=cairo.FONT_WEIGHT_NORMAL, maxw=40))
    C(cv.line([(0.32, 0.30), (0.68, 0.30)], 0.6), a=0.6)
    for (x, kind), pr in zip([(0.20, 'cup'), (0.50, 'croissant'), (0.80, 'cake')], ['3', '2', '4']):
        y = 0.56
        if kind == 'cup':
            C(cv.line([(x - 0.07, y - 0.08), (x + 0.07, y - 0.08), (x + 0.05, y + 0.08), (x - 0.05, y + 0.08), (x - 0.07, y - 0.08)], 1.0))
            C(cv.shape(lambda c, W, H, x=x, y=y: (c.set_line_width(1.0 * SS), c.arc((x + 0.08) * W, y * H, 0.03 * W, -math.pi / 2, math.pi / 2), c.stroke())))
            for k_ in range(2): C(cv.line([(x - 0.02 + k_ * 0.04, y - 0.12), (x - 0.03 + k_ * 0.04, y - 0.18), (x - 0.01 + k_ * 0.04, y - 0.22)], 0.7), a=0.7)
        elif kind == 'croissant':
            C(cv.line([(x - 0.10, y + 0.04), (x - 0.06, y - 0.08), (x + 0.06, y - 0.08), (x + 0.10, y + 0.04), (x, y + 0.08), (x - 0.10, y + 0.04)], 1.1), hexc('f4c8a0'))
            for k_ in range(3): C(cv.line([(x - 0.04 + k_ * 0.04, y - 0.07), (x - 0.03 + k_ * 0.04, y + 0.06)], 0.6), hexc('f4c8a0'), 0.8)
        else:
            C(cv.line([(x - 0.08, y + 0.08), (x + 0.08, y + 0.08), (x + 0.08, y - 0.04), (x - 0.08, y - 0.04), (x - 0.08, y + 0.08)], 1.0))
            C(cv.line([(x - 0.08, y), (x - 0.04, y + 0.02), (x, y), (x + 0.04, y + 0.02), (x + 0.08, y)], 0.8), hexc('f4a0b0'))
            C(cv.ell(x, y - 0.08, 0.02), hexc('e85a6a'))
        C(cv.text_mask(pr, 'Archivo Black', 8, x * cv.tw, 0.88 * cv.th, maxw=8), hexc('f4c8a0'))

def city_map(cv):
    paper_bg(cv, 'efe2c2', 6)
    xx, yy = cv.grid()
    sea = cv.shape(lambda c, W, H: (c.move_to(0, 0.72 * H), c.curve_to(0.3 * W, 0.66 * H, 0.6 * W, 0.88 * H, W, 0.76 * H), c.line_to(W, H), c.line_to(0, H), c.close_path(), c.fill()))
    cv.paint(sea * 0.85, cv.mat('8cc0cc', '5a90a0', 'b8dce0', scale=4, seed=7, contrast=0.5))
    river = cv.line([(0.45, 0.0), (0.40, 0.25), (0.48, 0.50), (0.42, 0.74)], 3.2); cv.paint(river * 0.85, hexc('8cc0cc'))
    for pts in [[(0, 0.40), (0.3, 0.42), (0.6, 0.35), (1, 0.38)], [(0.15, 0.05), (0.2, 0.70)], [(0.72, 0.05), (0.76, 0.72)]]:
        cv.paint(cv.line(pts, 2.6), hexc('fbf6ea')); cv.paint(cv.line(pts, 0.5) * 0.7, hexc('c8a878'))
    rnd = random.Random(5)
    for i in range(46):
        x, y = rnd.uniform(0.04, 0.94), rnd.uniform(0.06, 0.66)
        if abs(x - 0.44) < 0.05 or abs(y - 0.40) < 0.04 or abs(x - 0.17) < 0.03 or abs(x - 0.74) < 0.03: continue
        cv.put(cv.rect(x, y, 0.026, 0.04), hexc('f6ead2'), light=0.2, shadow=(0.4, 0.5, 0.5, 0.3))
        cv.paint(cv.rect(x, y, 0.026, 0.016), hexc(rnd.choice(['c8483a', '3a6ab0', '4a8a4a', 'd8983a'])))
    cv.paint(cv.ell(0.60, 0.18, 0.06) * 0.9, cv.mat('8ab87a', scale=1, seed=8))
    for k_ in range(6): cv.put(cv.ell(0.56 + k_ * 0.015, 0.16 + (k_ % 2) * 0.04, 0.012), hexc('4a8a4a'), light=0.4, soft=cv.s(0.8))
    cv.put(cv.rect(0.30, 0.84, 0.40, 0.13), cv.mat('fbf2dc', scale=3, seed=9, contrast=0.3), light=0.1, shadow=(0.5, 0.8, 1, 0.3))
    cv.paint(np.clip(cv.rect(0.30, 0.84, 0.40, 0.13) - cv.rect(0.305, 0.85, 0.39, 0.11), 0, 1), hexc('5a4430'))
    cv.text('LITTLELIA', 'Archivo Black', 6, 0.5, 0.94, '5a4430', maxw=34, shadow=None, light=0)
    cv.paint(cv.poly([(0.92, 0.04), (0.935, 0.12), (0.92, 0.20), (0.905, 0.12)]), hexc('a83a2a'))
    cv.paint(cv.poly([(0.88, 0.12), (0.92, 0.105), (0.96, 0.12), (0.92, 0.135)]), hexc('5a4430'))

def arthouse_real(cv):
    # oil on canvas: big colour fields with visible brush texture
    cv.fill(cv.mat('1a1830', '0c0c18', '2a2440', scale=8, seed=1))
    rnd = random.Random(4)
    cols = ['e84a5f', 'ff847c', 'fecea8', '2a9d8f', 'e9c46a', '7a5cc3', 'f4a261']
    cv.put(cv.ell(0.62, 0.38, 0.26), cv.mat('e84a5f', scale=2, seed=2, contrast=0.8), light=0.2, soft=cv.s(6))
    cv.put(cv.ell(0.62, 0.38, 0.17), cv.mat('fecea8', scale=2, seed=3, contrast=0.8), light=0.2, soft=cv.s(6))
    cv.put(cv.ell(0.30, 0.66, 0.20), cv.mat('2a9d8f', scale=2, seed=4, contrast=0.8), light=0.2, soft=cv.s(6))
    for i in range(10):
        x, y, a = rnd.random(), rnd.random(), rnd.uniform(0, math.pi)
        bar = cv.shape(lambda c, W, H, x=x, y=y, a=a: (c.save(), c.translate(x * W, y * H), c.rotate(a), c.rectangle(-0.22 * W, -0.025 * W, 0.44 * W, 0.05 * W), c.restore(), c.fill()))
        cv.put(bar * 0.9, cv.mat(rnd.choice(cols), scale=1.5, seed=10 + i, contrast=0.8), light=0.25, soft=cv.s(2), ao=0.1)
    for i in range(5): cv.paint(cv.line([(rnd.random(), rnd.random()) for _ in range(5)], 1.4) * 0.9, hexc('fbf8f2'))
    for i in range(14): cv.put(cv.ell(rnd.random(), rnd.random(), rnd.uniform(0.008, 0.02)), hexc(rnd.choice(cols)), light=0.3, soft=cv.s(0.6))

# ---------------------------------------------------------------- registry and rendering
DRAW = {
    'lemons': lambda cv: lemons(cv, 0), 'grapefruit': lambda cv: lemons(cv, 1), 'cocktail': cocktail,
    'baroque_still_life': still_life, 'bakery_ad': bakery, 'ice_cream_ad': ice_cream, 'help_wanted': coffee_top, 'for_rent': for_rent,
    'pearl_girl': pearl_girl, 'sunset': sunset, 'mountain_lake': mountain_lake, 'misty_forest': misty_forest, 'cherry_scroll': cherry,
    'bauhaus': bauhaus, 'line_apple': lambda cv: line_art(cv, 'apple'), 'line_lemon': lambda cv: line_art(cv, 'lemon'),
    'line_strawberry': lambda cv: line_art(cv, 'strawberry'), 'wanted': wanted, 'missing_cat': missing_cat, 'jazz_poster': jazz,
    'travel_poster': travel, 'movie_poster': movie, 'chalk_menu': chalk_menu, 'city_map': city_map, 'arthouse': arthouse_real,
}
OLD_MASTERS = {'starry_night', 'great_wave', 'water_lilies', 'sunflowers', 'the_cry'}

def render(entry, seed):
    pid, w, h, fr, title, author, fn = entry
    if pid == 'cat_portrait':
        return cat_portrait_natural()
    if pid in OLD_MASTERS:
        img = old.render(entry, seed)                      # painterly already; add canvas relief and varnish
        a = np.asarray(img, np.float32)
        n = len(pkit.FRAMES[fr]) if pkit.FRAMES.get(fr) else 2
        inner = a[n:-n, n:-n]
        a[n:-n, n:-n] = impasto(inner, 0.25, seed)
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    cv = R(w, h)
    DRAW[pid](cv)
    a = cv.finish(warm=0.06 if fr in ('gold', 'walnut') else 0.04, grain=2.0, seed=seed)
    a = pkit.frame(a, fr, seed)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def main():
    A = 'src/main/resources/assets/cozybillboards/textures/painting'
    images = {}
    only = [a for a in sys.argv[1:] if not a.startswith('--') and not a.endswith('.png')]
    for i, e in enumerate(old.PAINTINGS):
        if only and e[0] not in only: continue
        img = render(e, 1000 + i)
        img.save(f'{A}/{e[0]}.png'); images[e[0]] = img
    if '--sheet' in sys.argv:
        out = sys.argv[sys.argv.index('--sheet') + 1]
        Z = 3; pad = 10; maxw = 1400; x = y = pad; rowh = 0; places = []
        for pid, im in images.items():
            w_, h_ = im.width * Z, im.height * Z
            if x + w_ > maxw: x = pad; y += rowh + pad; rowh = 0
            places.append((pid, x, y)); x += w_ + pad; rowh = max(rowh, h_)
        sheet = Image.new('RGB', (maxw, y + rowh + pad), (226, 222, 214))
        for pid, x, y in places:
            sheet.paste(images[pid].resize((images[pid].width * Z, images[pid].height * Z), Image.NEAREST), (x, y))
        sheet.save(out)

if __name__ == '__main__':
    main()
