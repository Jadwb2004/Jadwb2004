"""Tiny pseudo-3D cartoon toolkit: shaded 'clay' balls, capsule limbs, characters."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, S = 720, 1280, 2
FD = "/tmp/claude-0/-home-user-Jadwb2004/48562f5d-75ac-55fe-bbc8-821f3a013e0d/scratchpad/fonts/"


def font_fredoka(size, wght=700):
    f = ImageFont.truetype(FD + "Fredoka%5Bwdth%2Cwght%5D.ttf", size)
    f.set_variation_by_axes([wght, 100])
    return f


def font_cairo(size, wght=900):
    f = ImageFont.truetype(FD + "Cairo%5Bslnt%2Cwght%5D.ttf", size, layout_engine=ImageFont.Layout.RAQM)
    f.set_variation_by_axes([wght, 0])
    return f


def clamp(v, a=0.0, b=1.0):
    return a if v < a else b if v > b else v


def lerp(a, b, t):
    return a + (b - a) * t


def lerpc(c1, c2, t):
    return tuple(int(lerp(c1[i], c2[i], t)) for i in range(3))


def shade(c, f):
    return tuple(int(clamp(v * f, 0, 255)) for v in c)


def light(c, t):
    return lerpc(c, (255, 255, 255), t)


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_out_back(t):
    t = clamp(t)
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


# ---------------------------------------------------------------- sprites
_ball_cache = {}
_soft_cache = {}


def ball_sprite(rx, ry, col, amb, kk):
    key = (rx, ry, col, amb, kk)
    s = _ball_cache.get(key)
    if s is not None:
        return s
    if len(_ball_cache) > 6000:
        _ball_cache.clear()
    w = rx * 2 + 4
    h = ry * 2 + 4
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (x - (w - 1) / 2) / rx
    v = (y - (h - 1) / 2) / ry
    r2 = u * u + v * v
    r = np.sqrt(r2)
    alpha = np.clip((1 - r) * min(rx, ry) + 0.5, 0, 1)
    nz = np.sqrt(np.clip(1 - r2, 0, 1))
    L = np.array([-0.5, -0.62, 0.6], np.float32)
    L /= np.linalg.norm(L)
    d = np.clip(u * L[0] + v * L[1] + nz * L[2], 0, 1)
    base = np.array(col, np.float32) / 255
    sh = amb + kk * d
    c = base[None, None, :] * sh[..., None]
    bounce = np.clip(u * 0.45 + v * 0.65, 0, 1) * (1 - nz) * 0.32
    c += base[None, None, :] * bounce[..., None]
    spec = (np.clip((d - 0.80) / 0.2, 0, 1) ** 2 * 0.40 * (kk > 0.3))
    c += spec[..., None]
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = np.clip(c * 255, 0, 255).astype(np.uint8)
    out[..., 3] = (alpha * 255).astype(np.uint8)
    im = Image.fromarray(out, "RGBA")
    _ball_cache[key] = im
    return im


def soft_sprite(r, col):
    key = (r, col)
    s = _soft_cache.get(key)
    if s is not None:
        return s
    w = r * 2 + 2
    y, x = np.mgrid[0:w, 0:w].astype(np.float32)
    d = np.sqrt((x - (w - 1) / 2) ** 2 + (y - (w - 1) / 2) ** 2) / r
    a = np.clip(1 - d, 0, 1) ** 0.8
    out = np.zeros((w, w, 4), np.uint8)
    out[..., 0], out[..., 1], out[..., 2] = col
    out[..., 3] = (a * 255).astype(np.uint8)
    im = Image.fromarray(out, "RGBA")
    _soft_cache[key] = im
    return im


class Cv:
    def __init__(self, img=None):
        self.img = img if img is not None else Image.new("RGB", (W * S, H * S), (255, 255, 255))
        self.d = ImageDraw.Draw(self.img)

    # -- primitives (logical coordinates) --
    def ball(self, cx, cy, rx, ry, col, amb=0.58, kk=0.5):
        rxp = max(2, int(round(rx * S / 2) * 2))
        ryp = max(2, int(round(ry * S / 2) * 2))
        spr = ball_sprite(rxp, ryp, tuple(int(c) for c in col), amb, kk)
        self.img.paste(spr, (int(round(cx * S - spr.width / 2)), int(round(cy * S - spr.height / 2))), spr)

    def soft(self, cx, cy, r, col, op=1.0):
        rp = max(2, int(r * S))
        spr = soft_sprite(rp, tuple(int(c) for c in col))
        if op < 0.999:
            a = spr.getchannel("A").point(lambda v: int(v * op))
        else:
            a = spr.getchannel("A")
        self.img.paste(spr.convert("RGB"), (int(round(cx * S - spr.width / 2)), int(round(cy * S - spr.height / 2))), a)

    def line(self, p1, p2, w, col):
        self.d.line([(p1[0] * S, p1[1] * S), (p2[0] * S, p2[1] * S)], fill=col, width=max(1, int(w * S)))
        r = w * S / 2
        for p in (p1, p2):
            self.d.ellipse([p[0] * S - r, p[1] * S - r, p[0] * S + r, p[1] * S + r], fill=col)

    def limb(self, p1, p2, w, col):
        self.line(p1, p2, w, shade(col, 0.70))
        o = -0.13 * w
        self.line((p1[0] + o, p1[1] + o), (p2[0] + o, p2[1] + o), w * 0.74, col)
        o = -0.24 * w
        self.line((p1[0] + o, p1[1] + o * 1.1), (p2[0] + o, p2[1] + o * 1.1), w * 0.26, light(col, 0.38))

    def poly(self, pts, col):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=col)

    def ell(self, cx, cy, rx, ry, col, outline=None, width=0):
        self.d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=col,
                       outline=outline, width=int(width * S))

    def rrect(self, x0, y0, x1, y1, r, col, outline=None, width=0):
        self.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=col,
                                 outline=outline, width=int(width * S))

    def rect(self, x0, y0, x1, y1, col):
        self.d.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], fill=col)

    def text(self, x, y, s, font, col, anchor="mm", stroke=0, stroke_col=(0, 0, 0), **kw):
        self.d.text((x * S, y * S), s, font=font, fill=col, anchor=anchor, stroke_width=int(stroke * S),
                    stroke_fill=stroke_col, **kw)


def vgrad(w, h, top, bot):
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    a = np.array(top, np.float32)[None, None, :]
    b = np.array(bot, np.float32)[None, None, :]
    arr = np.repeat(a + (b - a) * t, w, axis=1)
    return Image.fromarray(arr.astype(np.uint8), "RGB")


# ---------------------------------------------------------------- characters
DEF = dict(eye=1.0, pupil=1.0, look=(0, 0), brow=0.0, browy=0.0, m=0.0, mw=44, curve=0.6, blush=0.25,
           teeth=False, blink=0.0, sweat=0, tongue=True, redden=0.0)


def E(**k):
    d = dict(DEF)
    d.update(k)
    return d


HUS = dict(kind="hus", skin=(255, 200, 150), body=(58, 175, 98), shirt=(255, 246, 225), pants=(150, 92, 62),
           shoe=(78, 48, 36), torso=(94, 92), head=(68, 62), leg=64, legw=46, sep=38, arm=84, armw=32,
           sleeve=(255, 246, 225), hair=(70, 44, 30), hat="tarboush", hatcol=(226, 40, 60), shoe_s=1.15,
           shw=125, mustache=True)
WIFE = dict(kind="wife", skin=(255, 210, 172), body=(255, 112, 150), shirt=(255, 244, 236), pants=(255, 210, 172),
            shoe=(210, 50, 100), torso=(66, 82), head=(62, 57), leg=64, legw=24, sep=28, arm=76, armw=26,
            sleeve=(255, 112, 150), hair=(78, 42, 36), hat="bun", shoe_s=0.95, shw=105, skirt=True)
STR = dict(kind="str", skin=(252, 206, 166), body=(70, 120, 224), shirt=(255, 255, 255), pants=(54, 96, 200),
           shoe=(36, 36, 62), torso=(48, 88), head=(46, 60), leg=122, legw=26, sep=20, arm=104, armw=22,
           sleeve=(70, 120, 224), hair=(60, 40, 30), hat="bowler", hatcol=(60, 60, 84), shoe_s=1.05, shw=85,
           bignose=True)
OLD = dict(HUS, kind="old", skin=(240, 188, 148), body=(150, 110, 210), shirt=(235, 235, 235),
           sleeve=(235, 235, 235), pants=(90, 90, 110), hair=(205, 205, 205), hat="beret", hatcol=(120, 80, 60),
           torso=(88, 88), head=(64, 60), leg=60)
BAKER = dict(HUS, kind="baker", skin=(250, 196, 150), body=(255, 252, 245), shirt=(255, 252, 245),
             sleeve=(255, 252, 245), pants=(70, 110, 190), hair=(50, 35, 30), hat="chef", hatcol=(255, 255, 255),
             torso=(96, 88), head=(66, 60), leg=58, shoe=(60, 60, 70), mustache=False, neck=(255, 90, 70))
AUNT = dict(WIFE, kind="aunt", skin=(246, 196, 156), body=(40, 190, 190), sleeve=(40, 190, 190),
            shirt=(255, 230, 120), hair=(255, 160, 40), hat="scarf", pants=(246, 196, 156), shoe=(120, 70, 40),
            torso=(72, 84), head=(62, 58), shoe_s=0.95)


def shadow(cv, x, y, w):
    cv.soft(x, y + 4, w * 0.5, (40, 20, 40), 0.45)
    # flatten: the soft sprite is round, squash by overlaying 2 offset copies
    cv.soft(x - w * 0.25, y + 4, w * 0.3, (40, 20, 40), 0.25)
    cv.soft(x + w * 0.25, y + 4, w * 0.3, (40, 20, 40), 0.25)


def drop(cv, x, y, s, col=(120, 200, 255)):
    cv.ell(x, y + s * 0.3, s * 0.55, s * 0.62, col)
    cv.poly([(x, y - s * 1.25), (x - s * 0.5, y), (x + s * 0.5, y)], col)
    cv.ell(x - s * 0.18, y + s * 0.15, s * 0.14, s * 0.2, (230, 248, 255))


def person(cv, sp, x, y, sc=1.0, f=1.0, gait=None, arms=(0, 0), ex=None, bob=0.0, sq=1.0, lean=0.0,
           hat=(0, 0), T=0.0, finger=None, shadow_on=True, fist=(False, False), who=None, idle=True):
    ex = E(**(ex or {}))
    k = sc
    # ---- lip-sync from the voice track
    talk_bob = 0.0
    env, shp, active = lip_at(who, T)
    if active:
        ex["m"] = (0.04 + 0.86 * env) if shp > -0.5 else 0.05 + 0.15 * env
        ex["round"] = max(0.0, shp)
        ex["tongue"] = True
        talk_bob = env * 3.5 * sc
    # ---- idle life: breathing + gentle sway when standing still
    if idle and gait is None:
        ph_ = T * 2.4 + len(sp["kind"]) * 1.7
        sq = sq * (1 + 0.018 * math.sin(ph_))
        arms = (arms[0] - 3 * math.sin(ph_ + 0.5), arms[1] + 3 * math.sin(ph_ + 0.5))
    tr_x, tr_y = sp["torso"]
    hr_x, hr_y = sp["head"]
    leg, lw = sp["leg"], sp["legw"]
    ff = 0 if abs(f) < 0.25 else (1 if f > 0 else -1)
    skin = lerpc(sp["skin"], (255, 95, 75), ex["redden"])
    if shadow_on:
        shadow(cv, x, y, sp["shw"] * k)
    hip_y = y - leg * k
    sep = sp["sep"] * k
    if gait:
        ph, stride, lift = gait
        fa = (x + math.sin(ph) * stride * k, y - max(0, math.cos(ph)) * lift * k)
        fb = (x + math.sin(ph + math.pi) * stride * k, y - max(0, math.cos(ph + math.pi)) * lift * k)
    else:
        fa = (x - sep * 1.25, y)
        fb = (x + sep * 1.25, y)
    for hp, fp in (((x - sep, hip_y), fa), ((x + sep, hip_y), fb)):
        cv.limb(hp, (fp[0], fp[1] - 12 * k), lw * k, sp["pants"])
        cv.ball(fp[0] + ff * 12 * k, fp[1] - 10 * k, 31 * k * sp["shoe_s"], 18 * k, sp["shoe"])
    tcx = x + lean * k * 0.5
    tcy = hip_y - tr_y * k * sq * 0.55 - bob * k
    top = tcy - tr_y * k * sq
    if sp.get("skirt"):
        cv.ball(x, hip_y - 6 * k, tr_x * 1.32 * k, 54 * k, shade(sp["body"], 0.92))
        cv.ball(x, hip_y + 4 * k, tr_x * 1.12 * k, 30 * k, light(sp["body"], 0.25), 0.7, 0.3)
    cv.ball(tcx, tcy, tr_x * k, tr_y * k * sq, sp["body"])
    kind = sp["kind"]
    if kind == "hus":
        cv.ball(tcx, tcy + 22 * k, tr_x * 0.62 * k, tr_y * 0.62 * k * sq, sp["shirt"])
        for i in range(3):
            cv.ell(tcx, tcy - 6 * k + i * 26 * k, 5 * k, 5 * k, (150, 100, 40))
    elif kind == "wife" or kind == "aunt":
        cv.ball(tcx, tcy + 28 * k, tr_x * 0.6 * k, tr_y * 0.55 * k * sq, sp["shirt"])
        cv.ell(tcx - 10 * k, tcy - 20 * k, 6 * k, 6 * k, (255, 230, 120))
        cv.ell(tcx + 14 * k, tcy + 6 * k, 6 * k, 6 * k, (255, 230, 120))
    elif kind == "str":
        cv.poly([(tcx - 18 * k, top + 10 * k), (tcx + 18 * k, top + 10 * k), (tcx, top + 56 * k)], sp["shirt"])
        cv.poly([(tcx - 8 * k, top + 34 * k), (tcx + 8 * k, top + 34 * k), (tcx + 11 * k, tcy + 20 * k),
                 (tcx, tcy + 34 * k), (tcx - 11 * k, tcy + 20 * k)], (230, 50, 70))
    elif kind == "old":
        cv.ball(tcx, tcy + 22 * k, tr_x * 0.6 * k, tr_y * 0.6 * k * sq, sp["shirt"])
    elif kind == "baker":
        cv.poly([(tcx - 26 * k, top + 6 * k), (tcx + 26 * k, top + 6 * k), (tcx, top + 36 * k)], sp["neck"])
        cv.ball(tcx, tcy + 30 * k, tr_x * 0.7 * k, tr_y * 0.5 * k * sq, (240, 232, 215))
    # arms
    sh_y = top + 36 * k
    hands = []
    for side, th in zip((-1, 1), arms):
        sx = tcx + side * tr_x * 0.84 * k
        L = sp["arm"] * k
        hx_ = sx + L * math.sin(math.radians(th))
        hy_ = sh_y + L * math.cos(math.radians(th))
        cv.limb((sx, sh_y), (hx_, hy_), sp["armw"] * k, sp["sleeve"])
        hands.append((hx_, hy_))
    for i, (hx_, hy_) in enumerate(hands):
        if finger is not None and i == finger:
            cv.limb((hx_, hy_), (hx_ + 2 * k, hy_ - 52 * k), 15 * k, skin)
            cv.ball(hx_, hy_, 22 * k, 20 * k, skin)
        else:
            cv.ball(hx_, hy_, (20 if not fist[i] else 23) * k, 19 * k, skin)
    # head
    hx = x + lean * k
    hy = top - hr_y * k * 0.38 - talk_bob
    cv.soft(hx, top + 6 * k, hr_x * 0.85 * k, shade(sp["body"], 0.45), 0.4)
    # back-of-head hair / scarf
    hair = sp["hair"]
    if sp["hat"] in ("bun", "scarf"):
        bc = hair if sp["hat"] == "bun" else (255, 150, 40)
        cv.ball(hx, hy - 2 * k, hr_x * 1.14 * k, hr_y * 1.08 * k, bc)
        if sp["hat"] == "bun":
            cv.ball(hx, hy - hr_y * 1.02 * k, 30 * k, 27 * k, bc)
    for sgn in (-1, 1):
        cv.ball(hx + sgn * hr_x * 0.96 * k, hy + 6 * k, 14 * k, 18 * k, shade(skin, 0.95))
    cv.ball(hx, hy, hr_x * k, hr_y * k, skin)
    # cheeks
    if ex["blush"] > 0.02:
        for sgn in (-1, 1):
            cv.soft(hx + sgn * hr_x * 0.62 * k + ff * 10 * k, hy + hr_y * 0.32 * k, 17 * k, (255, 110, 120),
                    ex["blush"] * 0.8)
    # hair front (fringe)
    if sp["hat"] in ("bun", "scarf"):
        fc = hair if sp["hat"] == "bun" else (255, 160, 40)
        cv.ball(hx + ff * 4 * k, hy - hr_y * 0.72 * k, hr_x * 0.98 * k, hr_y * 0.36 * k, fc)
    # jaw / chin: drops open with the mouth so speech reads clearly
    jx = hx + f * hr_x * 0.3 * k
    jm = ex["m"]
    cv.ball(jx, hy + hr_y * 0.78 * k + jm * 10 * k, hr_x * 0.56 * k, hr_y * (0.36 + 0.12 * jm) * k, skin)
    # eyes (with irises, eyelids, auto-blink)
    blink = ex["blink"]
    seed = sum(ord(c) for c in kind) * 0.37
    bp = (T + seed) % 3.9
    if bp < 0.14 and ex["eye"] < 1.3:
        blink = max(blink, math.sin(bp / 0.14 * math.pi))
    ecx = hx + ff * hr_x * 0.30 * k + (f - ff) * hr_x * 0.3 * k
    edx = hr_x * 0.39 * k * (1 - 0.15 * abs(f))
    ecy = hy + hr_y * 0.02 * k - talk_bob
    erx = 19 * k * ex["eye"]
    ery = 23.5 * k * ex["eye"]
    lid = ex.get("lid", 0.16 if ex["eye"] <= 1.1 else 0.0)
    tilt = 0.0
    if ex["brow"] > 8:
        lid, tilt = max(lid, 0.22), 0.32
    elif ex["brow"] < -8:
        lid, tilt = 0.0, -0.12
    lid = lid + (1 - lid) * blink
    for sgn in (-1, 1):
        exx = ecx + sgn * edx
        cv.ball(exx, ecy + 1.5 * k, erx + 3.5 * k, ery + 3.5 * k, shade(skin, 0.82), 0.7, 0.3)
        draw_eye(cv, exx, ecy, erx, ery, ex["look"], 9.0 * k * ex["pupil"], sp.get("iris", (110, 70, 40)),
                 lid, tilt, sgn, skin, k)
        # brows (curved)
        by = ecy - ery - 13 * k + ex["browy"] * k
        inner = (exx - sgn * erx * 0.95, by + ex["brow"] * 0.55 * k)
        outer = (exx + sgn * erx * 1.05, by - ex["brow"] * 0.55 * k + 3 * k)
        mid = ((inner[0] + outer[0]) / 2, (inner[1] + outer[1]) / 2 - 6 * k * (1 if ex["brow"] < 10 else 0.2))
        bc = sp.get("brow", hair)
        cv.limb(inner, mid, 10 * k, bc)
        cv.limb(mid, outer, 9 * k, bc)
    # nose
    nrx = 19 if sp.get("bignose") else 14
    nry = 16 if sp.get("bignose") else 12
    nx = hx + ff * hr_x * 0.50 * k + (f - ff) * hr_x * 0.5 * k
    ny = hy + hr_y * 0.24 * k - talk_bob * 0.5
    cv.soft(nx + 3 * k, ny + nry * 0.9 * k, nrx * 0.9 * k, shade(skin, 0.6), 0.35)
    cv.ball(nx, ny, nrx * k, nry * k, shade(skin, 1.02))
    # mouth
    my = hy + hr_y * 0.50 * k
    mxc = hx + f * hr_x * 0.3 * k
    mouth_y = my + 22 * k
    m = ex["m"]
    mw = ex["mw"] * k * (1 - 0.42 * max(0.0, ex.get("round", 0.0)))
    lipc = shade(skin, 0.72)
    if m < 0.06:
        c = ex["curve"]
        pts = []
        for i in range(13):
            u = i / 12 * 2 - 1
            pts.append(((mxc + u * mw / 2) * S, (mouth_y - 4 * k + c * 14 * k * (1 - u * u)) * S))
        cv.d.line(pts, fill=(120, 40, 50), width=int(5.5 * k * S), joint="curve")
        if c > 0.4:
            for sg in (-1, 1):
                cv.ell(mxc + sg * mw * 0.52, mouth_y - 5 * k, 3 * k, 3 * k, lipc)
    else:
        mh = (8 + 40 * m) * k * (1 + 0.25 * max(0.0, ex.get("round", 0.0)))
        cy_ = mouth_y + mh * 0.2
        cv.ell(mxc, cy_, mw / 2 + 3.5 * k, mh / 2 + 3.5 * k, lipc)
        cv.ell(mxc, cy_, mw / 2, mh / 2, (100, 20, 34))
        if m > 0.25 or ex["teeth"]:
            th = min(mh * 0.28, 11 * k) if not ex["teeth"] else mh * 0.3
            cv.d.chord([(mxc - mw / 2) * S, (cy_ - mh / 2) * S, (mxc + mw / 2) * S, (cy_ + mh / 2) * S], 200, 340,
                       fill=(255, 255, 255)) if False else None
            cv.rect(mxc - mw * 0.32, cy_ - mh / 2 + 1.5 * k, mxc + mw * 0.32, cy_ - mh / 2 + th, (255, 255, 255))
        if ex["tongue"]:
            cv.ell(mxc, cy_ + mh * 0.3, mw * 0.3, mh * 0.2, (255, 115, 135))
    # mustache (drawn over the top lip)
    if sp.get("mustache", kind in ("hus", "old")):
        mc = hair
        mo = -talk_bob
        for sgn in (-1, 1):
            cv.ball(mxc + sgn * 25 * k, my + mo, 30 * k, 12 * k, mc)
            cv.ball(mxc + sgn * 50 * k, my - 5 * k + mo, 11 * k, 9 * k, mc)
    # sweat
    for i in range(int(ex["sweat"])):
        age = (T * 1.8 + i / max(1, ex["sweat"])) % 1
        side = -1 if i % 2 else 1
        drop(cv, hx + side * (hr_x * 0.9 + age * 60) * k, hy - 30 * k + age * age * 120 * k - (1 - age) * 20 * k,
             (9 + 3 * (i % 2)) * k * (1 - age * 0.4))
    # hats
    hhx, hhy = hx + hat[0], hy + hat[1]
    ht = sp["hat"]
    if ht == "tarboush":
        w = hr_x * 0.86 * k
        base = hhy - hr_y * 0.62 * k
        hh = 66 * k
        col = sp["hatcol"]
        cv.poly([(hhx - w, base), (hhx + w, base), (hhx + w * 0.8, base - hh), (hhx - w * 0.8, base - hh)], col)
        cv.poly([(hhx + w * 0.25, base), (hhx + w, base), (hhx + w * 0.8, base - hh), (hhx + w * 0.25, base - hh)],
                shade(col, 0.82))
        cv.ell(hhx, base, w, 11 * k, shade(col, 0.82))
        cv.ell(hhx, base - hh, w * 0.8, 11 * k, light(col, 0.25))
        cv.line((hhx + w * 0.7, base - hh), (hhx + w * 1.12, base - hh + 30 * k), 4 * k, (30, 20, 20))
        cv.ball(hhx + w * 1.12, base - hh + 40 * k, 9 * k, 12 * k, (30, 20, 20))
    elif ht == "bowler":
        base = hhy - hr_y * 0.66 * k
        cv.ball(hhx, base - 14 * k, hr_x * 0.88 * k, 42 * k, sp["hatcol"])
        cv.ell(hhx, base + 4 * k, hr_x * 1.28 * k, 12 * k, shade(sp["hatcol"], 0.7))
        cv.ell(hhx, base - 2 * k, hr_x * 0.9 * k, 7 * k, (230, 60, 80))
    elif ht == "beret":
        cv.ball(hhx + 8 * k, hhy - hr_y * 0.85 * k, hr_x * 1.0 * k, 28 * k, sp["hatcol"])
        cv.ball(hhx + 12 * k, hhy - hr_y * 1.12 * k, 6 * k, 8 * k, sp["hatcol"])
    elif ht == "chef":
        base = hhy - hr_y * 0.72 * k
        cv.ell(hhx, base, hr_x * 0.9 * k, 12 * k, (235, 235, 235))
        cv.ball(hhx, base - 28 * k, hr_x * 0.88 * k, 30 * k, (255, 255, 255), 0.78, 0.3)
        for dx in (-40, 0, 40):
            cv.ball(hhx + dx * k, base - 60 * k - (abs(dx) < 1) * 14 * k, 34 * k, 34 * k, (255, 255, 255), 0.78, 0.3)
    elif ht == "bun":
        cv.ball(hhx + 26 * k, hhy - hr_y * 1.15 * k, 12 * k, 12 * k, (255, 70, 90))
        cv.ell(hhx + 26 * k, hhy - hr_y * 1.15 * k, 5 * k, 5 * k, (255, 220, 60))
    elif ht == "scarf":
        cv.ball(hhx - 38 * k, hhy + hr_y * 0.95 * k, 20 * k, 32 * k, (255, 150, 40))
        cv.ell(hhx - 30 * k, hhy - hr_y * 0.55 * k, 8 * k, 8 * k, (255, 255, 255))
    return dict(hands=hands, head=(hx, hy), top=top, torso=(tcx, tcy), hr=(hr_x * k, hr_y * k))


# ---------------------------------------------------------------- props & fx
LENT = [(214, 120, 40), (190, 88, 34), (118, 160, 58), (232, 152, 56)]


def lentil(cv, x, y, s=1.0, i=0):
    cv.ball(x, y, 8 * s, 6 * s, LENT[i % 4], 0.7, 0.4)


def lentil_pile(cv, x, y, n, rad, seed=1, s=1.0):
    r = random.Random(seed)
    for i in range(n):
        a = r.random() * math.tau
        d = math.sqrt(r.random()) * rad
        lentil(cv, x + math.cos(a) * d, y + math.sin(a) * d * 0.5, s, i)


def bowl(cv, x, y, s=1.0, full=True, seed=2):
    cv.ball(x, y + 10 * s, 62 * s, 30 * s, (70, 170, 220))
    cv.ell(x, y - 8 * s, 62 * s, 22 * s, (40, 110, 160))
    if full:
        cv.ell(x, y - 10 * s, 56 * s, 18 * s, (180, 100, 40))
        lentil_pile(cv, x, y - 14 * s, 26, 44 * s, seed, s * 1.1)
    cv.ball(x, y + 40 * s, 34 * s, 10 * s, (50, 140, 190))


def puff(cv, x, y, r, op=0.8, col=(255, 255, 255)):
    cv.soft(x, y, r, col, op)


def steam(cv, x, y, T, side=1, n=5, size=18):
    for i in range(n):
        age = (T * 1.6 + i / n) % 1
        puff(cv, x + side * (10 + age * 40) + math.sin(age * 8 + i) * 6, y - age * 110, size * (0.6 + age),
             0.85 * (1 - age))


def dust_run(cv, x, y, T, drift=1, n=8, size=26):
    for i in range(n):
        age = (T * 2.5 + i / n) % 1
        puff(cv, x + drift * (age * 120), y - 6 - age * 40, size * (0.5 + age * 1.1), 0.7 * (1 - age), (240, 224, 190))


def sparkle(cv, x, y, r, col=(255, 240, 120)):
    cv.poly([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y), (x + r * 0.28, y + r * 0.28), (x, y + r),
             (x - r * 0.28, y + r * 0.28), (x - r, y), (x - r * 0.28, y - r * 0.28)], col)


def burst(cv, x, y, r, col, spikes=12, rot=0.0):
    pts = []
    for i in range(spikes * 2):
        a = rot + i * math.pi / spikes
        rr = r if i % 2 == 0 else r * 0.62
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    cv.poly(pts, col)


_sym = {}


def symfont(sz):
    if sz not in _sym:
        _sym[sz] = font_fredoka(sz, 700)
    return _sym[sz]


def exclaim(cv, x, y, size, T0, T, txt="!"):
    p = ease_out_back((T - T0) / 0.25)
    if p <= 0.01:
        return
    s = size * p
    burst(cv, x, y, s, (255, 70, 60), 12, T * 1.5)
    burst(cv, x, y, s * 0.78, (255, 224, 70), 12, T * 1.5)
    cv.text(x, y - s * 0.04, txt, symfont(int(s * 1.0 * S)), (220, 30, 40), stroke=0)


def bubble(cv, x, y, tx, ty, content, T0, T, w=130, h=100):
    p = ease_out_back((T - T0) / 0.3)
    if p <= 0.01:
        return
    wob = 1 + 0.03 * math.sin((T - T0) * 9)
    ww, hh = w * p * wob, h * p * wob
    cv.poly([(x - 18 * p, y + hh * 0.35), (x + 22 * p, y + hh * 0.35), (tx, ty)], (60, 40, 60))
    cv.poly([(x - 14 * p, y + hh * 0.3), (x + 18 * p, y + hh * 0.3), (tx, ty - 5)], (255, 255, 255))
    cv.ell(x, y, ww / 2 + 4, hh / 2 + 4, (60, 40, 60))
    cv.ell(x, y, ww / 2, hh / 2, (255, 255, 255))
    if content == "?!":
        cv.text(x, y - 4, "?!", symfont(int(hh * 0.8 * S)), (230, 40, 70))
    elif content == "?":
        cv.text(x, y - 4, "?", symfont(int(hh * 0.9 * S)), (60, 90, 220))
    elif content == "lentil?!":
        for i in range(5):
            lentil(cv, x - 40 * p + i * 9 * p, y + 14 * p - (i % 2) * 6 * p, 1.0 * p, i)
        cv.text(x + 22 * p, y - 4, "?!", symfont(int(hh * 0.7 * S)), (230, 40, 70))
    elif content == "bulb":
        cv.ball(x, y - 6 * p, 22 * p, 24 * p, (255, 225, 60))
        cv.rect(x - 11 * p, y + 14 * p, x + 11 * p, y + 28 * p, (150, 150, 160))
        for a in range(-2, 3):
            ang = math.radians(-90 + a * 40)
            cv.line((x + math.cos(ang) * 32 * p, y - 6 * p + math.sin(ang) * 34 * p),
                    (x + math.cos(ang) * 44 * p, y - 6 * p + math.sin(ang) * 46 * p), 4, (255, 190, 40))
    elif content == "heart":
        cv.ball(x - 14 * p, y - 8 * p, 17 * p, 17 * p, (255, 70, 110))
        cv.ball(x + 14 * p, y - 8 * p, 17 * p, 17 * p, (255, 70, 110))
        cv.poly([(x - 30 * p, y - 2 * p), (x + 30 * p, y - 2 * p), (x, y + 30 * p)], (255, 70, 110))


def hen(cv, x, y, T, f=-1, sc=1.0):
    fl = math.sin(T * 25)
    shadow(cv, x, y, 70 * sc)
    for sg in (-8, 8):
        cv.line((x + sg * sc, y - 28 * sc), (x + sg * sc + f * 8 * sc * fl, y - 2 * sc), 5 * sc, (240, 150, 40))
    cv.ball(x, y - 50 * sc, 44 * sc, 36 * sc, (255, 250, 240))
    cv.ball(x - f * 38 * sc, y - 64 * sc - 10 * sc * abs(fl), 20 * sc, 28 * sc, (240, 235, 225))
    cv.ball(x + f * 28 * sc, y - 82 * sc, 24 * sc, 22 * sc, (255, 250, 240))
    cv.ball(x + f * 28 * sc, y - 104 * sc, 8 * sc, 10 * sc, (230, 40, 50))
    cv.poly([(x + f * 46 * sc, y - 84 * sc), (x + f * 66 * sc, y - 78 * sc), (x + f * 46 * sc, y - 72 * sc)],
            (255, 170, 30))
    cv.ell(x + f * 34 * sc, y - 88 * sc, 4 * sc, 4 * sc, (20, 20, 20))


# ---------------------------------------------------------------- eyes & lip-sync helpers
def draw_eye(cv, cx, cy, erx, ery, look, pr, iris, lid, tilt, sgn, skin, k):
    """Eye rendered on its own layer and clipped to the eye shape (so lids/iris never spill)."""
    rxp = max(2, int(round(erx * S / 2) * 2))
    ryp = max(2, int(round(ery * S / 2) * 2))
    white = ball_sprite(rxp, ryp, (255, 255, 255), 0.86, 0.14)
    w, h = white.size
    layer = white.copy()
    sub = Cv.__new__(Cv)
    sub.img = layer
    sub.d = ImageDraw.Draw(layer)
    ox, oy = cx - w / 2 / S, cy - h / 2 / S  # logical origin of the layer

    def L(x, y):
        return x - ox, y - oy

    lx, ly = look
    px = cx + lx * (erx - pr * 1.5) * 0.85
    py = cy + ly * (ery - pr * 1.5) * 0.85 + ery * 0.08
    ipx, ipy = L(px, py)
    ir = pr * 1.6
    isp = ball_sprite(max(2, int(round(ir * S / 2) * 2)), max(2, int(round(ir * 1.05 * S / 2) * 2)), iris, 0.75, 0.35)
    layer.paste(isp, (int(ipx * S - isp.width / 2), int(ipy * S - isp.height / 2)), isp)
    sub.ell(ipx, ipy, pr, pr * 1.05, (22, 16, 20))
    sub.ell(ipx - pr * 0.45, ipy - pr * 0.55, pr * 0.42, pr * 0.42, (255, 255, 255))
    sub.ell(ipx + pr * 0.55, ipy + pr * 0.5, pr * 0.18, pr * 0.18, (255, 255, 255))
    if lid > 0.01:
        lidc = shade(skin, 0.94)
        top = -2
        base = lid * (2 * ery) + (cy - ery)  # logical y of lid edge at centre
        inner = base + tilt * ery * 2 * 0.5
        outer = base - tilt * ery * 2 * 0.5
        # inner side is toward the face centre
        yl, yr = (outer, inner) if sgn < 0 else (inner, outer)
        x0, x1 = cx - erx - 2, cx + erx + 2
        pts = [L(x0, cy - ery - 4), L(x1, cy - ery - 4), L(x1, yr), L(x0, yl)]
        sub.poly(pts, lidc)
        sub.line(L(x0, yl), L(x1, yr), 3.2 * k, (60, 30, 30))
    else:
        # lash line on the top edge
        sub.d.arc([2, 2, w - 3, h - 3], 200, 340, fill=(60, 30, 30), width=max(2, int(3 * k * S)))
    cv.img.paste(layer.convert("RGB"), (int(round(ox * S)), int(round(oy * S))), white.getchannel("A"))


LIP = {}


def set_lip(path):
    LIP.clear()
    if path:
        d = np.load(path)
        for kk in d.files:
            LIP[kk] = d[kk]


LIPCLOCK = {"t": None}  # final-video clock (the choreography may run on a remapped clock)


def lip_at(who, T):
    if LIPCLOCK["t"] is not None:
        T = LIPCLOCK["t"]
    if not who or who not in LIP:
        return 0.0, 0.0, False
    i = int(T * 100)
    a = LIP[who]
    if i < 0 or i >= len(a):
        return 0.0, 0.0, False
    return float(a[i]), float(LIP[who + "_shape"][i]), bool(LIP[who + "_active"][i])


HUS["iris"] = (120, 72, 36)
WIFE["iris"] = (50, 150, 100)
STR["iris"] = (60, 130, 230)
OLD["iris"] = (90, 110, 130)
BAKER["iris"] = (110, 70, 40)
AUNT["iris"] = (150, 90, 40)
