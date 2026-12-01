"""Paper cut-out style: flat coloured paper pieces with white cut edges + drop shadows.

Same public API as gfx.py (person, bowl, lentil, puff, steam, hen ...), so the scene
choreography in scenes.py is reused unchanged.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from gfx import (W, H, S, Cv, E, clamp, lerp, lerpc, shade, light, smooth, ease_out_back, lip_at,
                 HUS, WIFE, STR, OLD, BAKER, AUNT, LENT, symfont, font_fredoka, font_cairo, vgrad,
                 sparkle, burst, exclaim, bubble, drop)

PAPER = (255, 251, 240)
SHADOW = (45, 28, 45)
OUTLINE = (52, 30, 62)
MODE = {"flat": False}  # flat=True: modern flat cartoon (outlines, no paper edge/grain/boil)

# ------------------------------------------------------------------ stop-motion "boil"
_frame = {"step": 0, "n": 0}


def begin_frame(step):
    _frame["step"] = step
    _frame["n"] = 0


def _jit():
    _frame["n"] += 1
    r = random.Random(_frame["step"] * 7919 + _frame["n"] * 104729)
    return r.uniform(-0.7, 0.7) * S, r.uniform(-0.7, 0.7) * S


def new_layer():
    return Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))


def stamp(dst, layer, border=3.2, shadow=(5, 7), shadow_op=0.42, blur=4.0, jitter=True):
    """Composite a paper piece: drop shadow, white cut edge, then the piece itself.
    In flat mode, character pieces get a thin dark outline and set pieces a soft shadow only."""
    edge_col = PAPER
    if MODE["flat"]:
        if jitter:  # character / prop piece
            edge_col, border, shadow, shadow_op, blur = OUTLINE, 1.7, (2, 3), 0.16, 3.0
        else:  # set piece
            border, shadow_op = 0, shadow_op * 0.5
        jitter = False
    bb = layer.getbbox()
    if not bb:
        return
    pad = int((border + blur * 2 + max(abs(shadow[0]), abs(shadow[1]))) * S) + 4
    x0, y0 = max(0, bb[0] - pad), max(0, bb[1] - pad)
    x1, y1 = min(layer.width, bb[2] + pad), min(layer.height, bb[3] + pad)
    piece = layer.crop((x0, y0, x1, y1))
    a = piece.getchannel("A")
    if border > 0:
        edge = a.filter(ImageFilter.GaussianBlur(border * S * 0.55)).point(lambda v: 255 if v > 28 else v * 9)
        if MODE["flat"]:  # crisper, anti-aliased outline
            edge = a.filter(ImageFilter.MaxFilter(2 * int(border * S) + 1)).filter(ImageFilter.GaussianBlur(0.6 * S))
        edge = ImageChops.lighter(edge, a)
    else:
        edge = a
    jx, jy = _jit() if jitter else (0, 0)
    jx, jy = int(jx), int(jy)
    w, h = piece.size
    rgba = dst.mode == "RGBA"
    if shadow_op > 0:
        sh = edge.filter(ImageFilter.GaussianBlur(blur * S)).point(lambda v: int(v * shadow_op))
        sx, sy = x0 + int(shadow[0] * S) + jx, y0 + int(shadow[1] * S) + jy
        dst.paste(SHADOW + ((255,) if rgba else ()), (sx, sy, sx + w, sy + h), sh)
    if border > 0:
        dst.paste(edge_col + ((255,) if rgba else ()), (x0 + jx, y0 + jy, x0 + jx + w, y0 + jy + h), edge)
    dst.paste(piece if rgba else piece.convert("RGB"), (x0 + jx, y0 + jy), a)


# ------------------------------------------------------------------ flat primitives
def fball(c, cx, cy, rx, ry, col, dark=0.84):
    """flat paper disc with a cut 'crescent' shade on the lower right"""
    c.ell(cx, cy, rx, ry, shade(col, dark))
    c.ell(cx - rx * 0.07, cy - ry * 0.08, rx * 0.93, ry * 0.92, col)


def flimb(c, p1, p2, w, col):
    c.line(p1, p2, w, shade(col, 0.82))
    o = -w * 0.08
    c.line((p1[0] + o, p1[1] + o), (p2[0] + o, p2[1] + o), w * 0.76, col)


def ground_shadow(cv, x, y, w, op=0.35):
    lay = Image.new("L", (int(w * 1.4 * S), int(w * 0.4 * S)), 0)
    ImageDraw.Draw(lay).ellipse([w * 0.2 * S, w * 0.08 * S, w * 1.2 * S, w * 0.32 * S], fill=int(255 * op))
    lay = lay.filter(ImageFilter.GaussianBlur(3 * S))
    cv.img.paste(SHADOW, (int((x - w * 0.7) * S), int((y - w * 0.2 + 4) * S),
                          int((x - w * 0.7) * S) + lay.width, int((y - w * 0.2 + 4) * S) + lay.height), lay)


shadow = ground_shadow


# ------------------------------------------------------------------ the character
def person(cv, sp, x, y, sc=1.0, f=1.0, gait=None, arms=(0, 0), ex=None, bob=0.0, sq=1.0, lean=0.0,
           hat=(0, 0), T=0.0, finger=None, shadow_on=True, fist=(False, False), who=None, idle=True):
    ex = E(**(ex or {}))
    k = sc
    talk_bob = 0.0
    env, shp, active = lip_at(who, T)
    if active:
        ex["m"] = (0.04 + 0.86 * env) if shp > -0.5 else 0.05 + 0.15 * env
        ex["round"] = max(0.0, shp)
        ex["tongue"] = True
        talk_bob = env * 3.5 * sc
    if idle and gait is None:
        ph_ = T * 2.4 + len(sp["kind"]) * 1.7
        sq = sq * (1 + 0.018 * math.sin(ph_))
        arms = (arms[0] - 3 * math.sin(ph_ + 0.5), arms[1] + 3 * math.sin(ph_ + 0.5))
    tr_x, tr_y = sp["torso"]
    hr_x, hr_y = sp["head"]
    leg, lw = sp["leg"], sp["legw"]
    ff = 0 if abs(f) < 0.25 else (1 if f > 0 else -1)
    skin = lerpc(sp["skin"], (255, 95, 75), ex["redden"])
    kind = sp["kind"]
    if shadow_on:
        ground_shadow(cv, x, y, sp["shw"] * k)
    hip_y = y - leg * k
    sep = sp["sep"] * k
    if gait:
        ph, stride, lift = gait
        fa = (x + math.sin(ph) * stride * k, y - max(0, math.cos(ph)) * lift * k)
        fb = (x + math.sin(ph + math.pi) * stride * k, y - max(0, math.cos(ph + math.pi)) * lift * k)
    else:
        fa = (x - sep * 1.25, y)
        fb = (x + sep * 1.25, y)

    # ---------- piece 1: legs
    L1 = new_layer()
    c = Cv(L1)
    for hp, fp in (((x - sep, hip_y), fa), ((x + sep, hip_y), fb)):
        flimb(c, hp, (fp[0], fp[1] - 12 * k), lw * k, sp["pants"])
        sx_ = fp[0] + ff * 12 * k
        c.ell(sx_, fp[1] - 9 * k, 31 * k * sp["shoe_s"], 17 * k, shade(sp["shoe"], 0.8))
        c.ell(sx_ - 2 * k, fp[1] - 11 * k, 29 * k * sp["shoe_s"], 14 * k, sp["shoe"])
    stamp(cv.img, L1, shadow=(3, 4))

    # ---------- piece 2: body + arms
    tcx = x + lean * k * 0.5
    tcy = hip_y - tr_y * k * sq * 0.55 - bob * k
    top = tcy - tr_y * k * sq
    L2 = new_layer()
    c = Cv(L2)
    if sp.get("skirt"):
        pts = [(x - tr_x * 1.35 * k, hip_y + 28 * k), (x + tr_x * 1.35 * k, hip_y + 28 * k),
               (x + tr_x * 0.75 * k, hip_y - 50 * k), (x - tr_x * 0.75 * k, hip_y - 50 * k)]
        c.poly(pts, shade(sp["body"], 0.88))
        for j in range(5):  # scalloped hem
            hx0 = x - tr_x * 1.35 * k + (j + 0.5) * tr_x * 2.7 * k / 5
            c.ell(hx0, hip_y + 28 * k, tr_x * 0.27 * k, 10 * k, shade(sp["body"], 0.88))
    fball(c, tcx, tcy, tr_x * k, tr_y * k * sq, sp["body"])
    if kind == "hus":
        c.ell(tcx, tcy + 24 * k, tr_x * 0.58 * k, tr_y * 0.6 * k * sq, sp["shirt"])
        c.poly([(tcx - tr_x * 0.6 * k, top + 20 * k), (tcx, top + 70 * k), (tcx + tr_x * 0.6 * k, top + 20 * k),
                (tcx + tr_x * 0.3 * k, top + 6 * k), (tcx - tr_x * 0.3 * k, top + 6 * k)], sp["shirt"])
        for i in range(3):
            c.ell(tcx, tcy - 4 * k + i * 26 * k, 5 * k, 5 * k, (170, 110, 40))
        # vest trim
        c.line((tcx - tr_x * 0.6 * k, top + 22 * k), (tcx - tr_x * 0.55 * k, tcy + tr_y * 0.6 * k), 5 * k, (230, 190, 60))
        c.line((tcx + tr_x * 0.6 * k, top + 22 * k), (tcx + tr_x * 0.55 * k, tcy + tr_y * 0.6 * k), 5 * k, (230, 190, 60))
    elif kind in ("wife", "aunt"):
        c.ell(tcx, tcy + 30 * k, tr_x * 0.58 * k, tr_y * 0.52 * k * sq, sp["shirt"])
        for (dx, dy) in ((-30, -30), (28, -12), (-34, 18), (24, 40), (0, -50)):
            c.ell(tcx + dx * k, tcy + dy * k, 6 * k, 6 * k, light(sp["body"], 0.45))
    elif kind == "str":
        c.poly([(tcx - 20 * k, top + 8 * k), (tcx + 20 * k, top + 8 * k), (tcx, top + 60 * k)], sp["shirt"])
        c.poly([(tcx - 8 * k, top + 30 * k), (tcx + 8 * k, top + 30 * k), (tcx + 12 * k, tcy + 22 * k),
                (tcx, tcy + 36 * k), (tcx - 12 * k, tcy + 22 * k)], (230, 50, 70))
        c.line((tcx - 20 * k, top + 8 * k), (tcx - 6 * k, tcy + 10 * k), 4 * k, shade(sp["body"], 0.7))
        c.line((tcx + 20 * k, top + 8 * k), (tcx + 6 * k, tcy + 10 * k), 4 * k, shade(sp["body"], 0.7))
    elif kind == "old":
        c.ell(tcx, tcy + 22 * k, tr_x * 0.55 * k, tr_y * 0.6 * k * sq, sp["shirt"])
    elif kind == "baker":
        c.ell(tcx, tcy + 30 * k, tr_x * 0.7 * k, tr_y * 0.52 * k * sq, (240, 232, 215))
        c.poly([(tcx - 28 * k, top + 6 * k), (tcx + 28 * k, top + 6 * k), (tcx, top + 40 * k)], sp["neck"])
    sh_y = top + 36 * k
    hands = []
    for side, th in zip((-1, 1), arms):
        sx = tcx + side * tr_x * 0.84 * k
        Lr = sp["arm"] * k
        hx_ = sx + Lr * math.sin(math.radians(th))
        hy_ = sh_y + Lr * math.cos(math.radians(th))
        flimb(c, (sx, sh_y), (hx_, hy_), sp["armw"] * k, sp["sleeve"])
        hands.append((hx_, hy_))
    for i, (hx_, hy_) in enumerate(hands):
        if finger is not None and i == finger:
            flimb(c, (hx_, hy_), (hx_ + 2 * k, hy_ - 50 * k), 14 * k, skin)
            fball(c, hx_, hy_, 21 * k, 19 * k, skin)
        else:
            fball(c, hx_, hy_, (19 if not fist[i] else 22) * k, 18 * k, skin)
    stamp(cv.img, L2)

    # ---------- piece 3: head
    hx = x + lean * k
    hy = top - hr_y * k * 0.38 - talk_bob
    L3 = new_layer()
    c = Cv(L3)
    hair = sp["hair"]
    if sp["hat"] in ("bun", "scarf"):
        bc = hair if sp["hat"] == "bun" else (255, 150, 40)
        fball(c, hx, hy - 2 * k, hr_x * 1.14 * k, hr_y * 1.08 * k, bc)
        if sp["hat"] == "bun":
            fball(c, hx, hy - hr_y * 1.05 * k, 30 * k, 27 * k, bc)
        else:
            fball(c, hx - 40 * k, hy + hr_y * 0.95 * k, 20 * k, 32 * k, bc)
    for sgn in (-1, 1):
        fball(c, hx + sgn * hr_x * 0.96 * k, hy + 6 * k, 14 * k, 18 * k, shade(skin, 0.96))
        c.ell(hx + sgn * hr_x * 0.98 * k, hy + 6 * k, 6 * k, 9 * k, shade(skin, 0.8))
    fball(c, hx, hy, hr_x * k, hr_y * k, skin, 0.88)
    jx = hx + f * hr_x * 0.3 * k
    jm = ex["m"]
    c.ell(jx, hy + hr_y * 0.78 * k + jm * 10 * k, hr_x * 0.56 * k, hr_y * (0.36 + 0.12 * jm) * k, skin)
    if ex["blush"] > 0.02:
        for sgn in (-1, 1):
            c.ell(hx + sgn * hr_x * 0.6 * k + ff * 10 * k, hy + hr_y * 0.34 * k, 13 * k, 9 * k,
                  lerpc(skin, (255, 120, 130), min(1, ex["blush"] * 1.4)))
    if sp["hat"] in ("bun", "scarf"):
        fc = hair if sp["hat"] == "bun" else (255, 160, 40)
        c.ell(hx + ff * 4 * k, hy - hr_y * 0.72 * k, hr_x * 0.98 * k, hr_y * 0.36 * k, fc)
        if sp["hat"] == "bun":
            c.line((hx - hr_x * 0.4 * k, hy - hr_y * 0.8 * k), (hx + hr_x * 0.2 * k, hy - hr_y * 0.5 * k), 3 * k,
                   shade(fc, 0.75))
    # eyes
    blink = ex["blink"]
    seed = sum(ord(ch) for ch in kind) * 0.37
    bp = (T + seed) % 3.9
    if bp < 0.16 and ex["eye"] < 1.3:
        blink = 1.0
    ecx = hx + ff * hr_x * 0.30 * k + (f - ff) * hr_x * 0.3 * k
    edx = hr_x * 0.39 * k * (1 - 0.15 * abs(f))
    ecy = hy + hr_y * 0.02 * k
    erx = 18 * k * ex["eye"]
    ery = 22.5 * k * ex["eye"]
    lid = ex.get("lid", 0.12 if ex["eye"] <= 1.1 else 0.0)
    tilt = 0.0
    if ex["brow"] > 8:
        lid, tilt = max(lid, 0.25), 0.35
    for sgn in (-1, 1):
        ex_ = ecx + sgn * edx
        if blink > 0.5:
            c.d.arc([(ex_ - erx) * S, (ecy - ery * 0.6) * S, (ex_ + erx) * S, (ecy + ery * 0.6) * S], 20, 160,
                    fill=(60, 30, 30), width=int(4 * k * S))
        else:
            c.ell(ex_, ecy, erx + 2.5 * k, ery + 2.5 * k, (60, 34, 40))
            c.ell(ex_, ecy, erx, ery, (255, 255, 255))
            lx, ly = ex["look"]
            pr = 9.5 * k * ex["pupil"]
            px = ex_ + lx * (erx - pr * 1.4) * 0.85
            py = ecy + ly * (ery - pr * 1.4) * 0.85 + ery * 0.1
            c.ell(px, py, pr * 1.5, pr * 1.55, sp.get("iris", (110, 70, 40)))
            c.ell(px, py, pr, pr * 1.05, (25, 18, 22))
            c.ell(px - pr * 0.45, py - pr * 0.55, pr * 0.4, pr * 0.4, (255, 255, 255))
            if lid > 0.02:
                base = ecy - ery + lid * 2 * ery
                inner = base + tilt * ery
                outer = base - tilt * ery * 0.6
                yl, yr = (outer, inner) if sgn < 0 else (inner, outer)
                x0, x1 = ex_ - erx - 3 * k, ex_ + erx + 3 * k
                c.poly([(x0, ecy - ery - 5 * k), (x1, ecy - ery - 5 * k), (x1, yr), (x0, yl)], skin)
                c.line((x0 + 2 * k, yl), (x1 - 2 * k, yr), 3.5 * k, (60, 34, 40))
        by = ecy - ery - 13 * k + ex["browy"] * k
        inner = (ex_ - sgn * erx * 0.95, by + ex["brow"] * 0.55 * k)
        outer = (ex_ + sgn * erx * 1.05, by - ex["brow"] * 0.55 * k + 3 * k)
        mid = ((inner[0] + outer[0]) / 2, (inner[1] + outer[1]) / 2 - 6 * k * (1 if ex["brow"] < 10 else 0.2))
        bc = sp.get("brow", hair)
        c.line(inner, mid, 9 * k, bc)
        c.line(mid, outer, 8 * k, bc)
    # nose
    nrx = 19 if sp.get("bignose") else 14
    nry = 16 if sp.get("bignose") else 12
    nx = hx + ff * hr_x * 0.50 * k + (f - ff) * hr_x * 0.5 * k
    ny = hy + hr_y * 0.24 * k
    fball(c, nx, ny, nrx * k, nry * k, shade(skin, 0.97), 0.8)
    # mouth (replacement shapes, like real cut-out animation)
    my = hy + hr_y * 0.50 * k
    mxc = hx + f * hr_x * 0.3 * k
    mouth_y = my + 22 * k
    m = ex["m"]
    rnd = max(0.0, ex.get("round", 0.0))
    mw = ex["mw"] * k * (1 - 0.42 * rnd)
    if m < 0.06:
        cc = ex["curve"]
        pts = [((mxc + (i / 12 * 2 - 1) * mw / 2) * S,
                (mouth_y - 4 * k + cc * 14 * k * (1 - (i / 12 * 2 - 1) ** 2)) * S) for i in range(13)]
        c.d.line(pts, fill=(110, 36, 46), width=int(5.5 * k * S), joint="curve")
    else:
        mh = (8 + 40 * m) * k * (1 + 0.25 * rnd)
        cy_ = mouth_y + mh * 0.2
        c.ell(mxc, cy_, mw / 2 + 3 * k, mh / 2 + 3 * k, (70, 20, 30))
        c.ell(mxc, cy_, mw / 2, mh / 2, (120, 26, 40))
        if m > 0.25 or ex["teeth"]:
            th = min(mh * 0.28, 11 * k) if not ex["teeth"] else mh * 0.3
            c.rect(mxc - mw * 0.32, cy_ - mh / 2 + 2 * k, mxc + mw * 0.32, cy_ - mh / 2 + th, (255, 255, 255))
        if ex["tongue"]:
            c.ell(mxc, cy_ + mh * 0.3, mw * 0.3, mh * 0.18, (255, 110, 130))
    if sp.get("mustache", kind in ("hus", "old")):
        mc = hair
        for sgn in (-1, 1):
            c.ell(mxc + sgn * 25 * k, my, 31 * k, 13 * k, shade(mc, 0.85))
            c.ell(mxc + sgn * 24 * k, my - 2 * k, 29 * k, 11 * k, mc)
            c.ell(mxc + sgn * 52 * k, my - 7 * k, 11 * k, 10 * k, mc)
    for i in range(int(ex["sweat"])):
        age = (T * 1.8 + i / max(1, ex["sweat"])) % 1
        side = -1 if i % 2 else 1
        drop(c, hx + side * (hr_x * 0.9 + age * 60) * k, hy - 30 * k + age * age * 120 * k - (1 - age) * 20 * k,
             (9 + 3 * (i % 2)) * k * (1 - age * 0.4))
    # hats
    hhx, hhy = hx + hat[0], hy + hat[1]
    ht = sp["hat"]
    if ht == "tarboush":
        w = hr_x * 0.86 * k
        base = hhy - hr_y * 0.62 * k
        hh = 66 * k
        col = sp["hatcol"]
        c.poly([(hhx - w, base), (hhx + w, base), (hhx + w * 0.8, base - hh), (hhx - w * 0.8, base - hh)], col)
        c.poly([(hhx + w * 0.35, base), (hhx + w, base), (hhx + w * 0.8, base - hh), (hhx + w * 0.3, base - hh)],
               shade(col, 0.85))
        c.ell(hhx, base - hh, w * 0.8, 10 * k, light(col, 0.2))
        c.rect(hhx - w, base - 12 * k, hhx + w, base, shade(col, 0.75))
        c.line((hhx + w * 0.1, base - hh), (hhx + w * 1.12, base - hh + 30 * k), 4 * k, (30, 20, 20))
        c.ell(hhx + w * 1.12, base - hh + 40 * k, 8 * k, 13 * k, (30, 20, 20))
    elif ht == "bowler":
        base = hhy - hr_y * 0.66 * k
        c.d.chord([(hhx - hr_x * 0.9 * k) * S, (base - 56 * k) * S, (hhx + hr_x * 0.9 * k) * S, (base + 28 * k) * S],
                  180, 360, fill=sp["hatcol"])
        c.ell(hhx, base + 2 * k, hr_x * 1.3 * k, 11 * k, shade(sp["hatcol"], 0.7))
        c.rect(hhx - hr_x * 0.88 * k, base - 12 * k, hhx + hr_x * 0.88 * k, base - 2 * k, (230, 60, 80))
    elif ht == "beret":
        fball(c, hhx + 8 * k, hhy - hr_y * 0.85 * k, hr_x * 1.0 * k, 28 * k, sp["hatcol"])
        c.ell(hhx + 12 * k, hhy - hr_y * 1.15 * k, 6 * k, 8 * k, sp["hatcol"])
    elif ht == "chef":
        base = hhy - hr_y * 0.72 * k
        c.rect(hhx - hr_x * 0.85 * k, base - 34 * k, hhx + hr_x * 0.85 * k, base + 8 * k, (245, 245, 245))
        for dx in (-40, 0, 40):
            fball(c, hhx + dx * k, base - 56 * k - (abs(dx) < 1) * 14 * k, 34 * k, 32 * k, (255, 255, 255), 0.9)
    elif ht == "bun":
        for a in range(5):
            ang = a * math.tau / 5
            c.ell(hhx + 26 * k + math.cos(ang) * 9 * k, hhy - hr_y * 1.15 * k + math.sin(ang) * 9 * k, 7 * k, 7 * k,
                  (255, 80, 100))
        c.ell(hhx + 26 * k, hhy - hr_y * 1.15 * k, 5 * k, 5 * k, (255, 220, 60))
    elif ht == "scarf":
        c.ell(hhx - 30 * k, hhy - hr_y * 0.55 * k, 7 * k, 7 * k, (255, 255, 255))
    stamp(cv.img, L3)
    return dict(hands=hands, head=(hx, hy), top=top, torso=(tcx, tcy), hr=(hr_x * k, hr_y * k))


# ------------------------------------------------------------------ props & effects
def lentil(cv, x, y, s=1.0, i=0):
    col = LENT[i % 4]
    cv.ell(x, y, 8 * s, 6 * s, shade(col, 0.75))
    cv.ell(x - 0.8 * s, y - 0.8 * s, 6.6 * s, 4.6 * s, col)


def lentil_pile(cv, x, y, n, rad, seed=1, s=1.0):
    r = random.Random(seed)
    for i in range(n):
        a = r.random() * math.tau
        d = math.sqrt(r.random()) * rad
        lentil(cv, x + math.cos(a) * d, y + math.sin(a) * d * 0.5, s, i)


def bowl(cv, x, y, s=1.0, full=True, seed=2):
    L = new_layer()
    c = Cv(L)
    c.d.chord([(x - 62 * s) * S, (y - 40 * s) * S, (x + 62 * s) * S, (y + 46 * s) * S], 0, 180, fill=(60, 160, 215))
    c.ell(x, y - 2 * s, 62 * s, 16 * s, (40, 110, 160))
    for j in range(4):
        c.ell(x - 36 * s + j * 24 * s, y + 22 * s, 6 * s, 6 * s, (255, 230, 120))
    if full:
        c.ell(x, y - 4 * s, 56 * s, 13 * s, (180, 100, 40))
        lentil_pile(c, x, y - 8 * s, 26, 46 * s, seed, s * 1.1)
    stamp(cv.img, L, border=2.2, shadow=(3, 4))


def puff(cv, x, y, r, op=0.8, col=(255, 255, 255)):
    if op <= 0.03:
        return
    rr = r * (0.55 + 0.45 * min(1.0, op / 0.8))
    cv.ell(x + rr * 0.08, y + rr * 0.1, rr, rr * 0.92, shade(col, 0.86))
    cv.ell(x, y, rr * 0.94, rr * 0.88, col)


def steam(cv, x, y, T, side=1, n=5, size=18):
    for i in range(n):
        age = (T * 1.6 + i / n) % 1
        puff(cv, x + side * (10 + age * 40) + math.sin(age * 8 + i) * 6, y - age * 110, size * (0.7 + age * 0.6),
             0.85 * (1 - age))


def dust_run(cv, x, y, T, drift=1, n=8, size=26):
    for i in range(n):
        age = (T * 2.5 + i / n) % 1
        puff(cv, x + drift * (age * 120), y - 6 - age * 40, size * (0.6 + age * 0.6), 0.8 * (1 - age), (240, 222, 186))


def hen(cv, x, y, T, f=-1, sc=1.0):
    fl = math.sin(T * 25)
    ground_shadow(cv, x, y, 70 * sc)
    L = new_layer()
    c = Cv(L)
    for sg in (-8, 8):
        c.line((x + sg * sc, y - 28 * sc), (x + sg * sc + f * 8 * sc * fl, y - 2 * sc), 5 * sc, (240, 150, 40))
    fball(c, x, y - 50 * sc, 44 * sc, 36 * sc, (255, 250, 240), 0.9)
    c.poly([(x - f * 30 * sc, y - 60 * sc), (x - f * 70 * sc, y - 96 * sc - 10 * abs(fl) * sc), (x - f * 56 * sc, y - 48 * sc)],
           (235, 228, 215))
    fball(c, x + f * 30 * sc, y - 84 * sc, 24 * sc, 22 * sc, (255, 250, 240), 0.9)
    c.ell(x + f * 26 * sc, y - 108 * sc, 9 * sc, 10 * sc, (230, 40, 50))
    c.ell(x + f * 36 * sc, y - 106 * sc, 8 * sc, 9 * sc, (230, 40, 50))
    c.poly([(x + f * 48 * sc, y - 88 * sc), (x + f * 68 * sc, y - 82 * sc), (x + f * 48 * sc, y - 76 * sc)],
           (255, 170, 30))
    c.ell(x + f * 36 * sc, y - 90 * sc, 4 * sc, 4 * sc, (20, 20, 20))
    stamp(cv.img, L)


# ------------------------------------------------------------------ paper grain
_tex = {}


def paper_grain(img):
    if "t" not in _tex:
        rng = np.random.default_rng(3)
        h, w = img.size[1], img.size[0]
        n = rng.normal(0, 1, (h // 4, w // 4)).astype(np.float32)
        small = Image.fromarray(np.clip(128 + n * 30, 0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        fine = Image.fromarray(np.clip(128 + rng.normal(0, 1, (h, w)) * 22, 0, 255).astype(np.uint8))
        g = np.asarray(small, np.float32) * 0.5 + np.asarray(fine, np.float32) * 0.5
        # vignette
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        v = 1 - 0.18 * (((xx / w - 0.5) * 1.6) ** 2 + ((yy / h - 0.5) * 1.2) ** 2)
        tex = np.clip((242 + (g - 128) * 0.28) * v, 0, 255).astype(np.uint8)
        _tex["t"] = Image.fromarray(tex).convert("RGB")
    return ImageChops.multiply(img, _tex["t"]).point(lambda v: min(255, int(v * 1.045)))


# any leftover glossy "ball" calls in the scenes (grocery bag, confetti...) become flat paper discs
Cv.ball = lambda self, cx, cy, rx, ry, col, amb=0.58, kk=0.5: fball(self, cx, cy, rx, ry, col)
