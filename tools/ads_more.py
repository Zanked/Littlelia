"""More Littlelia ads, drawn with the paintings toolkit (MiniaTuria-like finish), 32 px per block.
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

def stripes(p, col, n=10, a=0.12):
    for i in range(n):
        p.c.save(); p.c.translate(p.u(i / n * 1.6 - 0.3), 0); p.c.rotate(0.5)
        p.c.rectangle(0, -p.H, p.u(0.05), p.H * 3); p.src(rgb(col, a)); p.c.fill(); p.c.restore()

def sparkle(p, x, y, s, col='ffffff', a=1.0):
    p.poly([(x, y - s), (x + s * 0.2, y - s * 0.2), (x + s, y), (x + s * 0.2, y + s * 0.2), (x, y + s),
            (x - s * 0.2, y + s * 0.2), (x - s, y), (x - s * 0.2, y - s * 0.2)], rgb(col, a))

def cloud(p, x, y, s, a=0.95):
    for (dx, dy, rr) in [(-0.9, 0.15, 0.55), (-0.35, -0.2, 0.7), (0.3, -0.3, 0.8), (0.9, 0.05, 0.6), (0.0, 0.2, 0.7)]:
        p.ell(x + dx * s, y + dy * s * (p.W / p.H), rr * s, rr * s, rgb('ffffff', a))
    p.rect(x - 0.9 * s, y + 0.15 * s * (p.W / p.H), 1.8 * s, 0.4 * s * (p.W / p.H), rgb('ffffff', a))

# ============================================================================ billboards
def pixel_pizza(p, r, f=0):
    p.fill(rgb('c8342e'))
    for i in range(12):
        p.rect(i / 12, 0, 1 / 24, 1, rgb('ffffff', 0.18)); p.rect(0, i / 8, 1, 1 / 16, rgb('ffffff', 0.18))
    cx, cy, R = 0.27, 0.55, 0.30          # a slice, tip down-left
    pts = [(cx - 0.20, cy + 0.38), (cx + 0.12, cy - 0.40), (cx + 0.30, cy - 0.22)]
    p.poly(pts, rgb('f3c45a'))
    p.poly([(cx + 0.10, cy - 0.42), (cx + 0.33, cy - 0.20), (cx + 0.30, cy - 0.16), (cx + 0.09, cy - 0.36)], rgb('c8782e'))
    for (x, y) in [(0.25, 0.42), (0.34, 0.34), (0.17, 0.62), (0.29, 0.52)]:
        p.ell(x, y, 0.035, 0.035, rgb('c8342e')); p.ell(x - 0.008, y - 0.01, 0.012, 0.01, rgb('f07a6a'))
    for (x, y) in [(0.21, 0.52), (0.31, 0.44)]: p.ell(x, y, 0.012, 0.02, rgb('3a8a3a'))
    p.curve([(0.13, 0.86), (0.12, 0.95)], rgb('f3c45a'), 2.0)          # cheese drip
    p.rect(0.50, 0.12, 0.42, 0.76, rgb('fbf2dc'))
    p.text('Pixel', 'TeX Gyre Chorus', 13, 0.71, 0.36, rgb('b8302e'), maxw=0.38)
    p.text('PIZZA', 'Anton', 15, 0.71, 0.64, rgb('2a6a3a'), maxw=0.38)
    p.text('hot slice · 2 coins', 'Crimson Text', 4.5, 0.71, 0.80, rgb('7a3a1e'), slant=I, maxw=0.38)

def carrot_juice(p, r, f=0):
    p.fill(p.lin(0, 0, 1, 1, [(0, rgb('2a2440')), (1, rgb('4a2c5a'))]))
    for i in range(40): p.ell(r.random(), r.random() * 0.7, 0.004, 0.004, rgb('fff3c0', r.uniform(0.3, 0.9)))
    p.ell(0.25, 0.50, 0.24, 0.24, p.rad(0.25, 0.5, 0.26, [(0, rgb('ffd35a', 0.5)), (1, rgb('ffd35a', 0))]))
    # glass of juice
    p.poly([(0.16, 0.26), (0.34, 0.26), (0.32, 0.88), (0.18, 0.88)], rgb('ffffff', 0.25))
    p.poly([(0.165, 0.36), (0.335, 0.36), (0.32, 0.86), (0.18, 0.86)], p.lin(0.16, 0, 0.34, 0, [(0, rgb('f08a1e')), (0.4, rgb('ffc04a')), (1, rgb('d8661a'))]))
    p.rect(0.19, 0.40, 0.02, 0.40, rgb('ffffff', 0.4))
    # golden carrot leaning on the glass
    p.poly([(0.36, 0.30), (0.44, 0.30), (0.40, 0.86)], p.lin(0.36, 0, 0.44, 0, [(0, rgb('ffe07a')), (1, rgb('c8962a'))]))
    for j in range(3): p.ell(0.38 + j * 0.02, 0.24, 0.012, 0.05, rgb('5aa84a'), -0.3 + j * 0.3)
    for y in (0.42, 0.55, 0.68): p.curve([(0.375, y), (0.405, y + 0.01)], rgb('b8862a'), 0.6)
    sparkle(p, 0.46, 0.34, 0.03, 'fff3c0'); sparkle(p, 0.12, 0.22, 0.025, 'fff3c0')
    p.text('Golden Carrot', 'TeX Gyre Chorus', 10, 0.73, 0.36, rgb('ffd35a'), maxw=0.48)
    p.text('JUICE', 'Cardo', 9, 0.73, 0.58, rgb('fff3e0'), weight=B, spacing=2.0, maxw=0.42)
    p.text('see in the dark!', 'Crimson Text', 4.5, 0.73, 0.76, rgb('e8c8f0'), slant=I, maxw=0.45)

def cloud_nine(p, r, f=0):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('7ab8e8')), (1, rgb('cfe8f6'))]))
    for (x, y, sc) in [(0.12, 0.80, 0.05), (0.42, 0.88, 0.06), (0.86, 0.82, 0.05), (0.60, 0.16, 0.03)]:
        cloud(p, x, y, sc)
    px = 0.10 + f * 0.06
    p.c.save(); p.c.translate(p.u(px + 0.15), p.v(0.42)); p.c.rotate(-0.12); p.c.translate(-p.u(px + 0.15), -p.v(0.42))
    p.ell(px + 0.15, 0.42, 0.13, 0.03, rgb('fbfbfb'))                  # fuselage
    p.poly([(px + 0.12, 0.42), (px + 0.20, 0.42), (px + 0.10, 0.62)], rgb('e85a6a'))   # wing
    p.poly([(px + 0.03, 0.42), (px + 0.06, 0.42), (px + 0.01, 0.30)], rgb('e85a6a'))   # tail
    for j in range(5): p.ell(px + 0.12 + j * 0.025, 0.415, 0.006, 0.008, rgb('5a7a9a'))
    p.c.restore()
    p.curve([(px - 0.25, 0.50), (px + 0.0, 0.45)], rgb('ffffff', 0.7), 1.2)
    p.text('Cloud Nine', 'TeX Gyre Chorus', 12, 0.70, 0.40, rgb('2a4a7a'), maxw=0.5)
    p.text('AIRLINES', 'Cardo', 6, 0.70, 0.58, rgb('e85a6a'), weight=B, spacing=2.0, maxw=0.46)
    p.text('fly to Littlelia', 'Crimson Text', 4.5, 0.70, 0.74, rgb('3a5a7a'), slant=I, maxw=0.45)

def mochi_cat_food(p, r, f=0):
    p.fill(rgb('f6d8e0'))
    for i in range(30): p.ell(r.random(), r.random(), 0.01, 0.01, rgb('e8a8b8', 0.6))
    # tin can
    p.rect(0.12, 0.48, 0.30, 0.42, p.lin(0.12, 0, 0.42, 0, [(0, rgb('a8b0b8')), (0.4, rgb('e8eef2')), (1, rgb('8890a0'))]))
    p.rect(0.12, 0.55, 0.30, 0.28, rgb('5a8ac8')); p.ell(0.27, 0.48, 0.15, 0.03, rgb('d8dee6'))
    p.ell(0.27, 0.69, 0.07, 0.07, rgb('fff6e8')); p.ell(0.27, 0.69, 0.035, 0.022, rgb('e8a050'))     # fish
    # the cat
    p.ell(0.68, 0.70, 0.22, 0.20, rgb('2e2e34'))
    p.ell(0.68, 0.42, 0.18, 0.15, rgb('2e2e34'))
    for sx in (-1, 1):
        p.poly([(0.68 + sx * 0.16, 0.36), (0.68 + sx * 0.17, 0.16), (0.68 + sx * 0.05, 0.30)], rgb('2e2e34'))
        p.ell(0.68 + sx * 0.07, 0.40, 0.03, 0.035, rgb('e8d050')); p.ell(0.68 + sx * 0.07, 0.40, 0.01, 0.03, rgb('1a1a1a'))
    p.ell(0.68, 0.50, 0.07, 0.04, rgb('fbf6ee'))
    p.text('MOCHI', 'Archivo Black', 9, 0.27, 0.22, rgb('c8485e'), maxw=0.40)
    p.text('cat food', 'TeX Gyre Chorus', 6, 0.27, 0.36, rgb('5a3a4a'), maxw=0.36)

def diamond_dentist(p, r, f=0):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('dff4f6')), (1, rgb('a8dce6'))]))
    stripes(p, 'ffffff', 10, 0.15)
    # a big shiny tooth with a diamond
    p.c.move_to(p.u(0.14), p.v(0.20))
    p.c.curve_to(p.u(0.14), p.v(0.05), p.u(0.40), p.v(0.05), p.u(0.40), p.v(0.20))
    p.c.curve_to(p.u(0.42), p.v(0.55), p.u(0.38), p.v(0.92), p.u(0.33), p.v(0.92))
    p.c.curve_to(p.u(0.30), p.v(0.92), p.u(0.29), p.v(0.60), p.u(0.27), p.v(0.60))
    p.c.curve_to(p.u(0.25), p.v(0.60), p.u(0.24), p.v(0.92), p.u(0.21), p.v(0.92))
    p.c.curve_to(p.u(0.16), p.v(0.92), p.u(0.12), p.v(0.55), p.u(0.14), p.v(0.20)); p.c.close_path()
    p.src(p.lin(0.12, 0, 0.42, 0, [(0, rgb('ffffff')), (0.6, rgb('f2f6f8')), (1, rgb('c8d4dc'))])); p.c.fill()
    p.poly([(0.24, 0.30), (0.30, 0.30), (0.32, 0.35), (0.27, 0.44), (0.22, 0.35)], rgb('5ad8e8'))
    p.poly([(0.24, 0.30), (0.27, 0.35), (0.22, 0.35)], rgb('b8f4fa')); p.poly([(0.30, 0.30), (0.32, 0.35), (0.27, 0.35)], rgb('2ab0c8'))
    sparkle(p, 0.36, 0.14, 0.04); sparkle(p, 0.10, 0.32, 0.025)
    p.text('Diamond', 'TeX Gyre Chorus', 11, 0.70, 0.36, rgb('1e7a8e'), maxw=0.5)
    p.text('DENTIST', 'Cardo', 8, 0.70, 0.58, rgb('2a3a4a'), weight=B, spacing=2.0, maxw=0.46)
    p.text('smiles that shine', 'Crimson Text', 4.5, 0.70, 0.76, rgb('3a6a7a'), slant=I, maxw=0.45)

def bees_knees(p, r, f=0):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('fbe6a8')), (1, rgb('f2c25a'))]))
    for i in range(7):                        # honeycomb
        for j in range(5):
            x = 0.1 + i * 0.15 + (j % 2) * 0.075; y = 0.06 + j * 0.10
            p.poly([(x + 0.06 * math.cos(a), y + 0.04 * math.sin(a)) for a in [k * PI / 3 for k in range(6)]], rgb('e8a838', 0.35), width=0.8)
    # honey jar
    p.rect(0.22, 0.46, 0.56, 0.42, p.lin(0.22, 0, 0.78, 0, [(0, rgb('c87a1a')), (0.35, rgb('f6b23a')), (1, rgb('a8601a'))]))
    p.rect(0.20, 0.40, 0.60, 0.07, rgb('b8302e')); p.rect(0.20, 0.40, 0.60, 0.015, rgb('e85a4a'))
    p.rect(0.30, 0.58, 0.40, 0.18, rgb('fbf2dc'))
    p.text('honey', 'TeX Gyre Chorus', 7, 0.5, 0.71, rgb('8a4a1a'))
    p.curve([(0.40, 0.47), (0.41, 0.53), (0.40, 0.56)], rgb('f6b23a'), 2.0)
    # the bee
    bx, by = 0.68 + 0.08 * math.cos(f * PI / 2), 0.28 + 0.04 * math.sin(f * PI / 2)
    p.ell(bx - 0.03, by - 0.04, 0.05, 0.03, rgb('ffffff', 0.7), -0.5); p.ell(bx + 0.03, by - 0.045, 0.05, 0.03, rgb('ffffff', 0.7), 0.5)
    p.ell(bx, by, 0.07, 0.04, rgb('f2c22a'))
    for k in (-1, 1): p.rect(bx + k * 0.022 - 0.01, by - 0.04, 0.02, 0.08, rgb('2a2018'))
    p.ell(bx + 0.06, by, 0.025, 0.025, rgb('2a2018'))
    p.curve([(bx - 0.16, by + 0.08), (bx - 0.12, by + 0.02), (bx - 0.08, by + 0.03)], rgb('8a6a2a', 0.6), 0.6)
    p.text("Bee's Knees", 'TeX Gyre Chorus', 9, 0.42, 0.16, rgb('8a3a1a'), maxw=0.6)

# ============================================================================ screen ads (4 frames)
def retro_arcade(p, r, f):
    p.fill(rgb('140c24'))
    for i in range(16): p.rect(0, i / 16, 1, 0.004, rgb('ff4ad8', 0.15))            # floor grid
    for i in range(30):
        x = (r.random() + f * 0.02) % 1; p.ell(x, r.random() * 0.6, 0.003, 0.003, rgb('ffffff', 0.8))
    # pixel spaceship (original)
    ship = ['...W...', '..WWW..', '.WCWCW.', 'WWWWWWW', 'W.R.R.W']
    sx, sy, c_ = 0.12, 0.38 - 0.02 * (f % 2), 0.018
    cols = {'W': rgb('e8f0ff'), 'C': rgb('3ad8ff'), 'R': rgb('ff5a3a') if f % 2 else rgb('ffd23a')}
    for j, row in enumerate(ship):
        for i, ch in enumerate(row):
            if ch != '.': p.rect(sx + i * c_, sy + j * c_ * 2, c_, c_ * 2, cols[ch])
    p.text('RETRO', 'Archivo Black', 13, 0.63, 0.42, rgb('ffd23a'), maxw=0.55)
    p.text('ARCADE', 'Archivo Black', 9, 0.63, 0.66, rgb('ff4ad8'), maxw=0.5)
    if f % 2 == 0: p.text('INSERT COIN', 'DejaVu Sans Mono', 4.5, 0.63, 0.86, rgb('ffffff'), weight=B, maxw=0.5)

def cloud_nine_screen(p, r, f):
    cloud_nine(p, r, f)

def littlelia_news(p, r, f):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('1e3a6a')), (1, rgb('2a5a9a'))]))
    p.rect(0, 0, 1, 0.20, rgb('c8303a'))
    p.text('LITTLELIA NEWS', 'Archivo Black', 6, 0.5, 0.15, rgb('ffffff'), maxw=0.9)
    # weather: rotating sun
    cx, cy = 0.22, 0.52
    for k in range(10):
        a0 = k / 10 * 2 * PI + f * PI / 20
        p.stroke_dab(cx + math.cos(a0) * 0.09, cy + math.sin(a0) * 0.18, a0, 0.05, 2.0, rgb('ffd23a'))
    p.ell(cx, cy, 0.07, 0.07, rgb('ffe27a'))
    p.ell(cx + 0.08, cy + 0.12, 0.08, 0.05, rgb('ffffff'))
    p.text('SUNNY', 'Archivo Black', 7, 0.62, 0.48, rgb('ffffff'), maxw=0.5)
    p.text('22°  ·  light breeze', 'Crimson Text', 4.5, 0.62, 0.64, rgb('d8e8ff'), maxw=0.55)
    # ticker
    p.rect(0, 0.78, 1, 0.22, rgb('fbf2dc'))
    msg = 'Mochi the cat found safe!  ·  Café Lumière hiring  ·  Jazz Night on Saturday  ·  '
    p.text(msg * 2, 'Bitter', 4.5, 1.0 - f * 0.25, 0.93, rgb('2a2a3a'), weight=B, anchor='l')

def pizza_screen(p, r, f):
    c = p.c
    p.fill(p.lin(0, 0, 1, 0, [(0, rgb('3a1a10')), (1, rgb('6a2a18'))]))
    for i in range(0, 10): p.rect(i / 10, 0, 0.05, 1, rgb('ffffff', 0.04))
    cx, cy, R = p.u(0.22), p.v(0.56), p.v(0.38)
    a0, a1 = -0.35, 0.45                       # the slice being lifted
    def disc(rad, col, skip=True):
        c.move_to(cx, cy) if skip else None
        if skip: c.arc(cx, cy, rad, a1, a0 + 2 * PI)
        else: c.arc(cx, cy, rad, 0, 2 * PI)
        c.close_path(); p.src(col); c.fill()
    disc(R, rgb('c8782e')); disc(R * 0.86, rgb('f3c45a'))
    rnd = random.Random(3)
    for k in range(7):
        ang = rnd.uniform(a1 + 0.3, a0 + 2 * PI - 0.3); d = rnd.uniform(0.25, 0.65) * R
        c.arc(cx + math.cos(ang) * d, cy + math.sin(ang) * d, R * 0.12, 0, 2 * PI); p.src(rgb('c8342e')); c.fill()
    lift = [0.0, 0.08, 0.16, 0.08][f] * p.H
    ox, oy = R * 0.25, -lift
    c.move_to(cx + ox, cy + oy); c.arc(cx + ox, cy + oy, R, a0, a1); c.close_path(); p.src(rgb('c8782e')); c.fill()
    c.move_to(cx + ox, cy + oy); c.arc(cx + ox, cy + oy, R * 0.86, a0, a1); c.close_path(); p.src(rgb('f3c45a')); c.fill()
    c.arc(cx + ox + R * 0.55, cy + oy + R * 0.02, R * 0.12, 0, 2 * PI); p.src(rgb('c8342e')); c.fill()
    for k in range(4):                         # stretching cheese
        t = 0.25 + k * 0.18
        x0 = cx + math.cos(a0 + 0.1) * R * t; y0 = cy + math.sin(a1 - 0.1) * R * t * 0.2
        c.move_to(cx + R * t * 0.9, cy + R * 0.1 * k - R * 0.1)
        c.line_to(cx + ox + R * t * 0.9, cy + oy + R * 0.1 * k - R * 0.1)
        p.src(rgb('ffe08a')); c.set_line_width(p.k(0.8 + (lift / p.H) * 4)); c.stroke()
    p.text('Pixel PIZZA', 'Archivo Black', 9, 0.72, 0.42, rgb('ffd23a'), maxw=0.48)
    p.text('open till midnight', 'Crimson Text', 4.5, 0.72, 0.62, rgb('ffe8d0'), slant=I, maxw=0.45)
    p.text('2 coins a slice', 'DejaVu Sans', 3.8, 0.72, 0.80, rgb('ffffff'), weight=B, maxw=0.45)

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

def draw(fn, w, h, seed, frame=0, grade='print', grain=None):
    p = P(w, h)
    fn(p, random.Random(seed), frame)
    a = finish(p.image(), w, h, grade, seed=seed + frame, blur=0.3)
    return a

def main():
    out = 'src/main/resources/assets/cozybillboards/textures/ad'
    os.makedirs(out, exist_ok=True)
    for i, (aid, w, h, fn, *_x) in enumerate(BILLBOARDS):
        a = draw(fn, w, h, 500 + i)
        Image.fromarray(a.astype(np.uint8)).save(f'{out}/{aid}.png')
    for i, (aid, fn, _t) in enumerate(SCREENS):
        frames = [draw(fn, 4, 2, 700 + i, f, grade='modern') for f in range(4)]
        Image.fromarray(np.concatenate(frames, 0).astype(np.uint8)).save(f'{out}/{aid}.png')

if __name__ == '__main__':
    main()
