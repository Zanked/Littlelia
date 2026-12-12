"""More Littlelia ads, designed to read well at 32 px per block: a full composition, one big hero object,
badges and ribbons, and only big outlined text. Drawn with the paintings toolkit (MiniaTuria-like finish).
Billboard pictures go to textures/ad/<id>.png (no frame: the blocks draw it).
Screen ads are 4 frames of 128x64 stacked vertically.  Run from the repo root."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image
import cairocffi as cairo
from paintings import P, rgb, mixc, jit, finish, PI

B = cairo.FONT_WEIGHT_BOLD
I = cairo.FONT_SLANT_ITALIC

# ============================================================================ design kit
def title(p, txt, font, size, x, y, fill, outline=None, ow=1.6, shadow=None, maxw=None, spacing=0.0,
          weight=cairo.FONT_WEIGHT_NORMAL, slant=cairo.FONT_SLANT_NORMAL, glow=None, rot=0.0):
    """Big display text: optional glow, drop shadow and outline, centred on (x, y)."""
    c = p.c
    c.select_font_face(font, slant, weight); sz = p.k(size); c.set_font_size(sz); sp = p.k(spacing)
    adv = [c.text_extents(ch)[4] for ch in txt]; tot = sum(adv) + sp * (len(txt) - 1)
    if maxw and tot > p.u(maxw):
        k = p.u(maxw) / tot; sz *= k; sp *= k; c.set_font_size(sz)
        adv = [c.text_extents(ch)[4] for ch in txt]; tot = sum(adv) + sp * (len(txt) - 1)
    def path(dx=0, dy=0):
        c.save(); c.translate(p.u(x) + dx, p.v(y) + dy); c.rotate(rot)
        X = -tot / 2
        for ch, a in zip(txt, adv):
            c.move_to(X, 0); c.text_path(ch); X += a + sp
        c.restore()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if glow:
        for w_, a_ in ((7, 0.10), (4.5, 0.18), (2.5, 0.30)):
            path(); c.set_line_width(p.k(w_)); p.src(rgb(glow, a_)); c.stroke()
    if shadow:
        path(p.k(shadow[0]), p.k(shadow[1])); p.src(rgb(shadow[2], shadow[3] if len(shadow) > 3 else 1)); c.fill_preserve()
        if outline: c.set_line_width(p.k(ow * 2)); c.stroke()
        else: c.new_path()
    if outline:
        path(); c.set_line_width(p.k(ow * 2)); p.src(rgb(outline)); c.stroke()
    path(); p.src(fill if isinstance(fill, cairo.Pattern) else rgb(fill)); c.fill()

def sunburst(p, x, y, n, col, a=0.18, rot=0.0):
    c = p.c; R = max(p.W, p.H) * 1.5
    for i in range(n):
        a0 = rot + i * 2 * PI / n
        c.move_to(p.u(x), p.v(y)); c.arc(p.u(x), p.v(y), R, a0, a0 + PI / n); c.close_path()
        p.src(rgb(col, a)); c.fill()

def inner_border(p, col, inset=2.5, w=0.9, a=0.9):
    c = p.c; i = p.k(inset)
    c.rectangle(i, i, p.W - 2 * i, p.H - 2 * i); c.set_line_width(p.k(w)); p.src(rgb(col, a)); c.stroke()

def ribbon(p, x, y, w, h, col, dark, txt=None, font='Archivo Black', tcol='ffffff', size=5.0):
    """A banner with folded tails, centred on (x, y); w, h are fractions of the width / height."""
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - h / 2, y + h / 2
    t = h * p.H / p.W
    for sgn, xe in ((-1, x0), (1, x1)):
        xa = xe + sgn * t * 0.9
        p.poly([(xe - sgn * t * 0.2, y0 + h * 0.25), (xa + sgn * t * 0.6, y0 + h * 0.25), (xa, y0 + h * 0.75),
                (xa + sgn * t * 0.6, y1 + h * 0.25), (xe - sgn * t * 0.2, y1 + h * 0.25)], rgb(dark))
    p.rect(x0, y0, w, h, rgb(col))
    p.rect(x0, y0, w, h * 0.18, rgb('ffffff', 0.25))
    if txt: title(p, txt, font, size, x, y + h * 0.32, tcol, maxw=w * 0.9)

def starburst(p, x, y, r_, col, n=12, inner=0.78):
    pts = []
    for i in range(n * 2):
        a0 = i * PI / n; rr = r_ if i % 2 == 0 else r_ * inner
        pts.append((x + math.cos(a0) * rr, y + math.sin(a0) * rr * p.W / p.H))
    p.poly(pts, rgb(col))

def sparkle(p, x, y, s, col='ffffff', a=1.0):
    k = p.W / p.H
    p.poly([(x, y - s * k), (x + s * 0.22, y - s * 0.22 * k), (x + s, y), (x + s * 0.22, y + s * 0.22 * k), (x, y + s * k),
            (x - s * 0.22, y + s * 0.22 * k), (x - s, y), (x - s * 0.22, y - s * 0.22 * k)], rgb(col, a))

def circle(p, x, y, r_, col):
    """A true circle: r_ is a fraction of the width."""
    p.c.arc(p.u(x), p.v(y), p.u(r_), 0, 2 * PI); p.src(col if isinstance(col, (cairo.Pattern, tuple)) else rgb(col)); p.c.fill()

def ball(p, x, y, r_, base, light='ffffff', dark='000000'):
    g = cairo.RadialGradient(p.u(x - r_ * 0.35), p.v(y) - p.u(r_ * 0.35), 0, p.u(x), p.v(y), p.u(r_))
    for o, cc in ((0, mixc(rgb(base), rgb(light), 0.45)), (0.55, rgb(base)), (1, mixc(rgb(base), rgb(dark), 0.45))): g.add_color_stop_rgba(o, *cc)
    circle(p, x, y, r_, g)

def cloud(p, x, y, s, top='ffffff', under='c9d8ea'):
    bumps = [(-0.9, 0.10, 0.50), (-0.4, -0.25, 0.65), (0.25, -0.38, 0.75), (0.85, -0.05, 0.55), (0.0, 0.12, 0.65)]
    k = p.W / p.H
    for dx, dy, rr in bumps: circle(p, x + dx * s, y + dy * s * k + s * 0.12 * k, rr * s, under)
    for dx, dy, rr in bumps: circle(p, x + dx * s, y + dy * s * k, rr * s, top)

# ============================================================================ billboards
def pixel_pizza(p, r, f=0):
    p.fill(p.rad(0.33, 0.55, 0.8, [(0, rgb('e2463c')), (1, rgb('8e1e1e'))]))
    sunburst(p, 0.33, 0.55, 14, 'ffd9a0', 0.16, rot=f * 0.08)
    p.ell(0.34, 0.84, 0.26, 0.05, rgb('000000', 0.25))
    slice_ = [(0.12, 0.86), (0.30, 0.10), (0.52, 0.26)]
    p.poly([(x + 0.015, y + 0.03) for x, y in slice_], rgb('3a0a0a', 0.45))
    p.poly(slice_, rgb('5a1a0e'), width=2.2)
    p.poly(slice_, p.lin(0.12, 0.1, 0.5, 0.9, [(0, rgb('ffe08a')), (1, rgb('f2b23a'))]))
    p.poly([(0.29, 0.08), (0.54, 0.25), (0.52, 0.30), (0.28, 0.15)], p.lin(0, 0.08, 0, 0.3, [(0, rgb('e8a050')), (1, rgb('a85a1e'))]))
    for (x, y, s) in [(0.30, 0.30, 0.040), (0.38, 0.44, 0.036), (0.23, 0.58, 0.034), (0.31, 0.68, 0.028), (0.42, 0.29, 0.026)]:
        ball(p, x, y, s, 'c8302a')
        for k_ in range(3): circle(p, x + r.uniform(-0.6, 0.6) * s, y + r.uniform(-0.6, 0.6) * s * 1.5, s * 0.12, rgb('f07060'))
    for (x, y, a0) in [(0.33, 0.55, 0.5), (0.25, 0.43, -0.6), (0.20, 0.73, 0.3)]: p.ell(x, y, 0.025, 0.012, rgb('2f8a3a'), a0)
    for (x, l) in [(0.15, 0.10), (0.22, 0.06)]:     # cheese drips
        p.curve([(x, 0.80), (x - 0.005, 0.80 + l)], rgb('ffd25a'), 2.2); circle(p, x - 0.005, 0.80 + l, 0.008, rgb('ffd25a'))
    for k_ in range(3):                             # steam
        x = 0.30 + k_ * 0.06
        p.curve([(x, 0.10), (x - 0.02, 0.0), (x + 0.01, -0.08)], rgb('ffffff', 0.45), 1.2)
    # logo panel with a little awning
    p.rect(0.56, 0.08, 0.40, 0.84, rgb('fff3dc'))
    p.poly([(0.57, 0.11), (0.95, 0.11), (0.95, 0.89), (0.57, 0.89)], rgb('c8302a'), width=0.8)
    for i in range(10): p.rect(0.56 + i * 0.04, 0.08, 0.02, 0.06, rgb('2f8a3a' if i % 2 else 'c8302a'))
    title(p, 'PIXEL', 'Archivo Black', 10, 0.76, 0.42, '2f7a3a', maxw=0.32)
    title(p, 'PIZZA', 'Anton', 18, 0.76, 0.72, 'ffc23a', outline='5a1a0e', ow=0.9, shadow=(0.8, 0.8, '5a1a0e'), maxw=0.34)
    circle(p, 0.52, 0.80, 0.075, rgb('7a5a1a')); circle(p, 0.52, 0.79, 0.07, p.rad(0.5, 0.75, 0.1, [(0, rgb('fff0a0')), (1, rgb('d8a82a'))]))
    title(p, '2', 'Archivo Black', 9, 0.52, 0.87, '7a4a10', maxw=0.06)
    inner_border(p, 'fff3dc', 1.6, 0.6, 0.6)

def carrot_juice(p, r, f=0):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('1a1438')), (1, rgb('3a2160'))]))
    for i in range(70):
        circle(p, r.random(), r.random(), r.uniform(0.002, 0.005), rgb('fff3c0', r.uniform(0.3, 0.9)))
    circle(p, 0.86, 0.20, 0.09, p.rad(0.86, 0.2, 0.09, [(0, rgb('fff6d0')), (1, rgb('f0d78a'))]))   # moon
    circle(p, 0.90, 0.16, 0.08, rgb('241a48'))
    circle(p, 0.27, 0.55, 0.26, p.rad(0.27, 0.55, 0.26, [(0, rgb('ffcf5a', 0.75)), (0.5, rgb('ff9a2a', 0.25)), (1, rgb('ff9a2a', 0))]))
    sunburst(p, 0.27, 0.55, 16, 'ffd86a', 0.08)
    for sgn in (-1, 1):     # crossed golden carrots behind the glass
        p.c.save(); p.c.translate(p.u(0.27), p.v(0.52)); p.c.rotate(sgn * 0.55); p.c.translate(-p.u(0.27), -p.v(0.52))
        p.poly([(0.25, 0.10), (0.29, 0.10), (0.27, 0.92)], p.lin(0.25, 0, 0.29, 0, [(0, rgb('fff09a')), (0.5, rgb('f2c43a')), (1, rgb('b8862a'))]))
        for j in range(3): p.ell(0.26 + j * 0.01, 0.07, 0.008, 0.035, rgb('6ab84a'), -0.3 + j * 0.3)
        p.c.restore()
    gl = [(0.18, 0.28), (0.36, 0.28), (0.34, 0.90), (0.20, 0.90)]
    p.poly(gl, rgb('ffffff', 0.25))
    p.poly([(0.185, 0.40), (0.355, 0.40), (0.338, 0.88), (0.202, 0.88)], p.lin(0.18, 0, 0.36, 0, [(0, rgb('f08a1e')), (0.35, rgb('ffcb5a')), (1, rgb('c85a14'))]))
    p.ell(0.27, 0.40, 0.085, 0.012, rgb('ffe09a'))
    p.poly(gl, rgb('fff6e0'), width=1.0)
    p.rect(0.205, 0.44, 0.012, 0.38, rgb('ffffff', 0.55))
    p.curve([(0.30, 0.44), (0.33, 0.20), (0.40, 0.12)], rgb('ff5a6a'), 1.6)   # straw
    for k_ in range(8): circle(p, r.uniform(0.2, 0.34), r.uniform(0.48, 0.86), 0.004, rgb('ffffff', 0.7))
    for (x, y, s) in [(0.06, 0.25, 0.025), (0.44, 0.18, 0.03), (0.47, 0.70, 0.02), (0.08, 0.78, 0.018)]: sparkle(p, x, y, s, 'fff3c0')
    gold = lambda y0, y1: p.lin(0, y0, 0, y1, [(0, rgb('fff6b0')), (1, rgb('e8a82a'))])
    title(p, 'GOLDEN', 'Archivo Black', 11, 0.73, 0.34, gold(0.18, 0.36), outline='4a2a10', ow=0.6, shadow=(0.7, 0.9, '120a24'), maxw=0.46)
    title(p, 'CARROT', 'Archivo Black', 11, 0.73, 0.58, gold(0.42, 0.6), outline='4a2a10', ow=0.6, shadow=(0.7, 0.9, '120a24'), maxw=0.46)
    ribbon(p, 0.73, 0.76, 0.36, 0.16, 'f07a1e', 'a8461a', 'JUICE', size=7)

def cloud_nine(p, r, f=0):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('4a8fd8')), (0.65, rgb('a8d4f2')), (1, rgb('ffe2c0'))]))
    circle(p, 0.78, 0.82, 0.16, p.rad(0.78, 0.82, 0.16, [(0, rgb('fff3c8', 0.9)), (1, rgb('ffd9a0', 0))]))
    for (x, y, s) in [(0.52, 0.14, 0.025), (0.95, 0.62, 0.025)]: cloud(p, x, y, s, 'eef6fc', 'b8d0e6')
    px = 0.06 + f * 0.05
    for k_ in range(2):     # contrail swoosh
        p.curve([(px - 0.12, 0.72 - k_ * 0.06), (px + 0.05, 0.56 - k_ * 0.05), (px + 0.20, 0.46 - k_ * 0.03)], rgb('ffffff', 0.75 - k_ * 0.3), 2.2 - k_ * 0.8)
    p.c.save(); p.c.translate(p.u(px + 0.25), p.v(0.42)); p.c.rotate(-0.18); p.c.translate(-p.u(px + 0.25), -p.v(0.42))
    p.ell(px + 0.26, 0.45, 0.17, 0.020, rgb('1e3a6a', 0.25))
    p.poly([(px + 0.21, 0.41), (px + 0.29, 0.41), (px + 0.21, 0.56), (px + 0.17, 0.56)], rgb('a82a3a'))     # far wing
    p.ell(px + 0.25, 0.40, 0.17, 0.040, p.lin(0, 0.3, 0, 0.5, [(0, rgb('ffffff')), (1, rgb('c8d4e0'))]))
    p.ell(px + 0.40, 0.40, 0.035, 0.032, rgb('ffffff'))
    p.rect(px + 0.10, 0.405, 0.28, 0.012, rgb('c83a4a'))
    for j in range(8): circle(p, px + 0.15 + j * 0.025, 0.385, 0.005, rgb('3a5a8a'))
    p.poly([(px + 0.09, 0.39), (px + 0.13, 0.39), (px + 0.08, 0.27), (px + 0.05, 0.27)], rgb('c83a4a'))   # tail
    p.poly([(px + 0.20, 0.42), (px + 0.28, 0.42), (px + 0.32, 0.27), (px + 0.29, 0.27)], p.lin(0, 0.2, 0, 0.42, [(0, rgb('e85a6a')), (1, rgb('a82a3a'))]))
    p.c.restore()
    for (x, y, s) in [(0.14, 0.92, 0.06), (0.40, 0.98, 0.075), (0.66, 0.95, 0.06), (0.92, 0.92, 0.07)]: cloud(p, x, y, s)
    title(p, 'CLOUD NINE', 'Archivo Black', 13, 0.73, 0.36, 'ffffff', outline='1e3a6a', ow=0.7, shadow=(0.8, 1.0, '1e3a6a', 0.6), maxw=0.48)
    ribbon(p, 0.73, 0.55, 0.34, 0.15, 'c83a4a', '8a2030', 'AIRLINES', size=6)
    inner_border(p, 'ffffff', 1.6, 0.6, 0.7)

def mochi_cat_food(p, r, f=0):
    p.fill(rgb('f8cdd8'))
    for i in range(6):
        for j in range(6): circle(p, (i + 0.5 * (j % 2)) / 5.5, j / 5.5, 0.018, rgb('ffffff', 0.45))
    sunburst(p, 0.5, 0.62, 18, 'ffffff', 0.14)
    circle(p, 0.5, 0.98, 0.36, rgb('26262c'))
    for sx in (-1, 1):
        p.poly([(0.5 + sx * 0.26, 0.48), (0.5 + sx * 0.30, 0.20), (0.5 + sx * 0.08, 0.36)], rgb('26262c'))
        p.poly([(0.5 + sx * 0.24, 0.44), (0.5 + sx * 0.27, 0.27), (0.5 + sx * 0.14, 0.37)], rgb('f29ab0'))
    circle(p, 0.5, 0.58, 0.27, rgb('26262c'))
    circle(p, 0.5, 0.70, 0.10, rgb('fbf6ee'))
    for sx in (-1, 1):
        circle(p, 0.5 + sx * 0.11, 0.55, 0.065, rgb('f4d24a')); p.ell(0.5 + sx * 0.11, 0.55, 0.022, 0.055, rgb('111114'))
        circle(p, 0.5 + sx * 0.11 - 0.02, 0.52, 0.016, rgb('ffffff'))
        for j in range(2): p.curve([(0.5 + sx * 0.17, 0.68 + j * 0.03), (0.5 + sx * 0.38, 0.64 + j * 0.06)], rgb('ffffff', 0.8), 0.6)
        circle(p, 0.5 + sx * 0.19, 0.66, 0.03, rgb('f48aa8', 0.55))
    p.poly([(0.47, 0.64), (0.53, 0.64), (0.5, 0.68)], rgb('f27a9a'))
    p.rect(0.30, 0.80, 0.40, 0.20, p.lin(0.3, 0, 0.7, 0, [(0, rgb('9aa4b0')), (0.45, rgb('f0f4f8')), (1, rgb('7a8494'))]))
    p.rect(0.30, 0.84, 0.40, 0.14, rgb('3a6ac8'))
    p.ell(0.5, 0.91, 0.06, 0.03, rgb('ffb45a')); p.poly([(0.55, 0.91), (0.59, 0.88), (0.59, 0.94)], rgb('ffb45a'))
    for sx in (-1, 1): p.ell(0.5 + sx * 0.12, 0.81, 0.05, 0.035, rgb('26262c'))
    ribbon(p, 0.5, 0.11, 0.62, 0.15, 'c8304e', '8a1a34', 'MOCHI', size=8)
    starburst(p, 0.82, 0.36, 0.15, 'ffd23a', 12, 0.8)
    title(p, 'NEW!', 'Archivo Black', 7, 0.82, 0.40, 'c8304e', maxw=0.22, rot=-0.3)

def diamond_dentist(p, r, f=0):
    p.fill(p.lin(0, 0, 1, 1, [(0, rgb('e6fbf8')), (1, rgb('8ed8d8'))]))
    sunburst(p, 0.25, 0.5, 16, 'ffffff', 0.35, rot=0.1)
    circle(p, 0.25, 0.52, 0.20, p.rad(0.25, 0.52, 0.2, [(0, rgb('ffffff', 0.9)), (1, rgb('ffffff', 0))]))
    c = p.c
    def tooth(dx=0.0, dy=0.0):
        c.move_to(p.u(0.12 + dx), p.v(0.24 + dy))
        c.curve_to(p.u(0.12 + dx), p.v(0.04 + dy), p.u(0.38 + dx), p.v(0.04 + dy), p.u(0.38 + dx), p.v(0.24 + dy))
        c.curve_to(p.u(0.40 + dx), p.v(0.58 + dy), p.u(0.36 + dx), p.v(0.92 + dy), p.u(0.31 + dx), p.v(0.92 + dy))
        c.curve_to(p.u(0.28 + dx), p.v(0.92 + dy), p.u(0.27 + dx), p.v(0.66 + dy), p.u(0.25 + dx), p.v(0.66 + dy))
        c.curve_to(p.u(0.23 + dx), p.v(0.66 + dy), p.u(0.22 + dx), p.v(0.92 + dy), p.u(0.19 + dx), p.v(0.92 + dy))
        c.curve_to(p.u(0.14 + dx), p.v(0.92 + dy), p.u(0.10 + dx), p.v(0.58 + dy), p.u(0.12 + dx), p.v(0.24 + dy)); c.close_path()
    tooth(0.012, 0.03); p.src(rgb('2a7a8a', 0.35)); c.fill()
    tooth(); c.set_line_width(p.k(1.6)); p.src(rgb('2a5a6a')); c.stroke_preserve()
    p.src(p.lin(0.12, 0, 0.4, 0, [(0, rgb('ffffff')), (0.65, rgb('f4f8fa')), (1, rgb('c4d4dc'))])); c.fill()
    for sx in (-1, 1):   # happy face
        circle(p, 0.25 + sx * 0.05, 0.40, 0.016, rgb('2a3a4a')); circle(p, 0.25 + sx * 0.05 - 0.005, 0.39, 0.005, rgb('ffffff'))
        circle(p, 0.25 + sx * 0.085, 0.47, 0.018, rgb('f8a8b8', 0.7))
    p.curve([(0.22, 0.47), (0.25, 0.51), (0.28, 0.47)], rgb('2a3a4a'), 1.0)
    gx, gy = 0.33, 0.22
    p.poly([(gx - 0.035, gy), (gx - 0.02, gy - 0.06), (gx + 0.02, gy - 0.06), (gx + 0.035, gy), (gx, gy + 0.07)], rgb('3ad0e8'))
    p.poly([(gx - 0.02, gy - 0.06), (gx, gy), (gx - 0.035, gy)], rgb('b8f6ff')); p.poly([(gx + 0.02, gy - 0.06), (gx + 0.035, gy), (gx, gy)], rgb('1aa0c0'))
    for (x, y, s) in [(0.40, 0.10, 0.04), (0.06, 0.30, 0.025), (0.44, 0.62, 0.02), (0.05, 0.80, 0.02)]: sparkle(p, x, y, s)
    title(p, 'DIAMOND', 'Archivo Black', 11, 0.72, 0.36, '1e6a80', outline='ffffff', ow=0.7, shadow=(0.6, 0.8, '1e4a5a', 0.4), maxw=0.48)
    ribbon(p, 0.72, 0.56, 0.38, 0.16, '1e8a9a', '125a68', 'DENTIST', size=6.5)
    for i in range(5): sparkle(p, 0.60 + i * 0.06, 0.80, 0.022, 'f2c43a')     # five stars
    inner_border(p, 'ffffff', 1.6, 0.6, 0.8)

def bees_knees(p, r, f=0):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('ffe7a0')), (1, rgb('f2b43a'))]))
    for i in range(8):
        for j in range(9):
            x = i * 0.15 + (j % 2) * 0.075; y = j * 0.085
            p.poly([(x + 0.065 * math.cos(a), y + 0.065 * math.sin(a) * p.W / p.H) for a in [k * PI / 3 for k in range(6)]], rgb('d8901e', 0.30), width=0.8)
    c = p.c   # honey dripping from the top edge
    c.move_to(0, 0)
    for i in range(9):
        x = i / 8; l = [0.08, 0.14, 0.06, 0.18, 0.09, 0.12, 0.05, 0.16, 0.08][i]
        c.line_to(p.u(x - 0.03), p.v(0.04)); c.curve_to(p.u(x - 0.02), p.v(l), p.u(x + 0.02), p.v(l), p.u(x + 0.03), p.v(0.04))
    c.line_to(p.W, 0); c.close_path(); p.src(p.lin(0, 0, 0, 0.18, [(0, rgb('e8901a')), (1, rgb('c8701a'))])); c.fill()
    p.ell(0.5, 0.92, 0.34, 0.03, rgb('7a4a10', 0.35))
    p.rect(0.18, 0.46, 0.64, 0.46, p.lin(0.18, 0, 0.82, 0, [(0, rgb('b8620e')), (0.3, rgb('ffb83a')), (0.6, rgb('f2a22a')), (1, rgb('9a500e'))]))
    p.rect(0.22, 0.48, 0.05, 0.40, rgb('ffffff', 0.35))
    p.rect(0.15, 0.38, 0.70, 0.10, rgb('fbf6ea'))
    for i in range(14): p.rect(0.15 + i * 0.05, 0.38, 0.025, 0.10, rgb('c8302e', 0.85))
    p.rect(0.15, 0.46, 0.70, 0.015, rgb('7a1a14', 0.6))
    p.rect(0.26, 0.58, 0.48, 0.24, rgb('fff6e2')); p.poly([(0.27, 0.59), (0.73, 0.59), (0.73, 0.81), (0.27, 0.81)], rgb('8a4a10'), width=0.6)
    title(p, 'HONEY', 'Archivo Black', 7, 0.5, 0.73, 'b8620e', maxw=0.42)
    c.save(); c.translate(p.u(0.80), p.v(0.42)); c.rotate(0.6); c.translate(-p.u(0.80), -p.v(0.42))
    p.rect(0.79, 0.10, 0.03, 0.30, rgb('a8743a'))
    for j in range(4): p.ell(0.805, 0.36 + j * 0.022, 0.06, 0.012, rgb('c8884a'))
    c.restore()
    bx = 0.70 + 0.06 * math.cos(f * PI / 2); by = 0.24 + 0.03 * math.sin(f * PI / 2)
    for k_ in range(6): circle(p, bx - 0.08 - k_ * 0.06, by + 0.05 + math.sin(k_) * 0.03, 0.007, rgb('7a4a10', 0.6))
    p.ell(bx - 0.02, by - 0.045, 0.05, 0.03, rgb('ffffff', 0.8), -0.5); p.ell(bx + 0.03, by - 0.05, 0.05, 0.03, rgb('ffffff', 0.8), 0.5)
    p.ell(bx, by, 0.075, 0.04, rgb('f8c82a'))
    for kx in (-0.02, 0.02): p.rect(bx + kx - 0.012, by - 0.038, 0.024, 0.076, rgb('2a2018'))
    circle(p, bx + 0.07, by, 0.03, rgb('2a2018')); circle(p, bx + 0.078, by - 0.008, 0.008, rgb('ffffff'))
    for (x, y) in [(0.10, 0.94), (0.88, 0.95), (0.08, 0.86)]:     # flowers
        for a0 in range(5): circle(p, x + math.cos(a0 * 1.256) * 0.03, y + math.sin(a0 * 1.256) * 0.02, 0.022, rgb('ffffff'))
        circle(p, x, y, 0.018, rgb('f2b43a'))
    title(p, "BEE'S", 'Archivo Black', 10, 0.36, 0.22, 'fff6e2', outline='7a3a10', ow=0.7, maxw=0.5)
    title(p, 'KNEES', 'Archivo Black', 10, 0.40, 0.33, 'fff6e2', outline='7a3a10', ow=0.7, maxw=0.55)

# ============================================================================ screen ads (4 frames)
def retro_arcade(p, r, f):
    p.fill(p.lin(0, 0, 0, 0.6, [(0, rgb('1a0a3a')), (1, rgb('d8287a'))]))
    for i in range(50): circle(p, r.random(), r.random() * 0.45, 0.002, rgb('ffffff', r.uniform(0.3, 1)))
    c = p.c
    c.save(); c.rectangle(0, 0, p.W, p.v(0.60)); c.clip()
    circle(p, 0.26, 0.50, 0.17, p.lin(0, 0.18, 0, 0.6, [(0, rgb('ffe86a')), (1, rgb('ff4a8a'))]))
    for i in range(5): p.rect(0.08, 0.40 + i * 0.045, 0.36, 0.012 + i * 0.004, rgb('d8287a'))
    c.restore()
    p.poly([(0, 0.60), (0.10, 0.50), (0.18, 0.56), (0.30, 0.46), (0.42, 0.58), (0.5, 0.60)], rgb('2a0a4a'))
    p.rect(0, 0.60, 1, 0.40, rgb('12062a'))     # perspective grid floor, scrolling
    for i in range(-10, 11): p.curve([(0.5 + i * 0.012, 0.60), (0.5 + i * 0.12, 1.0)], rgb('ff4ad8', 0.8), 0.6)
    for j in range(6):
        t = ((j + f / 4) / 6) ** 2; y = 0.60 + 0.40 * t
        p.rect(0, y, 1, 0.006 + t * 0.01, rgb('ff4ad8', 0.8))
    p.rect(0, 0.595, 1, 0.012, rgb('ff9ae8'))
    title(p, 'RETRO', 'Archivo Black', 13, 0.70, 0.32, p.lin(0, 0.14, 0, 0.32, [(0, rgb('ffffff')), (0.5, rgb('9ae8ff')), (1, rgb('3a8ae8'))]),
          outline='1a0a3a', ow=0.6, glow='3ad8ff', maxw=0.5)
    title(p, 'ARCADE', 'Archivo Black', 11, 0.70, 0.52, 'ff4ad8', outline='1a0a3a', ow=0.6, glow='ff4ad8', maxw=0.46, rot=-0.04)
    if f % 2 == 0:
        p.rect(0.52, 0.69, 0.36, 0.16, rgb('0a0418', 0.85))
        title(p, 'INSERT COIN', 'Archivo Black', 5.5, 0.70, 0.81, 'ffe86a', maxw=0.32)

def cloud_nine_screen(p, r, f):
    cloud_nine(p, r, f)

def littlelia_news(p, r, f):
    p.fill(p.lin(0, 0, 1, 1, [(0, rgb('16305a')), (1, rgb('2a5a9a'))]))
    for i in range(8): p.rect(0, 0.2 + i * 0.08, 1, 0.002, rgb('ffffff', 0.06))
    p.rect(0, 0, 1, 0.20, p.lin(0, 0, 0, 0.2, [(0, rgb('e8404a')), (1, rgb('a8202a'))]))
    title(p, 'LITTLELIA NEWS', 'Archivo Black', 7, 0.42, 0.15, 'ffffff', maxw=0.62)
    if f % 2 == 0:
        p.rect(0.80, 0.04, 0.16, 0.12, rgb('ffffff')); title(p, 'LIVE', 'Archivo Black', 4.5, 0.88, 0.135, 'c8202a', maxw=0.12)
    p.rect(0.05, 0.26, 0.42, 0.46, rgb('ffffff', 0.12))
    cx, cy = 0.17, 0.49
    for k_ in range(12):
        a0 = k_ / 12 * 2 * PI + f * PI / 24
        p.stroke_dab(cx + math.cos(a0) * 0.075, cy + math.sin(a0) * 0.15, a0, 0.04, 1.6, rgb('ffd23a'))
    circle(p, cx, cy, 0.05, p.rad(cx, cy, 0.05, [(0, rgb('fff2a0')), (1, rgb('ffc22a'))]))
    title(p, '22°', 'Archivo Black', 13, 0.36, 0.60, 'ffffff', maxw=0.18)
    title(p, 'SUNNY', 'Archivo Black', 10, 0.74, 0.44, 'ffe86a', maxw=0.40)
    title(p, 'WEEKEND', 'Archivo Black', 7, 0.74, 0.62, 'ffffff', maxw=0.40)
    p.rect(0, 0.78, 1, 0.22, rgb('fbf2dc'))
    msg = 'MOCHI THE CAT FOUND SAFE  ·  CAFÉ LUMIÈRE IS HIRING  ·  JAZZ NIGHT SATURDAY  ·  '
    p.c.save(); p.c.rectangle(p.u(0.2), p.v(0.78), p.W, p.H); p.c.clip()
    p.text(msg * 2, 'Archivo Black', 5.5, 1.0 - f * 0.22, 0.96, rgb('1e2a4a'), anchor='l')
    p.c.restore()
    p.rect(0, 0.78, 0.2, 0.22, rgb('ffc22a')); title(p, 'NEWS', 'Archivo Black', 5.5, 0.10, 0.96, '1e2a4a', maxw=0.17)

def pizza_screen(p, r, f):
    c = p.c
    p.fill(p.rad(0.25, 0.4, 0.7, [(0, rgb('a8381a')), (1, rgb('2a0e08'))]))
    for row in range(6):     # brick oven wall
        for col in range(12):
            x = col / 10 - (row % 2) * 0.05; y = row / 6
            p.rect(x + 0.004, y + 0.006, 0.092, 0.155, rgb('ffffff', 0.045))
    p.ell(0.25, 0.92, 0.30, 0.10, rgb('8a5a2a'))     # wooden board
    p.ell(0.25, 0.90, 0.28, 0.09, rgb('b8823e'))
    cx, cy, R = p.u(0.25), p.v(0.60), p.v(0.34)
    a0, a1 = -0.35, 0.45
    c.move_to(cx, cy); c.arc(cx, cy, R, a1, a0 + 2 * PI); c.close_path(); p.src(rgb('c8782e')); c.fill()
    c.move_to(cx, cy); c.arc(cx, cy, R * 0.86, a1, a0 + 2 * PI); c.close_path(); p.src(rgb('f6c64a')); c.fill()
    rnd = random.Random(3)
    for k_ in range(8):
        ang = rnd.uniform(a1 + 0.3, a0 + 2 * PI - 0.3); d = rnd.uniform(0.25, 0.68) * R
        g = cairo.RadialGradient(cx + math.cos(ang) * d - R * 0.04, cy + math.sin(ang) * d - R * 0.04, 0, cx + math.cos(ang) * d, cy + math.sin(ang) * d, R * 0.13)
        g.add_color_stop_rgba(0, *rgb('f06a5a')); g.add_color_stop_rgba(1, *rgb('a8201a'))
        c.arc(cx + math.cos(ang) * d, cy + math.sin(ang) * d, R * 0.12, 0, 2 * PI); c.set_source(g); c.fill()
    lift = [0.0, 0.09, 0.18, 0.09][f] * p.H
    ox, oy = R * 0.30, -lift
    for k_ in range(4):
        t = 0.3 + k_ * 0.17
        c.move_to(cx + R * t, cy - R * 0.05 + R * 0.08 * k_); c.line_to(cx + ox + R * t, cy + oy - R * 0.05 + R * 0.08 * k_)
        p.src(rgb('ffe08a')); c.set_line_width(p.k(0.8 + (lift / p.H) * 5)); c.stroke()
    c.move_to(cx + ox, cy + oy); c.arc(cx + ox, cy + oy, R, a0, a1); c.close_path(); p.src(rgb('c8782e')); c.fill()
    c.move_to(cx + ox, cy + oy); c.arc(cx + ox, cy + oy, R * 0.86, a0, a1); c.close_path(); p.src(rgb('f6c64a')); c.fill()
    c.arc(cx + ox + R * 0.55, cy + oy + R * 0.03, R * 0.12, 0, 2 * PI); p.src(rgb('c8302a')); c.fill()
    for k_ in range(3):      # steam
        x = 0.16 + k_ * 0.08
        p.curve([(x, 0.22), (x - 0.02, 0.12 - f * 0.01), (x + 0.01, 0.02)], rgb('ffffff', 0.35), 1.4)
    title(p, 'PIXEL', 'Archivo Black', 10, 0.74, 0.36, 'fff6e0', glow='ff7a3a', maxw=0.38)
    title(p, 'PIZZA', 'Archivo Black', 13, 0.74, 0.62, 'ffd23a', outline='5a1a0e', ow=0.6, glow='ffb23a', maxw=0.44)
    ribbon(p, 0.74, 0.80, 0.34, 0.13, 'c8302a', '7a1a14', '2 COINS', size=5)

# id, blocks w, h, function, display name (en), (ru)
BILLBOARDS = [
    ('pixel_pizza', 3, 2, pixel_pizza, 'Pixel Pizza Billboard', 'Щит «Pixel Pizza»'),
    ('golden_carrot_juice', 3, 2, carrot_juice, 'Golden Carrot Juice Billboard', 'Щит «Golden Carrot Juice»'),
    ('cloud_nine', 4, 2, cloud_nine, 'Cloud Nine Airlines Billboard', 'Щит «Cloud Nine Airlines»'),
    ('mochi_cat_food', 2, 2, mochi_cat_food, 'Mochi Cat Food Billboard', 'Щит «Mochi Cat Food»'),
    ('diamond_dentist', 3, 2, diamond_dentist, 'Diamond Dentist Billboard', 'Щит «Diamond Dentist»'),
    ('bees_knees', 2, 3, bees_knees, "Bee's Knees Honey Billboard", 'Щит «Bee’s Knees Honey»'),
]
SCREENS = [
    ('retro_arcade', retro_arcade, 5),
    ('cloud_nine_flight', cloud_nine_screen, 7),
    ('littlelia_news', littlelia_news, 6),
    ('pizza_pull', pizza_screen, 6),
]

def draw(fn, w, h, seed, frame=0, grade='modern'):
    p = P(w, h)
    fn(p, random.Random(seed), frame)
    return finish(p.image(), w, h, grade, seed=seed + frame, blur=0.22)

def main():
    out = 'src/main/resources/assets/cozybillboards/textures/ad'
    os.makedirs(out, exist_ok=True)
    for i, (aid, w, h, fn, *_x) in enumerate(BILLBOARDS):
        Image.fromarray(draw(fn, w, h, 500 + i).astype(np.uint8)).save(f'{out}/{aid}.png')
    for i, (aid, fn, _t) in enumerate(SCREENS):
        frames = [draw(fn, 4, 2, 700 + i, f) for f in range(4)]
        Image.fromarray(np.concatenate(frames, 0).astype(np.uint8)).save(f'{out}/{aid}.png')

if __name__ == '__main__':
    main()
