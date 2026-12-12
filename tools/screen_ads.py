"""Animated LED-screen ads for invented brands.
Each ad: 4 frames of 128x64 stacked vertically (128x256 png). Usage: python3 screen_ads.py OUT_DIR"""
import math, os, random, sys
import cairocffi as cairo
import numpy as np
from PIL import Image

S = 3
FW, FH = 256, 128
W, H = FW * S, FH * S
FRAMES = 4
OUT_W, OUT_H = 128, 64   # 32 px per block on a 4x2 screen

def rgb(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def lin(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in stops: g.add_color_stop_rgba(o, *col)
    return g

def radial(cx, cy, r, stops):
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
    for o, col in stops: g.add_color_stop_rgba(o, *col)
    return g

def ellipse(c, cx, cy, rx, ry):
    c.save(); c.translate(cx, cy); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()

def text(c, txt, font, size, cx, y, fill, slant=cairo.FONT_SLANT_NORMAL, weight=cairo.FONT_WEIGHT_NORMAL,
         spacing=0, shadow=None, glow=None, maxw=None):
    c.select_font_face(font, slant, weight); c.set_font_size(size)
    adv = [c.text_extents(ch)[4] for ch in txt]
    total = sum(adv) + spacing * (len(txt) - 1)
    if maxw and total > maxw:   # shrink to fit
        k = maxw / total; size *= k; spacing *= k
        c.set_font_size(size); adv = [c.text_extents(ch)[4] for ch in txt]
        total = sum(adv) + spacing * (len(txt) - 1)
    def run(dx, dy):
        x = cx - total / 2 + dx
        for ch, a in zip(txt, adv):
            c.move_to(x, y + dy); c.text_path(ch); x += a + spacing
    if glow:
        for r_, al in ((10, .10), (6, .16), (3, .25)):
            run(0, 0); c.set_line_width(r_ * S / 3 * 2); c.set_line_join(cairo.LINE_JOIN_ROUND)
            c.set_source_rgba(*glow[:3], al); c.stroke()
    if shadow:
        run(shadow[0], shadow[1]); c.set_source_rgba(*shadow[2]); c.fill()
    run(0, 0)
    c.set_source(fill) if isinstance(fill, cairo.Pattern) else c.set_source_rgba(*fill)
    c.fill()
    return total

def sparkle(c, x, y, r, a):
    c.set_source_rgba(1, 1, 1, a)
    c.move_to(x, y - r); c.curve_to(x + r * .15, y - r * .15, x + r * .15, y - r * .15, x + r, y)
    c.curve_to(x + r * .15, y + r * .15, x + r * .15, y + r * .15, x, y + r)
    c.curve_to(x - r * .15, y + r * .15, x - r * .15, y + r * .15, x - r, y)
    c.curve_to(x - r * .15, y - r * .15, x - r * .15, y - r * .15, x, y - r); c.fill()

# ================================================================== ads
def fizzberry(c, f):
    c.rectangle(0, 0, W, H); c.set_source(lin(0, 0, W, H, [(0, rgb('46c3c6')), (1, rgb('f48fb1'))])); c.fill()
    cx, cy = W * 0.22, H * 0.55
    c.save(); c.translate(cx, cy); c.rotate(f * math.pi / 24)
    for i in range(16):
        if i % 2: continue
        a0 = i * math.pi / 8
        c.move_to(0, 0); c.arc(0, 0, W, a0, a0 + math.pi / 8); c.close_path()
        c.set_source_rgba(1, 1, 1, 0.10); c.fill()
    c.restore()
    c.rectangle(0, 0, W, H); c.set_source(radial(cx, cy, H * 0.6, [(0, rgb('ffffff', .35)), (1, rgb('ffffff', 0))])); c.fill()
    # bottle
    bx, bw, top, bot = cx - 26 * S, 52 * S, 16 * S, 120 * S
    def bottle():
        c.move_to(cx - 7 * S, top); c.line_to(cx + 7 * S, top); c.line_to(cx + 7 * S, top + 22 * S)
        c.curve_to(cx + 26 * S, top + 34 * S, cx + 26 * S, top + 40 * S, cx + 26 * S, top + 50 * S)
        c.line_to(cx + 26 * S, bot - 6 * S); c.curve_to(cx + 26 * S, bot, cx + 20 * S, bot, cx + 14 * S, bot)
        c.line_to(cx - 14 * S, bot); c.curve_to(cx - 20 * S, bot, cx - 26 * S, bot, cx - 26 * S, bot - 6 * S)
        c.line_to(cx - 26 * S, top + 50 * S); c.curve_to(cx - 26 * S, top + 40 * S, cx - 26 * S, top + 34 * S, cx - 7 * S, top + 22 * S)
        c.close_path()
    bottle(); c.set_source(lin(bx, 0, bx + bw, 0, [(0, rgb('9b2f6d')), (.35, rgb('e0559a')), (.7, rgb('c23f84')), (1, rgb('7a2257'))])); c.fill()
    c.save(); bottle(); c.clip()
    random.seed(1)
    for i in range(26):
        x = bx + random.uniform(6, 46) * S; base = random.uniform(0, 110)
        y = bot - ((base + f * 14) % 100) * S
        ellipse(c, x, y, random.uniform(1.2, 2.6) * S, random.uniform(1.2, 2.6) * S)
        c.set_source_rgba(1, .85, .95, .55); c.fill()
    c.rectangle(bx + 7 * S, top + 30 * S, 5 * S, 80 * S); c.set_source_rgba(1, 1, 1, .35); c.fill()
    c.restore()
    # label
    c.rectangle(bx + 2 * S, top + 60 * S, bw - 4 * S, 24 * S); c.set_source_rgba(*rgb('fff4e0')); c.fill()
    text(c, 'Fizz', 'TeX Gyre Chorus', 18 * S, cx, top + 78 * S, rgb('c23f84'))
    c.rectangle(cx - 9 * S, top - 4 * S, 18 * S, 7 * S); c.set_source_rgba(*rgb('f2c14e')); c.fill()
    # berries
    for (x, y, r) in ((cx + 34 * S, bot - 6 * S, 9), (cx + 48 * S, bot - 2 * S, 7)):
        ellipse(c, x, y, r * S, r * S); c.set_source(radial(x - 3 * S, y - 3 * S, r * S * 1.4, [(0, rgb('ff6f9a')), (1, rgb('a3164a'))])); c.fill()
        ellipse(c, x - 3 * S, y - 3 * S, 2 * S, 1.5 * S); c.set_source_rgba(1, 1, 1, .5); c.fill()
    tx = W * 0.66
    text(c, 'Fizzberry', 'TeX Gyre Chorus', 46 * S, tx, 58 * S, rgb('fffaf0'), shadow=(2 * S, 2 * S, rgb('9b2f6d', .7)), glow=rgb('ffffff'), maxw=W * 0.6)
    text(c, 'SODA', 'Cardo', 20 * S, tx, 84 * S, rgb('fff1c9'), weight=cairo.FONT_WEIGHT_BOLD, spacing=8 * S, shadow=(S, S, rgb('7a2257', .6)))
    pulse = [1.0, 1.08, 1.0, 0.94][f]
    text(c, 'Pop the fizz!', 'Crimson Text', 15 * S * pulse, tx, 108 * S, rgb('7a2257'), slant=cairo.FONT_SLANT_ITALIC)
    random.seed(10)
    for i in range(9):
        x, y = random.uniform(.45, .98) * W, random.uniform(.05, .95) * H
        ph = (i + f) % 4
        sparkle(c, x, y, [2, 5, 3, 1][ph] * S, [.5, .95, .7, .3][ph])

def theater(c, f):
    c.rectangle(0, 0, W, H); c.set_source(lin(0, 0, 0, H, [(0, rgb('121a3d')), (1, rgb('2d2350'))])); c.fill()
    random.seed(4)
    for i in range(60):
        x, y = random.uniform(0, W), random.uniform(0, H)
        a = .3 + .7 * ((i + f) % 4 == 0)
        ellipse(c, x, y, .9 * S, .9 * S); c.set_source_rgba(1, 1, .9, a * .8); c.fill()
    # moon
    mx, my = W * 0.13, H * 0.30
    c.rectangle(0, 0, W, H); c.set_source(radial(mx, my, 40 * S, [(0, rgb('fff3c4', .35)), (1, rgb('fff3c4', 0))])); c.fill()
    ellipse(c, mx, my, 15 * S, 15 * S); c.set_source_rgba(*rgb('fff1c2')); c.fill()
    ellipse(c, mx + 7 * S, my - 4 * S, 13 * S, 13 * S); c.set_source_rgba(*rgb('17204a')); c.fill()
    # marquee box with chasing bulbs
    x0, y0, x1, y1 = W * 0.28, 10 * S, W - 10 * S, H - 10 * S
    c.rectangle(x0, y0, x1 - x0, y1 - y0); c.set_source(lin(0, y0, 0, y1, [(0, rgb('7a1f2c')), (1, rgb('4e1220'))])); c.fill()
    c.rectangle(x0 + 6 * S, y0 + 6 * S, x1 - x0 - 12 * S, y1 - y0 - 12 * S); c.set_line_width(1.2 * S); c.set_source_rgba(*rgb('e6b85c')); c.stroke()
    pts = []
    step = 9 * S
    x = x0;
    while x <= x1: pts += [(x, y0), (x, y1)]; x += step
    y = y0 + step
    while y < y1: pts += [(x0, y), (x1, y)]; y += step
    for i, (px, py) in enumerate(pts):
        on = (i // 2 + f) % 3 == 0
        if on:
            ellipse(c, px, py, 4 * S, 4 * S); c.set_source(radial(px, py, 4 * S, [(0, rgb('fff2b0', .9)), (1, rgb('ffd36b', 0))])); c.fill()
        ellipse(c, px, py, 1.8 * S, 1.8 * S); c.set_source_rgba(*(rgb('fff4c8') if on else rgb('8a6a3a'))); c.fill()
    cx = (x0 + x1) / 2
    text(c, 'MOONLIT THEATER', 'Cardo', 11 * S, cx, 32 * S, rgb('e6b85c'), weight=cairo.FONT_WEIGHT_BOLD, spacing=2 * S)
    text(c, 'The Velvet Clock', 'TeX Gyre Chorus', 34 * S, cx, 70 * S, rgb('fff3dc'), glow=rgb('ffcf7a'), shadow=(S, 2 * S, rgb('2a0810', .6)), maxw=(x1 - x0) - 34 * S)
    c.set_source_rgba(*rgb('e6b85c')); c.set_line_width(S)
    c.move_to(cx - 60 * S, 82 * S); c.line_to(cx + 60 * S, 82 * S); c.stroke()
    text(c, 'NOW SHOWING', 'Cardo', 13 * S, cx, 101 * S, rgb('ffe7a8') if f % 2 == 0 else rgb('ffffff'), weight=cairo.FONT_WEIGHT_BOLD, spacing=3 * S)

def cocoa(c, f):
    c.rectangle(0, 0, W, H); c.set_source(lin(0, 0, W, H, [(0, rgb('5a3424')), (1, rgb('2e1a14'))])); c.fill()
    for i in range(0, W, 14 * S):
        c.rectangle(i, 0, 6 * S, H); c.set_source_rgba(1, .85, .6, .04); c.fill()
    cx, cy = W * 0.25, H * 0.62
    c.rectangle(0, 0, W, H); c.set_source(radial(cx, cy, 70 * S, [(0, rgb('ffb36b', .35)), (1, rgb('ffb36b', 0))])); c.fill()
    # saucer + cup
    ellipse(c, cx, cy + 34 * S, 46 * S, 9 * S); c.set_source(lin(cx - 46 * S, 0, cx + 46 * S, 0, [(0, rgb('d9cbb8')), (.4, rgb('fff8ee')), (1, rgb('b8a894'))])); c.fill()
    c.move_to(cx - 32 * S, cy - 14 * S); c.line_to(cx + 32 * S, cy - 14 * S)
    c.curve_to(cx + 30 * S, cy + 22 * S, cx + 20 * S, cy + 32 * S, cx, cy + 32 * S)
    c.curve_to(cx - 20 * S, cy + 32 * S, cx - 30 * S, cy + 22 * S, cx - 32 * S, cy - 14 * S); c.close_path()
    c.set_source(lin(cx - 32 * S, 0, cx + 32 * S, 0, [(0, rgb('c9473f')), (.35, rgb('ef6a5c')), (1, rgb('8e2a27'))])); c.fill()
    c.new_sub_path(); c.arc(cx + 34 * S, cy + 4 * S, 10 * S, -math.pi / 2, math.pi / 2)
    c.set_line_width(4 * S); c.set_source_rgba(*rgb('b23a35')); c.stroke()
    ellipse(c, cx, cy - 14 * S, 32 * S, 6 * S); c.set_source_rgba(*rgb('6b3a22')); c.fill()
    for (mx, my) in ((-12, -16), (2, -17), (13, -14), (-3, -12)):
        c.rectangle(cx + mx * S - 4 * S, cy + my * S - 3 * S, 8 * S, 6 * S); c.set_source_rgba(*rgb('fff7ef')); c.fill()
    # steam
    for k, off in ((-14, 0), (0, 1.6), (14, 3.1)):
        c.move_to(cx + k * S, cy - 22 * S)
        ph = f * math.pi / 2 + off
        for t in range(1, 9):
            y = cy - 22 * S - t * 7 * S
            x = cx + k * S + math.sin(ph + t * .8) * 5 * S
            c.line_to(x, y)
        c.set_line_width(4 * S); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(1, .95, .9, .35); c.stroke()
    tx = W * 0.665
    text(c, 'Café Lumière', 'TeX Gyre Chorus', 38 * S, tx, 50 * S, rgb('fff1d6'), glow=rgb('ffc27a'), shadow=(S, 2 * S, rgb('1a0c06', .6)), maxw=W * 0.58)
    text(c, 'HOT COCOA', 'Cardo', 20 * S, tx, 80 * S, rgb('ffcf8a'), weight=cairo.FONT_WEIGHT_BOLD, spacing=5 * S, maxw=W * 0.5)
    text(c, 'warm up tonight', 'Crimson Text', 14 * S, tx, 104 * S, rgb('e8c9a8'), slant=cairo.FONT_SLANT_ITALIC)

def welcome(c, f):
    c.rectangle(0, 0, W, H); c.set_source(lin(0, 0, 0, H, [(0, rgb('2b1d55')), (.6, rgb('a0457a')), (1, rgb('f29e6b'))])); c.fill()
    random.seed(7)
    for i in range(30):
        ellipse(c, random.uniform(0, W), random.uniform(0, H * .5), .8 * S, .8 * S); c.set_source_rgba(1, 1, 1, .6); c.fill()
    # fireworks, different burst each frame
    bursts = [(.18, .25, 'ffd45a'), (.82, .22, '52e3ff'), (.30, .18, 'ff5fa2'), (.72, .30, 'ffd45a')]
    for i, (bx, by, col) in enumerate(bursts):
        age = (f - i) % 4
        if age > 2: continue
        r = (10 + age * 9) * S; a = [1, .7, .35][age]
        for k in range(14):
            ang = k * 2 * math.pi / 14
            x0, y0 = bx * W + math.cos(ang) * r * .45, by * H + math.sin(ang) * r * .45
            x1, y1 = bx * W + math.cos(ang) * r, by * H + math.sin(ang) * r
            c.move_to(x0, y0); c.line_to(x1, y1); c.set_line_width(1.6 * S); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_source_rgba(*rgb(col)[:3], a); c.stroke()
    # skyline
    random.seed(3)
    x = 0
    rows = []
    while x < W:
        bw = random.randint(14, 30) * S; bh = random.randint(22, 52) * S
        rows.append((x, bw, bh)); x += bw + random.randint(0, 3) * S
    for (x, bw, bh) in rows:
        c.rectangle(x, H - bh, bw, bh); c.set_source_rgba(*rgb('231638')); c.fill()
        for wy in range(int(H - bh + 5 * S), int(H - 4 * S), int(7 * S)):
            for wx in range(int(x + 3 * S), int(x + bw - 4 * S), int(6 * S)):
                on = (wx * 7 + wy * 3 + f * 5) % 11 < 5
                c.rectangle(wx, wy, 3 * S, 3.5 * S); c.set_source_rgba(*(rgb('ffd88a') if on else rgb('3a2a55'))); c.fill()
    cx = W / 2
    text(c, 'welcome to', 'Crimson Text', 14 * S, cx, 30 * S, rgb('ffe9cf'), slant=cairo.FONT_SLANT_ITALIC, spacing=S)
    text(c, 'Littlelia', 'TeX Gyre Chorus', 54 * S, cx, 74 * S, lin(0, 40 * S, 0, 76 * S, [(0, rgb('fff3c4')), (1, rgb('f2b84a'))]),
         glow=rgb('ffd36b'), shadow=(2 * S, 2 * S, rgb('2b1d55', .7)))

ADS = {'fizzberry_soda': fizzberry, 'moonlit_theater': theater, 'cafe_lumiere': cocoa, 'welcome_littlelia': welcome}

def render(fn):
    frames = []
    for f in range(FRAMES):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(surf); fn(c, f); surf.flush()
        a = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)[:, :, [2, 1, 0]].copy()
        im = Image.fromarray(a, 'RGB').resize((OUT_W, OUT_H), Image.LANCZOS)
        arr = np.asarray(im).astype(np.float32)
        arr += np.random.default_rng(f).normal(0, 2.0, arr.shape[:2])[..., None]   # faint screen noise
        frames.append(np.clip(arr, 0, 255).astype(np.uint8))
    return Image.fromarray(np.concatenate(frames, 0), 'RGB')

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name, fn in ADS.items():
        render(fn).save(os.path.join(out, name + '.png'))
