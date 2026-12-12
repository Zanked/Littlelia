"""Neon sign textures (32x32, transparent). Usage: python3 neon.py OUT_DIR
Each design gives <name>.png (lit, with glow) and <name>_off.png (glass tubes, no glow)."""
import math, os, sys
import cairocffi as cairo
import numpy as np
from PIL import Image, ImageFilter

S = 4                 # supersampling
N = 64 * S

def ctx():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, N, N)
    return surf, cairo.Context(surf)

def to_img(surf):
    surf.flush()
    a = np.frombuffer(surf.get_data(), np.uint8).reshape(N, N, 4)[:, :, [2, 1, 0, 3]].astype(np.float32)
    # un-premultiply
    al = a[:, :, 3:4] / 255.0
    a[:, :, :3] = np.where(al > 0, a[:, :, :3] / np.maximum(al, 1e-6), 0)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')

def hexf(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

# ---------------------------------------------------------------- designs: each draws a path
def text_path(txt, font, size, y, slant=cairo.FONT_SLANT_NORMAL, weight=cairo.FONT_WEIGHT_NORMAL):
    def f(c):
        c.select_font_face(font, slant, weight); c.set_font_size(size)
        xb, yb, w, h, xa, ya = c.text_extents(txt)
        c.move_to(N / 2 - w / 2 - xb, y); c.text_path(txt)
    return f, True   # True = filled glyphs

def heart(c):
    c.move_to(N / 2, N * 0.80)
    c.curve_to(N * 0.12, N * 0.52, N * 0.18, N * 0.18, N / 2, N * 0.34)
    c.curve_to(N * 0.82, N * 0.18, N * 0.88, N * 0.52, N / 2, N * 0.80)
    c.close_path()

def star(c):
    cx, cy, R, r = N / 2, N * 0.53, N * 0.38, N * 0.16
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = R if i % 2 == 0 else r
        (c.move_to if i == 0 else c.line_to)(cx + rr * math.cos(a), cy + rr * math.sin(a))
    c.close_path()

def coffee(c):
    # cup
    c.move_to(N * 0.22, N * 0.46); c.line_to(N * 0.70, N * 0.46)
    c.curve_to(N * 0.70, N * 0.70, N * 0.62, N * 0.80, N * 0.46, N * 0.80)
    c.curve_to(N * 0.30, N * 0.80, N * 0.22, N * 0.70, N * 0.22, N * 0.46); c.close_path()
    # handle
    c.new_sub_path(); c.arc(N * 0.72, N * 0.58, N * 0.08, -math.pi / 2, math.pi / 2)
    # saucer
    c.move_to(N * 0.14, N * 0.86); c.line_to(N * 0.80, N * 0.86)
    # steam
    for k in (0.34, 0.46, 0.58):
        c.move_to(N * k, N * 0.38)
        c.curve_to(N * (k - 0.06), N * 0.30, N * (k + 0.06), N * 0.24, N * k, N * 0.14)

DESIGNS = {
    # name: (path-fn, filled?, colour)
    'neon_open':   (text_path('Open', 'TeX Gyre Chorus', 26 * S, N * 0.64), "#ff5fa2"),
    'neon_cafe':   (text_path('Café', 'TeX Gyre Chorus', 30 * S, N * 0.66), '#52e3ff'),
    'neon_heart':  ((heart, False), '#ff3b5c'),
    'neon_star':   ((star, False), '#ffd45a'),
    'neon_coffee': ((coffee, False), '#ffa24a'),
}

def render(name, spec, colour, lit, out):
    (fn, filled) = spec
    col = hexf(colour)
    tube_w = 5.0 * S
    layers = []

    # glow (lit only): wide soft stroke, blurred
    if lit:
        surf, c = ctx(); fn(c)
        c.set_source_rgba(*col, 0.9); c.set_line_width(tube_w * 3.2); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
        if filled: c.fill_preserve()
        c.stroke()
        g = to_img(surf).filter(ImageFilter.GaussianBlur(5 * S))
        ga = np.asarray(g).astype(np.float32); ga[:, :, 3] *= 0.55
        layers.append(Image.fromarray(ga.astype(np.uint8), 'RGBA'))

    # tube
    surf, c = ctx(); fn(c)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if lit:
        c.set_source_rgba(*col, 1.0)
    else:
        grey = tuple(0.3 * v + 0.42 for v in col)
        c.set_source_rgba(*grey, 0.9)
    c.set_line_width(tube_w)
    if filled: c.fill_preserve()
    c.stroke()
    # hot core / glass highlight
    fn(c)
    if lit:
        core = tuple(0.35 * v + 0.65 for v in col)
        c.set_source_rgba(*core, 1.0); c.set_line_width(tube_w * 0.38)
    else:
        c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(tube_w * 0.25)
    c.stroke()
    layers.append(to_img(surf))

    img = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    for l in layers: img = Image.alpha_composite(img, l)
    img = img.resize((32, 32), Image.LANCZOS)
    img.save(os.path.join(out, name + ('' if lit else '_off') + '.png'))

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name, (spec, colour) in DESIGNS.items():
        render(name, spec, colour, True, out)
        render(name, spec, colour, False, out)
