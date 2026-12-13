"""Two samples in the MiniaTuria-like realistic manner: a boxy cat portrait and the Pixel Pizza billboard."""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cairocffi as cairo
from PIL import Image
from real import Canvas, value_noise, streak_noise, SS
import pkit

def hexc(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)

def poly(pts):
    def d(c, W, H):
        c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.close_path(); c.fill()
    return d

def disc(x, y, r, ry=None):
    def d(c, W, H):
        c.save(); c.translate(x, y); c.scale(r, ry or r); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    return d

def cat_portrait():
    cv = Canvas(2, 2); W, H = cv.W, cv.H
    bg = cv.material(hexc('4a3040'), hexc('22141c'), hexc('6a4a58'), value_noise(H, W, 120, 1))
    cv.paint(np.ones((H, W), np.float32), bg)
    vign = np.hypot(*np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H)))
    cv.img *= (1 - np.clip(vign - 0.5, 0, 1) * 0.6)[..., None]
    # velvet body box
    body = cv.mask(poly([(70, 380), (440, 380), (440, 512), (70, 512)]))
    cv.paint(body, cv.material(hexc('9a1e30'), hexc('4a0a16'), hexc('c8384a'), value_noise(H, W, 30, 2)))
    cv.light(body, 0.3)
    # lace ruff: a row of soft white puffs
    ruff = np.zeros((H, W), np.float32)
    for i in range(10):
        ruff = np.maximum(ruff, cv.mask(disc(95 + i * 36, 380, 24, 20)))
    cv.shadow(ruff, 6, 10, 10, 0.5)
    cv.paint(ruff, cv.material(hexc('f2ece0'), hexc('b8b0a0'), hexc('ffffff'), value_noise(H, W, 6, 3)))
    cv.light(ruff, 0.45, soft=8)
    gem = cv.mask(disc(256, 400, 14)); cv.paint(gem, hexc('d8b04a')); cv.light(gem, 0.6, soft=5)
    # the head: a box seen three-quarter
    F0, F1, Y0, Y1, D = 150, 340, 150, 340, 64
    front = cv.mask(poly([(F0, Y0), (F1, Y0), (F1, Y1), (F0, Y1)]))
    side = cv.mask(poly([(F1, Y0), (F1 + D, Y0 - D / 2), (F1 + D, Y1 - D / 2), (F1, Y1)]))
    top = cv.mask(poly([(F0, Y0), (F0 + D, Y0 - D / 2), (F1 + D, Y0 - D / 2), (F1, Y0)]))
    head = np.maximum(front, np.maximum(side, top))
    cv.shadow(head, 14, 18, 18, 0.55)
    fur = streak_noise(H, W, 5, 90, 14, 1)
    yy = np.arange(H)[:, None] / H; xx = np.arange(W)[None, :] / W
    stripes = (np.sin(xx * 70 + np.sin(yy * 20) * 1.5) > 0.55) * (yy < 0.42)
    tabby = cv.material(hexc('e2913a'), hexc('a85a1a'), hexc('ffd49a'), fur * 0.7 + 0.15 + stripes * -0.35)
    for m, k in ((front, 1.0), (side, 0.70), (top, 1.15)):
        cv.paint(m, tabby * k)
    # ears: small boxes on the top edge
    for ex in (F0 + 8, F1 - 50):
        ear = cv.mask(poly([(ex, Y0), (ex + 42, Y0), (ex + 42, Y0 - 44), (ex, Y0 - 44)]))
        inner = cv.mask(poly([(ex + 10, Y0 - 4), (ex + 32, Y0 - 4), (ex + 32, Y0 - 32), (ex + 10, Y0 - 32)]))
        cv.shadow(ear, 6, 6, 6, 0.3)
        cv.paint(ear, tabby); cv.paint(inner, cv.material(hexc('e8a0a0'), hexc('b86a70'), hexc('f8c8c8'), value_noise(H, W, 8, 6)))
        cv.light(ear, 0.3, soft=6)
    # muzzle, eyes, nose: painted onto the front face with soft edges
    muzzle = cv.mask(poly([(195, 262), (295, 262), (295, 330), (195, 330)]))
    muzzle = np.asarray(Image.fromarray((muzzle * 255).astype(np.uint8)).filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(8)), np.float32) / 255
    cv.paint(muzzle * front, cv.material(hexc('f4ece0'), hexc('c8b8a0'), hexc('ffffff'), fur))
    for ex in (200, 290):
        eye = cv.mask(disc(ex, 225, 22, 20)); cv.paint(eye, hexc('3a2a1a'))
        iris = cv.mask(disc(ex, 225, 19, 17))
        g = np.clip(1 - np.hypot((xx * W - ex) / 19, (yy * H - 225) / 17), 0, 1)[..., None]
        cv.paint(iris, hexc('3a7a3a') * (1 - g) + hexc('a8d870') * g)
        cv.paint(cv.mask(disc(ex, 225, 4, 15)), hexc('0c0c0c'))
        cv.paint(cv.mask(disc(ex - 7, 217, 5)), hexc('ffffff'))
    nose = cv.mask(poly([(232, 268), (258, 268), (245, 284)])); cv.paint(nose, hexc('e07a86')); cv.light(nose, 0.4, soft=4)
    def lines(c, W_, H_):
        c.set_line_width(3)
        for s in (-1, 1):
            for j in range(3):
                c.move_to(245 + s * 40, 292 + j * 9); c.line_to(245 + s * 140, 280 + j * 16); c.stroke()
    cv.paint(cv.mask(lines) * 0.8, hexc('fbf6ee'))
    cv.light(head, 0.25, soft=20, ao=0.3)
    # gold crown sitting on the top face
    crown = cv.mask(poly([(170, 112), (330, 112), (338, 60), (300, 86), (275, 44), (250, 86), (225, 44), (200, 86), (162, 60)]))
    cv.shadow(crown, 6, 8, 8, 0.4)
    gold = cv.material(hexc('d8a83a'), hexc('8a5a14'), hexc('fff0a0'), value_noise(H, W, 10, 9) * 0.5 + (1 - yy) * 0.5)
    cv.paint(crown, gold); cv.light(crown, 0.55, soft=6)
    for (gx, col) in ((200, '3a6ad8'), (250, 'c83a4a'), (300, '3a6ad8')):
        g = cv.mask(disc(gx, 98, 9)); cv.paint(g, hexc(col)); cv.light(g, 0.7, soft=3)
    a = cv.finish(seed=3)
    a = pkit.frame(a, 'gold', 3)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def pizza_billboard():
    cv = Canvas(3, 2); W, H = cv.W, cv.H
    yy = np.arange(H)[:, None] / H; xx = np.arange(W)[None, :] / W
    # red-and-white checked tablecloth with a woven feel and soft folds
    check = ((np.floor(xx * 12) + np.floor(yy * 8)) % 2)
    weave = value_noise(H, W, 3, 11)
    cloth = np.where(check[..., None] > 0, hexc('c8343a'), hexc('f2e8e0'))
    cloth = cloth * (0.9 + 0.2 * weave[..., None]) * (0.92 + 0.08 * np.sin(xx * 9 + yy * 3)[..., None])
    cv.img = cloth.astype(np.float32)
    # the slice
    sl = [(80, 470), (250, 40), (420, 160)]
    slice_m = cv.mask(poly(sl))
    cv.shadow(slice_m, 18, 22, 20, 0.55)
    cheese = cv.material(hexc('f2c24a'), hexc('d08a1e'), hexc('fff0a0'), value_noise(H, W, 18, 12), 1.6)
    brown = value_noise(H, W, 9, 13) > 0.72
    cheese = np.where(brown[..., None], cheese * 0.78, cheese)
    cv.paint(slice_m, cheese)
    crust = cv.mask(lambda c, W_, H_: (c.move_to(238, 30), c.curve_to(300, 40, 380, 90, 430, 150), c.line_to(410, 175),
                                       c.curve_to(360, 120, 300, 80, 232, 60), c.close_path(), c.fill()))
    cv.paint(crust, cv.material(hexc('d89040'), hexc('8a4a14'), hexc('f6c880'), value_noise(H, W, 7, 14), 1.4))
    for (x, y, r) in [(255, 150, 30), (300, 210, 28), (200, 280, 27), (250, 340, 22), (330, 150, 22), (175, 400, 18)]:
        pep = cv.mask(disc(x, y, r))
        cv.shadow(pep, 3, 4, 4, 0.35)
        cv.paint(pep, cv.material(hexc('b82a22'), hexc('6a1210'), hexc('e8604a'), value_noise(H, W, 4, x), 1.4))
        cv.light(pep, 0.5, soft=6, ao=0.4)
        cv.paint(cv.mask(disc(x - r * 0.35, y - r * 0.35, r * 0.18)), hexc('ffd0b8') * 1.0)
    for (x, y, a) in [(280, 270, 0.6), (215, 215, -0.5), (300, 330, 0.2)]:
        leaf = cv.mask(lambda c, W_, H_, x=x, y=y, a=a: (c.save(), c.translate(x, y), c.rotate(a), c.scale(20, 9), c.arc(0, 0, 1, 0, 6.3), c.restore(), c.fill()))
        cv.paint(leaf, cv.material(hexc('2f7a2a'), hexc('1a4a18'), hexc('5aa840'), value_noise(H, W, 5, 21)))
        cv.light(leaf, 0.4, soft=4)
    cv.light(slice_m, 0.3, soft=24, ao=0.25)
    drip = cv.mask(lambda c, W_, H_: (c.set_line_width(12), c.move_to(130, 395), c.line_to(124, 455), c.stroke(), c.arc(124, 458, 9, 0, 6.3), c.fill()))
    cv.paint(drip, hexc('f6c84a')); cv.light(drip, 0.4, soft=5)
    # printed card with the brand, standing on the cloth
    card = cv.mask(poly([(450, 50), (730, 50), (730, 470), (450, 470)]))
    cv.shadow(card, 12, 16, 16, 0.5)
    cv.paint(card, cv.material(hexc('f6ecd8'), hexc('d8c8a8'), hexc('fffaf0'), value_noise(H, W, 4, 31), 0.8))
    cv.light(card, 0.15, soft=30, ao=0.15)
    for i in range(10):
        st = cv.mask(poly([(450 + i * 28, 50), (464 + i * 28, 50), (464 + i * 28, 82), (450 + i * 28, 82)]))
        cv.paint(st, hexc('2f7a3a') if i % 2 else hexc('c8302a'))
    ink = value_noise(H, W, 2, 41)
    m1 = cv.text_mask('PIXEL', 'Archivo Black', 10, 73, 26, maxw=30)
    cv.paint(m1, hexc('2f6a34') * (0.92 + 0.12 * ink[..., None]))
    m2 = cv.text_mask('PIZZA', 'Anton', 19, 73, 49, maxw=32)
    cv.shadow(m2, 4, 5, 3, 0.5)
    cv.paint(m2, cv.material(hexc('e8a82a'), hexc('a8621a'), hexc('ffd870'), 1 - yy * 1.0 + ink * 0.2))
    coin = cv.mask(disc(445, 395, 40)); cv.shadow(coin, 6, 8, 8, 0.5)
    cv.paint(coin, cv.material(hexc('d8a83a'), hexc('8a5a14'), hexc('fff0a0'), value_noise(H, W, 6, 51) * 0.4 + (1 - (yy - 0.6) * 4) * 0.6))
    cv.light(coin, 0.6, soft=8)
    cv.paint(cv.text_mask('2', 'Archivo Black', 7, 55.6, 52.5), hexc('7a4a10'))
    return Image.fromarray(cv.finish(seed=5).astype(np.uint8))

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
    cat_portrait().save(f'{out}/sample_cat.png')
    pizza_billboard().save(f'{out}/sample_pizza.png')

def fuzzy(cv, mask, amount, seed):
    """Make an edge furry: push the silhouette in and out with fine noise."""
    from PIL import ImageFilter
    b = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    n = streak_noise(cv.H, cv.W, seed, 90, 6, 1)
    return np.clip((b + (n - 0.5) * amount - 0.5) * 6 + 0.5, 0, 1)

def cat_portrait_natural():
    from PIL import ImageFilter
    cv = Canvas(2, 2); W, H = cv.W, cv.H
    yy = np.arange(H)[:, None] / H; xx = np.arange(W)[None, :] / W
    cv.paint(np.ones((H, W), np.float32), cv.material(hexc('4a3040'), hexc('22141c'), hexc('6a4a58'), value_noise(H, W, 120, 1)))
    vign = np.hypot(*np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H)))
    cv.img *= (1 - np.clip(vign - 0.5, 0, 1) * 0.6)[..., None]
    # shoulders in red velvet, lace ruff
    body = cv.mask(lambda c, W_, H_: (c.move_to(40, 512), c.curve_to(60, 400, 160, 360, 256, 360), c.curve_to(352, 360, 452, 400, 472, 512), c.close_path(), c.fill()))
    cv.paint(body, cv.material(hexc('9a1e30'), hexc('4a0a16'), hexc('c8384a'), value_noise(H, W, 30, 2)))
    cv.light(body, 0.35, soft=20)
    ruff = np.zeros((H, W), np.float32)
    for i in range(11):
        a = math.pi * (0.1 + 0.8 * i / 10)
        ruff = np.maximum(ruff, cv.mask(disc(256 - math.cos(a) * 150, 372 + math.sin(a) * 18, 26, 22)))
    cv.shadow(ruff, 6, 10, 10, 0.5)
    cv.paint(ruff, cv.material(hexc('f2ece0'), hexc('b8b0a0'), hexc('ffffff'), value_noise(H, W, 6, 3)))
    cv.light(ruff, 0.45, soft=8)
    gem = cv.mask(disc(256, 400, 14)); cv.paint(gem, hexc('d8b04a')); cv.light(gem, 0.6, soft=5)
    # the head: round, with cheek fluff and furry edges
    head = cv.mask(lambda c, W_, H_: (c.move_to(256, 128), c.curve_to(345, 128, 392, 190, 392, 255), c.curve_to(400, 300, 370, 340, 256, 350),
                                      c.curve_to(142, 340, 112, 300, 120, 255), c.curve_to(120, 190, 167, 128, 256, 128), c.close_path(), c.fill()))
    ears = cv.mask(lambda c, W_, H_: ([(c.move_to(*a), c.line_to(*b), c.line_to(*d), c.close_path()) for a, b, d in
                                       (((140, 200), (150, 90), (225, 145)), ((372, 200), (362, 90), (287, 145)))], c.fill()))
    silhouette = fuzzy(cv, np.maximum(head, ears), 0.9, 7)
    cv.shadow(silhouette, 12, 16, 18, 0.55)
    fur = streak_noise(H, W, 5, 90, 10, 1)
    # tabby markings: an "M" of stripes on the forehead, stripes on the cheeks
    mark = np.zeros((H, W), np.float32)
    def stripes(c, W_, H_):
        c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for (a, b) in [((226, 140), (236, 190)), ((256, 132), (256, 186)), ((286, 140), (276, 190)), ((150, 250), (195, 258)), ((146, 280), (192, 280)),
                       ((362, 250), (317, 258)), ((366, 280), (320, 280))]:
            c.move_to(*a); c.line_to(*b); c.stroke()
    mark = cv.mask(stripes)
    mark = np.asarray(Image.fromarray((mark * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)), np.float32) / 255
    tabby = cv.material(hexc('e2913a'), hexc('a85a1a'), hexc('ffd49a'), fur * 0.7 + 0.2 - mark * 0.45)
    cv.paint(silhouette, tabby)
    for (a, b, d) in (((150, 190), (156, 112), (210, 150)), ((362, 190), (356, 112), (302, 150))):
        cv.paint(cv.mask(poly([a, b, d])), cv.material(hexc('e8a0a0'), hexc('b86a70'), hexc('f8c8c8'), value_noise(H, W, 8, 6)))
    muzzle = cv.mask(disc(232, 300, 40, 32)) + cv.mask(disc(280, 300, 40, 32)) + cv.mask(disc(256, 325, 30, 22))
    muzzle = fuzzy(cv, np.clip(muzzle, 0, 1), 0.7, 8)
    cv.paint(muzzle, cv.material(hexc('f4ece0'), hexc('c8b8a0'), hexc('ffffff'), fur))
    for ex, flip in ((205, 1), (307, -1)):
        eye = cv.mask(lambda c, W_, H_, ex=ex, flip=flip: (c.save(), c.translate(ex, 238), c.rotate(-0.25 * flip), c.scale(30, 20), c.arc(0, 0, 1, 0, 6.3), c.restore(), c.fill()))
        cv.paint(eye, hexc('2a1a10'))
        iris = cv.mask(lambda c, W_, H_, ex=ex, flip=flip: (c.save(), c.translate(ex, 238), c.rotate(-0.25 * flip), c.scale(26, 17), c.arc(0, 0, 1, 0, 6.3), c.restore(), c.fill()))
        g = np.clip(1 - np.hypot((xx * W - ex) / 26, (yy * H - 238) / 17), 0, 1)[..., None]
        cv.paint(iris, hexc('4a8a3a') * (1 - g) + hexc('c8e88a') * g)
        cv.paint(cv.mask(disc(ex, 238, 5, 16)), hexc('0c0c0c'))
        cv.paint(cv.mask(disc(ex - 9, 230, 5)), hexc('ffffff'))
    nose = cv.mask(poly([(240, 284), (272, 284), (256, 302)])); cv.paint(nose, hexc('e07a86')); cv.light(nose, 0.4, soft=4)
    mouth = cv.mask(lambda c, W_, H_: (c.set_line_width(3), c.move_to(256, 302), c.line_to(256, 314), c.move_to(236, 322), c.curve_to(246, 330, 256, 316, 256, 314),
                                       c.curve_to(256, 316, 266, 330, 276, 322), c.stroke()))
    cv.paint(mouth, hexc('5a3020'))
    cv.light(silhouette, 0.35, soft=26, ao=0.35)
    def whiskers(c, W_, H_):
        c.set_line_width(2.4)
        for s in (-1, 1):
            for j in range(3):
                c.move_to(256 + s * 38, 306 + j * 8); c.curve_to(256 + s * 90, 296 + j * 12, 256 + s * 130, 300 + j * 18, 256 + s * 165, 296 + j * 24); c.stroke()
    cv.paint(cv.mask(whiskers) * 0.85, hexc('fbf6ee'))
    crown = cv.mask(poly([(190, 140), (322, 140), (330, 92), (296, 114), (276, 74), (256, 108), (236, 74), (216, 114), (182, 92)]))
    cv.shadow(crown, 6, 8, 8, 0.4)
    cv.paint(crown, cv.material(hexc('d8a83a'), hexc('8a5a14'), hexc('fff0a0'), value_noise(H, W, 10, 9) * 0.5 + (1 - yy) * 0.5))
    cv.light(crown, 0.55, soft=6)
    for (gx, col) in ((216, '3a6ad8'), (256, 'c83a4a'), (296, '3a6ad8')):
        g_ = cv.mask(disc(gx, 126, 8)); cv.paint(g_, hexc(col)); cv.light(g_, 0.7, soft=3)
    a = cv.finish(seed=3)
    a = pkit.frame(a, 'gold', 3)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
