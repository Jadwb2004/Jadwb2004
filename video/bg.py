import math, random
import numpy as np
from PIL import Image
from gfx import *


def build_interior():
    cv = Cv(vgrad(W * S, H * S, (255, 232, 178), (255, 205, 150)))
    # wallpaper stripes + dots
    for i in range(0, W, 72):
        cv.rect(i, 0, i + 34, 890, (255, 238, 196))
    for yy in range(330, 880, 70):
        for xx in range(18, W, 72):
            cv.ell(xx + 17, yy, 7, 7, (255, 190, 130))
    # wood trim / dado
    cv.rect(0, 800, W, 890, (186, 118, 76))
    cv.rect(0, 800, W, 812, (214, 148, 98))
    # floor planks
    y = 890
    i = 0
    while y < H:
        hgt = 38 + (y - 890) * 0.12
        cv.rect(0, y, W, y + hgt, (214, 150, 94) if i % 2 == 0 else (200, 136, 84))
        cv.rect(0, y + hgt - 3, W, y + hgt, (150, 94, 58))
        off = (i * 97) % 160
        for xx in range(-off, W, 220):
            cv.rect(xx, y, xx + 3, y + hgt, (150, 94, 58))
        y += hgt
        i += 1
    cv.rect(0, 884, W, 902, (120, 72, 46))
    # window with arch
    wx0, wx1, wy0, wy1 = 215, 435, 390, 700
    cv.rrect(wx0 - 18, wy0 - 18, wx1 + 18, wy1 + 18, 70, (40, 150, 160))
    glass = vgrad(int((wx1 - wx0) * S), int((wy1 - wy0) * S), (120, 205, 255), (210, 240, 255))
    cv.img.paste(glass, (wx0 * S, wy0 * S))
    cv.rrect(wx0, wy0, wx1, wy0 + 120, 60, (120, 205, 255))
    cv.ell(380, 480, 36, 36, (255, 238, 110))
    cv.soft(380, 480, 80, (255, 245, 170), 0.5)
    cv.poly([(wx0, wy1), (wx0, 620), (300, 570), (360, 610), (wx1, 560), (wx1, wy1)], (110, 190, 130))
    cv.line((325, 574), (325, 540), 6, (110, 70, 40))
    cv.ball(325, 520, 28, 24, (40, 140, 70))
    cv.rect((wx0 + wx1) / 2 - 4, wy0, (wx0 + wx1) / 2 + 4, wy1, (255, 255, 255))
    cv.rect(wx0, 540, wx1, 548, (255, 255, 255))
    cv.rrect(wx0 - 30, wy1 + 10, wx1 + 30, wy1 + 34, 8, (200, 130, 80))
    for i, c in enumerate([(255, 90, 100), (255, 190, 60), (255, 120, 170)]):
        px = wx0 + 20 + i * 90
        cv.ball(px, wy1 - 6, 24, 24, (230, 130, 70))
        cv.ball(px, wy1 - 46, 26, 22, (60, 170, 80))
        cv.ball(px - 6, wy1 - 62, 12, 12, c)
    # curtains
    cv.poly([(wx0 - 22, wy0 - 10), (wx0 + 54, wy0 - 10), (wx0 + 30, wy1 - 20), (wx0 - 22, wy1 - 20)], (230, 60, 80))
    cv.poly([(wx1 + 22, wy0 - 10), (wx1 - 54, wy0 - 10), (wx1 - 30, wy1 - 20), (wx1 + 22, wy1 - 20)], (230, 60, 80))
    # doorways
    for dx0, dx1 in ((-30, 150), (570, 750)):
        cv.rrect(dx0 - 14, 470, dx1 + 14, 900, 80, (110, 66, 40))
        door = vgrad(int((dx1 - dx0) * S), int(430 * S), (150, 215, 255), (255, 245, 200))
        cv.img.paste(door, (dx0 * S, 480 * S))
        cv.rrect(dx0, 480, dx1, 640, 70, (150, 215, 255))
        cv.ball((dx0 + dx1) / 2 + 10, 840, 70, 50, (80, 170, 90))
        cv.ball((dx0 + dx1) / 2 - 30, 810, 40, 36, (110, 190, 100))
        cv.rect(dx0, 880, dx1, 902, (225, 200, 150))
    # shelf with pots
    cv.rrect(440, 570, 565, 588, 6, (150, 96, 60))
    for i, (c, ww) in enumerate([((230, 90, 90), 24), ((70, 160, 220), 30), ((250, 190, 60), 22)]):
        cv.ball(465 + i * 40, 548, ww, 28, c)
    cv.rrect(440, 700, 565, 718, 6, (150, 96, 60))
    cv.ball(470, 678, 26, 28, (100, 190, 120))
    cv.ball(520, 680, 30, 26, (240, 140, 80))
    # picture frames
    cv.rrect(30, 340, 130, 440, 10, (150, 96, 60))
    cv.rect(40, 350, 120, 430, (190, 235, 255))
    cv.poly([(80, 365), (60, 420), (100, 420)], (40, 140, 70))
    cv.rrect(590, 340, 690, 440, 10, (150, 96, 60))
    cv.rect(600, 350, 680, 430, (255, 225, 200))
    cv.ball(640, 390, 22, 22, (255, 120, 150))
    # hanging bunting (only visible below caption)
    for i in range(12):
        x0 = i * 62
        cv.poly([(x0, 310), (x0 + 50, 310), (x0 + 25, 360)], [(255, 90, 100), (255, 200, 60), (80, 190, 230), (120, 210, 120)][i % 4])
    cv.line((0, 310), (W, 310), 4, (150, 96, 60))
    # rug
    cv.ell(360, 1160, 345, 100, (60, 140, 160))
    cv.ell(360, 1160, 320, 86, (255, 222, 150))
    cv.ell(360, 1160, 285, 72, (230, 90, 100))
    cv.ell(360, 1160, 240, 58, (255, 222, 150))
    cv.ell(360, 1160, 195, 44, (60, 140, 160))
    # vignette light
    return cv.img


# ------------------------------------------------------------- street
STREET_P = 1440  # logical period of the building strip
HORIZON = 900


def build_sky():
    cv = Cv(vgrad(W * S, H * S, (86, 190, 255), (200, 240, 255)))
    cv.soft(600, 380, 200, (255, 250, 200), 0.8)
    cv.ell(600, 380, 62, 62, (255, 236, 90))
    for r in range(16):
        a = r * math.tau / 16
        cv.line((600 + math.cos(a) * 80, 380 + math.sin(a) * 80), (600 + math.cos(a) * 104, 380 + math.sin(a) * 104), 8,
                (255, 220, 70))
    return cv.img


def build_hills():
    P = STREET_P
    cv = Cv(Image.new("RGB", (P * S, 600 * S), (0, 0, 0)))
    mask = Image.new("L", cv.img.size, 0)
    from PIL import ImageDraw as ID
    md = ID.Draw(mask)
    pts = []
    rnd = random.Random(7)
    for x in range(0, P + 1, 60):
        hgt = 230 + 90 * math.sin(x / P * math.tau * 2) + 40 * math.sin(x / P * math.tau * 5 + 1)
        pts.append((x * S, (600 - hgt) * S))
    md.polygon([(0, 600 * S)] + pts + [(P * S, 600 * S)], fill=255)
    cols = vgrad(P * S, 600 * S, (150, 200, 190), (120, 190, 150))
    cv.img.paste(cols, (0, 0), mask)
    # snow caps
    for x in range(0, P, 60):
        pass
    return cv.img, mask


BUILD_COLS = [(255, 215, 160), (255, 175, 150), (255, 232, 170), (255, 195, 120)]
SHUT_COLS = [(40, 170, 160), (230, 80, 90), (60, 130, 220), (70, 180, 100)]


def build_buildings():
    P = STREET_P
    hh = 640
    img = Image.new("RGBA", (P * S, hh * S), (0, 0, 0, 0))
    cv = Cv(img)
    # use RGB drawing by wrapping: draw on RGB then build alpha from a mask drawn separately
    rgb = Image.new("RGB", img.size, (255, 0, 255))
    cv = Cv(rgb)
    base = hh  # ground line in this strip
    bw = P // 4
    for i in range(4):
        x0 = i * bw + 6
        x1 = (i + 1) * bw - 6
        top = base - (460 + (i % 2) * 70 + (i == 2) * 40)
        col = BUILD_COLS[i]
        cv.rect(x0, top, x1, base, col)
        cv.rect(x1 - 26, top, x1, base, shade(col, 0.9))
        # stone lines
        for yy in range(int(top) + 40, base, 56):
            cv.rect(x0, yy, x1, yy + 3, shade(col, 0.93))
        # roof (red tile)
        cv.poly([(x0 - 14, top + 6), (x1 + 14, top + 6), (x1 - 40, top - 70), (x0 + 40, top - 70)], (206, 74, 58))
        for xx in range(int(x0), int(x1), 34):
            cv.line((xx, top + 2), (xx + 12, top - 66), 4, (226, 100, 78))
        cv.rect(x0 - 14, top + 6, x1 + 14, top + 22, (150, 60, 50))
        sc = SHUT_COLS[i]
        wn = 2
        for fl in range(2):
            wy = top + 60 + fl * 190
            for j in range(wn):
                wx = x0 + 44 + j * ((x1 - x0 - 88 - 76) / (wn - 1))
                ww, wh = 76, 130
                cv.rrect(wx - 8, wy - 8, wx + ww + 8, wy + wh + 8, 36, shade(col, 0.72))
                cv.rrect(wx, wy, wx + ww, wy + wh, 34, (90, 70, 110) if fl else (70, 60, 100))
                cv.rect(wx, wy + 40, wx + ww, wy + wh, (90, 70, 110) if fl else (70, 60, 100))
                cv.rrect(wx - 26, wy, wx - 2, wy + wh, 6, sc)
                cv.rrect(wx + ww + 2, wy, wx + ww + 26, wy + wh, 6, sc)
                if fl == 1:
                    cv.rrect(wx - 16, wy + wh + 8, wx + ww + 16, wy + wh + 22, 4, (120, 80, 60))
                    cv.ball(wx + 16, wy + wh + 2, 15, 12, (230, 60, 90))
                    cv.ball(wx + 52, wy + wh + 2, 15, 12, (255, 190, 50))
        # door
        dx = (x0 + x1) / 2 - 40
        cv.rrect(dx - 10, base - 190, dx + 90, base, 50, shade(col, 0.7))
        cv.rect(dx - 10, base - 120, dx + 90, base, shade(col, 0.7))
        cv.rrect(dx, base - 180, dx + 80, base, 40, sc)
        cv.rect(dx, base - 120, dx + 80, base, sc)
        cv.ell(dx + 62, base - 70, 6, 6, (255, 220, 90))
        if i == 1:  # laundry line
            cv.line((x0 + 20, top + 20), (x1 + bw * 0.5, top + 90), 3, (80, 60, 50))
        # plants at base
        cv.ball(x0 + 30, base - 20, 30, 26, (60, 170, 80))
        cv.ball(x1 - 60, base - 18, 26, 22, (80, 190, 90))
    # alpha: everything that's not magenta
    arr = np.array(rgb)
    alpha = ~((arr[..., 0] == 255) & (arr[..., 1] == 0) & (arr[..., 2] == 255))
    # smooth edges slightly: any near-magenta antialias pixels -> treat as opaque only if mostly not magenta
    near = (arr[..., 0] > 200) & (arr[..., 1] < 80) & (arr[..., 2] > 200)
    alpha = ~near
    out = np.dstack([arr, (alpha * 255).astype(np.uint8)])
    return Image.fromarray(out, "RGBA"), hh


def build_road():
    P = 240  # period for cobbles
    cv = Cv(Image.new("RGB", (P * S, 420 * S), (0, 0, 0)))
    cv.img.paste(vgrad(P * S, 420 * S, (214, 190, 150), (186, 150, 110)), (0, 0))
    r = random.Random(11)
    for row in range(7):
        y = 60 + row * 58
        off = (row % 2) * 60
        for k in range(-1, 5):
            x = k * 120 + off
            cv.rrect(x + 4, y + 4, x + 112, y + 50, 16, (226, 204, 168) if (row + k) % 2 else (210, 184, 144),
                     (160, 125, 90), 2)
    # sidewalk (separate)
    return cv.img, P


def build_sidewalk():
    cv = Cv(Image.new("RGB", (W * S, 80 * S), (236, 220, 190)))
    cv.rect(0, 0, W, 14, (250, 238, 214))
    cv.rect(0, 62, W, 80, (150, 120, 95))
    return cv.img


class Street:
    def __init__(self):
        self.sky = build_sky()
        self.hills, self.hmask = build_hills()
        self.bld, self.bh = build_buildings()
        self.road, self.rp = build_road()
        self.walk = build_sidewalk()
        self.clouds = [(100, 420, 1.0), (460, 520, 0.8), (700, 380, 1.1), (1000, 470, 0.9)]

    def render(self, scroll, T=0.0):
        img = self.sky.copy()
        cv = Cv(img)
        for cx, cy, s in self.clouds:
            x = ((cx + T * 12 + scroll * 0.05) % 1000) - 150
            for dx, dy, r in ((0, 0, 50), (45, -14, 42), (88, 2, 46), (40, 14, 40), (-30, 12, 36)):
                cv.ball(x + dx * s, cy + dy * s, r * s, r * s * 0.8, (255, 255, 255), 0.88, 0.16)
        P = STREET_P
        # hills
        o = int((scroll * 0.08) % P)
        for sx in (o - P, o):
            img.paste(self.hills, (sx * S, (HORIZON - 600 + 40) * S), self.hmask)
        # buildings
        o = int((scroll * 0.75) % P)
        for sx in (o - P, o):
            img.paste(self.bld, (sx * S, (HORIZON + 6 - self.bh) * S), self.bld)
        img.paste(self.walk, (0, (HORIZON - 4) * S))
        # road
        o = int((scroll) % self.rp)
        for sx in range(o - self.rp, W + self.rp, self.rp):
            img.paste(self.road, (sx * S, (HORIZON + 76) * S))
        return img
