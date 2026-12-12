"""Shared drawing toolkit for Littlelia paintings and ads: canvas, MiniaTuria-like finish, painted frames, design kit."""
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


# ============================================================================ blocky (Minecraft) kit
# Everything here works in texture pixels (tx, ty) so the cells land exactly on the texture grid and stay crisp.
def tw(p): return int(round(p.W / S))
def th(p): return int(round(p.H / S))

def shade(col, k):
    c_ = rgb(col) if isinstance(col, str) else col
    return (max(0, min(1, c_[0] * k)), max(0, min(1, c_[1] * k)), max(0, min(1, c_[2] * k)), c_[3] if len(c_) > 3 else 1)

def pix(p, tx, ty, rows, pal, cell=1, k=1.0, mirror=False):
    """Pixel sprite: rows of characters, '.' is empty, pal maps characters to colours. mirror=True mirrors each row."""
    for j, row in enumerate(rows):
        if mirror: row = row + row[::-1]
        for i, ch in enumerate(row):
            if ch == '.' or ch == ' ': continue
            p.c.rectangle(p.k(tx + i * cell), p.k(ty + j * cell), p.k(cell), p.k(cell))
            p.src(shade(pal[ch], k)); p.c.fill()

def pblock(p, tx, ty, w, h, col, k=1.0):
    p.c.rectangle(p.k(tx), p.k(ty), p.k(w), p.k(h)); p.src(shade(col, k)); p.c.fill()

def pdisc(p, cx, cy, R, colour, cell=1):
    """A pixelated disc: colour(dx, dy, d) gives a colour (or None) for each cell, in cells from the centre."""
    n = int(math.ceil(R)) + 1
    for j in range(-n, n + 1):
        for i in range(-n, n + 1):
            d = math.hypot(i + 0.5 - 0.5, j + 0.5 - 0.5)
            if d > R: continue
            col = colour(i, j, d)
            if col is None: continue
            p.c.rectangle(p.k(cx + i * cell), p.k(cy + j * cell), p.k(cell), p.k(cell)); p.src(rgb(col) if isinstance(col, str) else col); p.c.fill()

def cube_head(p, tx, ty, F, D, front, side, top, pal, lit=(1.0, 0.74, 1.12)):
    """A cube seen three-quarter: front face F px square with an n x n grid, side and top faces D px deep."""
    c = p.c
    def face(o, ux, uy, grid, light):
        for j, row in enumerate(grid):
            for i, ch in enumerate(row):
                if ch == '.': continue
                x = o[0] + i * ux[0] + j * uy[0]; y = o[1] + i * ux[1] + j * uy[1]
                c.move_to(x, y); c.line_to(x + ux[0], y + ux[1]); c.line_to(x + ux[0] + uy[0], y + ux[1] + uy[1]); c.line_to(x + uy[0], y + uy[1]); c.close_path()
                p.src(shade(pal[ch], light)); c.fill_preserve(); c.set_line_width(0.6); c.stroke()
    n = len(front); m = len(side[0]) if side else 0
    cell = p.k(F) / n
    x0, y0 = p.k(tx), p.k(ty)
    if side: face((x0 + p.k(F), y0), (p.k(D) / m, -p.k(D) / m / 2), (0, cell), side, lit[1])
    if top: face((x0, y0), (cell, 0), (p.k(D) / len(top), -p.k(D) / len(top) / 2), top, lit[2])
    face((x0, y0), (cell, 0), (0, cell), front, lit[0])

def square_sun(p, cx, cy, s, core='fff3c8', glow='ffd88a', rays=True):
    if rays:
        for k_ in range(3):
            pblock(p, cx - s / 2 - (k_ + 1) * 2, cy - s / 2 - (k_ + 1) * 2, s + (k_ + 1) * 4, s + (k_ + 1) * 4, rgb(glow, 0.22 - k_ * 0.06))
    pblock(p, cx - s / 2, cy - s / 2, s, s, glow)
    pblock(p, cx - s / 2 + 1, cy - s / 2 + 1, s - 2, s - 2, core)

def block_cloud(p, tx, ty, w, h=None, col='ffffff', under='d8e4f0'):
    h = h or max(2, w // 4)
    pblock(p, tx, ty + h - 1, w, 1, under)
    pblock(p, tx, ty, w, h - 1, col)
    pblock(p, tx + w // 5, ty - h // 2, w * 3 // 5, h // 2 + 1, col)

def oak_tree(p, tx, ty, s=1, leaf='3f7a34', leaf2='55923e', trunk='6a4a2a'):
    """A blocky oak, s = cell size; (tx, ty) is the top-left of the crown."""
    pblock(p, tx + 2 * s, ty + 4 * s, 2 * s, 4 * s, trunk)
    pix(p, tx, ty, ['.LLLL.', 'LLlLLL', 'LLLLlL', 'lLLLLL', '.LlLL.'], {'L': leaf, 'l': leaf2}, s)

def spruce(p, tx, ty, s=1, col='24503a', col2='2f6448', trunk='4a3220'):
    pix(p, tx, ty, ['..L..', '..L..', '.LlL.', '.LLL.', 'LLlLL', 'LLLLl', '..T..', '..T..'],
        {'L': col, 'l': col2, 'T': trunk}, s)
