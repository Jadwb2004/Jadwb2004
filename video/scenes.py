import math, os, random
from gfx import *
from bg import Street, build_interior, HORIZON

# STYLE=paper (default): paper cut-out, stop-motion on twos.  STYLE=clay: the earlier shaded look.
# STYLE=flat (default): clean modern cartoon, outlined flat shapes, smooth motion.
STYLE = os.environ.get("STYLE", "flat")
if STYLE in ("paper", "flat"):
    import paper as _paper
    _paper.MODE["flat"] = STYLE == "flat"
    from paper import *
    from paper_bg import Street, build_interior, HORIZON
from timeline import new_to_old, LOCATION_CUTS, DUR

FPS = 24
SI = 1.12  # interior character scale
_state = {}


def get_bg():
    if "in" not in _state:
        _state["in"] = build_interior()
        _state["st"] = Street()
    return _state["in"], _state["st"]


# ---- captions (en, ar, start, end)
CAPS = [  # (start, end) on the final 30 s clock
    (0, 2.6, "A husband comes home…", "رجع الزوج ع البيت…"),
    (2.6, 6, "…and finds a strange man with his wife?!", "…ولقى رجّال غريب مع مرتو؟!"),
    (6, 8.4, "The stranger gets scared!", "الغريب خاف كتير!"),
    (8.4, 11, "He grabs a handful of lentils and runs!", "خطف كف عدس وهرب!"),
    (11, 16, "The husband chases him down the street!", "الزوج ركض وراه بالشارع!"),
    (16, 21, "“Why are you chasing him — for a handful of lentils?!”", "«ليش عم تركض وراه… عشان كف عدس؟!»"),
    (21, 26, "“He who knows, knows — and he who doesn't know says it's just a handful of lentils.”",
     "«اللي بيدري بيدري، واللي ما بيدري كف عدس.»"),
    (26, 30, "A Lebanese Proverb", "مثل لبناني"),
]

FINAL = {
    "en": [("He who knows, knows", (255, 255, 255)), ("and he who doesn't know", (255, 255, 255)),
           ("says it's just a", (255, 255, 255)), ("handful of lentils!", (255, 226, 70))],
    "ar": [("اللي بيدري بيدري", (255, 255, 255)), ("واللي ما بيدري", (255, 255, 255)),
           ("كف عدس!", (255, 226, 70))],
}


def runcyc(t, speed=14.0):
    return t * speed


def pop(t, t0, dur=0.3):
    return ease_out_back((t - t0) / dur)


# =========================================================== SCENE 1 & 2 (interior)
LEFT_DOOR_X = 60
FLOOR_LENT = [(random.Random(5 + i).uniform(60, 650), random.Random(50 + i).uniform(1105, 1235)) for i in range(26)]


def scene_interior(t):
    bgi, _ = get_bg()
    cv = Cv(bgi.copy())
    GY = 1170
    wife = dict(x=200, y=GY, f=1.0)
    ex_w = E(m=0.0, curve=0.9, blush=0.5)
    ex_s = E(m=0.0, curve=0.5)
    shake = (0, 0)

    # ---------------- timeline values
    hus_x = 900.0
    hus_gait = None
    hus_f = -1.0
    ex_h = E(m=0.0, curve=0.8)
    hus_arms = (10, -10)
    hus_lean = 0.0
    hus_sq = 1.0
    hus_bob = 0.0
    hus_hat = (0, 0)
    bag_on = True
    bag_y = 0.0
    hus_ex = {}
    show_hus = True

    # walk in
    if t < 4.0:
        u = clamp((t - 2.0) / 2.0)
        hus_x = 900 - (900 - 615) * u
        if 0 < u < 1:
            hus_gait = (t * 11, 34, 26)
            hus_bob = abs(math.sin(t * 11)) * 8
            hus_arms = (-25 * math.sin(t * 11) + 10, 25 * math.sin(t * 11) - 10)
        if t < 2.0:
            show_hus = False
        hus_ex = dict(m=0.0, curve=0.8)
    else:
        hus_x = 615
    hx_ = hus_x
    # shock timeline
    tt = t - 4.0
    ex_w_use = dict(ex_w)
    ex_s_use = dict(ex_s)
    s_f = -1.0
    w_f = 1.0
    w_arms = (60, 68)
    s_arms = (-30, 30)
    s_extra = {}
    if t >= 4.0:
        hus_sq = 1 + 0.06 * math.sin(tt * 30) * math.exp(-tt * 3) if tt < 1.2 else 1.0
        bag_y = clamp((t - 4.1) * 3, 0, 1) ** 2 * 118 if t < 4.6 else 118
        if tt < 0.5:
            hus_ex = dict(eye=1.0 + tt * 1.6, pupil=0.55, m=0.4 + tt, mw=34, blush=0.0, brow=-8, browy=-8 * tt * 2)
        else:
            u = clamp((tt - 0.5) / 2.0)
            hus_ex = dict(eye=1.45, pupil=0.7, m=0.45, mw=62, brow=18 * u - 6 * (1 - u),
                          redden=u * 0.85, teeth=True, blush=0.0, sweat=0)
            hus_arms = (150 + 8 * math.sin(t * 12), -150 - 8 * math.sin(t * 12 + 1))
        if 4.0 <= t < 5.0:
            sh = math.exp(-(t - 4.0) * 3) * 7
            shake = (math.sin(t * 80) * sh, math.cos(t * 70) * sh)
        s_f = 0.7
        w_f = 0.6
        ex_w_use = dict(m=0.3, mw=28, eye=1.2, curve=0.0, blush=0.2, brow=-8)
        ex_s_use = dict(eye=1.25, pupil=0.7, m=0.1, brow=-12, sweat=min(4, int((tt) * 2)), curve=-0.4, blush=0.0)
        w_arms = (50, 70)
    else:
        # chatting
        talk = abs(math.sin(t * 7))
        ex_w_use = dict(m=0.0, mw=34, curve=0.9, blush=0.5)
        ex_s_use = dict(m=0.0, mw=30, curve=0.6)
        w_arms = (58 + 3 * math.sin(t * 3), 66)
        s_arms = (-20, 25 + 22 * math.sin(t * 6) * (1 if int(t * 1.3) % 2 == 1 else 0))

    # ===== scene 2 overrides
    st_x = 430.0
    st_gait = None
    st_jit = 0.0
    wife_bowl = True
    fist_lent = False
    hat_s = (0, 0)
    w_y = 0
    lent_burst_t = None
    hus_show_lean = 0.0
    if t >= 10.0:
        t2 = t - 10.0
        # stranger trembles
        st_jit = math.sin(t * 60) * 3.5 if t < 12.3 else 0
        s_f = 0.7
        ex_s_use = dict(eye=1.35, pupil=0.55, m=0.35 + 0.15 * math.sin(t * 40), mw=40, brow=-14, sweat=5 if t < 12.4 else 6,
                        curve=-0.5, blush=0.0)
        s_arms = (-8 + 10 * math.sin(t * 50), 8 + 10 * math.sin(t * 52))
        hat_s = (0, -14 * abs(math.sin(t * 9)) * (1 if t < 12.4 else 0))
        # husband approaches
        if t < 13.2:
            hus_x_ = 615 - 35 * smooth(t2 / 3.0)
            hx_ = hus_x_
            hus_gait = (t * 7, 18, 12)
            hus_bob = abs(math.sin(t * 7)) * 6
            hus_arms = (130 + 10 * math.sin(t * 9), -130 - 10 * math.sin(t * 9))
        else:
            hx_ = 580
        # grab at 12.0
        if 12.0 <= t < 12.5:
            u = (t - 12.0) / 0.5
            s_arms = (-40, 70 + 0)  # reach toward wife's bowl (right side)
            s_arms = (-30, 100 * math.sin(u * math.pi) + 20)
            if u > 0.5:
                fist_lent = True
        if t >= 12.5:
            fist_lent = True
            # run left
            u = t - 12.5
            st_x = 430 - (u ** 1.6) * 260 if u < 1.8 else 430 - (1.8 ** 1.6) * 260 - (u - 1.8) * 520
            st_gait = (t * 22, 46, 38)
            s_f = -1.0
            st_jit = 0
            s_arms = (-70, 80 + 20 * math.sin(t * 22)) if True else s_arms
            ex_s_use = dict(eye=1.3, pupil=0.6, m=0.7, mw=44, brow=-14, sweat=4, curve=-0.4, blush=0.0)
        # husband's reaction at 12.6: freeze with "!" and then chase at 14.2
        if t >= 13.2 and t < 14.2:
            hx_ = 580
            hus_gait = None
            hus_arms = (160, -160)
            hus_ex = dict(eye=1.5, pupil=0.6, m=0.8, mw=60, brow=20, redden=1.0, teeth=True, blush=0.0)
            hus_f = -1.0
        if t >= 14.2:
            u = t - 14.2
            hx_ = 580 - (u ** 1.5) * 330 if u < 1.4 else 580 - (1.4 ** 1.5) * 330 - (u - 1.4) * 580
            hus_gait = (t * 20, 44, 36)
            hus_bob = abs(math.sin(t * 20)) * 12
            hus_arms = (-60 * math.sin(t * 20), 60 * math.sin(t * 20))
            hus_arms = (120, -60 * math.sin(t * 20))
            hus_lean = -26
            hus_ex = dict(eye=1.3, pupil=0.7, m=0.8, mw=60, brow=20, redden=1.0, teeth=True, blush=0.0)
        # wife
        if t >= 12.0:
            ex_w_use = dict(m=0.9, mw=34, eye=1.35, brow=-12, curve=0.0, blush=0.0)
            w_arms = (150, -150) if t < 12.4 else (60, 70)
            w_f = 0.3 if t < 15 else 0.4
        if t >= 15.5:
            u = clamp((t - 15.5) / 0.8)
            ex_w_use = dict(m=0.0, curve=-0.3, brow=8 * (1 - u) - 6, blush=0.0)
            if t >= 17.5:
                ex_w_use = dict(m=0.0, curve=0.9, blush=0.5, eye=1.0)
            w_f = 0.0
            wob = math.sin((t - 15.5) * 3) * 6
            w_arms = (68 + 4 * math.sin(t * 5), 70)
            w_arms = (80, 90)  # holds bowl
        if 16.8 < t < 18.8:
            w_arms = (85, 90)

    # ------ draw: wife first (back), stranger, husband
    # floor lentils
    if t >= 12.2:
        a = clamp((t - 12.2) / 0.6)
        for i, (lx, ly) in enumerate(FLOOR_LENT):
            lentil(cv, lx, lerp(ly - 300, ly, a ** 2) if a < 1 else ly, 1.1, i)
    wif = person(cv, WIFE, wife["x"], wife["y"], SI, w_f, arms=w_arms, ex=ex_w_use,
                 bob=abs(math.sin(t * 3)) * 3, T=t, who="wife")
    bx, by = wif["hands"][1]
    if True:
        hb = (wif["hands"][0][0] + wif["hands"][1][0]) / 2
        hyb = (wif["hands"][0][1] + wif["hands"][1][1]) / 2
        if hyb < wif["head"][1] + 40:  # arms thrown up: bowl goes above her head, not over her face
            hyb = wif["head"][1] - wif["hr"][1] * 1.7
        bowl(cv, hb + 14, hyb + 8, 0.62, full=(t < 12.4))
    # stranger
    sp_x = st_x + st_jit
    skip_s = (t >= 12.5 and st_x < -190)
    if not skip_s:
        s_hat = hat_s
        sres = person(cv, STR, sp_x, GY - 10, SI, s_f, gait=st_gait, arms=s_arms, ex=ex_s_use,
                      bob=abs(math.sin(t * 22)) * 10 if st_gait else 0, hat=s_hat, T=t,
                      lean=-20 if st_gait else 0, fist=(False, fist_lent), who="stranger")
        if fist_lent:
            fx, fy = sres["hands"][1]
            for i in range(4):
                lentil(cv, fx + (i - 1.5) * 7, fy - 20 + (i % 2) * 5, 1.0, i)
        if t >= 12.0 and t < 12.7:
            u = (t - 12.0) / 0.7
            for i in range(14):
                a = i * 2.4
                lentil(cv, 330 + math.cos(a) * 130 * u, 940 + math.sin(a) * 40 * u - 240 * u * (1 - u) * 2 + 300 * u * u, 1.0, i)
    # husband
    if show_hus and hx_ < 880 and not (t >= 14.2 and hx_ < -200):
        hres = person(cv, HUS, hx_, GY, SI, hus_f if (t >= 4 or t < 2) else -1, gait=hus_gait, arms=hus_arms,
                      ex=hus_ex, bob=hus_bob, sq=hus_sq, lean=hus_lean, T=t, hat=hus_hat, who="husband")
        # grocery bag
        if t < 4.6 and t >= 2.0 or (t >= 4.6 and t < 13.0):
            hb2 = hres["hands"][0]
            if t < 4.1:
                bx2, by2 = hb2[0], hb2[1] + 6
            else:
                bx2, by2 = hb2[0] - 4, hb2[1] + 6 + bag_y if t < 4.6 else hb2[1] + 6 + 0
                if t >= 4.1:
                    bx2 = (hres["hands"][0][0] if t < 4.1 else 560 - 110 + 0)
                    bx2 = hus_x - 100 if t < 10 else hx_ - 100
                    by2 = GY - 70 - 0 + (0 if t > 4.6 else -(118 - bag_y) + 0)
            if t >= 4.1:
                bx2 = (hx_) - 105
                by2 = (GY - 60) - max(0, 118 - bag_y) if t < 4.6 else GY - 60
            cv.ball(bx2, by2, 34, 42, (210, 170, 110))
            cv.ball(bx2 - 8, by2 - 46, 14, 26, (80, 170, 80))
            cv.ball(bx2 + 10, by2 - 44, 12, 24, (230, 80, 80))
        if t >= 4.0 and t < 4.8:
            exclaim(cv, hx_ + 20, 700, 70, 4.3, t, "!")
        if t >= 5.2 and t < 10.0:
            steam(cv, hres["head"][0] - 70, hres["head"][1] - 8, t, -1)
            steam(cv, hres["head"][0] + 70, hres["head"][1] - 8, t, 1)
        if 13.2 <= t < 14.2:
            steam(cv, hres["head"][0] - 70, hres["head"][1] - 8, t, -1)
            steam(cv, hres["head"][0] + 70, hres["head"][1] - 8, t, 1)
            exclaim(cv, hx_ - 10, 720, 62, 13.3, t, "!")
        if 4.0 <= t < 10 and True:
            pass
    if 4.4 <= t < 8.0:
        bubble(cv, 215, 780, 215, 840, "?", 5.0, t, 100, 90) if t >= 5.0 else None
    if 14.3 <= t < 14.9:
        for i in range(5):
            puff(cv, 560 - i * 30 + 30, GY - 20 - i * 6, 30 + i * 8, 0.8 * (1 - (t - 14.3) / 0.6), (240, 224, 190))
    if 17.2 <= t < 20.0:
        bubble(cv, 215, 760, 215, 830, "?", 17.3, t, 100, 90)
    img = cv.img
    if shake != (0, 0):
        from PIL import ImageChops
        img = ImageChops.offset(img, int(shake[0] * S), int(shake[1] * S))
    return img


# =========================================================== SCENE 3 (chase)
def scene_chase(t):
    _, st = get_bg()
    t3 = t - 20.0
    scroll = t3 * 780
    img = st.render(scroll, t)
    cv = Cv(img)
    GY = 1130
    # stranger & husband
    ph = t * 15
    g = (ph, 46, 40)
    sx = 280 + 30 * math.sin(t3 * 1.3)
    hxx = 560 - t3 * 6 + 40 * math.sin(t3 * 0.9) - (22 if t3 > 4 else 0)
    jump = 0.0
    hat_off = (0, 0)
    # hen crossing (ahead of husband)
    if 5.0 <= t3 < 7.4:
        u = (t3 - 5.0) / 2.4
        hen_x = 800 - u * 720
        # husband jumps when hen at ~x=660 -> t3 ~ 5.4-6.0
        hen(cv, hen_x, GY + 18, t, -1, 1.0)
        if 5.55 < t3 < 6.35:
            jump = math.sin((t3 - 5.55) / 0.8 * math.pi) * 170
    ex_h = dict(eye=1.25, pupil=0.7, m=0.75, mw=58, brow=20, redden=0.9, teeth=True, blush=0.0, sweat=3)
    look_back = smooth((t3 - 3.0) / 0.3) * (1 - smooth((t3 - 4.6) / 0.3))
    s_f = -1 + 1.6 * look_back
    ex_s = dict(eye=1.35, pupil=0.6, m=0.8, mw=46, brow=-14, sweat=6, curve=-0.4, blush=0.0)
    ex_s["look"] = (0.8 * look_back, 0)
    # hat flies off husband 8.5-10.5
    hat_fly = 0.0
    if 7.8 <= t3 < 9.2:
        u = (t3 - 7.8) / 1.4
        hat_off = (-20 + 0 * u, -150 * math.sin(u * math.pi) * (1 if u < 0.5 else 1))
        hat_off = (-60 * u, -170 * math.sin(u * math.pi))
        if u > 0.9:
            hat_off = (-60 * u, -170 * math.sin(u * math.pi) * 0.2)
    # dust for both
    dust_run(cv, sx + 20, GY, t, 1, 9, 24)
    dust_run(cv, hxx + 20, GY - jump * 0 + 5, t + 0.3, 1, 9, 28)
    # lentil trail from stranger fist
    for i in range(16):
        age = (t * 1.8 + i / 16) % 1
        fx = sx - 60 + age * 520
        fy = GY - 220 + (age ** 2) * 330 + 15 * math.sin(i)
        fy = min(fy, GY + 35)
        lentil(cv, fx, fy, 1.1, i)
    sres = person(cv, STR, sx, GY, 1.0, s_f, gait=g, arms=(-70, 85 + 25 * math.sin(ph)), ex=ex_s,
                  bob=abs(math.sin(ph)) * 12, lean=-24, T=t, fist=(False, True), who="stranger")
    fx, fy = sres["hands"][1]
    for i in range(4):
        lentil(cv, fx + (i - 1.5) * 7, fy - 20 + (i % 2) * 5, 1.0, i)
    # sweat flying
    for i in range(5):
        age = (t * 2.2 + i / 5) % 1
        drop(cv, sres["head"][0] + 60 + age * 160, sres["head"][1] - 60 + age * 40 - 30 * math.sin(age * 3), 10)
    if jump <= 0:
        hy_ = GY
    else:
        hy_ = GY - jump
    hres = person(cv, HUS, hxx, hy_, 1.0, -1.0, gait=(ph + 1, 44, 36) if jump <= 0 else (1.3, 30, 60),
                  arms=(120, -60 * math.sin(ph)) if jump <= 0 else (170, -170), ex=ex_h,
                  bob=abs(math.sin(ph)) * 12, lean=-28, T=t, hat=hat_off, fist=(True, True), who="husband")
    if jump > 0:
        shadow(cv, hxx, GY, 120 - jump * 0.3)
    # speed lines
    rr = random.Random(int(t * 12))
    for i in range(4):
        y = rr.uniform(430, 900)
        x = rr.uniform(0, 720)
        cv.line((x, y), (x + rr.uniform(80, 200), y), 2.5, (255, 255, 255))
    if 9.8 <= t3 < 10.8:
        exclaim(cv, hxx - 60, 780, 56, 9.8, t, "!")
    return cv.img


# =========================================================== SCENE 4/5 (crowd)
CROWD = [
    (OLD, 125, 1105, 0.88, 1.0, "?!"),
    (AUNT, 290, 1165, 0.92, 1.0, "?!"),
    (BAKER, 445, 1115, 0.9, 1.0, "lentil?!"),
]


def crowd_pose(t, i, talking, wild):
    ph = t * (8 + i)
    if wild:
        arms = (150 + 25 * math.sin(ph), -(150 + 25 * math.cos(ph + i)))
        arms = (-(150 + 25 * math.sin(ph)), 150 + 25 * math.cos(ph + i)) if i == 1 else arms
    else:
        arms = (-14, 14)
    return arms


def scene_crowd(t):
    _, st = get_bg()
    img = st.render(780 * 12.0, t)
    cv = Cv(img)
    GY = 1135
    t4 = t - 32.0
    in5 = t >= 44.0
    t5 = t - 44.0
    # tiny stranger in the distance
    if t4 < 4.0:
        u = t4 / 4.0
        sx = 330 - u * 420
        person(cv, STR, sx, 960, 0.2, -1.0, gait=(t * 30, 40, 40), arms=(-70, 85), ex=dict(m=0.6, mw=40), T=t,
               shadow_on=False)
    # crowd
    wild_end = 7.5
    for i, (sp, cx, cy, sc, _, bub) in enumerate(CROWD):
        wild = (t4 < wild_end) and not in5
        talk_m = 0.0
        if wild:
            talk_m = 0.5 + 0.5 * math.sin(t * (9 + 2 * i))
        face = 0.7 if wild else 0.9
        arms = crowd_pose(t, i, True, wild)
        exs = dict(m=0.25 if wild else 0.0, mw=42, eye=1.2, brow=10 if wild else -4, curve=-0.2,
                   blush=0.2, teeth=False)
        if in5:
            # curious / aha
            aha = clamp((t5 - 3.5 - i * 1.2) / 0.4)
            exs = dict(m=0.45 if aha > 0 and aha < 1.0 else 0.0,
                       mw=26, eye=1.2 + 0.2 * aha, brow=-6, curve=0.5 if aha > 0.5 else -0.1, blush=0.3)
            arms = (-14, 14)
            if i == 2 and t5 < 3.5:
                arms = (-14, 150)  # scratching head
            if i == 0 and t5 > 3.0:
                arms = (-14, 14 + 20 * math.sin(t * 6)) if aha > 0.5 else arms
            if t5 > 3.5 + i * 1.2 and t5 > 6.5:
                arms = (-150 - 20 * math.sin(t * 7 + i), 150 + 20 * math.sin(t * 7 + i * 2))
        sh = abs(math.sin(t * 6 + i)) * 6 if (wild or (in5 and t5 > 6.5)) else 0
        sres = person(cv, sp, cx, cy, sc, 1.0 if i < 2 else 0.9, arms=arms, ex=exs, bob=sh, T=t, who=("old", "aunt", "baker")[i])
        if not in5:
            ts = [1.5, 2.3, 3.1][i]
            if t4 >= ts and t4 < 10.5:
                hxh, hyh = sres["head"]
                bubble(cv, hxh + 6, hyh - 150 * sc, hxh, hyh - 72 * sc, bub, ts, t, 140 if bub != "?!" else 112, 100)
        else:
            aha_t = 44 + 3.5 + i * 1.2
            if t >= aha_t:
                hxh, hyh = sres["head"]
                bubble(cv, hxh, hyh - 150 * sc, hxh, hyh - 72 * sc, "bulb", aha_t, t, 100, 100)
            elif t5 < 3.5:
                hxh, hyh = sres["head"]
                bubble(cv, hxh, hyh - 150 * sc, hxh, hyh - 72 * sc, "?", 44.0 + i * 0.3, t, 90, 90)
    # husband
    hx_f = 620
    ex_h = {}
    arms = (-14, 14)
    gait = None
    bob = 0.0
    sq = 1.0
    lean = 0.0
    finger = None
    hf = -1.0
    sc_h = 1.0
    if t4 < 1.4:
        u = t4 / 1.4
        hx_ = 900 - (900 - 610) * (1 - (1 - u) ** 2)
        gait = (t * 20, 44, 36)
        bob = abs(math.sin(t * 20)) * 10
        arms = (120, -60 * math.sin(t * 20))
        lean = -26
        ex_h = dict(eye=1.3, m=0.8, mw=58, brow=20, redden=1.0, teeth=True, blush=0.0)
        hxx = hx_
        dust_run(cv, hxx + 20, GY, t, 1, 8, 28)
    elif not in5:
        hxx = 610
        pant = 1.0 if t4 < 7 else 0.0
        if t4 < 1.9:
            lean = -26 + (t4 - 1.4) * 40
            for i in range(6):
                puff(cv, hxx + 30 + i * 36, GY - 10 - i * 4, 30 + i * 8, 0.8 * (1 - (t4 - 1.4) / 0.5),
                     (240, 224, 190))
        sq = 1 + 0.05 * math.sin(t * 14) * pant
        bob = -4 * pant
        arms = (-38, 38) if pant else (-14, 14)
        ex_h = dict(eye=1.1, m=0.5 * abs(math.sin(t * 7)) + 0.2 if pant else 0.0, mw=40, brow=6, redden=max(0.0, 1.0 - t4 / 8),
                    sweat=4 if pant else 0, blush=0.0, curve=0.0)
        if t4 > 7:
            arms = (-14, 150 - 120 * clamp((t4 - 8.5) / 0.5)) if False else (-14, 14)
        if t4 > 8.2 and t4 < 9.4:
            # adjust hat
            arms = (-14, 160)
        lean = lean
    else:
        hxx = 610
    if in5:
        u = smooth(t5 / 1.0)
        hxx = lerp(610, 580, u)
        ex_h = dict(eye=1.05, m=0.0, mw=44, brow=-5,
                    curve=0.5, blush=0.3, look=(-0.3, 0.1))
        arms = (-40, 168)
        finger = 1
        bob = abs(math.sin(t * 2)) * 3
        sc_h = 1.0 + 0.06 * u
    # halo glow when speaking
    if in5 and t5 > 1.0:
        a = clamp((t5 - 1.0) / 1.0)
        cv.soft(hxx, 900, 260, (255, 245, 170), 0.5 * a)
        for i in range(8):
            ang = t * 0.8 + i * math.tau / 8
            sparkle(cv, hxx + math.cos(ang) * 190, 930 + math.sin(ang) * 130, 14 + 6 * math.sin(t * 5 + i))
    hres = person(cv, HUS, hxx, GY + 10, sc_h, hf, gait=gait, arms=arms, ex=ex_h, bob=bob, sq=sq, lean=lean, T=t,
                  finger=finger, who="husband")
    if 1.4 <= t4 < 7 and not in5:
        pass
    if 8.0 < t4 < 9.5 and not in5:
        pass
    img = cv.img
    # camera zoom in scene 5
    if in5:
        z = 1.0 + 0.28 * smooth(t5 / 2.5)
        cx, cy = 480, 860
        cw, ch = W / z, H / z
        x0 = clamp(cx - cw / 2, 0, W - cw)
        y0 = clamp(cy - ch / 2, 0, H - ch)
        img = img.crop((int(x0 * S), int(y0 * S), int((x0 + cw) * S), int((y0 + ch) * S))).resize(
            (W * S, H * S), Image.BICUBIC)
    return img


# =========================================================== SCENE 6 (final card)
def scene_final(t):
    t6 = t - 54.0
    top, bot = (170, 90, 255), (255, 110, 160)
    cv = Cv(vgrad(W * S, H * S, top, bot))
    cx, cy = 360, 700
    for i in range(18):
        a0 = t * 0.25 + i * math.tau / 18
        a1 = a0 + math.tau / 36
        R = 1500
        cv.poly([(cx, cy), (cx + math.cos(a0) * R, cy + math.sin(a0) * R), (cx + math.cos(a1) * R, cy + math.sin(a1) * R)],
                (255, 255, 255) if False else lerpc(bot, (255, 210, 120), 0.28))
    cv.soft(cx, cy, 420, (255, 235, 180), 0.55)
    # falling lentils confetti
    r = random.Random(3)
    for i in range(70):
        x = r.uniform(0, W)
        sp = r.uniform(120, 300)
        y = (r.uniform(0, 1500) + t * sp) % 1500 - 120
        cv.ball(x + 18 * math.sin(t * 2 + i), y, 11, 8, LENT[i % 4], 0.7, 0.4)
    # characters
    GY = 1245
    b = lambda i, p=0.0: abs(math.sin(t * 5 + i + p)) * 22
    ex_happy = dict(m=0.7, mw=50, curve=0.9, blush=0.5, teeth=True, eye=1.1)
    person(cv, WIFE, 120, GY - b(1), 0.88, 0.4, arms=(-150 + 12 * math.sin(t * 8), 70), ex=ex_happy, T=t, who="wife")
    # stranger happy w/ lentils
    ss = person(cv, STR, 610, GY - b(2), 0.82, -0.4, arms=(-70, 160 + 12 * math.sin(t * 8)), ex=ex_happy, T=t,
                fist=(False, False), who="stranger")
    fx, fy = ss["hands"][1]
    for i in range(5):
        lentil(cv, fx + (i - 2) * 7, fy - 18 + (i % 2) * 5, 1.0, i)
    person(cv, HUS, 360, GY - b(0, 0.5), 0.98, 0.0, arms=(-150 + 12 * math.sin(t * 8), 150 - 12 * math.sin(t * 8)),
           ex=ex_happy, T=t, who="husband")
    return cv.img


# =========================================================== frame dispatch
def camzoom(img, z, cx, cy):
    if z <= 1.001:
        return img
    cw, ch = W / z, H / z
    x0 = clamp(cx - cw / 2, 0, W - cw)
    y0 = clamp(cy - ch / 2, 0, H - ch)
    return img.crop((int(x0 * S), int(y0 * S), int((x0 + cw) * S), int((y0 + ch) * S))).resize((W * S, H * S), Image.BICUBIC)


def iris_wipe(img, t):
    for B in LOCATION_CUTS:
        d = t - B
        if -0.3 <= d < 0.3:
            r = abs(d) / 0.3
            r = r * r * 1500
            mask = Image.new("L", img.size, 0)
            ImageDraw.Draw(mask).ellipse([(360 - r) * S, (700 - r) * S, (360 + r) * S, (700 + r) * S], fill=255)
            img = Image.composite(img, Image.new("RGB", img.size, (20, 10, 30)), mask)
    return img


def render_base(i):
    """i = frame on the final 30 s clock; the choreography runs on the old clock."""
    t = i / FPS
    if STYLE != "paper":
        LIPCLOCK["t"] = t
        if STYLE == "flat":
            begin_frame(i)
        return iris_wipe(_render_base(new_to_old(t)), t)
    # stop-motion: animation advances on twos (12 poses/s); captions & wipes stay at 24 fps
    i2 = i - i % 2
    key = (i2, _state.get("lip"))
    if _state.get("base_key") != key:
        begin_frame(i2)
        LIPCLOCK["t"] = i2 / FPS
        _state["base"] = paper_grain(_render_base(new_to_old(i2 / FPS)))
        _state["base_key"] = key
    return iris_wipe(_state["base"], t)


def _render_base(t):
    close = STYLE == "flat"  # tighter framing so the characters fill the vertical screen
    if t < 20:
        img = scene_interior(t)
        # snap zoom on the husband's shock, then ease back out
        snap = smooth((t - 4.3) / 0.15) - smooth((t - 6.0) / 1.0) if 4.3 <= t < 7.0 else 0.0
        zb = 1.2 if close else 1.0
        z = zb * (1 + 0.2 * snap)
        cx, cy = (380, 900) if close else (590, 760)
        cx, cy = lerp(cx, 590, snap), lerp(cy, 780, snap)
        return camzoom(img, z, cx, cy)
    if t < 32:
        img = scene_chase(t)
        return camzoom(img, 1.14, 420, 960) if close else img
    if t < 54:
        img = scene_crowd(t)
        return camzoom(img, 1.12, 380, 940) if close and t < 44 else img
    return scene_final(t)


# =========================================================== captions & final text
_cap_cache = {}


def wrap_lines(text, font, maxw, rtl):
    kw = dict(direction="rtl", language="ar") if rtl else {}
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if font.getlength(trial, **kw) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def make_caption(text, lang):
    key = (text, lang)
    if key in _cap_cache:
        return _cap_cache[key]
    rtl = lang == "ar"
    maxw = 590 * S
    chosen = None
    for size in range(70, 36, -2):
        fnt = font_cairo(size * S, 900) if rtl else font_fredoka(size * S, 700)
        lines = wrap_lines(text, fnt, maxw, rtl)
        if len(lines) <= 4:
            chosen = (fnt, lines, size)
            break
    if chosen is None:
        chosen = (fnt, lines, size)
    fnt, lines, size = chosen
    lh = int(size * (1.5 if rtl else 1.22) * S)
    pad = 26 * S
    bw = 664 * S
    bh = lh * len(lines) + pad * 2
    layer = Image.new("RGBA", (bw + 40 * S, bh + 40 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([24 * S, 28 * S, 24 * S + bw, 28 * S + bh], radius=36 * S, fill=(40, 20, 60, 90))
    d.rounded_rectangle([20 * S, 20 * S, 20 * S + bw, 20 * S + bh], radius=36 * S, fill=(255, 255, 255, 255),
                        outline=(255, 190, 60, 255), width=8 * S)
    kw = dict(direction="rtl", language="ar") if rtl else {}
    for k, ln in enumerate(lines):
        y = 20 * S + pad + lh * k + lh // 2
        d.text((20 * S + bw // 2, y), ln, font=fnt, fill=(52, 28, 92), anchor="mm", **kw)
    _cap_cache[key] = layer
    return layer


def apply_caption(img, t, lang):
    for (a, b, en, ar) in CAPS:
        if a <= t < b:
            text = ar if lang == "ar" else en
            layer = make_caption(text, lang)
            p = clamp((t - a) / 0.35)
            sc = 0.8 + 0.2 * ease_out_back(p) if p < 1 else 1.0
            op = clamp(p * 1.6)
            if sc != 1.0:
                nw, nh = int(layer.width * sc), int(layer.height * sc)
                layer = layer.resize((nw, nh), Image.BICUBIC)
            if op < 1:
                al = layer.getchannel("A").point(lambda v: int(v * op))
                layer.putalpha(al)
            x = (W * S - layer.width) // 2
            y = 14 * S
            img.paste(layer, (x, y), layer)
            break
    return img


_final_cache = {}


def final_text(img, t, lang):
    if t < 54.0:
        return img
    t6 = t - 54.0
    lines = FINAL[lang]
    rtl = lang == "ar"
    size = 112 if rtl else 82
    fnt = font_cairo(size * S, 1000) if rtl else font_fredoka(size * S, 700)
    kw = dict(direction="rtl", language="ar") if rtl else {}
    n = len(lines)
    lh = int(size * (1.38 if rtl else 1.2) * S)
    cy0 = 700 * S - (lh * n) // 2 + lh // 2
    layer = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k, (ln, col) in enumerate(lines):
        p = ease_out_back((t6 - 0.4 - k * 0.45) / 0.35)
        if p <= 0:
            continue
        y = cy0 + lh * k
        sz = size
        # draw into small layer then scale for pop
        tmp = Image.new("RGBA", (2 * W * S, lh + 40 * S), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        mid = tmp.height // 2
        td.text((W * S + 6 * S, mid + 8 * S), ln, font=fnt, fill=(60, 20, 90, 255), anchor="mm",
                stroke_width=14 * S, stroke_fill=(60, 20, 90, 255), **kw)
        td.text((W * S, mid), ln, font=fnt, fill=col + (255,), anchor="mm", stroke_width=12 * S,
                stroke_fill=(120, 40, 160, 255) if col[2] > 200 else (200, 80, 20, 255), **kw)
        td.text((W * S, mid), ln, font=fnt, fill=col + (255,), anchor="mm", **kw)
        # fit width
        bbox = tmp.getbbox()
        if bbox and (bbox[2] - bbox[0]) > 650 * S:
            f2 = 650 * S / (bbox[2] - bbox[0])
            tmp = tmp.resize((int(tmp.width * f2), int(tmp.height * f2)), Image.LANCZOS)
        if p != 1:
            tmp = tmp.resize((max(2, int(tmp.width * p)), max(2, int(tmp.height * p))), Image.BICUBIC)
        layer.alpha_composite(tmp.crop((max(0,(tmp.width-W*S)//2),0,max(0,(tmp.width-W*S)//2)+min(W*S,tmp.width),tmp.height)), (max(0,(W*S-tmp.width)//2), y - tmp.height // 2))
    img.paste(layer, (0, 0), layer)
    return img


def compose(i, lang):
    base = _cur_base
    img = base.copy()
    t = i / FPS
    img = final_text(img, new_to_old(t), lang)
    img = apply_caption(img, t, lang)
    return img.reduce(S)


_cur_base = None


import os
_HERE = os.path.dirname(os.path.abspath(__file__))


def frame(i, lang):
    """final 720x1280 RGB frame for one language (lip-sync follows that language's voices)"""
    global _cur_base
    p = os.path.join(_HERE, f"lip_{lang}.npz")
    if _state.get("lip") != lang:
        cache = _state.setdefault("lipdata", {})
        if lang not in cache:
            set_lip(p if os.path.exists(p) else None)
            cache[lang] = dict(LIP)
        LIP.clear()
        LIP.update(cache[lang])
        _state["lip"] = lang
    _cur_base = render_base(i)
    return compose(i, lang)


def frames(i):
    return frame(i, "en"), frame(i, "ar")
