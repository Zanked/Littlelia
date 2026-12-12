"""Strawberry Milk billboard, painterly style. Rendered at 4x with cairo, downsampled to 96x64 (32 px per block)."""
import math, random, sys
import cairocffi as cairo
import numpy as np
from PIL import Image, ImageFilter

S = 4
W, H = 192 * S, 128 * S
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
c = cairo.Context(surf)

def rgb(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def lin(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in stops: g.add_color_stop_rgba(o, *col)
    return g

def rad(cx, cy, r0, r1, stops, cx1=None, cy1=None):
    g = cairo.RadialGradient(cx, cy, r0, cx if cx1 is None else cx1, cy if cy1 is None else cy1, r1)
    for o, col in stops: g.add_color_stop_rgba(o, *col)
    return g

def rrect(x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()

def ellipse(cx, cy, rx, ry):
    c.save(); c.translate(cx, cy); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()

# ------------------------------------------------------------------ wall
c.rectangle(0, 0, W, H); c.set_source(lin(0, 0, 0, H, [(0, rgb('f7ead6')), (1, rgb('efd9bf'))])); c.fill()
# soft wallpaper stripes
for i in range(0, W, 48):
    c.rectangle(i, 0, 22, H * 0.72); c.set_source_rgba(*rgb('f2c9c6', 0.22)); c.fill()
    c.rectangle(i + 30, 0, 3, H * 0.72); c.set_source_rgba(*rgb('e3b0ad', 0.18)); c.fill()
# warm light from upper left
c.rectangle(0, 0, W, H); c.set_source(rad(200, 120, 20, 620, [(0, rgb('fff6e6', 0.55)), (1, rgb('fff6e6', 0))])); c.fill()

# ------------------------------------------------------------------ table with gingham cloth
ty = H * 0.72
c.rectangle(0, ty, W, H - ty); c.set_source(lin(0, ty, 0, H, [(0, rgb('fbeff0')), (1, rgb('f1d2d6'))])); c.fill()
for i in range(-20, W + 40, 28):  # checks, slightly perspective
    c.move_to(i, ty); c.line_to(i + 14, ty); c.line_to((i - W / 2) * 1.25 + W / 2 + 18, H); c.line_to((i - W / 2) * 1.25 + W / 2, H); c.close_path()
    c.set_source_rgba(*rgb('e79aa6', 0.28)); c.fill()
y = ty; step = 10
while y < H:
    c.rectangle(0, y, W, step * 0.55); c.set_source_rgba(*rgb('e79aa6', 0.22)); c.fill()
    y += step; step *= 1.18
# table edge shadow line + wall shadow
c.rectangle(0, ty - 2, W, 4); c.set_source_rgba(*rgb('c98f8f', 0.45)); c.fill()
c.rectangle(0, ty - 18, W, 16); c.set_source(lin(0, ty - 18, 0, ty, [(0, rgb('b98a7a', 0)), (1, rgb('b98a7a', 0.18))])); c.fill()

# ------------------------------------------------------------------ objects: shadows first
def soft_shadow(cx, cy, rx, ry, a=0.28):
    c.save(); c.translate(cx, cy); c.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, 0.45, 0.25, 0.25, a); g.add_color_stop_rgba(1, 0.45, 0.25, 0.25, 0)
    c.arc(0, 0, 1, 0, 2 * math.pi); c.set_source(g); c.fill(); c.restore()

bx, bw, btop, bbot = 120, 112, 92, 404     # milk bottle
soft_shadow(bx + bw / 2 + 24, bbot + 2, 100, 20)
gx, gw, gtop, gbot = 250, 70, 270, 410     # glass
soft_shadow(gx + gw / 2 + 16, gbot + 2, 56, 12)

# ------------------------------------------------------------------ milk bottle
def bottle_path():
    neck = 34; sh = btop + 70
    c.move_to(bx + bw / 2 - neck / 2, btop + 18)
    c.line_to(bx + bw / 2 - neck / 2, btop + 40)
    c.curve_to(bx + bw / 2 - neck / 2, sh - 10, bx, sh - 18, bx, sh + 20)
    c.line_to(bx, bbot - 16); c.curve_to(bx, bbot, bx + 6, bbot, bx + 20, bbot)
    c.line_to(bx + bw - 20, bbot); c.curve_to(bx + bw - 6, bbot, bx + bw, bbot, bx + bw, bbot - 16)
    c.line_to(bx + bw, sh + 20)
    c.curve_to(bx + bw, sh - 18, bx + bw / 2 + neck / 2, sh - 10, bx + bw / 2 + neck / 2, btop + 40)
    c.line_to(bx + bw / 2 + neck / 2, btop + 18); c.close_path()

# glass (empty part)
bottle_path(); c.set_source(lin(bx, 0, bx + bw, 0, [(0, rgb('e6ecea', .9)), (.3, rgb('ffffff', .95)), (1, rgb('d4dcda', .9))])); c.fill()
# pink milk
c.save(); bottle_path(); c.clip()
milk_y = btop + 118
c.rectangle(bx - 5, milk_y, bw + 10, bbot - milk_y + 5)
c.set_source(lin(bx, 0, bx + bw, 0, [(0, rgb('eaa0ad')), (.28, rgb('fcd5da')), (.62, rgb('f4b3bd')), (1, rgb('d98896'))])); c.fill()
ellipse(bx + bw / 2, milk_y, bw / 2 + 4, 7); c.set_source_rgba(*rgb('fde3e6')); c.fill()
# bottom darkening
c.rectangle(bx - 5, bbot - 40, bw + 10, 45); c.set_source(lin(0, bbot - 40, 0, bbot, [(0, rgb('b86a7a', 0)), (1, rgb('b86a7a', .35))])); c.fill()
c.restore()
# glass rim/outline
bottle_path(); c.set_line_width(3); c.set_source_rgba(*rgb('9c7f7f', .55)); c.stroke()
# reflections
c.save(); bottle_path(); c.clip()
rrect(bx + 14, btop + 100, 10, 260, 5); c.set_source(lin(0, btop + 100, 0, btop + 360, [(0, rgb('ffffff', .0)), (.2, rgb('ffffff', .75)), (1, rgb('ffffff', .1))])); c.fill()
rrect(bx + 30, btop + 130, 4, 180, 2); c.set_source_rgba(1, 1, 1, .35); c.fill()
rrect(bx + bw - 18, btop + 110, 6, 230, 3); c.set_source_rgba(1, 1, 1, .25); c.fill()
c.restore()
# paper cap
cx_ = bx + bw / 2
rrect(cx_ - 24, btop, 48, 26, 6); c.set_source(lin(cx_ - 24, 0, cx_ + 24, 0, [(0, rgb('c8434f')), (.35, rgb('e86a72')), (1, rgb('a73340'))])); c.fill()
ellipse(cx_, btop + 2, 24, 7); c.set_source(lin(cx_ - 24, 0, cx_ + 24, 0, [(0, rgb('e2747b')), (1, rgb('c04450'))])); c.fill()
c.rectangle(cx_ - 25, btop + 19, 50, 4); c.set_source_rgba(*rgb('f3e3c0')); c.fill()  # string
# label
lx, ly, lw, lh = bx + 14, btop + 190, bw - 28, 110
rrect(lx, ly, lw, lh, 14); c.set_source(lin(lx, 0, lx + lw, 0, [(0, rgb('fbf3e4')), (1, rgb('ecdcc2'))])); c.fill()
rrect(lx + 5, ly + 5, lw - 10, lh - 10, 10); c.set_line_width(2); c.set_source_rgba(*rgb('c9a45a', .9)); c.stroke()

def strawberry(x, y, s=1.0, ang=0.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.move_to(0, -26); c.curve_to(26, -30, 30, -2, 14, 18); c.curve_to(6, 30, -6, 30, -14, 18)
    c.curve_to(-30, -2, -26, -30, 0, -26); c.close_path()
    c.set_source(rad(-8, -10, 2, 40, [(0, rgb('f2777c')), (.55, rgb('d9404c')), (1, rgb('9e2433'))])); c.fill_preserve()
    c.set_line_width(1.2); c.set_source_rgba(*rgb('7e1c28', .5)); c.stroke()
    random.seed(int(x * 7 + y))
    for i in range(16):
        sx = random.uniform(-16, 16); sy = random.uniform(-18, 16)
        if (sx / 20) ** 2 + ((sy - 2) / 24) ** 2 < 0.8:
            ellipse(sx, sy, 1.8, 2.4); c.set_source_rgba(*rgb('f4dc8a', .9)); c.fill()
    ellipse(-9, -12, 6, 4); c.set_source_rgba(1, 1, 1, .35); c.fill()
    for a in range(5):  # leaves
        c.save(); c.translate(0, -26); c.rotate(-1.1 + a * 0.55)
        c.move_to(0, 0); c.curve_to(5, -6, 4, -16, 0, -20); c.curve_to(-4, -16, -5, -6, 0, 0)
        c.set_source(lin(0, 0, 0, -20, [(0, rgb('3f6e36')), (1, rgb('8bbd5e'))])); c.fill(); c.restore()
    c.restore()

strawberry(cx_, ly + 56, 1.15)
# ------------------------------------------------------------------ glass of strawberry milk with straw
c.save()
c.move_to(gx, gtop); c.line_to(gx + gw, gtop); c.line_to(gx + gw - 7, gbot); c.line_to(gx + 7, gbot); c.close_path()
c.set_source(lin(gx, 0, gx + gw, 0, [(0, rgb('e6ecea', .8)), (.4, rgb('ffffff', .9)), (1, rgb('d0d8d6', .8))])); c.fill()
c.move_to(gx + 3, gtop + 26); c.line_to(gx + gw - 3, gtop + 26); c.line_to(gx + gw - 8, gbot - 4); c.line_to(gx + 8, gbot - 4); c.close_path()
c.set_source(lin(gx, 0, gx + gw, 0, [(0, rgb('eaa0ad')), (.35, rgb('fcd5da')), (1, rgb('d98896'))])); c.fill()
ellipse(gx + gw / 2, gtop + 26, gw / 2 - 3, 5); c.set_source_rgba(*rgb('fde3e6')); c.fill()
# straw
c.move_to(gx + 40, gtop + 30); c.line_to(gx + 74, gtop - 60); c.set_line_width(11); c.set_source_rgba(*rgb('b98a86', .8)); c.stroke()
c.move_to(gx + 40, gtop + 30); c.line_to(gx + 74, gtop - 60); c.set_line_width(8); c.set_source_rgba(*rgb('fffaf2')); c.stroke()
for t in np.linspace(0.05, 0.95, 6):
    x0 = gx + 40 + (34) * t; y0 = gtop + 30 - 90 * t
    c.move_to(x0 - 4, y0 + 2); c.line_to(x0 + 4, y0 - 2); c.set_line_width(5); c.set_source_rgba(*rgb('e0606b', .9)); c.stroke()
rrect(gx + 8, gtop + 8, 6, gbot - gtop - 20, 3); c.set_source_rgba(1, 1, 1, .45); c.fill()
c.move_to(gx, gtop); c.line_to(gx + gw, gtop); c.line_to(gx + gw - 7, gbot); c.line_to(gx + 7, gbot); c.close_path()
c.set_line_width(2.2); c.set_source_rgba(*rgb('9c7f7f', .5)); c.stroke()
c.restore()

# loose strawberries on the table
strawberry(86, 412, 0.95, -0.5)
strawberry(352, 420, 0.85, 0.6)
strawberry(326, 438, 0.75, -0.2)

# ------------------------------------------------------------------ typography (right side)
def text_center(txt, font, size, cx, y, col, slant=cairo.FONT_SLANT_NORMAL, weight=cairo.FONT_WEIGHT_NORMAL, spacing=0, shadow=None):
    c.select_font_face(font, slant, weight); c.set_font_size(size)
    widths = [c.text_extents(ch)[4] for ch in txt]
    total = sum(widths) + spacing * (len(txt) - 1)
    x = cx - total / 2
    for passes in ([shadow] if shadow else []) + [None]:
        xx = x
        for ch, w in zip(txt, widths):
            if passes:
                c.move_to(xx + passes[0], y + passes[1]); c.set_source_rgba(*passes[2])
            else:
                c.move_to(xx, y); c.set_source(col) if isinstance(col, cairo.Pattern) else c.set_source_rgba(*col)
            c.show_text(ch); xx += w + spacing
    return total

tc = 548
# small top line
text_center("SINCE 1928", "Cardo", 22, tc, 104, rgb('b0845a'), spacing=6)
c.move_to(tc - 120, 96); c.line_to(tc - 82, 96); c.move_to(tc + 82, 96); c.line_to(tc + 120, 96)
c.set_line_width(2); c.set_source_rgba(*rgb('c9a45a', .9)); c.stroke()
# script headline
text_center("Strawberry", "TeX Gyre Chorus", 88, tc, 188,
            lin(0, 130, 0, 200, [(0, rgb('e05b68')), (1, rgb('a92f3f'))]), shadow=(3, 4, rgb('7a3a3a', .22)))
# MILK in spaced serif caps
text_center("MILK", "Cardo", 74, tc + 6, 272, lin(0, 220, 0, 275, [(0, rgb('e79aa6')), (1, rgb('c96b7c'))]),
            weight=cairo.FONT_WEIGHT_BOLD, spacing=22, shadow=(3, 3, rgb('7a3a3a', .2)))
# ornament divider
c.set_line_width(2); c.set_source_rgba(*rgb('c9a45a', .95))
c.move_to(tc - 130, 296); c.line_to(tc - 18, 296); c.move_to(tc + 18, 296); c.line_to(tc + 130, 296); c.stroke()
c.save(); c.translate(tc, 296); c.rotate(math.pi / 4); c.rectangle(-7, -7, 14, 14); c.restore()
c.set_source_rgba(*rgb('d9727e')); c.fill()
# taglines
text_center("Fresh every morning", "Crimson Text", 36, tc, 340, rgb('8a4a4f'), slant=cairo.FONT_SLANT_ITALIC)

# ------------------------------------------------------------------ down-sample + painterly post-processing
surf.flush()
buf = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)
img = Image.fromarray(buf[:, :, [2, 1, 0, 3]].copy(), 'RGBA').convert('RGB')
img = img.filter(ImageFilter.GaussianBlur(2.0))
img = img.resize((W // (2 * S), H // (2 * S)), Image.LANCZOS)   # 96x64: 32 px per block
a = np.asarray(img).astype(np.float32)
# warm, slightly faded print
a = a * 0.92 + np.array([18, 10, 2], np.float32)
grey = a.mean(axis=2, keepdims=True); a = a * 0.88 + grey * 0.12
# vignette
yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
v = ((xx - a.shape[1] / 2) / (a.shape[1] / 2)) ** 2 + ((yy - a.shape[0] / 2) / (a.shape[0] / 2)) ** 2
a *= (1 - np.clip(v - 0.55, 0, 1) * 0.18)[..., None] * np.array([1, .97, .94])
# grain
rng = np.random.default_rng(5)
a += rng.normal(0, 2.4, a.shape[:2])[..., None]
a = np.clip(a, 0, 255)

NOFRAME = '--noframe' in sys.argv
# ------------------------------------------------------------------ frame (dark wood + gold lip), drawn at final res
h_, w_ = a.shape[:2]
FR = 4
wood = [np.array(x, np.float32) for x in ([52, 30, 20], [78, 48, 30], [104, 68, 42], [126, 86, 54])]
gold = [np.array(x, np.float32) for x in ([142, 106, 48], [196, 158, 84], [234, 206, 140])]
for y in range(h_):
    for x in range(w_):
        e = min(x, y, w_ - 1 - x, h_ - 1 - y)
        if NOFRAME or e >= FR: continue
        lit = (x < FR or y < FR) and not (w_ - 1 - x < FR or h_ - 1 - y < FR)
        if e == FR - 1:
            col = gold[2] if lit else gold[0]
        elif e == FR - 2:
            col = gold[1]
        else:
            col = wood[[0, 1, 2, 2][e]] if not lit else wood[[0, 2, 3, 3][e]]
            col = col * (0.92 + 0.08 * math.sin(x * 0.9 + y * 0.35))
        a[y, x] = np.clip(col + rng.normal(0, 3), 0, 255)
# inner shadow on the picture
for i in range(0 if NOFRAME else 2):
    s_ = 0.85 + i * 0.07
    a[FR + i, FR:w_ - FR] *= s_; a[FR:h_ - FR, FR + i] *= s_

Image.fromarray(a.astype(np.uint8), 'RGB').convert('RGBA').save(sys.argv[1] if len(sys.argv) > 1 else 'poster2.png')  # add --noframe for the panel version
