# Redesigned paintings (loaded by paintings.py; these definitions replace the first drafts of the same name).
# Rules at 32 px per block: fill the frame, one big hero, light from the upper left, and only big text.
import math, random
from pkit import *

# ---------------------------------------------------------------- shared bits
def paper(p, r, col='f1e2c0', stains=True):
    p.fill(rgb(col))
    for i in range(160): p.ell(r.random(), r.random(), r.uniform(0.01, 0.05), r.uniform(0.005, 0.02), rgb('b8946a', 0.06))
    if stains:
        circle(p, r.uniform(0.6, 0.85), r.uniform(0.55, 0.85), 0.09, rgb('a8743a', 0.10))
        circle(p, r.uniform(0.6, 0.85), r.uniform(0.55, 0.85), 0.07, rgb('f1e2c0', 0.5))
    p.rect(0, 0, 1, 1, p.rad(0.5, 0.45, 0.8, [(0, rgb('ffffff', 0)), (0.75, rgb('8a6a40', 0.08)), (1, rgb('6a4a20', 0.35))]))

def tape(p, x, y, w, rot, col='f4ecd0'):
    p.c.save(); p.c.translate(p.u(x), p.v(y)); p.c.rotate(rot)
    p.c.rectangle(-p.u(w) / 2, -p.u(w * 0.18), p.u(w), p.u(w * 0.36)); p.src(rgb(col, 0.85)); p.c.fill(); p.c.restore()

def leaf(p, x, y, l, ang, col='3f8a3a', vein='7ac060'):
    p.ell(x, y, l, l * 0.38, rgb(col), ang)
    p.stroke_dab(x, y, ang, l * 1.6, 0.5, rgb(vein, 0.8))

def citrus_slice(p, x, y, rr, rind, flesh, pith='fffbe8'):
    circle(p, x + rr * 0.08, y + rr * 0.12, rr, rgb('000000', 0.12))
    circle(p, x, y, rr, rgb(rind)); circle(p, x, y, rr * 0.88, rgb(pith)); circle(p, x, y, rr * 0.80, rgb(flesh))
    for t in range(10):
        a0 = t / 10 * 2 * PI
        p.c.move_to(p.u(x), p.v(y)); p.c.line_to(p.u(x) + math.cos(a0) * p.u(rr * 0.8), p.v(y) + math.sin(a0) * p.u(rr * 0.8))
        p.src(rgb(pith)); p.c.set_line_width(p.k(0.7)); p.c.stroke()
    circle(p, x - rr * 0.3, y - rr * 0.3, rr * 0.18, rgb('ffffff', 0.35))

# ---------------------------------------------------------------- fruit, pop
def lemons_pop(p, r, variant=0):
    bg = 'a8e4dc' if variant == 0 else 'bfe2f2'
    p.fill(rgb(bg))
    for i in range(7):
        for j in range(7): circle(p, (i + 0.5 * (j % 2)) / 6, j / 6, 0.012, rgb('ffffff', 0.35))
    if variant == 0:
        fruits = [(0.30, 0.32, 0.20, 'f5c82a'), (0.76, 0.26, 0.17, 'f5c82a'), (0.62, 0.66, 0.15, 'f5c82a')]
        slices = [(0.20, 0.80, 0.14, 'f5c82a', 'fff09a'), (0.92, 0.78, 0.13, 'f5c82a', 'fff09a'), (0.47, 0.95, 0.10, 'f5c82a', 'fff09a')]
    else:
        fruits = [(0.42, 0.40, 0.28, 'f3d23a'), (0.06, 0.86, 0.15, 'f3d23a')]
        slices = [(0.84, 0.72, 0.18, 'f08a5a', 'f6a888'), (0.56, 0.96, 0.13, 'f08a5a', 'f6a888')]
    for (x, y, rr, col) in fruits:
        leaf(p, x - rr * 0.85, y - rr * 0.95, rr * 0.6, -0.5, '2f7a34'); leaf(p, x - rr * 0.2, y - rr * 1.15, rr * 0.5, 0.3, '4f9a3a')
        p.curve([(x - rr * 0.9, y - rr * 1.2), (x - rr * 0.1, y - rr * 0.75)], rgb('5a4a2a'), 1.0)
    for (x, y, rr, col) in fruits:
        p.ell(x + rr * 0.1, y + rr * 0.16, rr * 1.02, rr * 0.86, rgb('000000', 0.12))
        g = cairo.RadialGradient(p.u(x - rr * 0.35), p.v(y) - p.u(rr * 0.3), 0, p.u(x), p.v(y), p.u(rr * 1.05))
        for o, cc in ((0, rgb('fff3a0')), (0.5, rgb(col)), (1, rgb('c88a14'))): g.add_color_stop_rgba(o, *cc)
        p.ell(x, y, rr, rr * 0.84, g)
        for k_ in range(12): circle(p, x + r.uniform(-0.6, 0.6) * rr, y + r.uniform(-0.5, 0.5) * rr, 0.004, rgb('c8901a', 0.5))
        p.ell(x - rr * 0.35, y - rr * 0.3, rr * 0.22, rr * 0.1, rgb('ffffff', 0.55), -0.5)
    for (x, y, rr, rind, flesh) in slices: citrus_slice(p, x, y, rr, rind, flesh)

def cocktail(p, r):
    p.fill(rgb('c3b0f0'))
    c = p.c
    c.move_to(0, 0); c.line_to(p.W, 0); c.line_to(p.W, p.v(0.58))
    c.curve_to(p.u(0.7), p.v(0.78), p.u(0.4), p.v(0.38), 0, p.v(0.52)); c.close_path(); p.src(rgb('8fdcf4')); c.fill()
    for (x, y, rr) in [(0.18, 0.12, 0.10), (0.86, 0.40, 0.08), (0.14, 0.62, 0.06), (0.80, 0.86, 0.09)]: circle(p, x, y, rr, rgb('ffffff', 0.25))
    sunburst(p, 0.5, 0.42, 16, 'ffffff', 0.08)
    ink = '2a3a5a'
    p.ell(0.5, 0.88, 0.20, 0.035, rgb('000000', 0.15))
    p.poly([(0.20, 0.28), (0.80, 0.28), (0.5, 0.56)], rgb('ffffff', 0.45))
    p.poly([(0.27, 0.34), (0.73, 0.34), (0.5, 0.55)], p.lin(0.27, 0, 0.73, 0, [(0, rgb('b8e86a')), (0.4, rgb('e2ff9a')), (1, rgb('8ac84a'))]))
    for (x, y) in [(0.43, 0.38), (0.52, 0.42), (0.47, 0.35)]:
        p.rect(x, y, 0.045, 0.035, rgb('ffffff', 0.85)); p.rect(x, y, 0.045, 0.008, rgb('ffffff'))
    for k_ in range(7): circle(p, r.uniform(0.4, 0.6), r.uniform(0.36, 0.5), 0.006, rgb('ffffff', 0.9))
    p.poly([(0.20, 0.28), (0.80, 0.28), (0.5, 0.56)], rgb(ink), width=1.0)
    p.rect(0.49, 0.56, 0.02, 0.29, rgb('ffffff')); p.ell(0.5, 0.86, 0.15, 0.025, rgb('ffffff'))
    p.curve([(0.58, 0.47), (0.70, 0.12), (0.82, 0.10)], rgb('f0a830'), 1.6)
    citrus_slice(p, 0.25, 0.25, 0.13, 'f5c82a', 'fff09a')
    citrus_slice(p, 0.27, 0.86, 0.11, '6ac84a', 'b8f08a', 'efffd8')
    circle(p, 0.70, 0.84, 0.10, p.rad(0.67, 0.80, 0.12, [(0, rgb('ffc890')), (1, rgb('e8804a'))]))
    leaf(p, 0.66, 0.73, 0.05, -0.6)
    for (x, y, s) in [(0.86, 0.18, 0.03), (0.10, 0.40, 0.025)]: sparkle(p, x, y, s)

def line_art(p, r, which):
    p.fill(rgb('fbf8f2'))
    ink = rgb('1e1e22')
    if which == 'apple':
        p.curve([(0.0, 0.48), (0.18, 0.46), (0.30, 0.50)], ink, 0.9)
        p.curve([(0.30, 0.50), (0.22, 0.62), (0.28, 0.80), (0.5, 0.84), (0.72, 0.80), (0.78, 0.60), (0.68, 0.47), (0.5, 0.52), (0.38, 0.47), (0.30, 0.50)], ink, 0.9)
        p.curve([(0.5, 0.52), (0.52, 0.38), (0.57, 0.32)], ink, 0.9)
        p.curve([(0.53, 0.42), (0.68, 0.34), (0.78, 0.38), (0.64, 0.44), (0.53, 0.42)], ink, 0.9)
        p.curve([(0.78, 0.60), (0.9, 0.52), (1.0, 0.52)], ink, 0.9)
    elif which == 'lemon':
        p.curve([(0.0, 0.30), (0.30, 0.26), (0.48, 0.20)], ink, 0.9)
        for (x, y) in [(0.40, 0.48), (0.64, 0.42), (0.52, 0.70)]:
            p.curve([(x, y - 0.11), (x + 0.12, y - 0.05), (x + 0.12, y + 0.07), (x, y + 0.12), (x - 0.12, y + 0.05), (x - 0.11, y - 0.07), (x, y - 0.11)], ink, 0.9)
        p.curve([(0.48, 0.20), (0.52, 0.32), (0.64, 0.31)], ink, 0.9)
        p.curve([(0.64, 0.31), (0.85, 0.28), (1.0, 0.30)], ink, 0.9)
    else:
        p.curve([(0.0, 0.42), (0.2, 0.42), (0.30, 0.44)], ink, 0.9)
        for (x, y) in [(0.40, 0.56), (0.62, 0.52)]:
            p.curve([(x - 0.11, y - 0.07), (x + 0.11, y - 0.07), (x + 0.09, y + 0.09), (x, y + 0.16), (x - 0.09, y + 0.09), (x - 0.11, y - 0.07)], ink, 0.9)
            p.curve([(x - 0.10, y - 0.07), (x - 0.06, y - 0.10), (x - 0.03, y - 0.075), (x, y - 0.105), (x + 0.03, y - 0.075), (x + 0.06, y - 0.10), (x + 0.10, y - 0.07)], ink, 0.9)
            p.curve([(x, y - 0.10), (x + 0.01, y - 0.15)], ink, 0.9)
            for k_ in range(4): circle(p, x + r.uniform(-0.06, 0.06), y + r.uniform(-0.02, 0.1), 0.006, ink)
        p.curve([(0.72, 0.60), (0.86, 0.50), (1.0, 0.50)], ink, 0.9)
    circle(p, 0.78, 0.86, 0.05, rgb(r.choice(['f2c8a8', 'f6e0a0', 'f4b8b8']), 0.6))   # one soft colour dot

# ---------------------------------------------------------------- minimal / modern
def sunset_minimal(p, r):
    p.fill(p.lin(0, 0, 0, 0.6, [(0, rgb('f8d2b0')), (1, rgb('f09070'))]))
    circle(p, 0.5, 0.52, 0.22, p.lin(0, 0.3, 0, 0.6, [(0, rgb('fff3c8')), (1, rgb('ffd08a'))]))
    for (y, col) in [(0.58, 'c86a7a'), (0.66, 'a04e70'), (0.76, '6e3a64'), (0.88, '3e2650')]:
        pts = [(0, y)] + [(x / 8, y - 0.05 * math.sin(x * 1.3 + y * 20) - 0.03) for x in range(9)] + [(1, 1), (0, 1)]
        p.poly(pts, rgb(col))
    for i in range(6): p.rect(0.36 + i * 0.015, 0.62 + i * 0.03, 0.28 - i * 0.03, 0.01, rgb('fff3c8', 0.35))
    for k_ in range(3): p.curve([(0.2 + k_ * 0.06, 0.24), (0.22 + k_ * 0.06, 0.22), (0.24 + k_ * 0.06, 0.24)], rgb('3e2650', 0.7), 0.7)

def abstract_arthouse(p, r):
    p.fill(p.lin(0, 0, 1, 1, [(0, rgb('141428')), (1, rgb('2a1838'))]))
    cols = ['e84a5f', 'ff847c', 'fecea8', '2a9d8f', 'e9c46a', '7a5cc3', 'f4a261']
    circle(p, 0.62, 0.38, 0.26, rgb('e84a5f', 0.9)); circle(p, 0.62, 0.38, 0.18, rgb('fecea8'))
    circle(p, 0.30, 0.66, 0.20, rgb('2a9d8f', 0.9))
    for i in range(10):
        p.c.save(); p.c.translate(p.u(r.random()), p.v(r.random())); p.c.rotate(r.uniform(0, PI))
        p.c.rectangle(-p.u(0.22), -p.u(0.025), p.u(0.44), p.u(0.05)); p.src(rgb(r.choice(cols), 0.85)); p.c.fill(); p.c.restore()
    for i in range(5):
        p.curve([(r.random(), r.random()) for _ in range(5)], rgb('fbf8f2', 0.9), 1.4)
    for i in range(14): circle(p, r.random(), r.random(), r.uniform(0.008, 0.02), rgb(r.choice(cols)))
    p.rect(0.08, 0.84, 0.30, 0.06, rgb('e9c46a'))

# ---------------------------------------------------------------- nature
def mountain_lake(p, r):
    p.fill(p.lin(0, 0, 0, 0.55, [(0, rgb('6aa0d8')), (0.7, rgb('f6d6b0')), (1, rgb('f8c8a0'))]))
    for (x, y, s) in [(0.2, 0.14, 0.04), (0.7, 0.10, 0.05)]: cloud(p, x, y, s, 'fbf4ee', 'e8d0c8')
    ranges = [(0.30, 0.20, 'a8a8c8', 0.38), (0.70, 0.16, '9898b8', 0.42), (0.52, 0.28, '7a86a8', 0.36)]
    for (x, h, col, w) in ranges:
        p.poly([(x - w, 0.58), (x, h), (x + w, 0.58)], rgb(col))
        p.poly([(x, h), (x + w, 0.58), (x + w * 0.2, 0.58)], rgb('000000', 0.12))
        p.poly([(x - 0.06, h + 0.08), (x, h), (x + 0.06, h + 0.08), (x + 0.025, h + 0.10), (x, h + 0.075), (x - 0.03, h + 0.11)], rgb('ffffff'))
    p.rect(0, 0.58, 1, 0.42, p.lin(0, 0.58, 0, 1, [(0, rgb('7aa8c8')), (1, rgb('2a5a7a'))]))
    for (x, h, col, w) in ranges:     # reflections
        p.poly([(x - w, 0.58), (x, 0.58 + (0.58 - h) * 0.6), (x + w, 0.58)], rgb(col, 0.35))
    for i in range(60): p.stroke_dab(r.random(), r.uniform(0.6, 0.98), 0, 0.06, 0.6, rgb('ffffff', 0.35))
    for side in (0, 1):
        for i in range(14):
            x = (r.uniform(-0.04, 0.26) if side == 0 else r.uniform(0.74, 1.04)); base = r.uniform(0.62, 0.78); hgt = r.uniform(0.14, 0.26)
            for t in range(4):
                yy = base - hgt * t / 4; ww = hgt * 0.32 * (1 - t / 5)
                p.poly([(x - ww, yy), (x, yy - hgt * 0.4), (x + ww, yy)], jit(rgb('24503a'), 0.04, r))
    p.poly([(0.46, 0.84), (0.56, 0.84), (0.54, 0.87), (0.48, 0.87)], rgb('8a4a2a')); p.rect(0.507, 0.76, 0.004, 0.08, rgb('5a3a2a'))
    p.poly([(0.511, 0.76), (0.511, 0.83), (0.55, 0.83)], rgb('fbf4ee'))

def misty_forest(p, r):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('e8ece0')), (1, rgb('b0c0ac'))]))
    for k_ in range(5):
        p.poly([(0.15 + k_ * 0.05, 0), (0.25 + k_ * 0.05, 0), (0.55 + k_ * 0.12, 1), (0.40 + k_ * 0.12, 1)], rgb('fff8e0', 0.10))
    for layer, (col, y0, n) in enumerate([('b8c8b4', 0.30, 20), ('8aa890', 0.42, 18), ('5a7e66', 0.55, 16), ('2f4a3c', 0.70, 12)]):
        for i in range(n):
            x = r.uniform(-0.05, 1.05); hgt = r.uniform(0.25, 0.42) * (1 + layer * 0.1)
            for t in range(4):
                yy = y0 + 0.28 - hgt * t / 4; ww = hgt * 0.2 * (1 - t / 5)
                p.poly([(x - ww, yy), (x, yy - hgt * 0.45), (x + ww, yy)], jit(rgb(col), 0.015, r))
        p.rect(0, y0 + 0.27, 1, 1, rgb(col))
        p.rect(0, y0 + 0.1, 1, 0.2, p.lin(0, y0 + 0.1, 0, y0 + 0.3, [(0, rgb('ffffff', 0)), (1, rgb('ffffff', 0.18))]))
    dx, dy = 0.68, 0.86   # a deer
    p.ell(dx, dy, 0.05, 0.022, rgb('1e2e26')); p.rect(dx + 0.03, dy - 0.07, 0.012, 0.07, rgb('1e2e26')); circle(p, dx + 0.042, dy - 0.075, 0.014, rgb('1e2e26'))
    for lx in (-0.035, -0.015, 0.02, 0.035): p.rect(dx + lx, dy, 0.006, 0.05, rgb('1e2e26'))
    p.curve([(dx + 0.04, dy - 0.09), (dx + 0.03, dy - 0.13), (dx + 0.05, dy - 0.15)], rgb('1e2e26'), 0.6)

def cherry_scroll(p, r):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('f6eedc')), (1, rgb('ecdcc0'))]))
    circle(p, 0.62, 0.30, 0.30, rgb('e8584a', 0.85))       # red sun
    p.curve([(0.05, 1.0), (0.25, 0.78), (0.40, 0.55), (0.55, 0.36), (0.95, 0.16)], rgb('3a2a22'), 3.6)
    p.curve([(0.40, 0.55), (0.70, 0.50), (0.90, 0.58)], rgb('3a2a22'), 2.2)
    p.curve([(0.55, 0.36), (0.45, 0.18), (0.52, 0.06)], rgb('3a2a22'), 1.6)
    for i in range(70):
        x, y = r.uniform(0.15, 0.98), r.uniform(0.04, 0.68)
        for j in range(5):
            a0 = j / 5 * 2 * PI
            circle(p, x + math.cos(a0) * 0.022, y + math.sin(a0) * 0.011, 0.017, jit(rgb('f290b0'), 0.05, r))
        circle(p, x, y, 0.008, rgb('b8305a'))
    for i in range(10): p.ell(r.uniform(0.1, 0.9), r.uniform(0.7, 0.95), 0.012, 0.006, rgb('f290b0', 0.8), r.uniform(0, PI))
    bx, by = 0.34, 0.60     # a small bird
    p.ell(bx, by, 0.06, 0.025, rgb('5a6a8a')); circle(p, bx + 0.05, by - 0.012, 0.022, rgb('5a6a8a'))
    p.poly([(bx + 0.07, by - 0.012), (bx + 0.10, by - 0.008), (bx + 0.07, by - 0.002)], rgb('e8a83a'))
    p.ell(bx + 0.005, by + 0.008, 0.035, 0.012, rgb('f0d8c0'))
    p.rect(0.08, 0.86, 0.10, 0.06, rgb('c83a3a'))

def cat_portrait(p, r):
    p.fill(p.rad(0.4, 0.35, 0.8, [(0, rgb('5a3a4a')), (1, rgb('1e1218'))]))
    p.poly([(0.12, 1.0), (0.2, 0.70), (0.5, 0.64), (0.8, 0.70), (0.88, 1.0)], p.lin(0, 0.6, 0, 1, [(0, rgb('8a1e2e')), (1, rgb('4a0e18'))]))
    for i in range(12):     # ruff collar
        a0 = PI + i * PI / 11
        circle(p, 0.5 + math.cos(a0) * 0.22, 0.68 - math.sin(a0) * 0.06, 0.06, rgb('fbf6ea'))
    circle(p, 0.5, 0.74, 0.04, rgb('e8c24a')); circle(p, 0.5, 0.74, 0.02, rgb('c83a3a'))
    p.ell(0.5, 0.44, 0.26, 0.22, p.rad(0.42, 0.36, 0.3, [(0, rgb('f8b868')), (1, rgb('c8702a'))]))
    for sx in (-1, 1):
        p.poly([(0.5 + sx * 0.22, 0.36), (0.5 + sx * 0.25, 0.12), (0.5 + sx * 0.06, 0.26)], rgb('e8963a'))
        p.poly([(0.5 + sx * 0.19, 0.32), (0.5 + sx * 0.22, 0.18), (0.5 + sx * 0.10, 0.27)], rgb('f4c0b0'))
        circle(p, 0.5 + sx * 0.10, 0.42, 0.05, rgb('6ab86a')); p.ell(0.5 + sx * 0.10, 0.42, 0.014, 0.05, rgb('141414'))
        circle(p, 0.5 + sx * 0.10 - 0.015, 0.40, 0.012, rgb('ffffff'))
        for j in range(2): p.curve([(0.5 + sx * 0.12, 0.54 + j * 0.03), (0.5 + sx * 0.38, 0.50 + j * 0.05)], rgb('fbf6ea', 0.85), 0.6)
    for i in range(4): p.curve([(0.42 + i * 0.05, 0.24), (0.43 + i * 0.045, 0.32)], rgb('a8501a'), 1.4)
    p.poly([(0.47, 0.51), (0.53, 0.51), (0.5, 0.54)], rgb('e87a8a'))
    p.curve([(0.45, 0.57), (0.5, 0.555), (0.55, 0.57)], rgb('5a2a1a'), 0.8)
    p.poly([(0.36, 0.20), (0.64, 0.20), (0.60, 0.08), (0.52, 0.14), (0.5, 0.04), (0.48, 0.14), (0.40, 0.08)], p.lin(0, 0.04, 0, 0.2, [(0, rgb('fff0a0')), (1, rgb('d8a82a'))]))  # crown
    for x in (0.42, 0.5, 0.58): circle(p, x, 0.17, 0.014, rgb('c83a5a'))

# ---------------------------------------------------------------- roleplay posters
def wanted(p, r):
    paper(p, r, 'efdcb2'); ink = '3a2414'
    title(p, 'WANTED', 'Bitter', 15, 0.5, 0.16, ink, weight=B, maxw=0.86, shadow=(0.4, 0.4, 'a8865a', 0.6))
    p.rect(0.10, 0.20, 0.80, 0.008, rgb(ink)); p.rect(0.10, 0.215, 0.80, 0.004, rgb(ink))
    p.rect(0.16, 0.25, 0.68, 0.42, rgb('e2c898')); p.poly([(0.16, 0.25), (0.84, 0.25), (0.84, 0.67), (0.16, 0.67)], rgb(ink), width=1.0)
    p.rect(0.16, 0.25, 0.68, 0.42, p.rad(0.5, 0.45, 0.4, [(0, rgb('ffffff', 0.15)), (1, rgb('6a4a20', 0.25))]))
    # the outlaw: hat, bandana, stubble, sketched shading
    p.poly([(0.24, 0.67), (0.30, 0.58), (0.70, 0.58), (0.76, 0.67)], rgb('5a3a22'))
    p.ell(0.5, 0.48, 0.15, 0.17, p.rad(0.46, 0.44, 0.2, [(0, rgb('e2b88a')), (1, rgb('a8784a'))]))
    p.poly([(0.36, 0.50), (0.64, 0.50), (0.62, 0.60), (0.5, 0.64), (0.38, 0.60)], rgb('a82a22'))
    for k_ in range(5): circle(p, 0.40 + k_ * 0.05, 0.55, 0.008, rgb('f0d0a0'))
    for sx in (-1, 1): p.ell(0.5 + sx * 0.06, 0.45, 0.025, 0.012, rgb('2a1a10'))
    p.curve([(0.40, 0.41), (0.46, 0.40)], rgb('2a1a10'), 0.8); p.curve([(0.54, 0.40), (0.60, 0.41)], rgb('2a1a10'), 0.8)
    p.poly([(0.22, 0.37), (0.78, 0.37), (0.70, 0.34), (0.66, 0.26), (0.34, 0.26), (0.30, 0.34)], p.lin(0, 0.26, 0, 0.37, [(0, rgb('6a4a2e')), (1, rgb('3a2414'))]))
    p.rect(0.33, 0.325, 0.34, 0.02, rgb('a8865a'))
    for k_ in range(14): p.stroke_dab(r.uniform(0.2, 0.8), r.uniform(0.28, 0.64), 0.7, 0.03, 0.4, rgb(ink, 0.25))
    ribbon(p, 0.5, 0.75, 0.62, 0.075, '7a2a1a', '4a1a10', 'REWARD', font='Bitter', size=5.2)
    title(p, '$500', 'Bitter', 13, 0.5, 0.94, '8a2a1a', weight=B, maxw=0.7, shadow=(0.4, 0.4, 'a8865a', 0.6))
    circle(p, 0.82, 0.30, 0.02, rgb('2a1a10', 0.85)); circle(p, 0.82, 0.30, 0.03, rgb('2a1a10', 0.2))   # bullet hole
    for (x, y) in [(0.06, 0.04), (0.94, 0.04)]: circle(p, x, y, 0.02, rgb('6a6a70'))

def missing_cat(p, r):
    paper(p, r, 'fbf6ea', stains=False)
    p.rect(0, 0, 1, 0.20, rgb('d8343e'))
    title(p, 'MISSING', 'Archivo Black', 11, 0.5, 0.155, 'ffffff', maxw=0.86)
    # polaroid with Mochi, taped and a little tilted
    p.c.save(); p.c.translate(p.u(0.5), p.v(0.46)); p.c.rotate(-0.06); p.c.translate(-p.u(0.5), -p.v(0.46))
    p.rect(0.17, 0.25, 0.66, 0.44, rgb('000000', 0.12)); p.rect(0.15, 0.23, 0.66, 0.44, rgb('ffffff'))
    p.rect(0.19, 0.26, 0.58, 0.30, p.lin(0, 0.26, 0, 0.56, [(0, rgb('a8d0e8')), (1, rgb('e8d8b8'))]))
    circle(p, 0.48, 0.48, 0.16, rgb('26262c'))
    for sx in (-1, 1):
        p.poly([(0.48 + sx * 0.13, 0.40), (0.48 + sx * 0.15, 0.28), (0.48 + sx * 0.04, 0.36)], rgb('26262c'))
        circle(p, 0.48 + sx * 0.06, 0.45, 0.035, rgb('f4d24a')); p.ell(0.48 + sx * 0.06, 0.45, 0.01, 0.03, rgb('111114'))
    circle(p, 0.48, 0.53, 0.05, rgb('fbf6ee'))
    p.c.restore()
    tape(p, 0.30, 0.235, 0.18, -0.3); tape(p, 0.70, 0.235, 0.18, 0.25)
    title(p, 'MOCHI', 'Archivo Black', 10, 0.5, 0.77, '26262c', maxw=0.7)
    for (x, y) in [(0.12, 0.70), (0.88, 0.62), (0.86, 0.30)]:     # paw prints
        circle(p, x, y, 0.025, rgb('d8343e', 0.6))
        for k_ in range(3): circle(p, x - 0.025 + k_ * 0.025, y - 0.035, 0.01, rgb('d8343e', 0.6))
    for i in range(7):   # tear-off tabs
        x = 0.07 + i * 0.125
        p.rect(x, 0.84, 0.11, 0.16, rgb('fffaf0')); p.rect(x, 0.84, 0.003, 0.16, rgb('b8b0a0'))
        p.rect(x + 0.04, 0.87, 0.03, 0.10, rgb('3a3a40', 0.5))

def help_wanted(p, r):
    p.fill(rgb('caa274'))
    for i in range(30): p.stroke_dab(r.random(), r.random(), 0.1, 0.2, 0.5, rgb('8a6a40', 0.2))
    sunburst(p, 0.5, 0.55, 16, 'fff3dc', 0.12)
    ball(p, 0.5, 0.56, 0.22, 'fbf6ea', dark='8a7a60')       # cup from above
    circle(p, 0.5, 0.56, 0.17, p.rad(0.47, 0.53, 0.18, [(0, rgb('c88a5a')), (1, rgb('6a3a1e'))]))
    p.curve([(0.44, 0.52), (0.5, 0.60), (0.56, 0.52)], rgb('f6e6cc'), 1.6); p.curve([(0.5, 0.46), (0.5, 0.62)], rgb('f6e6cc'), 1.2)
    p.ell(0.74, 0.56, 0.06, 0.03, rgb('fbf6ea'))
    ribbon(p, 0.5, 0.14, 0.74, 0.16, 'b8303a', '7a1a24', 'HELP WANTED', size=6.5)
    p.rect(0.14, 0.82, 0.72, 0.13, rgb('2a2a2e'))
    title(p, 'BARISTA', 'Archivo Black', 7, 0.5, 0.925, 'fff3dc', maxw=0.66)

def for_rent(p, r):
    p.fill(rgb('b8282e'))
    p.rect(0.06, 0.06, 0.88, 0.88, rgb('fbf6ea')); p.rect(0.09, 0.09, 0.82, 0.82, rgb('c8303a'))
    title(p, 'FOR', 'Archivo Black', 9, 0.5, 0.28, 'ffffff', maxw=0.7)
    title(p, 'RENT', 'Archivo Black', 13, 0.5, 0.52, 'ffffff', maxw=0.74, shadow=(0.6, 0.6, '7a1a1e'))
    p.poly([(0.30, 0.82), (0.30, 0.66), (0.5, 0.56), (0.70, 0.66), (0.70, 0.82)], rgb('fbf6ea'))      # little house
    p.rect(0.45, 0.70, 0.10, 0.12, rgb('c8303a')); p.rect(0.34, 0.68, 0.07, 0.06, rgb('8ac0e8')); p.rect(0.59, 0.68, 0.07, 0.06, rgb('8ac0e8'))
    circle(p, 0.84, 0.80, 0.05, rgb('f2c43a')); p.rect(0.84, 0.79, 0.09, 0.02, rgb('f2c43a'))        # key

def bakery_ad(p, r):
    p.fill(p.rad(0.5, 0.65, 0.8, [(0, rgb('fbe8c8')), (1, rgb('e8b880'))]))
    sunburst(p, 0.5, 0.70, 20, 'ffffff', 0.18)
    for i in range(13): p.rect(i / 12 - 0.04, 0, 1 / 24, 0.12, rgb('c8483a'))
    p.rect(0, 0, 1, 0.12, p.lin(0, 0, 0, 0.12, [(0, rgb('ffffff', 0.0)), (1, rgb('000000', 0.12))]))
    for i in range(13): circle(p, i / 12 + 0.002, 0.12, 0.042, rgb('c8483a' if i % 2 == 0 else 'fbf6ea'))
    p.ell(0.5, 0.86, 0.38, 0.06, rgb('8a5a2a'))        # basket
    p.ell(0.5, 0.83, 0.36, 0.05, rgb('c8945a'))
    for (x, y, w, h, a0) in [(0.32, 0.68, 0.20, 0.08, -0.25), (0.68, 0.68, 0.20, 0.08, 0.25), (0.5, 0.64, 0.24, 0.10, 0.0)]:
        p.ell(x, y, w, h, p.rad(x - 0.05, y - 0.05, w, [(0, rgb('f2c078')), (0.6, rgb('d0883a')), (1, rgb('8a4a1a'))]), a0)
        for k_ in range(4): p.stroke_dab(x - w * 0.5 + k_ * w * 0.3, y - h * 0.3, 1.0 + a0, h * 0.8, 1.0, rgb('f8dca8'))
    for sx in (-1, 1):
        for k_ in range(5): p.ell(0.5 + sx * 0.44, 0.50 - k_ * 0.06, 0.02, 0.01, rgb('d8a24a'), sx * 0.6)
        p.curve([(0.5 + sx * 0.44, 0.56), (0.5 + sx * 0.44, 0.22)], rgb('b8862a'), 0.8)
    title(p, 'FRESH', 'Archivo Black', 10, 0.5, 0.36, '8a3a22', outline='fbf0dc', ow=0.6, maxw=0.5)
    ribbon(p, 0.5, 0.46, 0.50, 0.12, 'c8483a', '8a2a22', 'BREAD', size=6.5)

def ice_cream_ad(p, r):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('ffd6e2')), (1, rgb('c4ecf4'))]))
    for i in range(7):
        for j in range(10): circle(p, (i + 0.5 * (j % 2)) / 6, j / 9, 0.015, rgb('ffffff', 0.5))
    sunburst(p, 0.5, 0.45, 18, 'ffffff', 0.15)
    p.poly([(0.32, 0.52), (0.68, 0.52), (0.5, 0.92)], p.lin(0.32, 0, 0.68, 0, [(0, rgb('f0b060')), (1, rgb('b8742e'))]))
    for k_ in range(6):
        p.curve([(0.34 + k_ * 0.06, 0.52), (0.5 + (k_ - 2.5) * 0.01, 0.90)], rgb('a8642a', 0.7), 0.6)
        p.curve([(0.66 - k_ * 0.06, 0.52), (0.5 - (k_ - 2.5) * 0.01, 0.90)], rgb('a8642a', 0.7), 0.6)
    for (x, y, rr, col) in [(0.40, 0.46, 0.15, 'a8e0c0'), (0.60, 0.44, 0.15, 'fff0d0'), (0.5, 0.30, 0.16, 'f6a0bc')]:
        ball(p, x, y, rr, col, dark='8a6a7a')
        for k_ in range(3): p.curve([(x - rr * 0.6 + k_ * rr * 0.5, y + rr * 0.6), (x - rr * 0.6 + k_ * rr * 0.5, y + rr * 0.9)], rgb(col), 2.0)
    for k_ in range(18):
        p.stroke_dab(r.uniform(0.38, 0.62), r.uniform(0.22, 0.48), r.uniform(0, PI), 0.03, 1.0, rgb(r.choice(['e84a5f', '3a8ae8', 'f2c43a', '6ac84a'])))
    ball(p, 0.52, 0.19, 0.045, 'd8243a'); p.curve([(0.52, 0.16), (0.55, 0.14)], rgb('3a6a2a'), 0.8)
    title(p, 'GELATO', 'Archivo Black', 10, 0.5, 0.135, 'ffffff', outline='c8485e', ow=0.7, maxw=0.74)
    ribbon(p, 0.5, 0.94, 0.70, 0.07, 'c8485e', '8a2a40', '2 SCOOPS', size=5)

def jazz_poster(p, r):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('16203a')), (1, rgb('0c1222'))]))
    for k_ in range(9):    # art-deco arcs
        p.c.arc(p.u(0.5), p.v(0.42), p.u(0.12 + k_ * 0.05), PI, 2 * PI); p.src(rgb('e8b84a', 0.5 - k_ * 0.045)); p.c.set_line_width(p.k(0.8)); p.c.stroke()
    circle(p, 0.5, 0.42, 0.10, rgb('e8b84a'))
    # saxophone
    p.curve([(0.40, 0.12), (0.43, 0.20), (0.47, 0.40), (0.48, 0.60), (0.44, 0.70), (0.56, 0.74), (0.64, 0.62)], rgb('f2cc6a'), 4.2)
    p.curve([(0.40, 0.12), (0.43, 0.20), (0.47, 0.40), (0.48, 0.60), (0.44, 0.70), (0.56, 0.74), (0.64, 0.62)], rgb('fff0b0', 0.8), 1.0)
    p.ell(0.66, 0.58, 0.06, 0.045, rgb('f2cc6a'), -0.7); p.ell(0.66, 0.58, 0.035, 0.025, rgb('16203a'), -0.7)
    for k_ in range(6): circle(p, 0.485 - k_ * 0.003, 0.30 + k_ * 0.06, 0.012, rgb('8a6a2a'))
    p.curve([(0.40, 0.12), (0.37, 0.09)], rgb('2a2a2a'), 1.6)
    for (x, y) in [(0.20, 0.20), (0.80, 0.26), (0.24, 0.52), (0.78, 0.50)]:      # notes
        circle(p, x, y, 0.025, rgb('e8b84a')); p.rect(x + 0.02, y - 0.10, 0.008, 0.10, rgb('e8b84a'))
    title(p, 'JAZZ', 'Anton', 22, 0.5, 0.88, 'f6e6c0', shadow=(0.7, 0.7, 'a8782a'), maxw=0.74)
    ribbon(p, 0.5, 0.94, 0.62, 0.06, 'b8303a', '7a1a24', 'SATURDAY', size=4.5)
    inner_border(p, 'e8b84a', 2.0, 0.6, 0.8)

def travel_poster(p, r):
    p.fill(p.lin(0, 0, 0, 0.55, [(0, rgb('f4a878')), (1, rgb('fde6b8'))]))
    sunburst(p, 0.5, 0.46, 20, 'ffffff', 0.12)
    circle(p, 0.5, 0.46, 0.20, p.lin(0, 0.3, 0, 0.5, [(0, rgb('fff3c0')), (1, rgb('ffcf7a'))]))
    for (y, col) in [(0.50, '3aa0b8'), (0.56, '2a88a8'), (0.62, '1e7098')]:
        p.rect(0, y, 1, 0.07, rgb(col))
        for k_ in range(8): p.curve([(k_ / 7 - 0.05, y + 0.01), (k_ / 7, y - 0.005), (k_ / 7 + 0.05, y + 0.01)], rgb('ffffff', 0.4), 0.6)
    p.poly([(0.62, 0.53), (0.72, 0.53), (0.70, 0.555), (0.64, 0.555)], rgb('fbf6ea')); p.poly([(0.67, 0.53), (0.67, 0.42), (0.71, 0.52)], rgb('fbf6ea'))
    p.rect(0, 0.68, 1, 0.32, p.lin(0, 0.68, 0, 1, [(0, rgb('f8e0b0')), (1, rgb('e8c08a'))]))
    p.curve([(0.20, 0.96), (0.17, 0.76), (0.24, 0.50)], rgb('6a4a2a'), 3.0)
    for j in range(7):
        a0 = -PI + j * 0.5
        leaf(p, 0.24 + math.cos(a0) * 0.10, 0.50 + math.sin(a0) * 0.05 + 0.03, 0.10, a0, '2f8a4a', '6ac07a')
    p.ell(0.74, 0.80, 0.12, 0.02, rgb('000000', 0.12)); p.rect(0.737, 0.68, 0.006, 0.12, rgb('6a4a2a'))
    p.poly([(0.62, 0.70), (0.74, 0.64), (0.86, 0.70)], rgb('e86a5a')); p.poly([(0.68, 0.67), (0.74, 0.64), (0.74, 0.70)], rgb('fbf6ea'))
    title(p, 'VISIT', 'Archivo Black', 8, 0.5, 0.14, 'ffffff', outline='c85a3a', ow=0.6, maxw=0.5)
    p.rect(0, 0.84, 1, 0.16, rgb('c85a3a'))
    title(p, 'LITTLELIA', 'Archivo Black', 9, 0.5, 0.955, 'fff3dc', maxw=0.88)

def movie_poster(p, r):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('1e0a18')), (1, rgb('4a1422'))]))
    for sx in (0, 1):      # velvet curtains
        for k_ in range(5):
            x = (0.0 if sx == 0 else 0.82) + k_ * 0.036
            p.rect(x, 0, 0.04, 1, p.lin(x, 0, x + 0.04, 0, [(0, rgb('5a0e1a')), (0.5, rgb('b8283a')), (1, rgb('5a0e1a'))]))
    for k_ in range(2):    # spotlights
        x = 0.3 + k_ * 0.4
        p.poly([(x, 0), (x + 0.06, 0), (0.5 + (k_ - 0.5) * 0.3, 0.75), (0.5 + (k_ - 0.5) * 0.1, 0.75)], rgb('fff0c0', 0.10))
    circle(p, 0.5, 0.34, 0.28, p.lin(0, 0.15, 0, 0.55, [(0, rgb('fff0a0')), (1, rgb('b8862a'))]))
    circle(p, 0.5, 0.34, 0.24, rgb('f8eed4'))
    for t in range(12):
        a0 = t / 12 * 2 * PI
        p.stroke_dab(0.5 + math.cos(a0) * 0.20, 0.34 + math.sin(a0) * 0.20 * (2 / 3), a0, 0.04, 1.2, rgb('5a2a2a'))
    p.curve([(0.5, 0.34), (0.5, 0.22)], rgb('3a1a1a'), 1.8); p.curve([(0.5, 0.34), (0.60, 0.39)], rgb('3a1a1a'), 1.8)
    circle(p, 0.5, 0.34, 0.02, rgb('b8862a'))
    for (x, s) in [(0.40, 1), (0.60, -1)]:
        circle(p, x, 0.64, 0.045, rgb('0c0408')); p.poly([(x - 0.08, 0.82), (x - 0.05, 0.68), (x + 0.05, 0.68), (x + 0.08, 0.82)], rgb('0c0408'))
    p.curve([(0.45, 0.72), (0.5, 0.70), (0.55, 0.72)], rgb('0c0408'), 1.6)
    title(p, 'VELVET', 'Bitter', 9, 0.5, 0.855, 'f2d28a', weight=B, shadow=(0.5, 0.5, '2a0a10'), maxw=0.6)
    title(p, 'CLOCK', 'Bitter', 9, 0.5, 0.93, 'f2d28a', weight=B, shadow=(0.5, 0.5, '2a0a10'), maxw=0.6)

def chalk_menu(p, r):
    p.fill(rgb('2a3a32'))
    for i in range(300): p.ell(r.random(), r.random(), r.uniform(0.01, 0.04), 0.004, rgb('ffffff', 0.035))
    chalk = 'f2efe6'
    title(p, 'Menu', 'TeX Gyre Chorus', 13, 0.5, 0.25, chalk, maxw=0.5)
    p.curve([(0.32, 0.30), (0.68, 0.30)], rgb(chalk, 0.6), 0.6)
    items = [(0.20, 'cup'), (0.50, 'croissant'), (0.80, 'cake')]
    prices = ['3', '2', '4']
    for (x, kind), pr in zip(items, prices):
        y = 0.56
        if kind == 'cup':
            p.poly([(x - 0.07, y - 0.08), (x + 0.07, y - 0.08), (x + 0.05, y + 0.08), (x - 0.05, y + 0.08)], rgb(chalk), width=1.0)
            p.c.arc(p.u(x + 0.08), p.v(y), p.u(0.03), -PI / 2, PI / 2); p.src(rgb(chalk)); p.c.set_line_width(p.k(1.0)); p.c.stroke()
            for k_ in range(2): p.curve([(x - 0.02 + k_ * 0.04, y - 0.12), (x - 0.03 + k_ * 0.04, y - 0.18), (x - 0.01 + k_ * 0.04, y - 0.22)], rgb(chalk, 0.7), 0.7)
        elif kind == 'croissant':
            p.curve([(x - 0.10, y + 0.04), (x - 0.06, y - 0.08), (x + 0.06, y - 0.08), (x + 0.10, y + 0.04)], rgb('f4c8a0'), 1.2)
            p.curve([(x - 0.10, y + 0.04), (x, y + 0.08), (x + 0.10, y + 0.04)], rgb('f4c8a0'), 1.2)
            for k_ in range(3): p.curve([(x - 0.04 + k_ * 0.04, y - 0.07), (x - 0.03 + k_ * 0.04, y + 0.06)], rgb('f4c8a0', 0.8), 0.6)
        else:
            p.poly([(x - 0.08, y + 0.08), (x + 0.08, y + 0.08), (x + 0.08, y - 0.04), (x - 0.08, y - 0.04)], rgb(chalk), width=1.0)
            p.curve([(x - 0.08, y), (x - 0.04, y + 0.02), (x, y), (x + 0.04, y + 0.02), (x + 0.08, y)], rgb('f4a0b0'), 0.8)
            circle(p, x, y - 0.08, 0.02, rgb('e85a6a'))
        title(p, pr, 'Archivo Black', 8, x, 0.88, 'f4c8a0', maxw=0.08)
    for (x, y) in [(0.08, 0.10), (0.92, 0.10), (0.08, 0.92), (0.92, 0.92)]: sparkle(p, x, y, 0.02, chalk, 0.6)

def city_map(p, r):
    paper(p, r, 'efe2c2', stains=False); ink = '5a4430'
    c = p.c
    c.move_to(0, p.v(0.72)); c.curve_to(p.u(0.3), p.v(0.66), p.u(0.6), p.v(0.88), p.W, p.v(0.76)); c.line_to(p.W, p.H); c.line_to(0, p.H); c.close_path()
    p.src(rgb('8cc0cc')); c.fill()
    for k_ in range(5): p.curve([(k_ * 0.22, 0.86), (k_ * 0.22 + 0.04, 0.84), (k_ * 0.22 + 0.08, 0.86)], rgb('ffffff', 0.6), 0.6)
    p.curve([(0.45, 0.0), (0.40, 0.25), (0.48, 0.50), (0.42, 0.74)], rgb('8cc0cc'), 3.2)         # river
    for pts in [[(0, 0.40), (0.3, 0.42), (0.6, 0.35), (1, 0.38)], [(0.15, 0.05), (0.2, 0.70)], [(0.72, 0.05), (0.76, 0.72)]]:
        p.curve(pts, rgb('fbf6ea'), 2.6); p.curve(pts, rgb('c8a878'), 0.6)
    rnd = random.Random(5)
    for i in range(46):    # houses with coloured roofs
        x, y = rnd.uniform(0.04, 0.94), rnd.uniform(0.06, 0.66)
        if abs(x - 0.44) < 0.05 or abs(y - 0.40) < 0.04 or abs(x - 0.17) < 0.03 or abs(x - 0.74) < 0.03: continue
        p.rect(x, y, 0.026, 0.04, rgb('f6ead2'))
        p.rect(x, y, 0.026, 0.016, rgb(rnd.choice(['c8483a', '3a6ab0', '4a8a4a', 'd8983a'])))
    circle(p, 0.60, 0.18, 0.06, rgb('8ab87a'))
    for k_ in range(5): circle(p, 0.57 + k_ * 0.015, 0.16 + (k_ % 2) * 0.04, 0.012, rgb('4a8a4a'))
    starburst(p, 0.30, 0.56, 0.03, 'e8b84a', 5, 0.45)                      # theater
    circle(p, 0.88, 0.22, 0.02, rgb('8a5a3a'))                              # café
    p.rect(0.30, 0.84, 0.40, 0.13, rgb('fbf2dc')); p.poly([(0.30, 0.84), (0.70, 0.84), (0.70, 0.97), (0.30, 0.97)], rgb(ink), width=0.6)
    title(p, 'LITTLELIA', 'Archivo Black', 6, 0.5, 0.94, ink, maxw=0.36)
    p.poly([(0.92, 0.04), (0.935, 0.12), (0.92, 0.20), (0.905, 0.12)], rgb('a83a2a')); p.poly([(0.88, 0.12), (0.92, 0.105), (0.96, 0.12), (0.92, 0.135)], rgb(ink))
