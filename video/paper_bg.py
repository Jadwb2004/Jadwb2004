"""Paper cut-out sets (same API as bg.py)."""
import math, random
from PIL import Image, ImageDraw
from gfx import W, H, S, Cv, shade, light, lerpc
from paper import stamp, new_layer, fball

HORIZON = 900
STREET_P = 1440


def cedar(c, x, y, s, col=(46, 140, 80)):
    c.rect(x - 6 * s, y - 30 * s, x + 6 * s, y, (120, 76, 46))
    for j, (wd, yy) in enumerate(((70, -30), (56, -58), (42, -84), (26, -106))):
        c.poly([(x - wd * s, y + yy * s), (x + wd * s, y + yy * s), (x + wd * 0.55 * s, y + (yy - 26) * s),
                (x - wd * 0.55 * s, y + (yy - 26) * s)], shade(col, 1.0 - j * 0.04))


def build_interior():
    img = Image.new("RGB", (W * S, H * S), (255, 214, 152))
    cv = Cv(img)
    for yy in range(300, 820, 64):  # wallpaper: little cut diamonds
        for xx in range(0, W + 64, 64):
            ox = 32 if (yy // 64) % 2 else 0
            cv.poly([(xx + ox, yy - 9), (xx + ox + 7, yy), (xx + ox, yy + 9), (xx + ox - 7, yy)], (255, 230, 186))
    cv.rect(0, 800, W, 890, (196, 124, 78))
    y = 890
    i = 0
    while y < H:  # floor boards
        hgt = 40 + (y - 890) * 0.12
        cv.rect(0, y, W, y + hgt, (220, 156, 98) if i % 2 == 0 else (206, 142, 88))
        off = (i * 97) % 160
        for xx in range(-off, W, 220):
            cv.rect(xx, y, xx + 3, y + hgt, (176, 112, 70))
        y += hgt
        i += 1
    # dado trim (paper strip)
    L = new_layer()
    c = Cv(L)
    c.rect(0, 796, W, 812, (226, 160, 106))
    c.rect(0, 880, W, 898, (130, 78, 50))
    stamp(img, L, border=0, shadow=(0, 4), jitter=False)
    # window
    wx0, wx1, wy0, wy1 = 215, 435, 390, 700
    L = new_layer()
    c = Cv(L)
    c.rrect(wx0 - 18, wy0 - 18, wx1 + 18, wy1 + 18, 80, (40, 150, 160))
    c.rrect(wx0, wy0, wx1, wy1, 66, (150, 214, 255))
    c.rect(wx0, 560, wx1, wy1, (190, 232, 255))
    c.ell(385, 470, 34, 34, (255, 222, 90))
    c.poly([(wx0, wy1), (wx0, 610), (290, 560), (360, 600), (wx1, 550), (wx1, wy1)], (120, 196, 130))
    c.poly([(wx0, wy1), (wx0, 650), (330, 620), (wx1, 660), (wx1, wy1)], (90, 170, 100))
    cedar(c, 300, 640, 0.55)
    c.rect((wx0 + wx1) / 2 - 5, wy0, (wx0 + wx1) / 2 + 5, wy1, (255, 255, 255))
    c.rect(wx0, 545, wx1, 553, (255, 255, 255))
    stamp(img, L, jitter=False)
    L = new_layer()
    c = Cv(L)
    c.rrect(wx0 - 34, wy1 + 12, wx1 + 34, wy1 + 34, 8, (204, 132, 82))
    for i, col in enumerate([(255, 90, 100), (255, 190, 60), (255, 120, 170)]):
        px = wx0 + 20 + i * 90
        c.poly([(px - 24, wy1 - 30), (px + 24, wy1 - 30), (px + 18, wy1 + 10), (px - 18, wy1 + 10)], (226, 120, 70))
        fball(c, px, wy1 - 52, 26, 22, (70, 170, 90))
        c.ell(px - 6, wy1 - 66, 12, 12, col)
        c.ell(px - 6, wy1 - 66, 5, 5, (255, 236, 120))
    stamp(img, L, jitter=False)
    # curtains
    for side in (-1, 1):
        L = new_layer()
        c = Cv(L)
        xo = wx0 if side < 0 else wx1
        pts = [(xo - side * 26, wy0 - 14), (xo + side * 56, wy0 - 14), (xo + side * 26, wy1 - 30),
               (xo - side * 26, wy1 - 30)]
        c.poly(pts, (226, 56, 80))
        for j in range(3):
            c.line((xo + side * (j * 22 - 10), wy0), (xo + side * (j * 12 - 14), wy1 - 40), 3, (190, 40, 64))
        c.ell(xo + side * 4, 590, 30, 10, (255, 200, 70))
        stamp(img, L, jitter=False)
    c = None
    L = new_layer()
    c = Cv(L)
    c.rrect(wx0 - 40, wy0 - 30, wx1 + 40, wy0 - 14, 6, (150, 96, 60))
    stamp(img, L, jitter=False)
    # doorways
    for dx0, dx1 in ((-30, 150), (570, 750)):
        L = new_layer()
        c = Cv(L)
        c.rrect(dx0 - 16, 466, dx1 + 16, 900, 90, (130, 80, 50))
        c.rrect(dx0, 480, dx1, 900, 76, (190, 230, 255))
        c.rect(dx0, 760, dx1, 900, (236, 226, 186))
        fball(c, (dx0 + dx1) / 2 + 20, 790, 70, 52, (90, 176, 96))
        fball(c, (dx0 + dx1) / 2 - 30, 770, 42, 38, (120, 196, 110))
        c.rect(dx0, 880, dx1, 900, (226, 200, 150))
        stamp(img, L, jitter=False)
    # shelf + jars
    L = new_layer()
    c = Cv(L)
    c.rrect(440, 570, 565, 586, 4, (156, 100, 62))
    for i, (col, ww) in enumerate([((230, 90, 90), 24), ((70, 160, 220), 30), ((250, 190, 60), 22)]):
        c.rrect(465 + i * 40 - ww * 0.8, 520, 465 + i * 40 + ww * 0.8, 570, 10, col)
        c.rect(465 + i * 40 - ww * 0.5, 512, 465 + i * 40 + ww * 0.5, 522, shade(col, 0.7))
    c.rrect(440, 700, 565, 716, 4, (156, 100, 62))
    c.rrect(452, 650, 492, 700, 14, (100, 190, 120))
    c.rrect(502, 660, 550, 700, 14, (240, 140, 80))
    stamp(img, L, jitter=False)
    # frames
    for fx, inner in ((30, "cedar"), (590, "heart")):
        L = new_layer()
        c = Cv(L)
        c.rrect(fx, 340, fx + 100, 440, 10, (160, 100, 62))
        c.rect(fx + 10, 350, fx + 90, 430, (200, 236, 255) if inner == "cedar" else (255, 226, 205))
        if inner == "cedar":
            cedar(c, fx + 50, 425, 0.45, (40, 130, 70))
        else:
            c.ell(fx + 40, 382, 14, 14, (255, 100, 130))
            c.ell(fx + 60, 382, 14, 14, (255, 100, 130))
            c.poly([(fx + 27, 388), (fx + 73, 388), (fx + 50, 412)], (255, 100, 130))
        stamp(img, L, jitter=False)
    # bunting
    L = new_layer()
    c = Cv(L)
    c.line((0, 312), (W, 312), 3, (150, 96, 60))
    cols = [(255, 90, 100), (255, 200, 60), (80, 190, 230), (120, 210, 120)]
    for i in range(12):
        x0 = i * 62
        c.poly([(x0, 312), (x0 + 50, 312), (x0 + 25, 364)], cols[i % 4])
    stamp(img, L, jitter=False)
    # rug
    L = new_layer()
    c = Cv(L)
    for rx, ry, col in ((345, 100, (60, 140, 160)), (318, 86, (255, 222, 150)), (282, 72, (230, 90, 100)),
                        (238, 58, (255, 222, 150)), (192, 44, (60, 140, 160))):
        c.ell(360, 1160, rx, ry, col)
    for a in range(24):
        ang = a * math.tau / 24
        c.ell(360 + math.cos(ang) * 300, 1160 + math.sin(ang) * 79, 7, 5, (255, 255, 255))
    stamp(img, L, border=2, shadow=(0, 3), shadow_op=0.25, jitter=False)
    return img


# ------------------------------------------------------------------ street
def build_sky():
    from paper import MODE
    from gfx import vgrad
    if MODE["flat"]:
        img = vgrad(W * S, H * S, (92, 190, 255), (214, 242, 255))
        cv = Cv(img)
    else:
        img = Image.new("RGB", (W * S, H * S), (126, 206, 255))
        cv = Cv(img)
        for j, col in enumerate([(150, 216, 255), (176, 226, 255), (204, 238, 255)]):
            cv.rect(0, 430 + j * 110, W, H, col)
    L = new_layer()
    c = Cv(L)
    for r in range(14):
        a = r * math.tau / 14
        c.poly([(600 + math.cos(a - 0.1) * 70, 380 + math.sin(a - 0.1) * 70),
                (600 + math.cos(a) * 112, 380 + math.sin(a) * 112),
                (600 + math.cos(a + 0.1) * 70, 380 + math.sin(a + 0.1) * 70)], (255, 210, 70))
    c.ell(600, 380, 66, 66, (255, 230, 90))
    c.ell(584, 372, 6, 8, (200, 120, 40))
    c.ell(616, 372, 6, 8, (200, 120, 40))
    c.d.arc([(580) * S, (380) * S, (620) * S, (408) * S], 20, 160, fill=(200, 120, 40), width=6)
    stamp(img, L, jitter=False)
    return img


def cloud_layer():
    L = Image.new("RGBA", (300 * S, 160 * S), (0, 0, 0, 0))
    c = Cv(L)
    for dx, dy, r in ((70, 90, 46), (120, 70, 52), (170, 88, 44), (110, 104, 40), (210, 104, 34), (40, 108, 30)):
        c.ell(dx, dy, r, r * 0.86, (255, 255, 255))
    out = Image.new("RGBA", L.size, (0, 0, 0, 0))
    stamp(out, L, border=0, shadow=(3, 5), shadow_op=0.18, jitter=False)
    return out


def build_hills():
    P = STREET_P
    L = Image.new("RGBA", (P * S, 600 * S), (0, 0, 0, 0))
    out = Image.new("RGBA", L.size, (0, 0, 0, 0))
    # far mountains with snow caps
    c = Cv(L)
    pts = [(0, 600)]
    peaks = []
    for x in range(0, P + 1, 120):
        hgt = 300 + 90 * math.sin(x / P * math.tau * 3) + 50 * math.sin(x / P * math.tau * 7 + 1)
        pts.append((x, 600 - hgt))
        peaks.append((x, 600 - hgt))
    pts.append((P, 600))
    c.poly(pts, (150, 186, 214))
    for x, yy in peaks:
        if yy < 330:
            c.poly([(x - 36, yy + 34), (x, yy), (x + 36, yy + 34), (x + 12, yy + 26), (x - 10, yy + 36)],
                   (255, 255, 255))
    stamp(out, L, border=0, shadow=(0, 4), shadow_op=0.2, jitter=False)
    L = Image.new("RGBA", L.size, (0, 0, 0, 0))
    c = Cv(L)
    pts = [(0, 600)]
    for x in range(0, P + 1, 60):
        pts.append((x, 600 - (190 + 50 * math.sin(x / P * math.tau * 4 + 2))))
    pts.append((P, 600))
    c.poly(pts, (110, 190, 120))
    r = random.Random(4)
    for j in range(14):
        x = j * P / 14 + r.uniform(0, 50)
        cedar(c, x, 600 - (190 + 50 * math.sin(x / P * math.tau * 4 + 2)) + 30, r.uniform(0.6, 0.85))
    stamp(out, L, border=2.5, shadow=(0, 5), shadow_op=0.25, jitter=False)
    return out


BUILD_COLS = [(255, 214, 160), (255, 176, 150), (255, 230, 168), (255, 196, 124)]
SHUT_COLS = [(40, 170, 160), (230, 80, 90), (60, 130, 220), (70, 180, 100)]


def build_buildings():
    P = STREET_P
    hh = 640
    out = Image.new("RGBA", (P * S, hh * S), (0, 0, 0, 0))
    base = hh
    bw = P // 4
    for i in range(4):
        L = Image.new("RGBA", out.size, (0, 0, 0, 0))
        c = Cv(L)
        x0, x1 = i * bw + 10, (i + 1) * bw - 10
        top = base - (460 + (i % 2) * 70 + (i == 2) * 40)
        col = BUILD_COLS[i]
        c.rect(x0, top, x1, base, col)
        r = random.Random(i)
        for _ in range(16):  # stone blocks
            sx, sy = r.uniform(x0 + 10, x1 - 60), r.uniform(top + 20, base - 40)
            c.rrect(sx, sy, sx + r.uniform(30, 60), sy + 22, 6, shade(col, 0.94))
        c.poly([(x0 - 16, top + 6), (x1 + 16, top + 6), (x1 - 40, top - 72), (x0 + 40, top - 72)], (210, 78, 60))
        for row in range(3):
            yy = top - 6 - row * 24
            for xx in range(int(x0) + 20 + row * 14, int(x1) - 10 - row * 14, 30):
                c.d.chord([(xx - 15) * S, (yy - 14) * S, (xx + 15) * S, (yy + 14) * S], 0, 180,
                          fill=(232, 104, 80))
        c.rect(x0 - 16, top + 6, x1 + 16, top + 22, (160, 64, 52))
        sc = SHUT_COLS[i]
        for fl in range(2):
            wy = top + 60 + fl * 190
            for j in range(2):
                wx = x0 + 44 + j * (x1 - x0 - 88 - 76)
                ww, wh = 76, 130
                c.rrect(wx - 8, wy - 8, wx + ww + 8, wy + wh + 8, 44, (255, 246, 226))
                c.rrect(wx, wy, wx + ww, wy + wh, 38, (80, 64, 108))
                c.rect(wx, wy + 40, wx + ww, wy + wh, (80, 64, 108))
                c.rect(wx + ww / 2 - 3, wy + 10, wx + ww / 2 + 3, wy + wh, (255, 246, 226))
                for sx_ in (wx - 28, wx + ww + 4):
                    c.rrect(sx_, wy, sx_ + 24, wy + wh, 5, sc)
                    for yy in range(int(wy) + 12, int(wy + wh) - 6, 14):
                        c.rect(sx_ + 4, yy, sx_ + 20, yy + 3, shade(sc, 0.8))
                if fl == 1:
                    c.rrect(wx - 18, wy + wh + 6, wx + ww + 18, wy + wh + 20, 4, (130, 86, 60))
                    for q in range(4):
                        c.ell(wx - 4 + q * 28, wy + wh - 2, 13, 11, (70, 170, 90))
                        c.ell(wx - 6 + q * 28, wy + wh - 8, 6, 6, [(255, 80, 110), (255, 200, 60)][q % 2])
        dx = (x0 + x1) / 2 - 40
        c.rrect(dx - 10, base - 196, dx + 90, base, 50, (255, 246, 226))
        c.rect(dx - 10, base - 120, dx + 90, base, (255, 246, 226))
        c.rrect(dx, base - 186, dx + 80, base, 40, sc)
        c.rect(dx, base - 120, dx + 80, base, sc)
        c.rect(dx + 38, base - 170, dx + 42, base, shade(sc, 0.75))
        c.ell(dx + 62, base - 70, 6, 6, (255, 220, 90))
        fball(c, x0 + 34, base - 22, 30, 26, (70, 170, 90))
        fball(c, x1 - 58, base - 20, 26, 22, (90, 186, 96))
        stamp(out, L, border=2.5, shadow=(5, 6), shadow_op=0.3, jitter=False)
        if i in (0, 2):  # laundry line between buildings
            L = Image.new("RGBA", out.size, (0, 0, 0, 0))
            c = Cv(L)
            ly = top + 70
            c.line((x1 - 30, ly), (x1 + bw * 0.4, ly + 30), 3, (90, 70, 60))
            for q, colq in enumerate([(255, 90, 110), (90, 170, 240), (255, 220, 80)]):
                qx = x1 - 10 + q * 40
                qy = ly + 6 + q * 6
                c.rect(qx, qy, qx + 30, qy + 40, colq)
            stamp(out, L, border=2, shadow=(3, 4), shadow_op=0.25, jitter=False)
    return out, hh


def build_road():
    P = 240
    img = Image.new("RGB", (P * S, 420 * S), (206, 180, 140))
    c = Cv(img)
    for row in range(7):
        y = 60 + row * 58
        off = (row % 2) * 60
        for k in range(-1, 5):
            x = k * 120 + off
            col = (226, 204, 166) if (row + k) % 2 else (216, 190, 150)
            c.rrect(x + 6, y + 6, x + 114, y + 52, 18, shade(col, 0.88))
            c.rrect(x + 5, y + 4, x + 110, y + 48, 18, col)
    return img, P


def build_sidewalk():
    img = Image.new("RGB", (W * S, 80 * S), (240, 224, 194))
    c = Cv(img)
    for x in range(0, W, 90):
        c.rect(x, 0, x + 3, 62, (220, 200, 166))
    c.rect(0, 0, W, 12, (252, 242, 220))
    c.rect(0, 62, W, 80, (160, 126, 98))
    return img


class Street:
    def __init__(self):
        self.sky = build_sky()
        self.cloud = cloud_layer()
        self.hills = build_hills()
        self.bld, self.bh = build_buildings()
        self.road, self.rp = build_road()
        self.walk = build_sidewalk()
        self.clouds = [(100, 430, 1.0), (460, 520, 0.8), (760, 380, 1.1), (1050, 470, 0.9)]

    def render(self, scroll, T=0.0):
        img = self.sky.copy()
        for cx, cy, s in self.clouds:
            x = ((cx + T * 12 + scroll * 0.05) % 1150) - 220
            cl = self.cloud if s == 1.0 else self.cloud.resize((int(self.cloud.width * s), int(self.cloud.height * s)))
            img.paste(cl, (int(x * S), int((cy - 80) * S)), cl)
        P = STREET_P
        o = int((scroll * 0.08) % P)
        for sx in (o - P, o):
            img.paste(self.hills, (sx * S, (HORIZON - 600 + 40) * S), self.hills)
        o = int((scroll * 0.75) % P)
        for sx in (o - P, o):
            img.paste(self.bld, (sx * S, (HORIZON + 6 - self.bh) * S), self.bld)
        img.paste(self.walk, (0, (HORIZON - 4) * S))
        o = int(scroll % self.rp)
        for sx in range(o - self.rp, W + self.rp, self.rp):
            img.paste(self.road, (sx * S, (HORIZON + 76) * S))
        return img
