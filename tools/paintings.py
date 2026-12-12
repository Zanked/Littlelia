"""Littlelia paintings: data-driven painting variants in a MiniaTuria-like style, 32 px per block.
Each painting is drawn large with cairo, scaled down, warmed, given grain, and framed (the frame is part of the texture).

Run from the repo root:  python3 tools/paintings.py            (writes textures, variant JSONs, tag, lang, Paintings.java)
                         python3 tools/paintings.py --sheet X  (also writes a contact sheet png to X)
"""
import json, math, os, random, sys
import cairocffi as cairo
import numpy as np
from PIL import Image

M = 'cozybillboards'
PX = 32          # pixels per block in the final texture
S = 6            # supersampling while drawing
PI = math.pi

# ============================================================================ helpers
def rgb(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def mixc(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3)) + (1.0,)

def jit(col, amt, r):
    return tuple(max(0, min(1, col[i] + r.uniform(-amt, amt))) for i in range(3)) + (col[3] if len(col) > 3 else 1,)

class P:
    """Drawing context in canvas pixels; u(x) is a fraction of the width, v(y) of the height, k(n) final pixels."""
    def __init__(self, w, h):
        self.W, self.H = w * PX * S, h * PX * S
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.W, self.H)
        self.c = cairo.Context(self.surf)
        self.c.set_line_cap(cairo.LINE_CAP_ROUND); self.c.set_line_join(cairo.LINE_JOIN_ROUND)
    def u(self, x): return x * self.W
    def v(self, y): return y * self.H
    def k(self, n): return n * S

    def fill(self, col):
        c = self.c; c.rectangle(0, 0, self.W, self.H); self.src(col); c.fill()
    def src(self, col):
        if isinstance(col, cairo.Pattern): self.c.set_source(col)
        else: self.c.set_source_rgba(*col)
    def lin(self, x0, y0, x1, y1, stops):
        g = cairo.LinearGradient(self.u(x0), self.v(y0), self.u(x1), self.v(y1))
        for o, col in stops: g.add_color_stop_rgba(o, *col)
        return g
    def rad(self, x, y, r, stops):
        g = cairo.RadialGradient(self.u(x), self.v(y), 0, self.u(x), self.v(y), self.u(r))
        for o, col in stops: g.add_color_stop_rgba(o, *col)
        return g
    def ell(self, x, y, rx, ry, col, rot=0.0):
        c = self.c; c.save(); c.translate(self.u(x), self.v(y)); c.rotate(rot); c.scale(self.u(rx), self.u(ry))
        c.arc(0, 0, 1, 0, 2 * PI); c.restore(); self.src(col); c.fill()
    def rect(self, x, y, w, h, col):
        self.c.rectangle(self.u(x), self.v(y), self.u(w), self.v(h)); self.src(col); self.c.fill()
    def poly(self, pts, col, close=True, width=None):
        c = self.c
        c.move_to(self.u(pts[0][0]), self.v(pts[0][1]))
        for x, y in pts[1:]: c.line_to(self.u(x), self.v(y))
        if close: c.close_path()
        self.src(col)
        if width: c.set_line_width(self.k(width)); c.stroke()
        else: c.fill()
    def curve(self, pts, col, width):
        """Smooth line through points (Catmull-Rom)."""
        c = self.c
        P_ = [(self.u(x), self.v(y)) for x, y in pts]
        c.move_to(*P_[0])
        for i in range(len(P_) - 1):
            p0 = P_[max(i - 1, 0)]; p1 = P_[i]; p2 = P_[i + 1]; p3 = P_[min(i + 2, len(P_) - 1)]
            c.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                       p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])
        self.src(col); c.set_line_width(self.k(width)); c.stroke()
    def stroke_dab(self, x, y, ang, length, width, col):
        c = self.c
        dx, dy = math.cos(ang) * self.u(length) / 2, math.sin(ang) * self.u(length) / 2
        c.move_to(self.u(x) - dx, self.v(y) - dy); c.line_to(self.u(x) + dx, self.v(y) + dy)
        self.src(col); c.set_line_width(self.k(width)); c.stroke()
    def text(self, txt, font, size, x, y, col, weight=cairo.FONT_WEIGHT_NORMAL, slant=cairo.FONT_SLANT_NORMAL,
             spacing=0.0, maxw=None, anchor='c'):
        c = self.c; c.select_font_face(font, slant, weight); size = self.k(size); c.set_font_size(size)
        sp = self.k(spacing)
        adv = [c.text_extents(ch)[4] for ch in txt]; tot = sum(adv) + sp * (len(txt) - 1)
        if maxw and tot > self.u(maxw):
            f = self.u(maxw) / tot; size *= f; sp *= f; c.set_font_size(size)
            adv = [c.text_extents(ch)[4] for ch in txt]; tot = sum(adv) + sp * (len(txt) - 1)
        X = self.u(x) - (tot / 2 if anchor == 'c' else 0)
        for ch, a in zip(txt, adv):
            c.move_to(X, self.v(y)); c.text_path(ch); X += a + sp
        self.src(col); c.fill()

    def image(self):
        self.surf.flush()
        a = np.frombuffer(self.surf.get_data(), np.uint8).reshape(self.H, self.W, 4)[:, :, [2, 1, 0]].copy()
        return Image.fromarray(a, 'RGB')

# ============================================================================ post-processing & frames
GRADES = {
    # how a picture has aged: warm varnish for old masters, a little faded ink for posters, a light touch for modern prints
    'old':    dict(blur=0.45, desat=0.14, lift=8, contrast=0.97, tone=0.12, sepia=(255, 214, 150), grain=2.8, vignette=0.22, texture='canvas'),
    'print':  dict(blur=0.40, desat=0.14, lift=12, contrast=0.95, tone=0.10, sepia=(255, 226, 180), grain=2.6, vignette=0.16, texture='paper'),
    'modern': dict(blur=0.35, desat=0.08, lift=6, contrast=1.0, tone=0.06, sepia=(255, 232, 196), grain=2.2, vignette=0.10, texture='canvas'),
}

def finish(img, w, h, grade, seed=0, blur=None):
    g = dict(GRADES[grade])
    if blur is not None: g['blur'] = blur
    rng = np.random.default_rng(seed)
    big = np.asarray(img).astype(np.float32)
    H_, W_ = big.shape[:2]
    # soft light from the upper left, a little shadow at the lower right
    yy, xx = np.mgrid[0:H_, 0:W_]
    light = 1.06 - 0.16 * ((xx / W_) * 0.6 + (yy / H_) * 0.4)
    big *= light[..., None]
    img = Image.fromarray(np.clip(big, 0, 255).astype(np.uint8))
    from PIL import ImageFilter
    img = img.filter(ImageFilter.GaussianBlur(g['blur'] * S))          # painterly softness, no vector edges
    img = img.resize((w * PX, h * PX), Image.LANCZOS)
    a = np.asarray(img).astype(np.float32)
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    a = a * (1 - g['desat']) + lum[..., None] * g['desat']              # muted colours
    a = (a - 128) * g['contrast'] + 128                                 # softer contrast
    a = a * (1 - g['lift'] / 255) + g['lift']                           # faded blacks
    sep = (lum[..., None] / 255) * np.array(g['sepia'], np.float32)
    a = a * (1 - g['tone']) + sep * g['tone']                           # warm, aged tone
    h_, w_ = a.shape[:2]
    yy, xx = np.mgrid[0:h_, 0:w_]
    if g['texture'] == 'canvas':                                        # fine canvas weave
        a *= (1 + 0.015 * (((xx + yy) % 2) * 2 - 1))[..., None]
    else:                                                               # paper fibres
        a *= (1 + 0.03 * rng.normal(0, 1, (h_, w_)).clip(-2, 2) * (rng.random((h_, w_)) < 0.15))[..., None]
    v = ((xx - w_ / 2) / (w_ / 2)) ** 2 + ((yy - h_ / 2) / (h_ / 2)) ** 2
    a *= (1 - np.clip(v - 0.35, 0, 1.2) * g['vignette'])[..., None]
    a += rng.normal(0, g['grain'], (h_, w_))[..., None]
    return np.clip(a, 0, 255)

FRAMES = {
    # rings from the outside in: (lit colour, shaded colour)
    'gold':   [('3a2810', '2a1c0a'), ('b8913f', '7a5a22'), ('f6dc90', 'c89a48'), ('d8b05a', '9c7430'), ('a07a30', '74561e'), ('5a4018', '3e2c10')],
    'oak':    [('6e5236', '563e28'), ('d9bb92', 'b39270'), ('c8a67e', 'a2825e'), ('8a6a48', '6e5236')],
    'walnut': [('1e130b', '160d07'), ('7a5236', '553824'), ('5e3c26', '432a1a'), ('3a2416', '2a1a10')],
    'black':  [('060608', '060608'), ('4a4a52', '24242a'), ('1e1e24', '16161a'), ('0e0e10', '0e0e10')],
    'white':  [('a8a094', '8c8478'), ('ffffff', 'e6e0d6'), ('f2ede4', 'dcd5c8'), ('c8c0b2', 'b0a898')],
    'oak_mat':  None,    # oak frame + white passe-partout, for small prints
    'black_mat': None,   # black frame + white passe-partout
    'canvas': None,      # gallery-wrapped canvas: only a soft edge
    'paper': None,       # poster pinned to the wall
}
MATS = {'oak_mat': 'oak', 'black_mat': 'black'}

def rings(a, rs, seed, beading=False):
    h, w = a.shape[:2]
    rng = np.random.default_rng(seed + 99)
    n = len(rs)
    for y in range(h):
        for x in range(w):
            e = min(x, y, w - 1 - x, h - 1 - y)
            if e >= n: continue
            lit = (y == e or x == e) and not (x == w - 1 - e or y == h - 1 - e)
            col = np.array(rgb(rs[e][0 if lit else 1])[:3]) * 255
            if beading and e == 2 and (x + y) % 3 == 0: col = col * 1.15        # baroque beads
            if beading and e == 3 and (x * 7 + y * 3) % 5 == 0: col = col * 0.8  # carved shadows
            a[y, x] = np.clip(col + rng.normal(0, 3.5, 3), 0, 255)
    return n

def inner_shadow(a, n, depth=3, strength=0.42):
    h, w = a.shape[:2]
    for i in range(depth):
        f = 1 - strength * (1 - i / depth)
        a[n + i, n:w - n] *= f; a[n:h - n, n + i] *= f                  # light from the upper left:
        a[h - 1 - n - i, n:w - n] *= 1 - (1 - f) * 0.35                  # strong shadow under the top and left
        a[n:h - n, w - 1 - n - i] *= 1 - (1 - f) * 0.35                  # edges, a faint one on the others

def frame(a, kind, seed=0):
    h, w = a.shape[:2]
    if kind == 'canvas':
        for i in range(2):
            f = 0.72 + 0.12 * i
            a[i, :] *= f; a[:, i] *= f; a[h - 1 - i, :] *= f * 0.9; a[:, w - 1 - i] *= f * 0.9
        return a
    if kind == 'paper':
        rng = np.random.default_rng(seed)
        for i in range(2):
            f = 0.84 + 0.08 * i
            a[i, :] *= f; a[:, i] *= f; a[h - 1 - i, :] *= f; a[:, w - 1 - i] *= f
        for x in range(w):                      # slightly ragged, curled lower corners
            if rng.random() < 0.3: a[h - 1, x] *= 0.8
        a[h - 3:, :3] *= 0.85; a[h - 3:, w - 3:] *= 0.85
        cx = w // 2                             # brass pin with a little shadow
        for dy in range(-1, 3):
            for dx in range(-1, 3):
                if 0 <= 3 + dy < h and abs(dx - 0.5) + abs(dy - 0.5) < 2.2: a[3 + dy, cx + dx] *= 0.75
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if abs(dx) + abs(dy) < 2: a[3 + dy, cx + dx] = [178, 52, 58]
        a[2, cx] = [236, 140, 140]
        return a
    if kind in MATS:
        n = rings(a, FRAMES[MATS[kind]], seed)
        m = max(3, min(h, w) // 10)             # passe-partout
        mat = np.array([242, 236, 224], np.float32)
        rng = np.random.default_rng(seed)
        for y in range(n, h - n):
            for x in range(n, w - n):
                if min(x, y, w - 1 - x, h - 1 - y) < n + m: a[y, x] = mat + rng.normal(0, 2, 3)
        inner_shadow(a, n, 2, 0.25)
        inner_shadow(a, n + m, 1, 0.3)          # bevelled mat edge
        return a
    n = rings(a, FRAMES[kind], seed, beading=(kind == 'gold'))
    inner_shadow(a, n)
    return a

# ============================================================================ the paintings
def starry_night(p, r):           # after Van Gogh (1889, public domain)
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('1c2f6e')), (0.6, rgb('2c4a8c')), (1, rgb('1a2a50'))]))
    # swirling sky: short strokes following a flow field
    centres = [(0.42, 0.30, 1), (0.62, 0.22, -1), (0.30, 0.42, 1)]
    for i in range(2600):
        x, y = r.random(), r.random() * 0.72
        ang = 0.15 * math.sin(x * 9 + y * 4)
        for cx, cy, s in centres:
            d = math.hypot(x - cx, y - cy)
            if d < 0.16: ang = math.atan2(y - cy, x - cx) + s * PI / 2
        col = r.choice([rgb('3b64b5'), rgb('5d8ad6'), rgb('8fb3e8'), rgb('24438f'), rgb('c9dcf0')])
        p.stroke_dab(x, y, ang, 0.03, 1.1, jit(col, 0.05, r))
    # stars and moon with halos of concentric strokes
    for sx, sy, rr in [(0.12, 0.14, 0.05), (0.33, 0.12, 0.04), (0.55, 0.38, 0.045), (0.72, 0.12, 0.04), (0.82, 0.32, 0.035), (0.22, 0.56, 0.03)]:
        for k in range(5):
            rad_ = rr * (1 - k * 0.17)
            col = mixc(rgb('f8f0a0'), rgb('5d8ad6'), 1 - k / 4)
            for t in range(18):
                a0 = t / 18 * 2 * PI
                p.stroke_dab(sx + math.cos(a0) * rad_ * 0.75, sy + math.sin(a0) * rad_, a0 + PI / 2, 0.02, 1.0, col)
        p.ell(sx, sy, rr * 0.25, rr * 0.25, rgb('fffbe0'))
    p.ell(0.90, 0.12, 0.05, 0.05, p.rad(0.90, 0.12, 0.07, [(0, rgb('fff6b0')), (0.6, rgb('f0d050')), (1, rgb('f0d050', 0))]))
    p.ell(0.90, 0.12, 0.028, 0.028, rgb('fff3a0'))
    # hills and village
    p.poly([(0, 0.72), (0.2, 0.66), (0.45, 0.70), (0.7, 0.64), (1, 0.70), (1, 1), (0, 1)], rgb('1e3a5a'))
    for i in range(400):
        x, y = r.random(), 0.70 + r.random() * 0.3
        p.stroke_dab(x, y, r.uniform(-0.3, 0.3), 0.03, 1.0, jit(rgb('2d4f74'), 0.06, r))
    for hx in np.linspace(0.35, 0.9, 11):
        hy = 0.80 + r.uniform(-0.03, 0.04); hw = r.uniform(0.03, 0.05)
        p.rect(hx, hy, hw, 0.05, rgb('2a3550')); p.poly([(hx - 0.005, hy), (hx + hw / 2, hy - 0.03), (hx + hw + 0.005, hy)], rgb('3a3f5a'))
        if r.random() < 0.7: p.rect(hx + hw * 0.35, hy + 0.015, hw * 0.25, 0.015, rgb('f2d36a'))
    p.poly([(0.62, 0.80), (0.635, 0.62), (0.65, 0.80)], rgb('2a3550'))   # church spire
    # cypress: dark flame on the left
    for i in range(500):
        t = r.random(); y = 0.18 + t * 0.82; wdt = 0.02 + 0.09 * t
        x = 0.14 + r.uniform(-wdt, wdt) * (0.6 + 0.4 * math.sin(y * 30))
        p.stroke_dab(x, y, PI / 2 + r.uniform(-0.4, 0.4), 0.06, 1.6, jit(rgb('1d2b1c'), 0.05, r))

def great_wave(p, r):             # after Hokusai (c. 1831, public domain)
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('eadcbc')), (1, rgb('d8c49c'))]))
    for i in range(30):   # sky clouds
        p.ell(r.uniform(0.3, 1), r.uniform(0.05, 0.25), r.uniform(0.04, 0.09), 0.012, rgb('d9c7a2', 0.6))
    # Mount Fuji
    p.poly([(0.55, 0.78), (0.66, 0.60), (0.77, 0.78)], rgb('3c4f6a'))
    p.poly([(0.635, 0.645), (0.66, 0.60), (0.685, 0.645), (0.67, 0.64), (0.66, 0.655), (0.65, 0.64)], rgb('f4ecdc'))
    # sea
    p.rect(0, 0.75, 1, 0.25, p.lin(0, 0.75, 0, 1, [(0, rgb('3d6a9a')), (1, rgb('1e3f6b'))]))
    # the big wave
    pts = [(0.0, 1.0), (0.0, 0.62), (0.08, 0.45), (0.2, 0.28), (0.34, 0.16), (0.48, 0.14), (0.58, 0.20),
           (0.60, 0.28), (0.55, 0.34), (0.50, 0.31), (0.46, 0.36), (0.50, 0.45), (0.58, 0.62), (0.70, 0.84), (0.75, 1.0)]
    p.poly(pts, p.lin(0, 0.14, 0, 1, [(0, rgb('2f5f95')), (0.5, rgb('1f4478')), (1, rgb('153056'))]))
    # inner lines of the wave
    for k in range(7):
        off = k * 0.035
        p.curve([(0.04 + off, 0.95), (0.08 + off, 0.6), (0.2 + off * 0.8, 0.36), (0.36 + off * 0.5, 0.24 + off * 0.3)], rgb('8ab3d8', 0.7), 1.0)
    # foam claws along the crest
    for i in range(140):
        t = r.random()
        x = 0.30 + 0.30 * t; y = 0.15 + 0.2 * (t - 0.5) ** 2 * 4 * 0.5 + r.uniform(-0.03, 0.03)
        p.ell(x, y, 0.008, 0.008, rgb('fbf7ee'))
    for i in range(60):
        a0 = r.uniform(PI * 0.9, PI * 1.9); x = 0.54 + math.cos(a0) * 0.06; y = 0.24 + math.sin(a0) * 0.07
        p.stroke_dab(x, y, a0 + 1.2, 0.03, 1.2, rgb('fbf7ee'))
    for i in range(80):    # spray
        p.ell(r.uniform(0.45, 0.72), r.uniform(0.1, 0.4), 0.005, 0.005, rgb('fbf7ee', 0.9))
    # small waves and boats
    for i in range(10):
        x = r.uniform(0.6, 1.0); y = r.uniform(0.80, 0.97)
        p.curve([(x - 0.05, y), (x, y - 0.04), (x + 0.03, y - 0.01)], rgb('fbf7ee'), 1.2)
    for bx, by, ang in [(0.35, 0.80, 0.3), (0.72, 0.70, -0.2)]:
        p.c.save(); p.c.translate(p.u(bx), p.v(by)); p.c.rotate(ang); p.c.translate(-p.u(bx), -p.v(by))
        p.poly([(bx - 0.12, by), (bx + 0.12, by - 0.01), (bx + 0.10, by + 0.025), (bx - 0.10, by + 0.03)], rgb('e8d2a0'))
        for j in range(6): p.ell(bx - 0.08 + j * 0.03, by - 0.008, 0.006, 0.006, rgb('1f2f44'))
        p.c.restore()
    p.text('Kanagawa', 'Cardo', 4, 0.10, 0.12, rgb('6a4a2a'), anchor='l')

def water_lilies(p, r):           # after Monet (public domain)
    p.fill(p.lin(0, 0, 1, 1, [(0, rgb('5b8f8a')), (0.5, rgb('7fa6b8')), (1, rgb('4c7a74'))]))
    for i in range(1800):
        x, y = r.random(), r.random()
        col = r.choice([rgb('8ab8c8'), rgb('a8c8d8'), rgb('5f8e88'), rgb('3f6e6a'), rgb('c2d6dc'), rgb('9cbfa0')])
        p.stroke_dab(x, y, r.uniform(-0.15, 0.15), 0.04, 1.2, jit(col, 0.04, r))
    for i in range(16):        # lily pads
        x, y = r.random(), r.uniform(0.15, 0.95); rr = r.uniform(0.03, 0.06)
        p.ell(x, y, rr, rr * 0.35, jit(rgb('4f8a4a'), 0.06, r))
        for j in range(8): p.stroke_dab(x + r.uniform(-rr, rr) * 0.8, y + r.uniform(-rr, rr) * 0.25, 0, 0.015, 0.9, rgb('8cc070'))
        if r.random() < 0.6:     # flower
            for j in range(8):
                p.ell(x + r.uniform(-0.01, 0.01), y - rr * 0.25 + r.uniform(-0.008, 0.004), 0.007, 0.005, jit(rgb('f0a8c0'), 0.08, r))
            p.ell(x, y - rr * 0.25, 0.004, 0.003, rgb('fff0a0'))
    for i in range(40):        # willow reflections
        x = r.random(); p.stroke_dab(x, r.uniform(0, 0.3), PI / 2, 0.15, 1.4, rgb('2f5a50', 0.35))

def sunflowers(p, r):             # after Van Gogh (public domain)
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('f0d478')), (1, rgb('e2bd52'))]))
    for i in range(900):
        p.stroke_dab(r.random(), r.random() * 0.7, r.uniform(-0.5, 0.5), 0.05, 1.3, jit(rgb('ecca62'), 0.05, r))
    p.rect(0, 0.70, 1, 0.30, rgb('d99e3c'))
    for i in range(200): p.stroke_dab(r.random(), r.uniform(0.7, 1), 0, 0.06, 1.2, jit(rgb('d08f30'), 0.05, r))
    p.poly([(0.32, 0.55), (0.68, 0.55), (0.66, 0.86), (0.34, 0.86)], p.lin(0.32, 0, 0.68, 0, [(0, rgb('d8a848')), (0.4, rgb('f2d58a')), (1, rgb('b88a30'))]))
    p.rect(0.32, 0.62, 0.36, 0.03, rgb('3c6ab0'))
    p.text('Vincent', 'TeX Gyre Chorus', 3, 0.5, 0.75, rgb('3c6ab0'))
    heads = [(0.35, 0.20, 0.09), (0.62, 0.17, 0.08), (0.48, 0.36, 0.10), (0.25, 0.43, 0.07), (0.75, 0.40, 0.08), (0.55, 0.05, 0.06)]
    for hx, hy, hr in heads:
        p.curve([(hx, hy), (0.5 + (hx - 0.5) * 0.3, 0.56)], rgb('5d7a2a'), 1.3)
    for hx, hy, hr in heads:
        for t in range(22):
            a0 = t / 22 * 2 * PI + r.uniform(-0.1, 0.1)
            p.stroke_dab(hx + math.cos(a0) * hr * 0.65, hy + math.sin(a0) * hr * 0.9, a0, hr * 0.7, 2.0, jit(rgb('f2a71c'), 0.08, r))
        p.ell(hx, hy, hr * 0.42, hr * 0.42 * 1.4, p.rad(hx, hy, hr * 0.5, [(0, rgb('7a4a16')), (1, rgb('4a2a0c'))]))
        for t in range(12): p.ell(hx + r.uniform(-hr, hr) * 0.3, hy + r.uniform(-hr, hr) * 0.4, 0.004, 0.004, rgb('c88a2a'))

def pearl_girl(p, r):             # after Vermeer (c. 1665, public domain), as a blocky Minecraft-style portrait
    c = p.c
    p.fill(p.rad(0.35, 0.4, 0.8, [(0, rgb('34302a')), (1, rgb('0c0b09'))]))
    COL = {'B': rgb('3e64ae'), 'b': rgb('2c4a88'), 'h': rgb('6f94d4'), 'Y': rgb('e6c463'), 'y': rgb('b8953c'),
           'S': rgb('f0cba6'), 's': rgb('d9ab86'), 'P': rgb('eaa6a0'), 'N': rgb('dba684'), 'W': rgb('f6f3ea'),
           'E': rgb('3a2618'), 'L': rgb('c8524c'), 'l': rgb('e07a6c'), 'e': rgb('c8967a'),
           'J': rgb('8a6630'), 'j': rgb('5a421c'), 'C': rgb('f3eee2'), 'K': rgb('2a1c10')}

    def face(origin, ux, uy, grid, light):
        """Paint a pixel grid on a parallelogram: cell (i, j) spans origin + i*ux + j*uy."""
        n_rows = len(grid); n_cols = len(grid[0])
        for j, row in enumerate(grid):
            for i, ch in enumerate(row):
                if ch == '.': continue
                x = origin[0] + i * ux[0] + j * uy[0]; y = origin[1] + i * ux[1] + j * uy[1]
                c.move_to(x, y); c.line_to(x + ux[0], y + ux[1]); c.line_to(x + ux[0] + uy[0], y + ux[1] + uy[1])
                c.line_to(x + uy[0], y + uy[1]); c.close_path()
                col = COL[ch]; k = light * (1 + r.uniform(-0.025, 0.025))
                c.set_source_rgba(min(1, col[0] * k), min(1, col[1] * k), min(1, col[2] * k), 1); c.fill_preserve()
                c.set_line_width(0.6); c.stroke()      # close the hairline gaps between cells

    F = p.k(32)                   # head: 32 texture pixels, so each face pixel is exactly 4x4
    D = p.k(16)                   # side face: 2 texture pixels per cell
    x0, y0 = p.k(10), p.k(24)
    cell = F / 8
    sx, sy = D / 8, -D / 16       # one step "into" the picture on the side and top faces

    # torso (jacket) first, behind the head
    tx, ty, tw = x0 - cell * 1.5, y0 + F + cell * 0.2, F + cell * 3
    face((tx, ty), (tw / 11, 0), (0, cell), ['JJJJJCCJJJJ', 'JJJJJCCJJJJ', 'JJJJJJJJJJJ', 'JjJJJJJJJjJ', 'JJJJJJJJJJJ',
                                              'JJJJJJJJJJJ', 'JJJJJJJJJJJ', 'JJJJJJJJJJJ'], 1.0)
    face((tx + tw, ty), (sx, sy), (0, cell), ['jjjjjjjj'] * 8, 0.62)
    face((tx, ty), (tw / 11, 0), (sx, sy), ['jjjjjjjj'[:1] * 11] * 8, 0.9)   # shoulders' top
    # yellow cloth hanging behind the head, down to the shoulder
    face((x0 + F + sx * 5, y0 + sy * 5 + cell * 2), (sx, sy), (0, cell), ['YYY', 'YyY', 'YYY', 'yYY', 'YYY', 'YYy', 'YYY', 'yYY', 'YYY'], 0.85)

    front = ['BhBBBhBB',
             'BBbBBBbB',
             'SSSSSSSS',
             'SWESSWES',
             'SSSSSSSS',
             'SPSNNSPS',
             'SSSlLSSS',
             'sSSSSSSs']
    side = ['BBBBBBBB',
            'BBBbBBBB',
            'ssssYYYY',
            'sseeYYYY',
            'sseeYyYY',
            'ssssYYYY',
            'ssssYYyY',
            'ssssYYYY']
    top = ['hBBBBBBh', 'BBbBBBBB', 'BBBBBbBB', 'BhBBBBBB', 'BBBBYYBB', 'BBBYYYYB', 'BBBBYYBB', 'BBBBBBBB']
    face((x0, y0), (cell, 0), (0, cell), front, 1.0)
    face((x0 + F, y0), (sx, sy), (0, cell), side, 0.76)
    face((x0, y0), (cell, 0), (sx, sy), top, 1.12)
    # hat-layer rim: the turban sticks out a little, like a Minecraft hat overlay
    c.rectangle(x0 - cell * 0.25, y0 + cell * 1.85, F + cell * 0.25, cell * 0.3); p.src(rgb('1e3366', 0.55)); c.fill()

    # the pearl: a small white cube on the ear
    px_, py_ = x0 + F + sx * 2.2, y0 + sy * 2.2 + cell * 5.4
    q = cell * 0.85
    c.rectangle(px_ - 1.5, py_ - q * 0.25 - 1.5, q * 1.5 + 3, q * 1.25 + 3); p.src(rgb('3a2a1e', 0.6)); c.fill()
    face((px_, py_), (q, 0), (0, q), ['W'], 1.0)
    face((px_ + q, py_), (q * 0.5, -q * 0.25), (0, q), ['W'], 0.7)
    face((px_, py_), (q, 0), (q * 0.5, -q * 0.25), ['W'], 1.15)
    c.rectangle(px_ + q * 0.15, py_ + q * 0.15, q * 0.3, q * 0.3); p.src(rgb('ffffff')); c.fill()

    # soft key light from the left on the whole figure, as in the painting
    p.rect(0, 0, 1, 1, p.lin(0, 0, 1, 0, [(0, rgb('fff2d8', 0.10)), (0.6, rgb('000000', 0)), (1, rgb('000000', 0.25))]))

pearl_girl.blur = 0.12            # keep the block pixels crisp

def the_cry(p, r):                # after Munch (1893, public domain)
    p.fill(rgb('e07a3a'))
    for i in range(80):
        y = i / 80 * 0.6
        col = mixc(rgb('f0a040'), rgb('c8402a'), (math.sin(y * 20) + 1) / 2)
        p.curve([(x / 10, y + 0.03 * math.sin(x * 1.3 + y * 12)) for x in range(11)], col, 2.0)
    for i in range(40):     # fjord
        y = 0.45 + i * 0.012
        p.curve([(0.4 + x / 15, y + 0.04 * math.sin(x * 0.8 + i)) for x in range(10)], mixc(rgb('2a4a8a'), rgb('4a6aa8'), r.random()), 2.2)
    p.poly([(0.0, 0.6), (0.35, 0.5), (0.55, 0.62), (0.45, 1.0), (0.0, 1.0)], rgb('5a4a3a'))
    for i in range(80): p.stroke_dab(r.uniform(0, 0.5), r.uniform(0.6, 1), 1.0, 0.06, 1.4, jit(rgb('6e5a40'), 0.06, r))
    # bridge railing, diagonal
    p.poly([(0.0, 0.85), (1.0, 0.35), (1.0, 0.42), (0.0, 1.0)], rgb('8a6a50'))
    for t in np.linspace(0, 1, 12): p.curve([(t, 0.85 - t * 0.5), (t + 0.02, 0.95 - t * 0.5)], rgb('3a2a20'), 1.0)
    p.curve([(0.0, 0.85), (1.0, 0.35)], rgb('3a2a20'), 1.4)
    # the figure
    fx, fy = 0.42, 0.62
    p.poly([(fx - 0.06, 1.0), (fx - 0.05, fy + 0.1), (fx + 0.05, fy + 0.1), (fx + 0.07, 1.0)], rgb('3a3040'))
    p.ell(fx, fy, 0.05, 0.08, rgb('d8c8a0'))
    p.ell(fx - 0.018, fy - 0.01, 0.01, 0.016, rgb('2a2020')); p.ell(fx + 0.018, fy - 0.01, 0.01, 0.016, rgb('2a2020'))
    p.ell(fx, fy + 0.035, 0.011, 0.022, rgb('2a2020'))
    p.curve([(fx - 0.06, fy + 0.12), (fx - 0.055, fy + 0.02), (fx - 0.04, fy - 0.03)], rgb('3a3040'), 3.0)
    p.curve([(fx + 0.06, fy + 0.12), (fx + 0.055, fy + 0.02), (fx + 0.04, fy - 0.03)], rgb('3a3040'), 3.0)
    for (x, y) in [(0.78, 0.48), (0.84, 0.45)]:     # two strollers
        p.ell(x, y, 0.012, 0.02, rgb('2a2028')); p.rect(x - 0.012, y + 0.015, 0.024, 0.07, rgb('2a2028'))

def baroque_still_life(p, r):
    p.fill(p.rad(0.35, 0.3, 0.9, [(0, rgb('4a3a26')), (1, rgb('120e0a'))]))
    p.rect(0, 0.70, 1, 0.30, p.lin(0, 0.7, 0, 1, [(0, rgb('5a3a1e')), (1, rgb('2a1a0c'))]))
    p.rect(0.0, 0.70, 0.6, 0.30, p.lin(0, 0.7, 0, 1, [(0, rgb('e8e0cc')), (1, rgb('9a9080'))]))   # white cloth
    # pewter jug
    p.poly([(0.70, 0.72), (0.68, 0.40), (0.74, 0.30), (0.86, 0.30), (0.90, 0.40), (0.88, 0.72)],
           p.lin(0.68, 0, 0.9, 0, [(0, rgb('3a3a40')), (0.35, rgb('b8bcc4')), (1, rgb('2a2a30'))]))
    p.curve([(0.89, 0.40), (0.96, 0.46), (0.89, 0.58)], rgb('6a6a72'), 2.0)
    # bowl of fruit
    p.ell(0.36, 0.66, 0.22, 0.05, rgb('8a6a40'))
    for (x, y, rr, col) in [(0.24, 0.58, 0.07, 'd8a030'), (0.36, 0.55, 0.08, 'c83a2a'), (0.48, 0.59, 0.065, 'e0c040'), (0.30, 0.50, 0.06, '9a2a3a')]:
        p.ell(x, y, rr, rr, p.rad(x - rr * 0.3, y - rr * 0.3, rr * 1.3, [(0, mixc(rgb(col), rgb('ffffff'), 0.4)), (0.5, rgb(col)), (1, mixc(rgb(col), rgb('000000'), 0.6))]))
    for i in range(18):   # grapes hanging over
        x = 0.50 + r.uniform(-0.03, 0.05) + i * 0.004; y = 0.62 + i * 0.012
        p.ell(x, y, 0.018, 0.018, p.rad(x - 0.005, y - 0.005, 0.03, [(0, rgb('8a7ab8')), (1, rgb('2a1a3a'))]))
    # lemon with peel spiral
    p.ell(0.15, 0.76, 0.06, 0.045, p.rad(0.13, 0.74, 0.08, [(0, rgb('fff0a0')), (1, rgb('c89a20'))]))
    p.curve([(0.19, 0.78), (0.23, 0.86), (0.18, 0.92), (0.24, 0.97)], rgb('e8c040'), 2.0)
    p.ell(0.55, 0.20, 0.25, 0.2, rgb('ffffff', 0.03))   # soft light

def lemons_pop(p, r, variant=0):  # flat pop-art fruit (like modern prints)
    p.fill(rgb('a8e4dc' if variant == 0 else 'bfe9f0'))
    fruits = [(0.30, 0.35, 0.22), (0.78, 0.25, 0.20), (0.62, 0.70, 0.16)] if variant == 0 else [(0.45, 0.40, 0.32), (0.10, 0.82, 0.18)]
    for (x, y, rr) in fruits:   # a twig with two leaves lying across the top-left of each fruit
        p.curve([(x - rr * 1.1, y - rr * 1.0), (x - rr * 0.2, y - rr * 0.75)], rgb('5a4a2a'), 1.0)
        p.ell(x - rr * 0.95, y - rr * 0.55, rr * 0.55, rr * 0.2, rgb('3f8a3a'), 0.5)
        p.ell(x - rr * 0.45, y - rr * 1.05, rr * 0.5, rr * 0.18, rgb('6aa848'), -0.4)
    for (x, y, rr) in fruits:
        p.ell(x, y, rr, rr * 0.82, rgb('f5c82a')); p.ell(x - rr * 0.25, y - rr * 0.2, rr * 0.55, rr * 0.4, rgb('ffe05a'))
        p.ell(x + rr * 0.2, y + rr * 0.2, rr * 0.5, rr * 0.35, rgb('e8a818'))
    slices = [(0.20, 0.82, 0.14), (0.52, 0.92, 0.12), (0.92, 0.80, 0.13)] if variant == 0 else [(0.85, 0.72, 0.18), (0.60, 0.95, 0.13)]
    for (x, y, rr) in slices:
        inner = 'f6c8a0' if variant else 'fff3a0'
        p.ell(x, y, rr, rr, rgb('f5c82a' if variant == 0 else 'f08a6a')); p.ell(x, y, rr * 0.86, rr * 0.86, rgb('fffbe8'))
        p.ell(x, y, rr * 0.78, rr * 0.78, rgb(inner))
        for t in range(10):
            a0 = t / 10 * 2 * PI
            p.c.move_to(p.u(x), p.v(y)); p.c.line_to(p.u(x + math.cos(a0) * rr * 0.78), p.v(y) + math.sin(a0) * p.u(rr * 0.78))
            p.src(rgb('fffbe8')); p.c.set_line_width(p.k(0.8)); p.c.stroke()

def cocktail(p, r):               # flat cocktail illustration
    p.fill(rgb('b8a8e8'))
    p.c.move_to(0, 0); p.c.line_to(p.W, 0); p.c.line_to(p.W, p.v(0.55))
    p.c.curve_to(p.u(0.7), p.v(0.75), p.u(0.4), p.v(0.35), 0, p.v(0.5)); p.c.close_path(); p.src(rgb('8fd8f0')); p.c.fill()
    for (x, y, rr) in [(0.2, 0.12, 0.08), (0.85, 0.42, 0.07), (0.2, 0.6, 0.05)]: p.ell(x, y, rr, rr, rgb('6cc0e8', 0.6))
    ink = rgb('2a3a5a')
    # glass
    p.poly([(0.22, 0.30), (0.78, 0.30), (0.5, 0.56)], rgb('ffffff', 0.35))
    p.poly([(0.30, 0.37), (0.70, 0.37), (0.5, 0.56)], rgb('c8f07a'))
    p.poly([(0.22, 0.30), (0.78, 0.30), (0.5, 0.56)], ink, width=1.0)
    p.rect(0.49, 0.56, 0.02, 0.28, rgb('ffffff')); p.ell(0.5, 0.86, 0.14, 0.025, rgb('ffffff'))
    for (x, y) in [(0.45, 0.42), (0.52, 0.46), (0.48, 0.38)]: p.rect(x, y, 0.035, 0.03, rgb('ffffff', 0.8))
    p.curve([(0.58, 0.48), (0.72, 0.15), (0.82, 0.14)], rgb('f0a830'), 1.4)
    # lemon wheel on the rim
    p.ell(0.25, 0.27, 0.12, 0.09, rgb('ffffff')); p.ell(0.25, 0.27, 0.105, 0.078, rgb('f5d030'))
    for t in range(10):
        a0 = t / 10 * 2 * PI
        p.c.move_to(p.u(0.25), p.v(0.27)); p.c.line_to(p.u(0.25 + math.cos(a0) * 0.1), p.v(0.27) + math.sin(a0) * p.u(0.1)); p.src(ink); p.c.set_line_width(p.k(0.5)); p.c.stroke()
    # fruit at the foot
    p.ell(0.62, 0.84, 0.12, 0.08, rgb('f2a070')); p.ell(0.28, 0.86, 0.13, 0.06, rgb('8ad86a')); p.ell(0.28, 0.86, 0.11, 0.045, rgb('c8f0a0'))
    p.ell(0.20, 0.78, 0.04, 0.02, rgb('4a9a4a'), -0.8)
    for i in range(6): p.ell(r.uniform(0.35, 0.7), r.uniform(0.1, 0.3), 0.008, 0.008, ink)

def line_art(p, r, which):        # minimalist one-line drawings on white
    p.fill(rgb('fbf8f2')); ink = rgb('1e1e22')
    p.curve([(0.0, 0.42), (0.2, 0.40), (0.35, 0.43)], ink, 0.8)
    if which == 'apple':
        p.curve([(0.35, 0.43), (0.28, 0.55), (0.32, 0.72), (0.5, 0.75), (0.68, 0.70), (0.72, 0.52), (0.62, 0.42), (0.5, 0.46), (0.4, 0.42), (0.35, 0.43)], ink, 0.8)
        p.curve([(0.5, 0.46), (0.52, 0.34), (0.56, 0.30)], ink, 0.8); p.curve([(0.53, 0.38), (0.65, 0.32), (0.72, 0.36), (0.6, 0.40), (0.53, 0.38)], ink, 0.8)
        p.curve([(0.72, 0.52), (0.85, 0.45), (1.0, 0.44)], ink, 0.8)
    elif which == 'lemon':
        p.curve([(0.35, 0.43), (0.45, 0.30), (0.55, 0.22)], ink, 0.8)
        for (x, y) in [(0.45, 0.48), (0.62, 0.42), (0.55, 0.65)]:
            p.curve([(x, y - 0.1), (x + 0.1, y - 0.05), (x + 0.1, y + 0.07), (x, y + 0.11), (x - 0.1, y + 0.05), (x - 0.09, y - 0.06), (x, y - 0.1)], ink, 0.8)
        p.curve([(0.62, 0.32), (0.75, 0.36), (1.0, 0.40)], ink, 0.8)
    else:
        for (x, y) in [(0.42, 0.52), (0.60, 0.48)]:
            p.curve([(x - 0.09, y - 0.06), (x + 0.09, y - 0.06), (x + 0.07, y + 0.08), (x, y + 0.14), (x - 0.07, y + 0.08), (x - 0.09, y - 0.06)], ink, 0.8)
            p.curve([(x - 0.07, y - 0.07), (x - 0.04, y - 0.12), (x, y - 0.08), (x + 0.04, y - 0.12), (x + 0.07, y - 0.07)], ink, 0.8)
        p.curve([(0.69, 0.55), (0.85, 0.46), (1.0, 0.45)], ink, 0.8)

def bauhaus(p, r):                # minimal geometry
    p.fill(rgb('f1e9da'))
    p.ell(0.36, 0.40, 0.22, 0.22, rgb('d95a3a'))
    p.rect(0.52, 0.12, 0.30, 0.42, rgb('2f5a8a'))
    p.c.move_to(p.u(0.12), p.v(0.92)); p.c.arc(p.u(0.40), p.v(0.92), p.u(0.28), PI, 2 * PI); p.c.close_path(); p.src(rgb('f0b83a')); p.c.fill()
    p.rect(0.66, 0.62, 0.02, 0.30, rgb('1e1e22')); p.rect(0.58, 0.70, 0.22, 0.02, rgb('1e1e22'))
    p.ell(0.80, 0.82, 0.06, 0.06, rgb('1e1e22'))

def sunset_minimal(p, r):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('f6c9a8')), (0.55, rgb('f29a7a')), (1, rgb('8a5a8a'))]))
    p.ell(0.5, 0.58, 0.22, 0.22, rgb('fff0c8'))
    p.rect(0, 0.62, 1, 0.38, rgb('5a4a7a'))
    for i in range(5): p.rect(0.3 + i * 0.02, 0.66 + i * 0.06, 0.4 - i * 0.04, 0.012, rgb('fff0c8', 0.6))

def abstract_arthouse(p, r):      # expressive colour fields
    p.fill(rgb('1a1a2a'))
    cols = ['e84a5f', 'ff847c', 'fecea8', '2a9d8f', 'e9c46a', '6a4c93', 'f4a261']
    for i in range(14):
        x, y = r.random(), r.random()
        p.c.save(); p.c.translate(p.u(x), p.v(y)); p.c.rotate(r.uniform(0, PI))
        p.c.rectangle(-p.u(0.25), -p.u(0.04), p.u(0.5), p.u(0.08)); p.src(rgb(r.choice(cols), 0.85)); p.c.fill(); p.c.restore()
    for i in range(6):
        p.ell(r.random(), r.random(), r.uniform(0.04, 0.12), r.uniform(0.04, 0.12), rgb(r.choice(cols), 0.8))
    for i in range(10):
        p.curve([(r.random(), r.random()) for _ in range(4)], rgb('fbf8f2', 0.8), 1.2)
    for i in range(300):
        p.ell(r.random(), r.random(), 0.003, 0.003, rgb('fbf8f2', 0.7))

def mountain_lake(p, r):
    p.fill(p.lin(0, 0, 0, 0.6, [(0, rgb('9cc8e8')), (1, rgb('f4e6cc'))]))
    for (x, h, col) in [(0.25, 0.25, '8a9ab8'), (0.55, 0.18, '7a8aa8'), (0.82, 0.28, '9aaac4')]:
        p.poly([(x - 0.35, 0.6), (x, h), (x + 0.35, 0.6)], rgb(col))
        p.poly([(x - 0.07, h + 0.07), (x, h), (x + 0.07, h + 0.07), (x + 0.03, h + 0.09), (x, h + 0.07), (x - 0.03, h + 0.09)], rgb('fbf8f2'))
    p.rect(0, 0.6, 1, 0.4, p.lin(0, 0.6, 0, 1, [(0, rgb('6a9ab8')), (1, rgb('3a6a88'))]))
    for i in range(120): p.stroke_dab(r.random(), r.uniform(0.62, 0.98), 0, 0.05, 0.8, rgb('c8e0f0', 0.5))
    for i in range(40):   # pines
        x = r.uniform(-0.05, 1.05); base = r.uniform(0.62, 0.72) if r.random() < 0.5 else 0.62; hgt = r.uniform(0.08, 0.16)
        if 0.3 < x < 0.7: continue
        p.poly([(x - hgt * 0.25, base), (x, base - hgt), (x + hgt * 0.25, base)], jit(rgb('2f5a3a'), 0.05, r))
    p.ell(0.5, 0.9, 0.04, 0.01, rgb('8a5a3a'))   # little boat

def cherry_scroll(p, r):          # tall Japanese-style scroll
    p.fill(rgb('f3ead8'))
    p.curve([(0.1, 1.0), (0.3, 0.75), (0.4, 0.5), (0.55, 0.32), (0.9, 0.18)], rgb('3a2a22'), 3.0)
    p.curve([(0.4, 0.5), (0.7, 0.45), (0.85, 0.52)], rgb('3a2a22'), 1.8)
    p.curve([(0.55, 0.32), (0.45, 0.15), (0.5, 0.05)], rgb('3a2a22'), 1.4)
    for i in range(90):
        x, y = r.uniform(0.2, 0.95), r.uniform(0.05, 0.7)
        for j in range(5):
            a0 = j / 5 * 2 * PI
            p.ell(x + math.cos(a0) * 0.025, y + math.sin(a0) * 0.01, 0.02, 0.008, jit(rgb('ec8aa8'), 0.06, r))
        p.ell(x, y, 0.008, 0.004, rgb('b83a5a'))
    p.rect(0.1, 0.80, 0.08, 0.06, rgb('c83a3a'))     # seal
    p.text('Littlelia', 'Noto Serif CJK JP', 2.5, 0.25, 0.78, rgb('3a2a22'))

def misty_forest(p, r):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('d8e2dc')), (1, rgb('a8b8a8'))]))
    for layer, (col, y0) in enumerate([('a8bca8', 0.35), ('7a9a84', 0.45), ('4f7260', 0.58), ('2f4a3c', 0.72)]):
        for i in range(26):
            x = r.uniform(-0.05, 1.05); hgt = r.uniform(0.25, 0.45)
            p.poly([(x - 0.035, y0 + 0.3), (x, y0 + 0.3 - hgt), (x + 0.035, y0 + 0.3)], jit(rgb(col), 0.02, r))
        p.rect(0, y0 + 0.25, 1, 0.75, rgb(col))
    p.rect(0, 0, 1, 1, p.lin(0, 0.3, 0, 0.7, [(0, rgb('ffffff', 0)), (0.5, rgb('ffffff', 0.25)), (1, rgb('ffffff', 0))]))

def cat_portrait(p, r):
    p.fill(rgb('e8d8c4'))
    p.ell(0.5, 0.95, 0.38, 0.3, rgb('f0a050'))
    p.ell(0.5, 0.52, 0.30, 0.26, rgb('f0a050'))
    for sx in (-1, 1):
        p.poly([(0.5 + sx * 0.26, 0.40), (0.5 + sx * 0.28, 0.18), (0.5 + sx * 0.10, 0.30)], rgb('f0a050'))
        p.poly([(0.5 + sx * 0.23, 0.36), (0.5 + sx * 0.25, 0.24), (0.5 + sx * 0.14, 0.31)], rgb('f4c0b0'))
        p.ell(0.5 + sx * 0.12, 0.50, 0.05, 0.06, rgb('3a8a5a')); p.ell(0.5 + sx * 0.12, 0.50, 0.015, 0.05, rgb('1a1a1a'))
        for j in range(3): p.curve([(0.5 + sx * 0.12, 0.62 + j * 0.02), (0.5 + sx * 0.42, 0.58 + j * 0.04)], rgb('fbf8f2'), 0.6)
    p.ell(0.5, 0.60, 0.035, 0.022, rgb('e87a8a'))
    p.curve([(0.44, 0.66), (0.5, 0.64), (0.56, 0.66)], rgb('5a3a2a'), 0.8)
    for i in range(5): p.curve([(0.38 + i * 0.06, 0.30), (0.40 + i * 0.05, 0.38)], rgb('c8782a'), 1.2)
    p.rect(0.36, 0.84, 0.28, 0.03, rgb('c83a4a')); p.ell(0.5, 0.88, 0.025, 0.025, rgb('f0d050'))

# ---------------------------------------------------------------- roleplay posters
def paper_bg(p, r, col='f1e2c0'):
    p.fill(rgb(col))
    for i in range(200): p.ell(r.random(), r.random(), r.uniform(0.01, 0.05), r.uniform(0.005, 0.02), rgb('b8946a', 0.06))
    p.rect(0, 0, 1, 1, p.rad(0.5, 0.5, 0.75, [(0, rgb('ffffff', 0)), (1, rgb('8a6a40', 0.35))]))

def wanted(p, r):
    paper_bg(p, r); ink = rgb('3a2414')
    p.text('WANTED', 'Bitter', 14, 0.5, 0.16, ink, weight=cairo.FONT_WEIGHT_BOLD, maxw=0.85)
    p.text('DEAD OR ALIVE', 'Bitter', 4.5, 0.5, 0.23, ink, spacing=1.0, maxw=0.7)
    p.rect(0.2, 0.27, 0.6, 0.38, rgb('d8c49c')); p.poly([(0.2, 0.27), (0.8, 0.27), (0.8, 0.65), (0.2, 0.65)], ink, width=1.0)
    # sketched outlaw: hat, mask
    p.ell(0.5, 0.50, 0.14, 0.16, rgb('c8a882'))
    p.rect(0.36, 0.43, 0.28, 0.06, rgb('2a1a10'))
    p.ell(0.44, 0.46, 0.025, 0.015, rgb('f1e2c0')); p.ell(0.56, 0.46, 0.025, 0.015, rgb('f1e2c0'))
    p.poly([(0.26, 0.38), (0.74, 0.38), (0.66, 0.35), (0.62, 0.28), (0.38, 0.28), (0.34, 0.35)], rgb('4a2e1a'))
    p.rect(0.34, 0.58, 0.32, 0.07, rgb('6a4a2a'))
    p.text('“Moonlit Thief”', 'Crimson Text', 5, 0.5, 0.73, ink, slant=cairo.FONT_SLANT_ITALIC, maxw=0.8)
    p.text('REWARD', 'Bitter', 6, 0.5, 0.83, ink, weight=cairo.FONT_WEIGHT_BOLD, spacing=1.2)
    p.text('$ 500', 'Bitter', 9, 0.5, 0.94, rgb('8a2a1a'), weight=cairo.FONT_WEIGHT_BOLD)

def missing_cat(p, r):
    paper_bg(p, r, 'fbf6ea'); ink = rgb('222226')
    p.text('MISSING', 'Anton', 12, 0.5, 0.17, rgb('c8343a'), maxw=0.85)
    p.rect(0.2, 0.23, 0.6, 0.42, rgb('e6ddd0'))
    p.ell(0.5, 0.50, 0.17, 0.14, rgb('3a3a40')); p.ell(0.5, 0.56, 0.08, 0.05, rgb('fbf6ea'))
    for sx in (-1, 1):
        p.poly([(0.5 + sx * 0.15, 0.44), (0.5 + sx * 0.16, 0.30), (0.5 + sx * 0.05, 0.38)], rgb('3a3a40'))
        p.ell(0.5 + sx * 0.06, 0.47, 0.025, 0.03, rgb('e8d050'))
    p.text('MOCHI', 'Bitter', 7, 0.5, 0.75, ink, weight=cairo.FONT_WEIGHT_BOLD, spacing=1.0)
    p.text('black cat · white chin', 'Crimson Text', 4, 0.5, 0.82, ink, maxw=0.8)
    for i in range(6):   # tear-off strips
        x = 0.12 + i * 0.13
        p.rect(x, 0.87, 0.002, 0.13, rgb('b8b0a0')); p.text('555-0142', 'Crimson Text', 2.2, x + 0.065, 0.95, ink, maxw=0.11)

def help_wanted(p, r):
    paper_bg(p, r, 'f6efe2'); ink = rgb('3a2a2a')
    p.rect(0.08, 0.08, 0.84, 0.84, rgb('fffaf2'))
    p.text('Help Wanted', 'TeX Gyre Chorus', 11, 0.5, 0.28, rgb('b8484e'), maxw=0.8)
    p.ell(0.5, 0.48, 0.10, 0.07, rgb('c8a070')); p.ell(0.5, 0.45, 0.10, 0.03, rgb('6a3a22'))
    p.curve([(0.6, 0.47), (0.66, 0.50), (0.6, 0.54)], rgb('c8a070'), 1.2)
    p.text('BARISTA · BAKER', 'Bitter', 4.2, 0.5, 0.66, ink, weight=cairo.FONT_WEIGHT_BOLD, maxw=0.75)
    p.text('ask inside the café', 'Crimson Text', 4, 0.5, 0.76, ink, slant=cairo.FONT_SLANT_ITALIC, maxw=0.75)

def for_rent(p, r):
    p.fill(rgb('c8343a')); p.rect(0.07, 0.1, 0.86, 0.8, rgb('fbf6ea'))
    p.text('FOR RENT', 'Anton', 10, 0.5, 0.42, rgb('c8343a'), maxw=0.78)
    p.text('cozy flat · 2nd floor', 'Crimson Text', 4, 0.5, 0.60, rgb('333338'), maxw=0.78)
    p.text('call 555-0199', 'Bitter', 4, 0.5, 0.75, rgb('333338'), weight=cairo.FONT_WEIGHT_BOLD, maxw=0.7)

def bakery_ad(p, r):
    p.fill(rgb('f3e0c0'))
    for i in range(0, 12): p.rect(i / 12, 0, 1 / 24, 0.14, rgb('c86a4a'))
    p.ell(0.5, 0.56, 0.26, 0.12, p.rad(0.45, 0.5, 0.3, [(0, rgb('e8a85a')), (1, rgb('9a5a22'))]))
    for i in range(4): p.curve([(0.34 + i * 0.09, 0.50), (0.38 + i * 0.09, 0.62)], rgb('f6d8a0'), 1.2)
    p.text('Fresh Bread', 'TeX Gyre Chorus', 8, 0.5, 0.33, rgb('8a3a22'), maxw=0.85)
    p.text('EVERY MORNING', 'Cardo', 3.6, 0.5, 0.82, rgb('6a4a2a'), weight=cairo.FONT_WEIGHT_BOLD, spacing=0.8, maxw=0.8)

def ice_cream_ad(p, r):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('ffd6e0')), (1, rgb('bfe8f0'))]))
    p.poly([(0.38, 0.52), (0.62, 0.52), (0.5, 0.88)], p.lin(0.38, 0, 0.62, 0, [(0, rgb('e0a060')), (1, rgb('b87838'))]))
    for i in range(5): p.curve([(0.40 + i * 0.05, 0.52), (0.5, 0.86)], rgb('a86a30', 0.6), 0.6)
    p.ell(0.5, 0.48, 0.14, 0.09, rgb('f6a8c0')); p.ell(0.44, 0.38, 0.11, 0.08, rgb('fff3dc')); p.ell(0.57, 0.36, 0.10, 0.08, rgb('a8e0c0'))
    p.ell(0.52, 0.27, 0.025, 0.02, rgb('d8343a'))
    p.text('Gelato', 'TeX Gyre Chorus', 7, 0.5, 0.14, rgb('c8485e'), maxw=0.85)
    p.text('2 scoops · 1 coin', 'Crimson Text', 3, 0.5, 0.96, rgb('5a4a5a'), maxw=0.85)

def jazz_poster(p, r):
    p.fill(rgb('1f2a3a'))
    p.ell(0.5, 0.40, 0.32, 0.32, rgb('e8a838'))
    # saxophone silhouette
    p.curve([(0.42, 0.14), (0.46, 0.30), (0.48, 0.50), (0.46, 0.62), (0.56, 0.66), (0.62, 0.56)], rgb('1f2a3a'), 6.0)
    p.ell(0.63, 0.53, 0.05, 0.035, rgb('1f2a3a'), -0.6)
    for i in range(5): p.ell(0.47 + i * 0.002, 0.30 + i * 0.06, 0.012, 0.012, rgb('e8a838'))
    p.text('JAZZ NIGHT', 'Anton', 9, 0.5, 0.82, rgb('f3e6c8'), maxw=0.85)
    p.text('Saturday · Moonlit Theater', 'Crimson Text', 3.5, 0.5, 0.90, rgb('e8a838'), slant=cairo.FONT_SLANT_ITALIC, maxw=0.85)

def travel_poster(p, r):
    p.fill(p.lin(0, 0, 0, 0.55, [(0, rgb('f6b88a')), (1, rgb('fbe6c0'))]))
    p.ell(0.65, 0.40, 0.14, 0.14, rgb('fff0c0'))
    p.rect(0, 0.48, 1, 0.20, p.lin(0, 0.48, 0, 0.68, [(0, rgb('3a9ab0')), (1, rgb('2a7a98'))]))
    for i in range(6): p.rect(0.5 + i * 0.01, 0.52 + i * 0.025, 0.3 - i * 0.02, 0.006, rgb('fff0c0', 0.7))
    p.rect(0, 0.66, 1, 0.34, rgb('f2dcae'))
    p.curve([(0.18, 0.95), (0.16, 0.72), (0.22, 0.52)], rgb('6a4a2a'), 2.5)
    for j in range(6):
        a0 = -PI + j * 0.55
        p.curve([(0.22, 0.52), (0.22 + math.cos(a0) * 0.10, 0.52 + math.sin(a0) * 0.06 + 0.02), (0.22 + math.cos(a0) * 0.16, 0.56 + abs(math.sin(a0)) * 0.03)], rgb('3a8a4a'), 2.2)
    p.ell(0.65, 0.84, 0.12, 0.02, rgb('e86a5a')); p.poly([(0.65, 0.84), (0.66, 0.70), (0.67, 0.84)], rgb('6a4a2a'))
    p.poly([(0.55, 0.72), (0.66, 0.68), (0.77, 0.72)], rgb('e86a5a'))
    p.text('Visit Littlelia', 'TeX Gyre Chorus', 9, 0.5, 0.15, rgb('8a3a3a'), maxw=0.85)
    p.text('SUN · SEA · CAFÉS', 'Cardo', 3.5, 0.5, 0.95, rgb('6a4a2a'), weight=cairo.FONT_WEIGHT_BOLD, spacing=0.8, maxw=0.8)

def movie_poster(p, r):
    p.fill(p.lin(0, 0, 0, 1, [(0, rgb('2a1430')), (1, rgb('5a1a2a'))]))
    # giant clock face
    p.ell(0.5, 0.40, 0.30, 0.30, rgb('e8d6a8')); p.ell(0.5, 0.40, 0.27, 0.27, rgb('f6ecd0'))
    for t in range(12):
        a0 = t / 12 * 2 * PI
        p.stroke_dab(0.5 + math.cos(a0) * 0.23, 0.40 + math.sin(a0) * 0.23 * (2 / 3) * 1.5, a0, 0.03, 1.0, rgb('5a2a2a'))
    p.curve([(0.5, 0.40), (0.5, 0.24)], rgb('5a2a2a'), 1.6); p.curve([(0.5, 0.40), (0.62, 0.46)], rgb('5a2a2a'), 1.6)
    # silhouette couple
    for (x, s) in [(0.40, 1), (0.60, -1)]:
        p.ell(x, 0.70, 0.04, 0.05, rgb('120a12')); p.poly([(x - 0.07, 1.0), (x - 0.05, 0.75), (x + 0.05, 0.75), (x + 0.07, 1.0)], rgb('120a12'))
    p.text('THE VELVET CLOCK', 'Cardo', 5.5, 0.5, 0.88, rgb('f0d08a'), weight=cairo.FONT_WEIGHT_BOLD, spacing=0.8, maxw=0.86)
    p.text('now showing', 'Crimson Text', 3.5, 0.5, 0.95, rgb('e8c8c8'), slant=cairo.FONT_SLANT_ITALIC)

def chalk_menu(p, r):
    p.fill(rgb('2c3a32'))
    for i in range(300): p.ell(r.random(), r.random(), r.uniform(0.01, 0.04), 0.004, rgb('ffffff', 0.03))
    chalk = rgb('f2efe6')
    p.text('Today', 'TeX Gyre Chorus', 9, 0.5, 0.20, chalk)
    items = [('Latte', '3'), ('Cocoa', '3'), ('Croissant', '2'), ('Berry Tart', '4')]
    for i, (n, pr) in enumerate(items):
        y = 0.38 + i * 0.14
        p.text(n, 'Crimson Text', 5, 0.12, y, chalk, anchor='l')
        p.text(pr, 'Crimson Text', 5, 0.85, y, rgb('f4c8a0'), anchor='l')
        p.curve([(0.12, y + 0.03), (0.88, y + 0.03)], rgb('f2efe6', 0.25), 0.4)

def city_map(p, r):
    paper_bg(p, r, 'efe4c8'); ink = rgb('5a4430')
    p.c.move_to(0, p.v(0.75)); p.c.curve_to(p.u(0.3), p.v(0.7), p.u(0.6), p.v(0.9), p.W, p.v(0.8)); p.c.line_to(p.W, p.H); p.c.line_to(0, p.H); p.c.close_path()
    p.src(rgb('9cc4c8')); p.c.fill()
    for (pts, wdt) in [([(0, 0.4), (0.3, 0.42), (0.6, 0.35), (1, 0.38)], 2.0), ([(0.45, 0), (0.42, 0.4), (0.5, 0.75)], 1.6), ([(0.15, 0.1), (0.2, 0.7)], 1.0), ([(0.7, 0.05), (0.75, 0.75)], 1.0)]:
        p.curve(pts, rgb('fbf6ea'), wdt * 1.6); p.curve(pts, rgb('c8a878'), wdt * 0.5)
    for i in range(40):
        x, y = r.uniform(0.05, 0.95), r.uniform(0.05, 0.65)
        p.rect(x, y, 0.025, 0.035, jit(rgb('d8b890'), 0.05, r))
    p.ell(0.58, 0.20, 0.05, 0.05, rgb('8ab87a'))          # park
    p.text('LITTLELIA', 'Cardo', 5, 0.5, 0.94, ink, weight=cairo.FONT_WEIGHT_BOLD, spacing=1.2, maxw=0.6)
    p.c.save(); p.c.translate(p.u(0.9), p.v(0.15))       # compass
    p.poly([(0.9, 0.06), (0.92, 0.15), (0.9, 0.24), (0.88, 0.15)], rgb('8a3a2a')); p.c.restore()
    p.text('N', 'Cardo', 3, 0.9, 0.05, ink)

# ============================================================================ the list
# id, width, height, frame, title, author, function
PAINTINGS = [
    ('starry_night', 4, 3, 'gold', 'The Starry Night (after van Gogh)', 'Littlelia Atelier', starry_night),
    ('great_wave', 3, 2, 'black', 'The Great Wave (after Hokusai)', 'Littlelia Atelier', great_wave),
    ('water_lilies', 4, 2, 'gold', 'Water Lilies (after Monet)', 'Littlelia Atelier', water_lilies),
    ('sunflowers', 2, 3, 'gold', 'Sunflowers (after van Gogh)', 'Littlelia Atelier', sunflowers),
    ('pearl_girl', 2, 3, 'gold', 'Girl with a Pearl (after Vermeer)', 'Littlelia Atelier', pearl_girl),
    ('the_cry', 2, 3, 'walnut', 'The Cry (after Munch)', 'Littlelia Atelier', the_cry),
    ('baroque_still_life', 3, 2, 'gold', 'Still Life with Grapes', 'Maître Lumière', baroque_still_life),
    ('lemons', 2, 2, 'canvas', 'Lemons', 'Mina Sol', lambda p, r: lemons_pop(p, r, 0)),
    ('grapefruit', 2, 2, 'canvas', 'Grapefruit', 'Mina Sol', lambda p, r: lemons_pop(p, r, 1)),
    ('cocktail', 2, 3, 'canvas', 'Summer Cocktail', 'Mina Sol', cocktail),
    ('line_apple', 1, 2, 'oak', 'Apple, One Line', 'A. Linnea', lambda p, r: line_art(p, r, 'apple')),
    ('line_lemon', 1, 2, 'oak', 'Lemons, One Line', 'A. Linnea', lambda p, r: line_art(p, r, 'lemon')),
    ('line_strawberry', 1, 2, 'oak', 'Strawberries, One Line', 'A. Linnea', lambda p, r: line_art(p, r, 'strawberry')),
    ('bauhaus', 2, 2, 'oak_mat', 'Composition No. 7', 'Studio Form', bauhaus),
    ('sunset', 1, 1, 'black_mat', 'Sunset', 'Studio Form', sunset_minimal),
    ('arthouse', 3, 3, 'black', 'Noise of the City', 'Rue Kino', abstract_arthouse),
    ('mountain_lake', 3, 2, 'walnut', 'Mountain Lake', 'Old Pine', mountain_lake),
    ('cherry_scroll', 1, 3, 'canvas', 'Cherry Blossom Scroll', 'Haru', cherry_scroll),
    ('misty_forest', 2, 1, 'oak', 'Misty Forest', 'Old Pine', misty_forest),
    ('cat_portrait', 1, 1, 'gold', 'Sir Whiskers', 'Maître Lumière', cat_portrait),
    ('wanted', 2, 3, 'paper', 'WANTED: Moonlit Thief', 'Sheriff of Littlelia', wanted),
    ('missing_cat', 1, 2, 'paper', 'MISSING: Mochi', 'a worried neighbour', missing_cat),
    ('help_wanted', 1, 1, 'paper', 'Help Wanted', 'Café Lumière', help_wanted),
    ('for_rent', 1, 1, 'paper', 'For Rent', 'Littlelia Homes', for_rent),
    ('bakery_ad', 2, 1, 'paper', 'Fresh Bread', 'Littlelia Bakery', bakery_ad),
    ('ice_cream_ad', 1, 2, 'paper', 'Gelato', 'Gelateria Luna', ice_cream_ad),
    ('jazz_poster', 2, 3, 'paper', 'Jazz Night', 'Moonlit Theater', jazz_poster),
    ('travel_poster', 2, 3, 'paper', 'Visit Littlelia', 'Littlelia Tourism', travel_poster),
    ('movie_poster', 2, 3, 'black', 'The Velvet Clock', 'Moonlit Theater', movie_poster),
    ('chalk_menu', 2, 2, 'oak', 'Today’s Menu', 'Café Lumière', chalk_menu),
    ('city_map', 3, 2, 'walnut', 'Map of Littlelia', 'Littlelia Survey', city_map),
]

def render(entry, seed):
    pid, w, h, fr, title, author, fn = entry
    p = P(w, h)
    fn(p, random.Random(seed))
    grade = 'print' if fr == 'paper' else ('old' if fr in ('gold', 'walnut') else 'modern')
    a = finish(p.image(), w, h, grade, seed=seed, blur=getattr(fn, 'blur', None))
    a = frame(a, fr, seed)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB')

def main():
    A = f'src/main/resources/assets/{M}'; D = 'src/main/resources/data'
    os.makedirs(f'{A}/textures/painting', exist_ok=True); os.makedirs(f'{D}/{M}/painting_variant', exist_ok=True)
    os.makedirs(f'{D}/minecraft/tags/painting_variant', exist_ok=True)
    images = {}
    for i, e in enumerate(PAINTINGS):
        pid, w, h = e[0], e[1], e[2]
        img = render(e, 1000 + i)
        img.save(f'{A}/textures/painting/{pid}.png')
        images[pid] = img
        with open(f'{D}/{M}/painting_variant/{pid}.json', 'w') as f:
            json.dump({"asset_id": f"{M}:{pid}", "width": w, "height": h}, f, indent=2)
    with open(f'{D}/minecraft/tags/painting_variant/placeable.json', 'w') as f:
        json.dump({"replace": False, "values": [f"{M}:{e[0]}" for e in PAINTINGS]}, f, indent=2)
    for lang in ('en_us', 'ru_ru'):
        path = f'{A}/lang/{lang}.json'; d = json.load(open(path))
        for e in PAINTINGS:
            d[f"painting.{M}.{e[0]}.title"] = e[4]; d[f"painting.{M}.{e[0]}.author"] = e[5]
        with open(path, 'w') as f: f.write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
    ids = ', '.join(f'"{e[0]}"' for e in PAINTINGS)
    java = f'''package com.cozybillboards;

/** Painting variants added by data (data/{M}/painting_variant). Generated by tools/paintings.py: keep in step. */
public final class Paintings {{
    public static final String[] IDS = {{{ids}}};

    private Paintings() {{
    }}
}}
'''
    open('src/main/java/com/cozybillboards/Paintings.java', 'w').write(java)
    if '--sheet' in sys.argv:
        out = sys.argv[sys.argv.index('--sheet') + 1]
        Z = 3; pad = 10; maxw = 1400
        x = y = pad; rowh = 0; places = []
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
