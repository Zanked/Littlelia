"""MiniaTuria-like realism: procedural materials (noise), masks drawn with cairo, lighting from the upper left
(embossed from the mask), soft ambient occlusion, then an area downscale so it reads like a shrunken photograph."""
import math, random
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageFilter

SS = 8   # supersampling factor: canvas pixels per texture pixel

def value_noise(h, w, scale, seed, octaves=4):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0
    for o in range(octaves):
        gh, gw = max(2, int(h / scale) + 2), max(2, int(w / scale) + 2)
        g = rng.random((gh, gw)).astype(np.float32)
        img = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += np.asarray(img, np.float32) / 255 * amp; tot += amp
        amp *= 0.5; scale /= 2
    return out / tot

def streak_noise(h, w, seed, angle_deg=0.0, length=40, width=2):
    """Fibrous noise (fur, wood grain): random dots smeared along a direction."""
    rng = np.random.default_rng(seed)
    base = (rng.random((h, w)) ** 3).astype(np.float32)
    img = Image.fromarray((base * 255).astype(np.uint8)).rotate(-angle_deg, resample=Image.BICUBIC, expand=False)
    img = img.filter(ImageFilter.BoxBlur(width)).resize((w, max(1, h // length)), Image.BILINEAR).resize((w, h), Image.BICUBIC)
    img = img.rotate(angle_deg, resample=Image.BICUBIC, expand=False)
    a = np.asarray(img, np.float32) / 255
    return (a - a.min()) / max(1e-6, a.max() - a.min())

class Canvas:
    def __init__(self, w_blocks, h_blocks, px=32):
        self.tw, self.th = w_blocks * px, h_blocks * px
        self.W, self.H = self.tw * SS, self.th * SS
        self.img = np.zeros((self.H, self.W, 3), np.float32)

    # masks are drawn with cairo in canvas pixels
    def mask(self, draw):
        s = cairo.ImageSurface(cairo.FORMAT_A8, self.W, self.H); c = cairo.Context(s)
        c.set_source_rgba(0, 0, 0, 1); draw(c, self.W, self.H); s.flush()
        stride = s.get_stride()
        a = np.frombuffer(s.get_data(), np.uint8).reshape(self.H, stride)[:, :self.W].astype(np.float32) / 255
        return a

    def paint(self, mask, colour):
        if not isinstance(colour, np.ndarray) or colour.ndim == 1: colour = np.broadcast_to(np.array(colour, np.float32), self.img.shape)
        m = mask[..., None]
        self.img = self.img * (1 - m) + colour * m

    def light(self, mask, strength=0.35, soft=None, ao=0.35):
        """Volume from the silhouette: bright towards the upper left, darker lower right, darker near the edges."""
        soft = soft or self.W / 60
        b = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(soft)), np.float32) / 255
        gy, gx = np.gradient(b)
        n = -(gx * 0.7 + gy * 0.7) * soft * 2.2
        k = 1 + np.clip(n, -1, 1) * strength
        edge = 1 - ao * (1 - np.clip(b * 1.6, 0, 1))
        m = mask[..., None]
        self.img = self.img * (1 - m) + self.img * (k * edge)[..., None] * m

    def shadow(self, mask, dx, dy, blur, a=0.45):
        sh = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
        sh = np.roll(np.roll(np.asarray(sh, np.float32) / 255, int(dy), 0), int(dx), 1)
        self.img *= (1 - sh * a)[..., None]

    def material(self, base, dark, light, noise, contrast=1.0):
        t = np.clip((noise - 0.5) * contrast + 0.5, 0, 1)[..., None]
        base, dark, light = (np.array(x, np.float32) for x in (base, dark, light))
        lo = dark + (base - dark) * np.clip(t * 2, 0, 1)
        hi = base + (light - base) * np.clip(t * 2 - 1, 0, 1)
        return np.where(t < 0.5, lo, hi)

    def text_mask(self, txt, font, size_px, x, y, weight=cairo.FONT_WEIGHT_BOLD, slant=cairo.FONT_SLANT_NORMAL, maxw=None, spacing=0):
        def d(c, W, H):
            c.select_font_face(font, slant, weight); sz = size_px * SS; c.set_font_size(sz)
            adv = [c.text_extents(ch)[4] for ch in txt]; tot = sum(adv) + spacing * SS * (len(txt) - 1)
            if maxw and tot > maxw * SS:
                sz *= maxw * SS / tot; c.set_font_size(sz); adv = [c.text_extents(ch)[4] for ch in txt]; tot = sum(adv) + spacing * SS * (len(txt) - 1) * maxw * SS / tot
            X = x * SS - tot / 2
            for ch, a in zip(txt, adv): c.move_to(X, y * SS); c.text_path(ch); X += a + spacing * SS
            c.fill()
        return self.mask(d)

    def finish(self, warm=0.05, grain=2.2, seed=0):
        img = Image.fromarray(np.clip(self.img, 0, 255).astype(np.uint8))
        img = img.resize((self.tw, self.th), Image.BOX)          # area average: the "shrunken photo" look
        a = np.asarray(img, np.float32)
        a = a * (1 - warm) + np.array([255, 230, 196], np.float32) * warm
        a += np.random.default_rng(seed).normal(0, grain, a.shape[:2])[..., None]
        return np.clip(a, 0, 255)

# ============================================================================ helpers for whole pictures
def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)

def blur(m, r):
    return np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255

class R(Canvas):
    """Canvas with fraction coordinates: x, y in 0..1 of the width / height; sizes s(...) in texture pixels."""
    def X(self, f): return f * self.W
    def Y(self, f): return f * self.H
    def s(self, px): return px * SS
    def grid(self):
        yy = np.arange(self.H, dtype=np.float32)[:, None] / self.H; xx = np.arange(self.W, dtype=np.float32)[None, :] / self.W
        return xx, yy

    # ---- masks
    def ell(self, x, y, rx, ry=None, rot=0.0):
        """rx, ry as fractions of the WIDTH (so circles stay round)."""
        ry = rx if ry is None else ry
        def d(c, W, H):
            c.save(); c.translate(x * W, y * H); c.rotate(rot); c.scale(rx * W, ry * W); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        return self.mask(d)
    def poly(self, pts):
        def d(c, W, H):
            c.move_to(pts[0][0] * W, pts[0][1] * H)
            for x, y in pts[1:]: c.line_to(x * W, y * H)
            c.close_path(); c.fill()
        return self.mask(d)
    def rect(self, x, y, w, h, r=0.0):
        def d(c, W, H):
            X, Y, Wd, Hd, rr = x * W, y * H, w * W, h * H, r * W
            if rr <= 0: c.rectangle(X, Y, Wd, Hd)
            else:
                c.new_sub_path(); c.arc(X + Wd - rr, Y + rr, rr, -math.pi / 2, 0); c.arc(X + Wd - rr, Y + Hd - rr, rr, 0, math.pi / 2)
                c.arc(X + rr, Y + Hd - rr, rr, math.pi / 2, math.pi); c.arc(X + rr, Y + rr, rr, math.pi, 1.5 * math.pi); c.close_path()
            c.fill()
        return self.mask(d)
    def line(self, pts, width_px, cap=cairo.LINE_CAP_ROUND):
        def d(c, W, H):
            P = [(x * W, y * H) for x, y in pts]
            c.move_to(*P[0])
            for i in range(len(P) - 1):
                p0 = P[max(i - 1, 0)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(i + 2, len(P) - 1)]
                c.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])
            c.set_line_width(width_px * SS); c.set_line_cap(cap); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
        return self.mask(d)
    def shape(self, draw):
        """Free cairo path in fraction coordinates: draw(c, W, H) fills."""
        return self.mask(draw)

    # ---- painting
    def put(self, m, col_or_mat, light=0.35, soft=None, ao=0.3, shadow=None):
        if shadow: self.shadow(m, self.s(shadow[0]), self.s(shadow[1]), self.s(shadow[2]), shadow[3] if len(shadow) > 3 else 0.45)
        self.paint(m, col_or_mat)
        if light: self.light(m, light, soft=soft or self.s(4), ao=ao)

    def mat(self, base, dark=None, light=None, scale=8.0, seed=0, contrast=1.0, octaves=4, extra=None):
        """Mottled material: base/dark/light hex colours, noise feature size in texture pixels."""
        b = hexc(base); d = hexc(dark) if dark else b * 0.6; l = hexc(light) if light else np.minimum(255, b * 1.25 + 20)
        n = value_noise(self.H, self.W, scale * SS, seed, octaves)
        if extra is not None: n = np.clip(n + extra, 0, 1)
        return self.material(b, d, l, n, contrast)

    def grad(self, stops, axis='y', x0=0, y0=0, x1=0, y1=1):
        xx, yy = self.grid()
        if axis == 'r':
            t = np.clip(np.hypot(xx - x0, (yy - y0) * self.H / self.W) / x1, 0, 1)
        else:
            dx, dy = x1 - x0, y1 - y0; L = dx * dx + dy * dy
            t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / L, 0, 1)
        out = np.zeros((self.H, self.W, 3), np.float32)
        for (o0, c0), (o1, c1) in zip(stops[:-1], stops[1:]):
            m = (t >= o0) & (t <= o1); k = ((t - o0) / max(1e-6, o1 - o0))[..., None]
            out = np.where(m[..., None], hexc(c0) * (1 - k) + hexc(c1) * k, out)
        out = np.where((t < stops[0][0])[..., None], hexc(stops[0][1]), out)
        out = np.where((t > stops[-1][0])[..., None], hexc(stops[-1][1]), out)
        return out

    def fill(self, col_or_mat):
        self.paint(np.ones((self.H, self.W), np.float32), col_or_mat)

    def text(self, txt, font, size, x, y, col, maxw=None, spacing=0.0, weight=cairo.FONT_WEIGHT_BOLD, slant=cairo.FONT_SLANT_NORMAL,
             shadow=(0.6, 0.8, 0.8, 0.45), light=0.25, outline=None):
        """size, maxw, spacing in texture pixels; x, y fractions (x centre, y baseline)."""
        m = self.text_mask(txt, font, size, x * self.tw, y * self.th, weight=weight, slant=slant, maxw=maxw, spacing=spacing)
        if outline:
            o = np.clip(blur(m, self.s(0.6)) * 4, 0, 1)
            self.put(o, hexc(outline) if isinstance(outline, str) else outline, light=0, shadow=shadow)
            shadow = None
        self.put(m, hexc(col) if isinstance(col, str) else col, light=light, soft=self.s(0.8), ao=0.1, shadow=shadow)
        return m

    def ribbon(self, x, y, w, h, col, txt=None, font='Archivo Black', size=6, tcol='fff6e8'):
        x0, x1, y0, y1 = x - w / 2, x + w / 2, y - h / 2, y + h / 2
        t = h * self.H / self.W
        dark = '%02x%02x%02x' % tuple(int(v * 0.6) for v in hexc(col))
        for sgn, xe in ((-1, x0), (1, x1)):
            xa = xe + sgn * t * 0.9
            tail = self.poly([(xe - sgn * t * 0.2, y0 + h * 0.25), (xa + sgn * t * 0.6, y0 + h * 0.25), (xa, y0 + h * 0.75),
                              (xa + sgn * t * 0.6, y1 + h * 0.25), (xe - sgn * t * 0.2, y1 + h * 0.25)])
            self.put(tail, self.mat(dark, scale=3, seed=7, contrast=0.6), light=0.25, shadow=(0.6, 0.8, 1.2, 0.4))
        band = self.rect(x0, y0, w, h)
        self.put(band, self.mat(col, scale=2, seed=8, contrast=0.5), light=0.35, soft=self.s(2), shadow=(0.6, 0.9, 1.4, 0.45))
        if txt: self.text(txt, font, size, x, y + h * 0.32, tcol, maxw=w * self.tw * 0.86, shadow=(0.3, 0.4, 0.4, 0.35))

    def glow(self, x, y, r, col, a=0.6):
        xx, yy = self.grid()
        g = np.clip(1 - np.hypot(xx - x, (yy - y) * self.H / self.W) / r, 0, 1) ** 2 * a
        self.img = self.img * (1 - g[..., None]) + hexc(col) * g[..., None]

    def vignette(self, a=0.35):
        xx, yy = self.grid()
        v = np.hypot(xx - 0.5, yy - 0.5) / 0.7
        self.img *= (1 - np.clip(v - 0.55, 0, 1) * a * 2.2)[..., None]

def impasto(arr, strength=0.22, seed=0):
    """Make a painted picture look like a photographed oil painting: raised brush strokes catching light from the upper left."""
    a = arr.astype(np.float32)
    lum = a @ np.array([0.3, 0.59, 0.11], np.float32)
    n = value_noise(a.shape[0], a.shape[1], 2.5, seed, 2) * 40
    h = Image.fromarray(np.clip(lum + n, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    gy, gx = np.gradient(np.asarray(h, np.float32) / 255)
    k = 1 - (gx + gy) * strength * 6
    return np.clip(a * k[..., None], 0, 255)
