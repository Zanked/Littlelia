"""Billboards and animated screen ads in the MiniaTuria-like realistic manner. Run from the repo root."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageFilter
from real import R, hexc, blur, value_noise, streak_noise, SS
from real_paintings import citrus_slice, leaf
from real_samples import pizza_billboard

OUT = 'src/main/resources/assets/cozybillboards/textures/ad'

def stars(cv, n, seed, twinkle=0):
    rnd = random.Random(seed)
    for i in range(n):
        x, y = rnd.random(), rnd.random() * 0.7
        a = 0.5 + 0.5 * math.sin(i * 1.7 + twinkle)
        cv.paint(cv.ell(x, y, rnd.uniform(0.002, 0.004)) * a, hexc('fff6d8'))

def moon(cv, x, y, r):
    cv.glow(x, y, r * 3, 'fff2c8', 0.35)
    cv.put(cv.ell(x, y, r), cv.mat('fff0c8', 'd8c89a', 'ffffff', scale=2, seed=3, contrast=0.6), light=0.3, soft=cv.s(2), ao=0.2)

def soft_cloud(cv, x, y, s, seed, col='ffffff', shade='b8cce0'):
    rnd = random.Random(seed)
    m = np.zeros((cv.H, cv.W), np.float32)
    for k in range(7):
        m = np.maximum(m, cv.ell(x + rnd.uniform(-1, 1) * s, y + rnd.uniform(-0.3, 0.3) * s * cv.W / cv.H, s * rnd.uniform(0.35, 0.6)))
    m = blur(m, cv.s(1.2))
    xx, yy = cv.grid()
    under = np.clip((yy - y) / (s * cv.W / cv.H) + 0.3, 0, 1)[..., None]
    cv.paint(m, hexc(col) * (1 - under * 0.5) + hexc(shade) * under * 0.5)

def black_cat(cv, x, y, s, seed=9):
    """A sitting black cat, centred on its head at (x, y); s = head radius as a fraction of the width."""
    fur = streak_noise(cv.H, cv.W, seed, 90, 8, 1)
    furmat = cv.material(hexc('26262c'), hexc('0e0e10'), hexc('56566a'), fur)
    k = cv.W / cv.H
    body = cv.ell(x, y + s * 1.9 * k, s * 1.5, s * 1.3)
    head = cv.ell(x, y, s, s * 0.88)
    ears = np.maximum(cv.poly([(x - s * 0.85, y - s * 0.1 * k), (x - s * 0.75, y - s * 1.15 * k), (x - s * 0.2, y - s * 0.7 * k)]),
                      cv.poly([(x + s * 0.85, y - s * 0.1 * k), (x + s * 0.75, y - s * 1.15 * k), (x + s * 0.2, y - s * 0.7 * k)]))
    sil = np.clip(body + head + ears, 0, 1)
    cv.put(sil, furmat, light=0.45, soft=cv.s(4), ao=0.35, shadow=(2, 3, 4, 0.45))
    for sx in (-1, 1):
        cv.paint(cv.poly([(x + sx * s * 0.72, y - s * 0.25 * k), (x + sx * s * 0.68, y - s * 0.95 * k), (x + sx * s * 0.32, y - s * 0.62 * k)]) * 0.8, hexc('c87a88'))
        ex = x + sx * s * 0.38
        cv.paint(cv.ell(ex, y - s * 0.05 * k, s * 0.24, s * 0.18), hexc('e8c83a'))
        cv.paint(cv.ell(ex, y - s * 0.05 * k, s * 0.05, s * 0.17), hexc('0a0a0a'))
        cv.paint(cv.ell(ex - s * 0.08, y - s * 0.12 * k, s * 0.05), hexc('ffffff'))
    cv.paint(blur(cv.ell(x, y + s * 0.42 * k, s * 0.34, s * 0.22), cv.s(1)), hexc('f4f0ea'))
    cv.paint(cv.poly([(x - s * 0.1, y + s * 0.3 * k), (x + s * 0.1, y + s * 0.3 * k), (x, y + s * 0.42 * k)]), hexc('e88a9a'))
    for sx in (-1, 1):
        for j in range(2):
            cv.paint(cv.line([(x + sx * s * 0.3, y + s * (0.45 + j * 0.1) * k), (x + sx * s * 1.3, y + s * (0.35 + j * 0.25) * k)], 0.5) * 0.8, hexc('f4f0ea'))

# ================================================================ billboards (no frame)
def carrot_juice(cv):
    cv.fill(cv.grad([(0, '1a1438'), (1, '3a2160')]))
    stars(cv, 70, 3); moon(cv, 0.88, 0.18, 0.06)
    cv.glow(0.27, 0.55, 0.30, 'ffb840', 0.55)
    for sgn in (-1, 1):
        x0, y0 = 0.27 + sgn * 0.16, 0.08; x1, y1 = 0.27 - sgn * 0.02, 0.92
        car = cv.shape(lambda c, W, H, x0=x0, y0=y0, x1=x1, y1=y1: (c.move_to((x0 - 0.025) * W, y0 * H), c.line_to((x0 + 0.025) * W, y0 * H), c.line_to(x1 * W, y1 * H), c.close_path(), c.fill()))
        cv.put(car, cv.mat('f2c43a', '9a6a14', 'fff6b0', scale=1.2, seed=5 + sgn, contrast=1.3), light=0.7, soft=cv.s(2.5), shadow=(1.5, 2, 2, 0.4))
        for j in range(3): leaf(cv, x0 + (j - 1) * 0.015, y0 - 0.04, 0.03, 0.01, -1.6 + (j - 1) * 0.4, '4a9a3a', seed=20 + j)
    glass = cv.shape(lambda c, W, H: (c.move_to(0.18 * W, 0.28 * H), c.line_to(0.36 * W, 0.28 * H), c.line_to(0.34 * W, 0.90 * H), c.line_to(0.20 * W, 0.90 * H), c.close_path(), c.fill()))
    juice = cv.shape(lambda c, W, H: (c.move_to(0.186 * W, 0.40 * H), c.line_to(0.354 * W, 0.40 * H), c.line_to(0.336 * W, 0.885 * H), c.line_to(0.204 * W, 0.885 * H), c.close_path(), c.fill()))
    cv.paint(glass * 0.3, hexc('ffffff'))
    cv.put(juice, cv.grad([(0, 'f08a1e'), (0.35, 'ffc85a'), (0.7, 'f0921e'), (1, 'c85a14')], x0=0.19, y0=0, x1=0.35, y1=0), light=0.25, soft=cv.s(4), ao=0.2)
    rnd = random.Random(4)
    for k in range(14): cv.paint(cv.ell(rnd.uniform(0.2, 0.34), rnd.uniform(0.45, 0.86), 0.004) * 0.6, hexc('fff0c0'))
    cv.paint(cv.rect(0.205, 0.32, 0.012, 0.55) * 0.55, hexc('ffffff'))
    cv.paint(cv.line([(0.18, 0.28), (0.36, 0.28)], 0.6) * 0.8, hexc('ffffff'))
    straw = cv.line([(0.30, 0.44), (0.33, 0.20), (0.40, 0.12)], 1.4); cv.put(straw, hexc('ff5a6a'), light=0.4, shadow=(0.5, 0.8, 1, 0.3))
    gold = cv.grad([(0, 'fff6b0'), (0.5, 'f2c43a'), (1, 'b8862a')], x0=0, y0=0.2, x1=0, y1=0.62)
    cv.text('GOLDEN', 'Archivo Black', 11, 0.73, 0.34, gold, maxw=44, outline='4a2a10')
    cv.text('CARROT', 'Archivo Black', 11, 0.73, 0.58, gold, maxw=44, outline='4a2a10')
    cv.ribbon(0.73, 0.76, 0.36, 0.16, 'f07a1e', 'JUICE', size=7)

def airliner(cv, px, py, scale=1.0):
    k = scale
    shadow = (1.5, 2.5, 3, 0.25)
    far = cv.poly([(px + 0.20 * k, py + 0.01), (px + 0.27 * k, py + 0.01), (px + 0.20 * k, py + 0.16), (px + 0.16 * k, py + 0.16)])
    cv.put(far, cv.mat('a82a3a', scale=2, seed=1), light=0.3)
    body = cv.shape(lambda c, W, H: (c.move_to((px + 0.04 * k) * W, py * H), c.curve_to((px + 0.10 * k) * W, (py - 0.05) * H, (px + 0.40 * k) * W, (py - 0.05) * H, (px + 0.44 * k) * W, py * H),
                                     c.curve_to((px + 0.40 * k) * W, (py + 0.045) * H, (px + 0.10 * k) * W, (py + 0.045) * H, (px + 0.04 * k) * W, py * H), c.close_path(), c.fill()))
    cv.put(body, cv.grad([(0, 'ffffff'), (0.6, 'e8eef4'), (1, 'a8b4c4')], x0=0, y0=py - 0.05, x1=0, y1=py + 0.05), light=0.3, soft=cv.s(2), shadow=shadow)
    cv.paint(cv.rect(px + 0.08 * k, py + 0.002, 0.32 * k, 0.012), hexc('c83a4a'))
    for j in range(10): cv.paint(cv.ell(px + (0.14 + j * 0.022) * k, py - 0.013, 0.004), hexc('3a5a8a'))
    tail = cv.poly([(px + 0.05 * k, py - 0.01), (px + 0.10 * k, py - 0.01), (px + 0.07 * k, py - 0.16), (px + 0.045 * k, py - 0.16)])
    cv.put(tail, cv.mat('c83a4a', scale=2, seed=2), light=0.35)
    near = cv.poly([(px + 0.19 * k, py + 0.01), (px + 0.27 * k, py + 0.01), (px + 0.32 * k, py - 0.13), (px + 0.29 * k, py - 0.13)])
    cv.put(near, cv.grad([(0, 'e85a6a'), (1, 'a82a3a')], x0=0, y0=py - 0.13, x1=0, y1=py), light=0.35, shadow=shadow)

def cloud_nine(cv, f=0):
    cv.fill(cv.grad([(0, '4a8fd8'), (0.65, 'a8d4f2'), (1, 'ffe2c0')]))
    cv.glow(0.80, 0.86, 0.25, 'fff3c8', 0.7)
    soft_cloud(cv, 0.55, 0.14, 0.04, 1); soft_cloud(cv, 0.93, 0.60, 0.04, 2)
    px = 0.08 + f * 0.05
    trail = cv.line([(px - 0.15, 0.72), (px + 0.0, 0.56), (px + 0.10, 0.48)], 2.4)
    cv.paint(blur(trail, cv.s(1)) * 0.8, hexc('ffffff'))
    airliner(cv, px + 0.06, 0.45)
    for (x, s, sd) in [(0.12, 0.07, 3), (0.38, 0.08, 4), (0.64, 0.07, 5), (0.92, 0.08, 6)]: soft_cloud(cv, x, 0.95, s, sd)
    cv.text('CLOUD NINE', 'Archivo Black', 13, 0.73, 0.36, 'ffffff', maxw=60, outline='1e3a6a')
    cv.ribbon(0.73, 0.55, 0.34, 0.15, 'c83a4a', 'AIRLINES', size=6)

def mochi_food(cv):
    cv.fill(cv.grad([(0, 'fbd8e2'), (1, 'f2b8c8')]))
    xx, yy = cv.grid()
    dots = ((np.hypot((xx * 8) % 1 - 0.5, (yy * 8) % 1 - 0.5) < 0.12)).astype(np.float32)
    cv.paint(dots * 0.35, hexc('ffffff'))
    cv.glow(0.5, 0.6, 0.45, 'ffffff', 0.4)
    black_cat(cv, 0.5, 0.48, 0.20)
    tin = cv.rect(0.28, 0.76, 0.44, 0.24, 0.02)
    cv.put(tin, cv.grad([(0, '8a94a0'), (0.4, 'f4f8fc'), (1, '6a7484')], x0=0.28, y0=0, x1=0.72, y1=0), light=0.3, shadow=(2, 3, 3, 0.45))
    cv.put(cv.rect(0.28, 0.80, 0.44, 0.17), cv.mat('3a6ac8', '1e3a8a', '6a9ae8', scale=3, seed=4, contrast=0.6), light=0.3)
    fish = cv.ell(0.48, 0.885, 0.07, 0.035)
    fish = np.maximum(fish, cv.poly([(0.54, 0.885), (0.60, 0.85), (0.60, 0.92)]))
    cv.put(fish, cv.mat('ffb45a', 'c87a20', 'ffe0a0', scale=1, seed=5), light=0.5, soft=cv.s(1.5))
    for sx in (-1, 1): cv.put(cv.ell(0.5 + sx * 0.13, 0.77, 0.06, 0.035), cv.material(hexc('26262c'), hexc('0e0e10'), hexc('56566a'), streak_noise(cv.H, cv.W, 12, 90, 8, 1)), light=0.4, soft=cv.s(2))
    cv.ribbon(0.5, 0.11, 0.62, 0.15, 'c8304e', 'MOCHI', size=8)
    badge = np.zeros((cv.H, cv.W), np.float32)
    pts = []
    for i in range(24):
        a = i * math.pi / 12; r = 0.12 if i % 2 == 0 else 0.095
        pts.append((0.84 + math.cos(a) * r, 0.36 + math.sin(a) * r * cv.W / cv.H))
    badge = cv.poly(pts)
    cv.put(badge, cv.mat('ffd23a', 'd8a020', 'fff09a', scale=2, seed=6, contrast=0.5), light=0.35, soft=cv.s(2), shadow=(1, 1.5, 2, 0.4))
    cv.text('NEW!', 'Archivo Black', 6, 0.84, 0.385, 'c8304e', maxw=11, shadow=None, light=0.05)

def tooth_shape(c, W, H, dx=0.0, dy=0.0):
    c.move_to((0.12 + dx) * W, (0.24 + dy) * H)
    c.curve_to((0.12 + dx) * W, (0.04 + dy) * H, (0.38 + dx) * W, (0.04 + dy) * H, (0.38 + dx) * W, (0.24 + dy) * H)
    c.curve_to((0.40 + dx) * W, (0.58 + dy) * H, (0.36 + dx) * W, (0.92 + dy) * H, (0.31 + dx) * W, (0.92 + dy) * H)
    c.curve_to((0.28 + dx) * W, (0.92 + dy) * H, (0.27 + dx) * W, (0.66 + dy) * H, (0.25 + dx) * W, (0.66 + dy) * H)
    c.curve_to((0.23 + dx) * W, (0.66 + dy) * H, (0.22 + dx) * W, (0.92 + dy) * H, (0.19 + dx) * W, (0.92 + dy) * H)
    c.curve_to((0.14 + dx) * W, (0.92 + dy) * H, (0.10 + dx) * W, (0.58 + dy) * H, (0.12 + dx) * W, (0.24 + dy) * H); c.close_path(); c.fill()

def dentist(cv):
    cv.fill(cv.grad([(0, 'e6fbf8'), (1, '8ed8d8')], x0=0, y0=0, x1=1, y1=1))
    cv.glow(0.25, 0.5, 0.35, 'ffffff', 0.7)
    tooth = cv.shape(tooth_shape)
    cv.put(tooth, cv.mat('fbfdff', 'b8ccd8', 'ffffff', scale=6, seed=2, contrast=0.4), light=0.7, soft=cv.s(6), ao=0.4, shadow=(2, 3, 4, 0.35))
    cv.paint(blur(cv.ell(0.18, 0.22, 0.03, 0.06, 0.3), cv.s(1)) * 0.9, hexc('ffffff'))
    gem = cv.poly([(0.295, 0.22), (0.31, 0.16), (0.35, 0.16), (0.365, 0.22), (0.33, 0.29)])
    cv.put(gem, cv.grad([(0, 'd8ffff'), (0.5, '3ad0e8'), (1, '1a80a0')], x0=0.3, y0=0.16, x1=0.36, y1=0.29), light=0.4, soft=cv.s(1), shadow=(0.6, 0.8, 1, 0.4))
    cv.paint(cv.poly([(0.31, 0.16), (0.33, 0.22), (0.295, 0.22)]) * 0.6, hexc('ffffff'))
    for (x, y, s) in [(0.40, 0.10, 0.025), (0.06, 0.30, 0.018), (0.44, 0.62, 0.015)]:
        sp = np.maximum(cv.ell(x, y, s, s * 0.15), cv.ell(x, y, s * 0.15, s))
        cv.paint(blur(sp, cv.s(0.3)), hexc('ffffff'))
    cv.text('DIAMOND', 'Archivo Black', 11, 0.72, 0.36, '1e6a80', maxw=44, outline='ffffff')
    cv.ribbon(0.72, 0.56, 0.38, 0.16, '1e8a9a', 'DENTIST', size=6.5)
    for i in range(5):
        st = []
        for j in range(10):
            a = -math.pi / 2 + j * math.pi / 5; r = 0.022 if j % 2 == 0 else 0.009
            st.append((0.60 + i * 0.06 + math.cos(a) * r, 0.80 + math.sin(a) * r * cv.W / cv.H))
        cv.put(cv.poly(st), hexc('f2c43a'), light=0.3, soft=cv.s(0.6))

def bee(cv, x, y, s, seed=0):
    k = cv.W / cv.H
    for sx in (-1, 1):
        w = cv.ell(x + sx * s * 0.2, y - s * 0.7 * k, s * 0.55, s * 0.32, -0.5 * sx)
        cv.paint(blur(w, cv.s(0.4)) * 0.55, hexc('f0f8ff'))
    body = cv.ell(x, y, s, s * 0.6)
    xx, yy = cv.grid()
    stripes = (np.sin((xx - x) / s * 7) > 0.3)[..., None]
    fuzz = streak_noise(cv.H, cv.W, seed, 90, 4, 1)
    mat = np.where(stripes, cv.material(hexc('2a2018'), hexc('120c08'), hexc('4a3a28'), fuzz), cv.material(hexc('f8c82a'), hexc('c8901a'), hexc('fff0a0'), fuzz))
    cv.put(body, mat, light=0.5, soft=cv.s(2), ao=0.3, shadow=(1, 1.5, 2, 0.35))
    cv.put(cv.ell(x + s * 1.0, y, s * 0.45), hexc('2a2018'), light=0.4, soft=cv.s(1))
    cv.paint(cv.ell(x + s * 1.1, y - s * 0.12 * k, s * 0.12), hexc('ffffff'))

def honey(cv, f=0):
    cv.fill(cv.grad([(0, 'ffe7a0'), (1, 'f2b43a')]))
    xx, yy = cv.grid()
    hx = xx * 8; hy = yy * 8 * cv.H / cv.W / 0.866
    cell = np.minimum(np.abs((hx + (np.floor(hy) % 2) * 0.5) % 1 - 0.5), np.abs(hy % 1 - 0.5))
    wax = (cell < 0.07).astype(np.float32)
    cv.paint(blur(wax, cv.s(0.3)) * 0.5, hexc('d88a1a'))
    drips = cv.shape(lambda c, W, H: (c.move_to(0, 0), [((c.line_to((i / 8 - 0.03) * W, 0.04 * H), c.curve_to((i / 8 - 0.02) * W, l * H, (i / 8 + 0.02) * W, l * H, (i / 8 + 0.03) * W, 0.04 * H)))
                                                         for i, l in enumerate([0.08, 0.14, 0.06, 0.18, 0.09, 0.12, 0.05, 0.16, 0.08])], c.line_to(W, 0), c.close_path(), c.fill()))
    cv.put(drips, cv.grad([(0, 'c86a10'), (1, 'f0a030')], x0=0, y0=0, x1=0, y1=0.18), light=0.5, soft=cv.s(2), shadow=(0.6, 1.2, 1.5, 0.35))
    jar = cv.rect(0.16, 0.46, 0.68, 0.46, 0.06)
    cv.put(jar, cv.grad([(0, 'a8580e'), (0.3, 'ffb83a'), (0.6, 'f2a22a'), (1, '8a480e')], x0=0.16, y0=0, x1=0.84, y1=0), light=0.3, soft=cv.s(6), shadow=(2, 3, 4, 0.45))
    cv.paint(blur(cv.rect(0.22, 0.50, 0.05, 0.38, 0.02), cv.s(1)) * 0.5, hexc('fff6e0'))
    lid = cv.rect(0.13, 0.38, 0.74, 0.10, 0.02)
    check = ((np.floor(xx * 20) + np.floor(yy * 40)) % 2 == 0)[..., None]
    cv.put(lid, np.where(check, hexc('c8302e'), hexc('fbf6ea')), light=0.35, soft=cv.s(2), shadow=(0.6, 1.2, 1.5, 0.35))
    label = cv.rect(0.26, 0.58, 0.48, 0.24, 0.01); cv.put(label, cv.mat('fff6e2', scale=3, seed=4, contrast=0.3), light=0.2)
    cv.text('HONEY', 'Archivo Black', 7, 0.5, 0.73, 'b8620e', maxw=26, shadow=None, light=0.05)
    bx = 0.76 + 0.03 * math.cos(f * math.pi / 2); by = 0.14 + 0.015 * math.sin(f * math.pi / 2)
    for k_ in range(6): cv.paint(cv.ell(bx - 0.10 - k_ * 0.06, by + 0.05 + math.sin(k_) * 0.03, 0.006) * 0.6, hexc('7a4a10'))
    bee(cv, bx, by, 0.10, seed=7)
    for (x, y) in [(0.10, 0.94), (0.88, 0.95)]:
        for a in range(5): cv.put(cv.ell(x + math.cos(a * 1.256) * 0.03, y + math.sin(a * 1.256) * 0.02, 0.022), hexc('ffffff'), light=0.3, soft=cv.s(0.8))
        cv.paint(cv.ell(x, y, 0.016), hexc('f2a82a'))
    cv.text("BEE'S", 'Archivo Black', 10, 0.36, 0.22, 'fff6e2', maxw=32, outline='7a3a10')
    cv.text('KNEES', 'Archivo Black', 10, 0.40, 0.33, 'fff6e2', maxw=36, outline='7a3a10')

# ================================================================ screens (4 frames of 4x2)
def fizzberry(cv, f):
    cv.fill(cv.grad([(0, '46c3c6'), (1, 'f48fb1')], x0=0, y0=0, x1=1, y1=1))
    cv.glow(0.22, 0.55, 0.35, 'ffffff', 0.45)
    bottle = cv.shape(lambda c, W, H: (c.move_to(0.20 * W, 0.08 * H), c.line_to(0.24 * W, 0.08 * H), c.line_to(0.24 * W, 0.30 * H),
                                       c.curve_to(0.31 * W, 0.40 * H, 0.31 * W, 0.42 * H, 0.31 * W, 0.50 * H), c.line_to(0.31 * W, 0.92 * H), c.line_to(0.13 * W, 0.92 * H),
                                       c.line_to(0.13 * W, 0.50 * H), c.curve_to(0.13 * W, 0.42 * H, 0.13 * W, 0.40 * H, 0.20 * W, 0.30 * H), c.close_path(), c.fill()))
    cv.put(bottle, cv.grad([(0, '7a1e56'), (0.35, 'e0559a'), (0.7, 'c23f84'), (1, '5a1440')], x0=0.13, y0=0, x1=0.31, y1=0), light=0.3, soft=cv.s(3), shadow=(2, 3, 4, 0.4))
    rnd = random.Random(1)
    for i in range(24):
        x = rnd.uniform(0.15, 0.29); base = rnd.uniform(0, 1)
        y = 0.90 - ((base + f * 0.12) % 0.55)
        cv.paint(cv.ell(x, y, rnd.uniform(0.003, 0.007)) * bottle * 0.8, hexc('ffd8ee'))
    cv.paint(blur(cv.rect(0.15, 0.42, 0.015, 0.45), cv.s(0.6)) * 0.5, hexc('ffffff'))
    cv.put(cv.rect(0.135, 0.58, 0.17, 0.16), cv.mat('fff4e0', scale=3, seed=2, contrast=0.3), light=0.2)
    cv.text('Fizz', 'TeX Gyre Chorus', 9, 0.22, 0.70, 'c23f84', maxw=18, weight=cairo.FONT_WEIGHT_NORMAL, shadow=None)
    cv.put(cv.rect(0.195, 0.04, 0.05, 0.05, 0.01), cv.grad([(0, 'fff0a0'), (1, 'b8862a')], x0=0, y0=0.04, x1=0, y1=0.09), light=0.4)
    for (x, y, r) in [(0.38, 0.86, 0.045), (0.44, 0.90, 0.035)]:
        cv.put(cv.ell(x, y, r), cv.mat('d02a5a', '6a0a2a', 'ff8aaa', scale=0.8, seed=int(x * 100), contrast=1.2), light=0.7, soft=cv.s(2), shadow=(1, 1.5, 2))
        cv.paint(cv.ell(x - r * 0.3, y - r * 0.6, r * 0.25) * 0.7, hexc('ffffff'))
    cv.text('Fizzberry', 'TeX Gyre Chorus', 22, 0.66, 0.46, 'fffaf0', maxw=72, weight=cairo.FONT_WEIGHT_NORMAL, outline='9b2f6d')
    cv.text('SODA', 'Cardo', 10, 0.66, 0.72, 'fff1c9', spacing=3, maxw=40, outline='7a2257')
    for i in range(7):
        x, y = rnd.uniform(0.48, 0.97), rnd.uniform(0.08, 0.95); a = 0.3 + 0.7 * ((i + f) % 4 == 0)
        sp = np.maximum(cv.ell(x, y, 0.012, 0.002), cv.ell(x, y, 0.002, 0.012))
        cv.paint(blur(sp, cv.s(0.3)) * a, hexc('ffffff'))

def theater(cv, f):
    cv.fill(cv.grad([(0, '121a3d'), (1, '2d2350')]))
    stars(cv, 50, 4, twinkle=f)
    moon(cv, 0.12, 0.28, 0.06)
    box = cv.rect(0.28, 0.10, 0.68, 0.80, 0.01)
    cv.put(box, cv.mat('7a1f2c', '3a0a14', 'a8384a', scale=4, seed=5, contrast=0.5), light=0.3, soft=cv.s(6), shadow=(2, 3, 4, 0.5))
    cv.paint(np.clip(cv.rect(0.31, 0.15, 0.62, 0.70) - cv.rect(0.315, 0.16, 0.61, 0.68), 0, 1), hexc('e6b85c'))
    pts = []
    for i in range(18): pts.append((0.29 + i * 0.039, 0.115)); pts.append((0.29 + i * 0.039, 0.885))
    for j in range(1, 9): pts.append((0.29, 0.115 + j * 0.0857)); pts.append((0.95, 0.115 + j * 0.0857))
    for i, (x, y) in enumerate(pts):
        on = (i // 2 + f) % 3 == 0
        if on: cv.glow(x, y, 0.03, 'fff2b0', 0.6)
        cv.put(cv.ell(x, y, 0.011), hexc('fff4c8') if on else hexc('8a6a3a'), light=0.4, soft=cv.s(0.6), ao=0.1)
    cv.text('MOONLIT THEATER', 'Cardo', 6, 0.62, 0.30, 'e6b85c', spacing=1, maxw=74, shadow=None)
    cv.text('The Velvet Clock', 'TeX Gyre Chorus', 15, 0.62, 0.58, 'fff3dc', maxw=74, weight=cairo.FONT_WEIGHT_NORMAL, outline='5a1a20')
    cv.text('NOW SHOWING', 'Cardo', 6, 0.62, 0.79, 'ffe7a8' if f % 2 == 0 else 'ffffff', spacing=1.5, maxw=60, shadow=None)

def cafe(cv, f):
    cv.fill(cv.mat('5a3424', '2e1a14', '7a4a34', scale=12, seed=1, contrast=0.6))
    cv.glow(0.25, 0.62, 0.35, 'ffb36b', 0.45)
    cv.put(cv.ell(0.25, 0.86, 0.20, 0.045), hexc('fff8ee'), light=0.4, soft=cv.s(3), shadow=(1, 2, 3, 0.5))
    cup = cv.shape(lambda c, W, H: (c.move_to(0.12 * W, 0.50 * H), c.line_to(0.38 * W, 0.50 * H), c.curve_to(0.37 * W, 0.76 * H, 0.32 * W, 0.84 * H, 0.25 * W, 0.84 * H),
                                    c.curve_to(0.18 * W, 0.84 * H, 0.13 * W, 0.76 * H, 0.12 * W, 0.50 * H), c.close_path(), c.fill()))
    cv.put(cup, cv.grad([(0, 'a83028'), (0.35, 'f06a5c'), (1, '6a1a16')], x0=0.12, y0=0, x1=0.38, y1=0), light=0.35, soft=cv.s(3), shadow=(1.5, 2, 3, 0.45))
    handle = cv.shape(lambda c, W, H: (c.set_line_width(2.4 * SS), c.arc(0.39 * W, 0.62 * H, 0.04 * W, -math.pi / 2, math.pi / 2), c.stroke()))
    cv.put(handle, hexc('b23a35'), light=0.4)
    cv.put(cv.ell(0.25, 0.50, 0.13, 0.025), cv.mat('6b3a22', '3a1a0a', '8a5a32', scale=1, seed=3), light=0.2)
    for (mx, my) in ((-0.05, -0.01), (0.01, -0.015), (0.06, -0.005), (-0.01, 0.005)):
        cv.put(cv.rect(0.25 + mx - 0.02, 0.50 + my - 0.02, 0.04, 0.035, 0.01), hexc('fff7ef'), light=0.4, soft=cv.s(0.8))
    for k_, off in enumerate((0.0, 1.6, 3.1)):
        x0 = 0.19 + k_ * 0.06; ph = f * math.pi / 2 + off
        pts = [(x0 + math.sin(ph + t * 0.8) * 0.02, 0.44 - t * 0.05) for t in range(7)]
        cv.paint(blur(cv.line(pts, 1.6), cv.s(0.8)) * 0.35, hexc('fff4ea'))
    cv.text('Café Lumière', 'TeX Gyre Chorus', 15, 0.68, 0.40, 'fff1d6', maxw=72, weight=cairo.FONT_WEIGHT_NORMAL, outline='3a1a0a')
    cv.ribbon(0.68, 0.64, 0.40, 0.16, 'b8483a', 'HOT COCOA', size=6)

def welcome(cv, f):
    cv.fill(cv.grad([(0, '2b1d55'), (0.6, 'a0457a'), (1, 'f29e6b')]))
    stars(cv, 30, 7, twinkle=f)
    for i, (bx, by, col) in enumerate([(0.18, 0.25, 'ffd45a'), (0.82, 0.22, '52e3ff'), (0.30, 0.18, 'ff5fa2'), (0.72, 0.30, 'ffd45a')]):
        age = (f - i) % 4
        if age > 2: continue
        r = 0.04 + age * 0.035; a = [1, 0.7, 0.35][age]
        for k in range(14):
            ang = k * 2 * math.pi / 14
            ln = cv.line([(bx + math.cos(ang) * r * 0.45, by + math.sin(ang) * r * 0.45 * 2), (bx + math.cos(ang) * r, by + math.sin(ang) * r * 2)], 0.9)
            cv.paint(blur(ln, cv.s(0.4)) * a, hexc(col))
        cv.glow(bx, by, r * 0.8, col, 0.25 * a)
    rnd = random.Random(3)
    x = 0.0
    while x < 1:
        bw = rnd.uniform(0.06, 0.12); bh = rnd.uniform(0.22, 0.48)
        cv.put(cv.rect(x, 1 - bh, bw, bh), cv.mat('231638', '140a24', '3a2a50', scale=3, seed=int(x * 100), contrast=0.5), light=0.15)
        for wy in np.arange(1 - bh + 0.04, 0.97, 0.07):
            for wx in np.arange(x + 0.012, x + bw - 0.015, 0.022):
                on = (int(wx * 500 + wy * 300 + f * 5) % 11) < 5
                cv.paint(cv.rect(wx, wy, 0.01, 0.03), hexc('ffd88a') if on else hexc('3a2a55'))
        x += bw + rnd.uniform(0, 0.012)
    cv.text('welcome to', 'Crimson Text', 7, 0.5, 0.30, 'ffe9cf', maxw=50, weight=cairo.FONT_WEIGHT_NORMAL, slant=cairo.FONT_SLANT_ITALIC, shadow=None)
    gold = cv.grad([(0, 'fff3c4'), (1, 'f2b84a')], x0=0, y0=0.4, x1=0, y1=0.72)
    cv.glow(0.5, 0.58, 0.32, 'ffd36b', 0.25)
    cv.text('Littlelia', 'TeX Gyre Chorus', 26, 0.5, 0.70, gold, maxw=90, weight=cairo.FONT_WEIGHT_NORMAL, outline='2b1d55')

def arcade(cv, f):
    cv.fill(cv.grad([(0, '1a0a3a'), (0.6, 'd8287a')]))
    stars(cv, 40, 2, twinkle=f)
    xx, yy = cv.grid()
    sun = cv.ell(0.26, 0.50, 0.17) * (yy < 0.60)
    bands = np.ones_like(sun)
    for i in range(5): bands *= 1 - cv.rect(0.05, 0.40 + i * 0.045, 0.42, 0.012 + i * 0.004)
    cv.paint(sun * bands, cv.grad([(0, 'ffe86a'), (1, 'ff4a8a')], x0=0, y0=0.18, x1=0, y1=0.6))
    cv.glow(0.26, 0.50, 0.3, 'ff4a8a', 0.25)
    mts = cv.poly([(0, 0.60), (0.10, 0.48), (0.18, 0.56), (0.30, 0.44), (0.42, 0.57), (0.5, 0.60)])
    cv.put(mts, cv.mat('2a0a4a', '12062a', '4a1a6a', scale=3, seed=3), light=0.3)
    cv.paint(cv.rect(0, 0.60, 1, 0.40), hexc('12062a'))
    grid = np.zeros((cv.H, cv.W), np.float32)
    for i in range(-10, 11): grid = np.maximum(grid, cv.line([(0.5 + i * 0.012, 0.60), (0.5 + i * 0.12, 1.0)], 0.5))
    for j in range(6):
        t = ((j + f / 4) / 6) ** 2; grid = np.maximum(grid, cv.rect(0, 0.60 + 0.40 * t, 1, 0.006 + t * 0.01))
    cv.paint(blur(grid, cv.s(0.8)) * 0.6, hexc('ff4ad8')); cv.paint(grid * 0.9, hexc('ff9ae8'))
    cv.text('RETRO', 'Archivo Black', 13, 0.70, 0.32, cv.grad([(0, 'ffffff'), (0.5, '9ae8ff'), (1, '3a8ae8')], x0=0, y0=0.14, x1=0, y1=0.32), maxw=60, outline='1a0a3a')
    cv.glow(0.70, 0.45, 0.25, 'ff4ad8', 0.15)
    cv.text('ARCADE', 'Archivo Black', 11, 0.70, 0.52, 'ff4ad8', maxw=56, outline='1a0a3a')
    if f % 2 == 0:
        cv.put(cv.rect(0.52, 0.69, 0.36, 0.16, 0.01), hexc('0a0418'), light=0)
        cv.text('INSERT COIN', 'Archivo Black', 5.5, 0.70, 0.81, 'ffe86a', maxw=40, shadow=None, light=0)

def news(cv, f):
    cv.fill(cv.grad([(0, '16305a'), (1, '2a5a9a')], x0=0, y0=0, x1=1, y1=1))
    cv.put(cv.rect(0, 0, 1, 0.20), cv.grad([(0, 'e8404a'), (1, 'a8202a')], x0=0, y0=0, x1=0, y1=0.2), light=0)
    cv.text('LITTLELIA NEWS', 'Archivo Black', 7, 0.42, 0.15, 'ffffff', maxw=78, shadow=None, light=0)
    if f % 2 == 0:
        cv.put(cv.rect(0.80, 0.04, 0.16, 0.12, 0.01), hexc('ffffff'), light=0)
        cv.text('LIVE', 'Archivo Black', 4.5, 0.88, 0.135, 'c8202a', maxw=16, shadow=None, light=0)
    cv.paint(cv.rect(0.05, 0.26, 0.42, 0.46, 0.02) * 0.15, hexc('ffffff'))
    cx, cy = 0.17, 0.49
    cv.glow(cx, cy, 0.12, 'ffd23a', 0.5)
    for k in range(12):
        a = k / 12 * 2 * math.pi + f * math.pi / 24
        cv.paint(cv.line([(cx + math.cos(a) * 0.06, cy + math.sin(a) * 0.12), (cx + math.cos(a) * 0.09, cy + math.sin(a) * 0.18)], 1.4), hexc('ffd23a'))
    cv.put(cv.ell(cx, cy, 0.05), cv.grad([(0, 'fff2a0'), (1, 'ffc22a')], axis='r', x0=cx - 0.01, y0=cy - 0.02, x1=0.06), light=0.3, soft=cv.s(2))
    cv.text('22°', 'Archivo Black', 13, 0.36, 0.60, 'ffffff', maxw=22, shadow=None, light=0.1)
    cv.text('SUNNY', 'Archivo Black', 10, 0.74, 0.44, 'ffe86a', maxw=50, shadow=None, light=0.1)
    cv.text('WEEKEND', 'Archivo Black', 7, 0.74, 0.62, 'ffffff', maxw=50, shadow=None, light=0.1)
    cv.paint(cv.rect(0, 0.78, 1, 0.22), hexc('fbf2dc'))
    msg = 'MOCHI THE CAT FOUND SAFE  ·  CAFÉ LUMIÈRE IS HIRING  ·  JAZZ NIGHT SATURDAY  ·  '
    m = cv.mask(lambda c, W, H: (c.select_font_face('Archivo Black', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL), c.set_font_size(5.5 * SS),
                                 c.move_to((0.22 - f * 0.25) * W, 0.96 * H), c.text_path(msg * 2), c.fill()))
    cv.paint(m * (cv.grid()[0] > 0.2), hexc('1e2a4a'))
    cv.paint(cv.rect(0, 0.78, 0.2, 0.22), hexc('ffc22a'))
    cv.text('NEWS', 'Archivo Black', 5.5, 0.10, 0.96, '1e2a4a', maxw=22, shadow=None, light=0)

def pizza_pull(cv, f):
    cv.fill(cv.mat('8a2a14', '2a0e08', 'b8482a', scale=6, seed=1, contrast=0.5))
    xx, yy = cv.grid()
    mortar = ((np.abs((yy * 6) % 1 - 0.5) > 0.46) | (np.abs((xx * 10 + (np.floor(yy * 6) % 2) * 0.5) % 1 - 0.5) > 0.47)).astype(np.float32)
    cv.paint(mortar * 0.6, hexc('3a2418'))
    cv.glow(0.25, 0.55, 0.45, 'ffa040', 0.45)
    cv.put(cv.ell(0.25, 0.92, 0.30, 0.10), cv.mat('b8823e', '6a4018', 'd8a868', scale=2, seed=2), light=0.4, shadow=(2, 3, 4, 0.5))
    cx, cy, R_ = 0.25, 0.60, 0.17
    a0, a1 = -0.35, 0.45
    pie = cv.shape(lambda c, W, H: (c.move_to(cx * W, cy * H), c.arc(cx * W, cy * H, R_ * W, a1, a0 + 2 * math.pi), c.close_path(), c.fill()))
    cheese = cv.mat('f2c24a', 'd08a1e', 'fff0a0', scale=1.5, seed=3, contrast=1.5)
    cv.put(pie, cv.mat('d89040', '8a4a14', 'f6c880', scale=1.5, seed=4, contrast=1.3), light=0.4, soft=cv.s(3), shadow=(1.5, 2, 3, 0.4))
    top = cv.shape(lambda c, W, H: (c.move_to(cx * W, cy * H), c.arc(cx * W, cy * H, R_ * 0.86 * W, a1, a0 + 2 * math.pi), c.close_path(), c.fill()))
    cv.paint(top, cheese)
    rnd = random.Random(3)
    for k in range(8):
        ang = rnd.uniform(a1 + 0.3, a0 + 2 * math.pi - 0.3); d = rnd.uniform(0.25, 0.68) * R_
        pep = cv.ell(cx + math.cos(ang) * d, cy + math.sin(ang) * d * cv.W / cv.H, R_ * 0.13)
        cv.put(pep, cv.mat('b82a22', '6a1210', 'e8604a', scale=0.8, seed=10 + k, contrast=1.3), light=0.5, soft=cv.s(1.2), shadow=(0.5, 0.8, 0.8, 0.3))
    lift = [0.0, 0.09, 0.18, 0.09][f]
    ox, oy = R_ * 0.30, -lift
    for k in range(4):
        t = 0.3 + k * 0.17
        strand = cv.line([(cx + R_ * t, cy - 0.02 + 0.03 * k), (cx + ox + R_ * t, cy + oy - 0.02 + 0.03 * k)], 0.8 + lift * 5)
        cv.put(strand, hexc('ffe08a'), light=0.3, soft=cv.s(0.5))
    sl = cv.shape(lambda c, W, H: (c.move_to((cx + ox) * W, (cy + oy) * H), c.arc((cx + ox) * W, (cy + oy) * H, R_ * W, a0, a1), c.close_path(), c.fill()))
    cv.put(sl, cv.mat('d89040', '8a4a14', 'f6c880', scale=1.5, seed=5, contrast=1.3), light=0.4, soft=cv.s(2), shadow=(1.5, 2.5, 3, 0.45))
    slt = cv.shape(lambda c, W, H: (c.move_to((cx + ox) * W, (cy + oy) * H), c.arc((cx + ox) * W, (cy + oy) * H, R_ * 0.86 * W, a0, a1), c.close_path(), c.fill()))
    cv.paint(slt, cheese)
    cv.put(cv.ell(cx + ox + R_ * 0.55, cy + oy + 0.005, R_ * 0.12), cv.mat('b82a22', '6a1210', 'e8604a', scale=0.8, seed=30), light=0.5, soft=cv.s(1))
    for k in range(3):
        x = 0.16 + k * 0.08
        cv.paint(blur(cv.line([(x, 0.22), (x - 0.02, 0.12 - f * 0.01), (x + 0.01, 0.02)], 1.4), cv.s(0.8)) * 0.35, hexc('ffffff'))
    cv.glow(0.74, 0.45, 0.3, 'ff7a3a', 0.2)
    cv.text('PIXEL', 'Archivo Black', 10, 0.74, 0.36, 'fff6e0', maxw=46, outline='5a1a0e')
    cv.text('PIZZA', 'Archivo Black', 13, 0.74, 0.62, 'ffd23a', maxw=54, outline='5a1a0e')
    cv.ribbon(0.74, 0.80, 0.34, 0.13, 'c8302a', '2 COINS', size=5)

BILLBOARDS = {'golden_carrot_juice': (3, 2, carrot_juice), 'cloud_nine': (4, 2, lambda cv: cloud_nine(cv, 0)), 'mochi_cat_food': (2, 2, mochi_food),
              'diamond_dentist': (3, 2, dentist), 'bees_knees': (2, 3, lambda cv: honey(cv, 0))}
SCREENS = {'fizzberry_soda': fizzberry, 'moonlit_theater': theater, 'cafe_lumiere': cafe, 'welcome_littlelia': welcome,
           'retro_arcade': arcade, 'cloud_nine_flight': cloud_nine, 'littlelia_news': news, 'pizza_pull': pizza_pull}

def main():
    only = [a for a in sys.argv[1:] if not a.startswith('--')]
    for i, (aid, (w, h, fn)) in enumerate(BILLBOARDS.items()):
        if only and aid not in only: continue
        cv = R(w, h); fn(cv)
        Image.fromarray(cv.finish(seed=500 + i).astype(np.uint8)).save(f'{OUT}/{aid}.png')
    if not only or 'pixel_pizza' in only:
        pizza_billboard().save(f'{OUT}/pixel_pizza.png')
    for i, (aid, fn) in enumerate(SCREENS.items()):
        if only and aid not in only: continue
        frames = []
        for f in range(4):
            cv = R(4, 2); fn(cv, f); frames.append(cv.finish(warm=0.03, grain=1.6, seed=700 + i * 4 + f))
        Image.fromarray(np.concatenate(frames, 0).astype(np.uint8)).save(f'{OUT}/{aid}.png')

if __name__ == '__main__':
    main()
