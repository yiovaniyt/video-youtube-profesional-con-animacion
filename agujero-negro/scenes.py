import math, numpy as np, skia
from engine import *
import engine as E
from timing import lk, DUR, LEAD, W, H

R_ = np.random.default_rng(42)

# =====================================================================
# Scene 0 — Hook
def s0(c, t):
    d = DUR[0]
    tn = lk(0, 'negro'); tt = lk(0, 'Esto')
    R = loglerp(6, 105, ease(t / (tt + 1)))
    by = lerp(540, 420, ease((t - tt + 0.5) / 2.0))
    disk = sstep(tn - 0.3, tn + 2.5, t)
    arr = E.bh_frame(t, 960, by, R, tcx=1400 + 14 * t, tcy=1000 + 4 * t, zoom=1.0 + 0.012 * t,
                     disk=disk, k=0.19, roll=-0.1, gain=0.95)
    np_to_canvas(c, arr)
    text_anim(c, 'EN ALGÚN LUGAR DE LA VÍA LÁCTEA', 960, 960, 26, t, 1.2, lk(0, 'Frente') + 0.3, 'semi', (0.85, 0.88, 1.0), track=0.35)
    # title
    a = fade(t, tt - 0.2, d + 1, 0.9, 0.5)
    if a > 0:
        k = eout((t - tt + 0.2) / 1.2)
        s = 1.06 - 0.06 * k
        c.save(); c.translate(960, 830); c.scale(s, s)
        text(c, '¿QUÉ PASARÍA SI CAYERAS', 0, 0, 84, 'black', WHITE, a, track=0.02)
        text(c, 'EN UN AGUJERO NEGRO?', 0, 100, 84, 'black', ACC, a, track=0.02, glow=0.35)
        c.restore()
        w = 520 * eout((t - tt) / 1.4)
        line(c, 960 - w, 760 - 52, 960 + w, 760 - 52, WHITE, a * 0.35, 1.5)

# =====================================================================
# Scene 1 — Birth of a black hole
SN_N = 1100
SN_ANG = R_.uniform(0, 2 * math.pi, SN_N)
SN_SP = R_.uniform(120, 900, SN_N) * (0.4 + 0.6 * R_.random(SN_N))
SN_SZ = R_.uniform(1.2, 4.5, SN_N)
SN_HUE = R_.random(SN_N)

def star_body(c, x, y, R, t, core, mid, edge, glowc, ga=1.0):
    glow_dot(c, x, y, R * 3.2, glowc, 0.55 * ga)
    glow_dot(c, x, y, R * 1.6, glowc, 0.6 * ga)
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x - R * 0.12, y - R * 0.12), R * 1.08, [col(core), col(mid), col(edge)], [0, 0.62, 1]))
    c.drawCircle(x, y, R, p)
    c.save()
    path = skia.Path(); path.addCircle(x, y, R)
    c.clipPath(path, doAntiAlias=True)
    ns = skia.PerlinNoiseShader.MakeFractalNoise(0.018 * 230 / max(R, 20), 0.018 * 230 / max(R, 20), 4, 3.0)
    ns = ns.makeWithLocalMatrix(skia.Matrix.Translate(t * 9, t * 5))
    q = skia.Paint(AntiAlias=True); q.setShader(ns); q.setBlendMode(skia.BlendMode.kOverlay); q.setAlphaf(0.55)
    c.drawCircle(x, y, R, q)
    c.restore()

def s1(c, t):
    d = DUR[1]
    t_v = lk(1, 'veinte'); t_sol = lk(1, 'Sol'); t_comb = lk(1, 'combustible', end=True)
    t_ac = lk(1, 'acaba'); t_col = lk(1, 'colapsa'); t_sn = lk(1, 'supernova'); t_q = lk(1, 'queda'); t_imp = lk(1, 'imparable')
    shake = 0
    if t_sn < t < t_sn + 1.5:
        shake = 14 * (1 - (t - t_sn) / 1.5)
    sx = shake * math.sin(t * 91); sy = shake * math.cos(t * 77)
    if t < t_q - 0.3:
        draw_stars(c, 2900 - 10 * t, 700 + 3 * t, 1.05)
    c.save(); c.translate(sx, sy)
    x, y = 960, 540
    if t < t_col + 0.7:
        red = ease((t - t_ac) / 3.0)
        R = 220 + 70 * red + 6 * math.sin(t * 1.3)
        kcol = ease((t - t_col) / 0.65)
        R = R * (1 - kcol) + 4 * kcol
        core = (lerp(1, 1, red), lerp(1, 0.85, red), lerp(1, 0.6, red))
        mid = (lerp(0.75, 1.0, red), lerp(0.85, 0.45, red), lerp(1.0, 0.18, red))
        edge = (lerp(0.25, 0.6, red), lerp(0.4, 0.1, red), lerp(0.85, 0.03, red))
        gc = (lerp(0.45, 1.0, red), lerp(0.65, 0.35, red), lerp(1.0, 0.1, red))
        star_body(c, x, y, R, t, core, mid, edge, gc, 1 + kcol)
        # inward arrows during collapse
        a = fade(t, t_col - 0.8, t_col + 0.6, 0.3, 0.3)
        for i in range(12):
            an = i / 12 * 2 * math.pi + 0.2
            r0 = 420 - 60 * ((t * 2) % 1); r1 = r0 - 90
            arrow(c, x + math.cos(an) * r0, y + math.sin(an) * r0, x + math.cos(an) * r1, y + math.sin(an) * r1, WHITE, a * 0.8, 3, 16)
        text_anim(c, 'COLAPSO', 960, 960, 54, t, t_col - 0.6, t_sn - 0.1, 'black', WHITE, track=0.3)
    # comparisons
    callout(c, x + 160, y - 150, 1350, 260, '≥ 20 VECES', 'LA MASA DEL SOL', t, t_v - 0.2, t_comb + 0.4)
    a = fade(t, t_sol - 0.1, t_comb + 0.4, 0.4, 0.5)
    if a > 0:
        glow_dot(c, 1540, 760, 40, (1, 0.8, 0.3), a); circle(c, 1540, 760, 9, (1, 0.92, 0.6), a)
        text(c, 'SOL', 1540, 820, 26, 'semi', (1, 0.85, 0.5), a, track=0.25)
        text(c, '(a escala)', 1540, 852, 20, 'med', WHITE, a * 0.7)
    text_anim(c, 'MILLONES DE AÑOS', 960, 965, 30, t, lk(1, 'Durante') - 0.1, t_ac - 0.2, 'semi', (0.8, 0.9, 1.0), track=0.4)
    text_anim(c, 'SE ACABA EL COMBUSTIBLE', 960, 965, 30, t, t_ac - 0.1, t_col - 0.8, 'semi', (1, 0.6, 0.35), track=0.3)
    # supernova
    if t > t_sn - 0.05:
        ts = t - t_sn
        if t > t_q - 0.6:
            # black hole remains
            k = sstep(t_q - 0.6, t_q + 0.8, t)
            Rb = lerp(20, 70, ease((t - t_q + 0.6) / (d - t_q)))
            arr = E.bh_frame(t, 960, 540, Rb, tcx=2600, tcy=900, zoom=1.0, disk=0, lens=1.6, bloom=False)
            np_to_canvas(c, arr, k)
        # remnant nebula glow
        na = clamp(1 - ts / 9) * sstep(0, 0.3, ts)
        glow_dot(c, x, y, 200 + 380 * eout(ts / 6), (0.9, 0.35, 0.55), na * 0.6)
        glow_dot(c, x, y, 120 + 300 * eout(ts / 5), (0.35, 0.6, 1.0), na * 0.5)
        # shockwave
        rr = 1600 * eout(ts / 3.5)
        sa = clamp(1 - ts / 3.5)
        circle(c, x, y, rr, (0.85, 0.9, 1.0), sa * 0.9, fill=False, w=6, blur=4)
        circle(c, x, y, rr * 0.92, (1, 0.6, 0.3), sa * 0.5, fill=False, w=14, blur=10)
        # debris
        pa = clamp(1 - ts / 6)
        if pa > 0:
            dist = SN_SP * (1 - np.exp(-ts * 0.9)) * 1.4
            px = x + np.cos(SN_ANG) * dist; py = y + np.sin(SN_ANG) * dist
            for hb, cc in ((0.33, (1, 0.75, 0.45)), (0.66, (0.6, 0.8, 1.0)), (1.01, (1, 0.45, 0.6))):
                m = (SN_HUE < hb) & (SN_HUE >= hb - 0.34)
                pts = [skia.Point(float(a_), float(b_)) for a_, b_ in zip(px[m], py[m])]
                p = skia.Paint(AntiAlias=True, Color4f=col(cc, pa), StrokeWidth=3.0, StrokeCap=skia.Paint.kRound_Cap)
                p.setBlendMode(skia.BlendMode.kPlus)
                c.drawPoints(skia.Canvas.kPoints_PointMode, pts, p)
        # flash
        fa = math.exp(-ts * 2.2) * sstep(-0.05, 0.05, ts)
        if fa > 0.003:
            glow_dot(c, x, y, 900, (1, 1, 1), fa)
            c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color4f=col((1, 0.97, 0.9), fa * 0.85)))
        text_anim(c, 'SUPERNOVA', 960, 975, 96, t, t_sn + 0.15, t_q - 0.2, 'black', WHITE, track=0.25, glow=0.6)
    c.restore()
    text_anim(c, 'GRAVEDAD IMPARABLE', 960, 940, 64, t, t_imp - 1.2, d + 0.5, 'black', WHITE, track=0.12, glow=0.25)
    chapter(c, t, '01', 'EL NACIMIENTO')

# =====================================================================
# Scene 2 — Accretion disk
def s2(c, t):
    d = DUR[2]
    R = lerp(105, 185, ease(t / d))
    tdef = lk(2, 'deforma')
    lens = lerp(1.25, 1.75, ease((t - tdef) / 2.5))
    arr = E.bh_frame(t + 20, 960, 540 - 10 * ease(t / d), R, tcx=1900 - 18 * t, tcy=1300, zoom=1.0 + 0.01 * t,
                     disk=1.0, k=lerp(0.19, 0.24, t / d), roll=lerp(-0.14, -0.04, t / d), lens=lens, gain=1.0)
    np_to_canvas(c, arr)
    bx, by = 960, 540
    callout(c, bx - 3.0 * R, by + 0.12 * R, 330, 820, 'MILLONES DE °C', 'GAS Y POLVO A TODA VELOCIDAD', t, lk(2, 'millones') - 0.3, lk(2, 'Brilla') - 0.2, ACC, 'left')
    callout(c, bx + 2.6 * R, by + 0.06 * R, 1590, 250, 'MÁS QUE MIL SOLES', 'BRILLO DEL DISCO', t, lk(2, 'Brilla') - 0.1, tdef - 0.3, ACC, 'right')
    text_anim(c, 'LENTE GRAVITACIONAL', 960, 960, 56, t, tdef + 0.2, d + 0.6, 'black', WHITE, track=0.18, glow=0.2)
    text_anim(c, 'LA GRAVEDAD DOBLA LA LUZ', 960, 1010, 26, t, lk(2, 'gravedad') - 0.2, d + 0.6, 'semi', ACC, track=0.3)
    chapter(c, t, '02', 'EL DISCO DE ACRECIÓN')

# =====================================================================
# Scene 3 — Time dilation
def clock(c, x, y, r, secs, a=1.0, color=WHITE, accent=ACC, ticks=True):
    if a <= 0: return
    p = skia.Paint(AntiAlias=True, Color4f=col((0.02, 0.03, 0.06), 0.7 * a))
    c.drawCircle(x, y, r, p)
    circle(c, x, y, r, color, a * 0.9, fill=False, w=max(2, r * 0.025))
    if ticks:
        for i in range(60):
            an = i / 60 * 2 * math.pi
            l = r * (0.12 if i % 5 == 0 else 0.05)
            line(c, x + math.sin(an) * (r * 0.9 - l), y - math.cos(an) * (r * 0.9 - l), x + math.sin(an) * r * 0.9, y - math.cos(an) * r * 0.9,
                 color, a * (0.9 if i % 5 == 0 else 0.45), max(1.2, r * (0.018 if i % 5 == 0 else 0.008)))
    am = secs / 3600 * 2 * math.pi
    line(c, x, y, x + math.sin(am) * r * 0.55, y - math.cos(am) * r * 0.55, color, a, max(2, r * 0.035))
    an = secs / 60 * 2 * math.pi
    line(c, x - math.sin(an) * r * 0.15, y + math.cos(an) * r * 0.15, x + math.sin(an) * r * 0.82, y - math.cos(an) * r * 0.82, accent, a, max(1.5, r * 0.018), glow=0.4)
    circle(c, x, y, max(3, r * 0.04), accent, a)

def tick_secs(t):
    s = math.floor(t); f = t - s
    return s + eout(min(1.0, f / 0.18))

def s3(c, t):
    d = DUR[3]
    bx, by, R = 1340, 560, 92
    arr = E.bh_frame(t + 40, bx, by, R, tcx=800 + 8 * t, tcy=1500, zoom=1.0, disk=1.0, k=0.2, roll=-0.08, gain=0.9)
    np_to_canvas(c, arr)
    t_am = lk(3, 'amigos'); t_roja = lk(3, 'roja'); t_nun = lk(3, 'nunca')
    # left glass panel: your clock
    pa = fade(t, 0.4, d + 1, 0.8, 0.5)
    if pa > 0:
        rect = skia.RRect.MakeRectXY(skia.Rect(90, 190, 700, 900), 28, 28)
        c.drawRRect(rect, skia.Paint(AntiAlias=True, Color4f=col((0.03, 0.04, 0.08), 0.62 * pa)))
        c.drawRRect(rect, skia.Paint(AntiAlias=True, Color4f=col(WHITE, 0.18 * pa), Style=skia.Paint.kStroke_Style, StrokeWidth=1.5))
        text(c, 'TU RELOJ', 395, 270, 30, 'xbold', WHITE, pa, track=0.3)
        secs = tick_secs(t) + 0
        clock(c, 395, 545, 200, secs, pa)
        s = int(t)
        text(c, f'00:{s // 60:02d}:{s % 60:02d}', 395, 830, 44, 'semi', ACC, pa, track=0.1)
        text(c, 'EL TIEMPO PASA NORMAL PARA TI', 395, 875, 18, 'med', WHITE, pa * 0.7, track=0.2)
    # probe falling, as seen by distant friends
    dd = 470 * math.exp(-0.16 * t) + R * 1.18
    ang = math.radians(-148)
    px, py = bx + math.cos(ang) * dd * 1.0, by + math.sin(ang) * dd * 0.62
    rate = max(0.0, 1 - (R * 1.18) / dd) ** 0.5 if dd > R * 1.18 else 0
    rate = (dd - R * 1.18) / (470 + 0.0)
    rate = min(1.0, rate * 1.25) ** 0.6
    redk = clamp(1 - rate) if t > t_am - 2 else clamp(1 - rate) * 0.5
    fadek = 1 - sstep(t_roja, t_roja + 5, t) * 0.85
    pc = (1.0, lerp(0.95, 0.25, redk), lerp(0.9, 0.1, redk))
    # trail
    for k in range(14):
        tt = t - k * 0.12
        if tt < 0: break
        d2 = 470 * math.exp(-0.16 * tt) + R * 1.18
        glow_dot(c, bx + math.cos(ang) * d2, by + math.sin(ang) * d2 * 0.62, 14 - k * 0.7, pc, 0.25 * fadek * (1 - k / 14))
    glow_dot(c, px, py, 44, pc, 0.8 * fadek)
    circle(c, px, py, 6, (1, lerp(1, 0.6, redk), lerp(1, 0.5, redk)), fadek)
    # friends' view of your clock (slows)
    fa = fade(t, t_am - 0.3, d + 1, 0.6, 0.5)
    if fa > 0:
        # integrate observed seconds
        n = int(t * 20); obs = 0.0
        for i in range(n):
            tt = i / 20
            dd_ = 470 * math.exp(-0.16 * tt) + R * 1.18
            rr = min(1.0, ((dd_ - R * 1.18) / 470) * 1.25) ** 0.6
            obs += rr / 20
        cx_, cy_ = 1640, 250
        clock(c, cx_, cy_, 82, obs, fa * fadek + fa * 0.3 * (1 - fadek), WHITE, pc, ticks=True)
        line(c, px + 20, py - 10, cx_ - 70, cy_ + 50, WHITE, fa * 0.35, 1.2)
        text(c, 'LO QUE VEN TUS AMIGOS', cx_, cy_ - 108, 22, 'semi', WHITE, fa, track=0.25)
        factor = 1 / max(rate, 1e-3)
        text(c, f'×{factor:,.1f}'.replace(',', ' ') if factor < 1000 else '×∞', cx_, cy_ + 135, 40, 'xbold', pc, fa)
        text(c, 'MÁS LENTO', cx_, cy_ + 170, 18, 'med', WHITE, fa * 0.7, track=0.3)
    text_anim(c, 'PARA ELLOS, NUNCA TERMINAS DE CAER', 1180, 985, 40, t, t_nun - 0.2, d + 0.6, 'black', WHITE, track=0.06, glow=0.2)
    chapter(c, t, '03', 'EL TIEMPO SE DOBLA')

# =====================================================================
# Scene 4 — Event horizon
FR = np.array([1.0, 1.12, 1.3, 1.6, 2.0, 2.6, 3.4, 4.4, 5.6, 7.0, 8.6, 10.5])
def funnel_y(r):
    return 2.4 * np.sqrt(np.maximum(r - 1, 0)) - 7.8

def s4(c, t):
    d = DUR[4]
    t_cur = lk(4, 'curioso') - 0.6
    a1 = 1 - sstep(t_cur, t_cur + 0.8, t)
    a2 = sstep(t_cur, t_cur + 0.8, t)
    draw_stars(c, 3300 + 6 * t, 1700, 1.0, 0.55)
    if a1 > 0:
        yaw = 0.06 * t + 0.4; tilt = 0.62; cd = 25
        cy = 470
        # radial lines
        rs = np.linspace(1, 10.5, 40)
        for i in range(48):
            an = i / 48 * 2 * math.pi
            pts = np.stack([rs * math.cos(an), funnel_y(rs), rs * math.sin(an)], -1)
            sx, sy, z = project(pts, cd, tilt, yaw, 900, 960, cy)
            polyline(c, sx, sy, CYAN, a1 * 0.33, 1.3)
        th = np.linspace(0, 2 * math.pi, 160)
        for r in FR[1:]:
            pts = np.stack([r * np.cos(th), np.full_like(th, funnel_y(np.array(r))), r * np.sin(th)], -1)
            sx, sy, z = project(pts, cd, tilt, yaw, 900, 960, cy)
            polyline(c, sx, sy, CYAN, a1 * (0.25 + 0.35 * (r < 3)), 1.3)
        # horizon
        pts = np.stack([np.cos(th), np.full_like(th, funnel_y(np.array(1.0))), np.sin(th)], -1)
        sx, sy, z = project(pts, cd, tilt, yaw, 900, 960, cy)
        path = skia.Path(); path.moveTo(float(sx[0]), float(sy[0]))
        for a_, b_ in zip(sx[1:], sy[1:]): path.lineTo(float(a_), float(b_))
        path.close()
        c.drawPath(path, skia.Paint(AntiAlias=True, Color4f=col((0, 0, 0), a1)))
        hk = sstep(lk(4, 'horizonte') - 0.2, lk(4, 'horizonte') + 0.8, t)
        polyline(c, sx, sy, ACC, a1 * (0.4 + 0.6 * hk), 3 + 2 * hk, glow=0.8 * hk)
        # probe spiral
        tp = clamp(t / (lk(4, 'imposible') + 0.5))
        pr = lerp(10, 1.05, ease(tp) ** 0.8)
        pan = 1.5 + tp * 7
        pp = np.array([[pr * math.cos(pan), float(funnel_y(np.array(pr))), pr * math.sin(pan)]])
        qx, qy, _ = project(pp, cd, tilt, yaw, 900, 960, cy)
        glow_dot(c, qx[0], qy[0], 36, (1, 0.95, 0.8), a1 * 0.9); circle(c, qx[0], qy[0], 5, WHITE, a1)
        # horizon callout point: right-most point of horizon on screen
        j = int(np.argmax(sx))
        if a1 > 0.01:
            callout(c, sx[j], sy[j], 1430, 330, 'HORIZONTE DE EVENTOS', 'EL PUNTO DE NO RETORNO', t, lk(4, 'horizonte') + 0.2, t_cur + 0.3, ACC, 'left')
        ta = fade(t, lk(4, 'escapar') - 0.2, t_cur + 0.4, 0.5, 0.4) * a1
        text(c, 'PARA ESCAPAR:', 960, 900, 28, 'semi', WHITE, ta, track=0.3)
        text(c, 'MÁS RÁPIDO QUE LA LUZ', 960, 960, 56, 'black', WHITE, ta, track=0.08)
        ia = fade(t, lk(4, 'imposible') - 0.1, t_cur + 0.4, 0.25, 0.4) * a1
        if ia > 0:
            s = 1 + 0.25 * (1 - eout((t - lk(4, 'imposible') + 0.1) / 0.4))
            c.save(); c.translate(960, 1035); c.scale(s, s)
            text(c, '×  IMPOSIBLE', 0, 0, 44, 'black', RED, ia, track=0.2, glow=0.4)
            c.restore()
    if a2 > 0:
        bx, by, Rb = 520, 560, 175
        bh_simple(c, bx, by, Rb, t, a2)
        circle(c, bx, by, Rb * 1.0, ACC, a2 * 0.9, fill=False, w=3, dash=[14, 10])
        text(c, 'HORIZONTE', bx, by + Rb + 70, 24, 'semi', ACC, a2, track=0.3)
        dists = [1220, 930, 690, 480, 330, 235, 120]
        t0 = t_cur + 1.6
        for i, dx in enumerate(dists):
            ti = t0 + i * 0.5
            fa = sstep(ti, ti + 0.5, t) * a2
            if fa <= 0: continue
            x = bx + dx; y = by
            if dx < 140:
                x = bx + 70; y = by
            ratio = Rb / dx
            spread = math.pi * max(0.0, 1 - ratio ** 1.15) if dx > Rb else 0.18 * math.pi
            spread = max(spread, 0.12 * math.pi)
            n = 9
            inside = dx <= Rb * 1.02
            cc = RED if inside else (ACC if dx < 400 else CYAN)
            for k in range(n):
                an = math.pi + (k / (n - 1) - 0.5) * 2 * spread * 0.98
                L = 62 * (0.4 + 0.6 * eout((t - ti) / 0.7))
                arrow(c, x, y, x + math.cos(an) * L, y + math.sin(an) * L, cc, fa * 0.95, 2.4, 11)
            circle(c, x, y, 5, WHITE, fa)
        la = fade(t, t0 + 0.3, d + 1, 0.5, 0.5)
        text(c, 'LEJOS: CUALQUIER DIRECCIÓN', bx + 1080, by - 120, 22, 'semi', CYAN, la, track=0.15)
        tc = lk(4, 'caminos') - 0.3
        ca = fade(t, tc, d + 1, 0.5, 0.5)
        text(c, 'TODOS LOS CAMINOS', bx + 380, by + 300, 40, 'black', WHITE, ca, track=0.06)
        text(c, 'APUNTAN HACIA ADENTRO', bx + 380, by + 350, 40, 'black', RED, ca, track=0.06, glow=0.3)
        text_anim(c, 'NO HAY MURO.  NO HAY ALARMA.', 1130, 230, 40, t, lk(4, 'muro') - 0.2, tc - 0.2, 'black', WHITE, track=0.08)
    chapter(c, t, '04', 'EL HORIZONTE DE EVENTOS')

# =====================================================================
# Scene 5 — Spaghettification
ST_N = 260
ST_X = R_.uniform(0, W, ST_N); ST_Y0 = R_.uniform(0, H, ST_N); ST_SP = R_.uniform(0.4, 1.0, ST_N)

def capsule(c, x0, y0, x1, y1, w, color_top, color_bot, a, outline=True):
    p = skia.Paint(AntiAlias=True, StrokeWidth=w, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap)
    if outline:
        o = skia.Paint(p); o.setStrokeWidth(w + 5); o.setColor4f(col((0.35, 0.38, 0.45), a)); c.drawLine(x0, y0, x1, y1, o)
    p.setShader(skia.GradientShader.MakeLinear([(x0 - w, y0), (x0 + w, y0)], [col(color_top, a), col(color_bot, a)]))
    c.drawLine(x0, y0, x1, y1, p)

def astronaut(c, x, y, s, sx, sy, a=1.0, rot=0.0):
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * sx, s * sy)
    wt, gr = (0.98, 0.98, 1.0), (0.66, 0.70, 0.78)
    # backpack
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-60, -98, 60, 42), 22, 22), skia.Paint(AntiAlias=True, Color4f=col((0.42, 0.45, 0.52), a)))
    # legs
    for sgn in (-1, 1):
        capsule(c, sgn * 24, 28, sgn * 34, 92, 36, wt, gr, a)
        capsule(c, sgn * 34, 92, sgn * 30, 148, 34, wt, gr, a)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(sgn * 30 - 22, 140, sgn * 30 + 22, 172), 12, 12), skia.Paint(AntiAlias=True, Color4f=col((0.3, 0.32, 0.38), a)))
    # arms (floating up)
    for sgn in (-1, 1):
        capsule(c, sgn * 46, -70, sgn * 92, -40, 30, wt, gr, a)
        capsule(c, sgn * 92, -40, sgn * 112, -92, 28, wt, gr, a)
        circle(c, sgn * 113, -100, 17, (0.82, 0.84, 0.9), a)
    # torso
    tp = skia.Paint(AntiAlias=True)
    tp.setShader(skia.GradientShader.MakeLinear([(-50, 0), (50, 0)], [col(wt, a), col(gr, a)]))
    rr = skia.RRect.MakeRectXY(skia.Rect(-52, -96, 52, 42), 34, 34)
    c.drawRRect(rr, skia.Paint(AntiAlias=True, Color4f=col((0.35, 0.38, 0.45), a), Style=skia.Paint.kStroke_Style, StrokeWidth=5))
    c.drawRRect(rr, tp)
    # chest panel
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-26, -58, 26, -18), 8, 8), skia.Paint(AntiAlias=True, Color4f=col((0.28, 0.3, 0.36), a)))
    for i, cc in enumerate([(1, 0.3, 0.25), (0.3, 1, 0.5), (0.3, 0.7, 1)]):
        circle(c, -14 + i * 14, -38, 4.5, cc, a)
    # helmet
    hp = skia.Paint(AntiAlias=True)
    hp.setShader(skia.GradientShader.MakeRadial((-14, -150), 70, [col(wt, a), col(gr, a)]))
    circle(c, 0, -132, 54, (0.35, 0.38, 0.45), a)
    c.drawCircle(0, -132, 51, hp)
    vp = skia.Paint(AntiAlias=True)
    vp.setShader(skia.GradientShader.MakeLinear([(0, -160), (0, -104)], [col((0.95, 0.7, 0.3), a), col((0.08, 0.1, 0.2), a)], [0.0, 0.55]))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-38, -158, 38, -106), 22, 22), vp)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-26, -152, -6, -142), 5, 5), skia.Paint(AntiAlias=True, Color4f=col(WHITE, 0.55 * a)))
    c.restore()

def s5(c, t):
    d = DUR[5]
    t_pies = lk(5, 'pies'); t_cab = lk(5, 'cabeza'); t_fz = lk(5, 'fuerza')
    t_est = lk(5, 'estiras'); t_com = lk(5, 'comprimes'); t_fid = lk(5, 'fideo'); t_sp = lk(5, 'espaguetificación'); t_peq = lk(5, 'pequeño')
    # falling streaks (stars streaming up)
    speed = lerp(250, 1400, ease(t / d))
    p = skia.Paint(AntiAlias=True, StrokeWidth=1.6, StrokeCap=skia.Paint.kRound_Cap)
    dist = 250 * t + 0.5 * (1400 - 250) / d * t * t * 0.6
    for i in range(ST_N):
        yy = (ST_Y0[i] - dist * ST_SP[i]) % (H + 200) - 100
        L = speed * ST_SP[i] * 0.045
        p.setColor4f(col((0.85, 0.9, 1.0), 0.25 + 0.5 * ST_SP[i]))
        c.drawLine(ST_X[i], yy, ST_X[i], yy + L, p)
    # black hole below
    pull = ease(t / d)
    bh_simple(c, 960, 1780 - 200 * pull, 760 + 120 * pull, t, 1.0)
    # astronaut
    ks = ease((t - t_est) / 3.0)
    ks2 = ease((t - t_sp) / 3.5)
    sy = 1 + 0.8 * ks + 1.1 * ks2
    sx = 1 - 0.4 * ks - 0.4 * ks2
    cx, cy = 960, 470 + 20 * math.sin(t * 0.8)
    s = 0.85
    rot = 0.06 * math.sin(t * 0.6) * (1 - ks)
    fil = sstep(t_sp + 1.5, t_sp + 4.0, t)
    astronaut(c, cx, cy - 10 * (sy - 1), s, sx, sy, 1 - fil, rot)
    if fil > 0:
        L = 900 * (0.7 + 0.3 * fil)
        line(c, cx, cy - L / 2, cx, cy + L / 2, (1, 0.85, 0.6), fil, 6, glow=0.9)
        glow_dot(c, cx, cy, 160, (1, 0.6, 0.3), fil * 0.5)
    # force arrows
    head_y = cy - 10 * (sy - 1) + (-132 * s * sy)
    feet_y = cy - 10 * (sy - 1) + (172 * s * sy)
    fa = fade(t, t_cab - 0.1, t_sp - 0.3, 0.5, 0.5)
    if fa > 0:
        k = eout((t - t_cab) / 0.8)
        arrow(c, cx + 260, head_y, cx + 260, head_y + 70 * k, CYAN, fa, 5, 20, glow=0.4)
        text(c, 'TIRA MENOS', cx + 300, head_y + 30, 26, 'xbold', CYAN, fa, 'left', 0.1)
        kf = eout((t - t_fz + 0.2) / 0.8)
        arrow(c, cx + 260, feet_y - 160, cx + 260, feet_y - 160 + (70 + 190 * kf) * k, ACC, fa, 6, 24, glow=0.4)
        text(c, 'TIRA MÁS', cx + 300, feet_y - 110, 26, 'xbold', ACC, fa * sstep(t_fz - 0.3, t_fz + 0.2, t), 'left', 0.1)
        line(c, cx + 200, head_y, cx + 240, head_y, WHITE, fa * 0.5, 1.5)
        line(c, cx + 200, feet_y - 160, cx + 240, feet_y - 160, WHITE, fa * 0.5, 1.5)
    ca = fade(t, t_com - 0.1, t_sp + 1.0, 0.4, 0.5)
    if ca > 0:
        wob = 10 * math.sin(t * 6)
        for sgn in (-1, 1):
            for yy in (cy - 80, cy + 60):
                arrow(c, cx + sgn * (260 + wob), yy, cx + sgn * (150 + wob), yy, WHITE, ca * 0.9, 4, 16)
    text_anim(c, 'COMO UN FIDEO', 960, 990, 44, t, t_fid - 0.2, t_sp - 0.1, 'black', WHITE, track=0.15)
    a = fade(t, t_sp - 0.1, t_peq - 0.3, 0.3, 0.5)
    if a > 0:
        sc = 1 + 0.2 * (1 - eout((t - t_sp + 0.1) / 0.5))
        c.save(); c.translate(960, 985); c.scale(sc, sc)
        text(c, 'ESPAGUETIFICACIÓN', 0, 0, 92, 'black', ACC, a, track=0.05, glow=0.5)
        c.restore()
        text(c, 'SÍ, ASÍ SE LLAMA DE VERDAD', 960, 1040, 22, 'semi', WHITE, a * sstep(t_sp + 0.8, t_sp + 1.3, t), track=0.3)
    text_anim(c, 'EN AGUJEROS PEQUEÑOS, OCURRE ANTES DEL HORIZONTE', 960, 1000, 32, t, t_peq - 0.2, d + 0.6, 'xbold', WHITE, track=0.06)
    chapter(c, t, '05', 'ESPAGUETIFICACIÓN')

# =====================================================================
# Scene 6 — Size
def fmt_km(km):
    if km >= 1.496e8 * 0.9:
        v = km / 1.496e8; return f'{v:,.0f} UA'.replace(',', ' ')
    if km >= 1e6:
        v = km / 1e6; return f'{v:,.0f} millones de km'.replace(',', ' ')
    if km >= 1000:
        return f'{km:,.0f} km'.replace(',', ' ')
    return f'{km:.0f} km'

def nice(x):
    e = 10 ** math.floor(math.log10(x)); m = x / e
    return (1 if m < 2 else 2 if m < 5 else 5) * e

def s6(c, t):
    d = DUR[6]
    t_c = lk(6, 'centro') - 0.2; t_ex = lk(6, 'existen') - 0.2; t_par = lk(6, 'Paradójicamente')
    k1 = ease((t - t_c) / 3.6); k2 = ease((t - t_ex) / 4.5)
    if t < t_c:
        Wkm = lerp(320, 250, ease(t / t_c))
    elif t < t_ex:
        Wkm = loglerp(250, 1.9e8, k1) * (1 + 0.04 * (t - t_c - 3.6) * (k1 >= 1))
    else:
        Wkm = loglerp(1.9e8 * (1 + 0.04 * max(0, t_ex - t_c - 3.6)), 1.15e11, k2) * (1 + 0.012 * max(0, t - t_ex - 4.5))
    ppk = W / Wkm
    draw_stars(c, 1200 + 5 * t, 600, 1.0 + 0.35 * math.log10(1e11 / Wkm) / 9, 0.75)
    cx, cy = 960, 540
    # stellar BH
    Rs = 30 * ppk
    a = 1 - sstep(t_c + 0.4, t_c + 1.8, t)
    if Rs > 0.3 and a > 0:
        bh_simple(c, cx, cy, Rs, t, a)
        callout(c, cx + Rs * 0.8, cy - Rs * 0.6, 1360, 330, 'AGUJERO NEGRO ESTELAR', '≈ 60 KM DE ANCHO', t, lk(6, 'estelar') - 0.3, t_c + 0.3)
        ra = fade(t, lk(6, 'sesenta') - 0.2, t_c + 0.2, 0.4, 0.3)
        line(c, cx - Rs, cy + Rs + 70, cx + Rs, cy + Rs + 70, WHITE, ra, 2)
        line(c, cx - Rs, cy + Rs + 58, cx - Rs, cy + Rs + 82, WHITE, ra, 2); line(c, cx + Rs, cy + Rs + 58, cx + Rs, cy + Rs + 82, WHITE, ra, 2)
        text(c, '60 km', cx, cy + Rs + 120, 30, 'xbold', WHITE, ra)
    text_anim(c, 'NO TODOS SON IGUALES', 960, 980, 46, t, 0.3, lk(6, 'estelar') - 0.3, 'black', WHITE, track=0.1)
    # Sgr A*
    a = sstep(t_c + 1.0, t_c + 2.4, t) * (1 - sstep(t_ex + 1.0, t_ex + 2.6, t))
    Rg = 1.27e7 * ppk
    if a > 0 and Rg > 0.3:
        mo = 5.8e7 * ppk
        circle(c, cx, cy, mo, CYAN, a * 0.55, fill=False, w=2, dash=[10, 10])
        text(c, 'ÓRBITA DE MERCURIO', cx, cy - mo - 18 if mo < 500 else 70, 20, 'semi', CYAN, a * 0.8 * (mo < 1400), track=0.25)
        bh_simple(c, cx, cy, Rg, t, a)
        sx = cx + 3.8e7 * ppk
        glow_dot(c, sx, cy, max(18, 7e5 * ppk * 6), (1, 0.8, 0.3), a); circle(c, sx, cy, max(1.5, 7e5 * ppk), (1, 0.92, 0.6), a)
        text(c, 'SOL', sx, cy + 44, 22, 'semi', (1, 0.85, 0.5), a, track=0.25)
        callout(c, cx - Rg * 0.75, cy + Rg * 0.7, 520, 830, 'SAGITARIO A*', '4 MILLONES DE SOLES', t, lk(6, 'Sagitario') - 0.2, t_ex + 0.8, ACC, 'right')
    text_anim(c, 'CENTRO DE LA VÍA LÁCTEA', 960, 1000, 26, t, lk(6, 'galaxia') - 0.3, t_ex, 'semi', WHITE, track=0.35)
    # M87*
    a = sstep(t_ex + 1.2, t_ex + 3.0, t)
    Rm = 1.92e10 * ppk
    if a > 0 and Rm > 0.3:
        bh_simple(c, cx, cy, Rm, t, a)
        no = 4.5e9 * ppk
        circle(c, cx, cy, no, CYAN, a * 0.9, fill=False, w=2.5, dash=[8, 8])
        circle(c, cx, cy, max(2, 6.96e5 * ppk), (1, 0.85, 0.4), a)
        text(c, 'ÓRBITA DE NEPTUNO', cx, cy - no - 16, 20, 'semi', CYAN, a * sstep(40, 70, no), track=0.25)
        text(c, 'TODO EL SISTEMA SOLAR', cx, cy + no + 40, 20, 'semi', WHITE, a * sstep(60, 85, no), track=0.2)
        callout(c, cx + Rm * 0.72, cy - Rm * 0.7, 1440, 170, 'M87*', '6 500 MILLONES DE SOLES', t, lk(6, 'miles') - 0.1, d + 1, ACC, 'left')
    text_anim(c, 'MÁS GRANDE = CAÍDA MÁS SUAVE', 960, 1000, 42, t, t_par - 0.2, d + 0.6, 'black', WHITE, track=0.08, glow=0.2)
    # scale bar
    sa = fade(t, 1.0, d + 1, 0.6, 0.5)
    km = nice(220 / ppk); L = km * ppk
    line(c, 90, 1010, 90 + L, 1010, WHITE, sa * 0.8, 2)
    line(c, 90, 1000, 90, 1020, WHITE, sa * 0.8, 2); line(c, 90 + L, 1000, 90 + L, 1020, WHITE, sa * 0.8, 2)
    text(c, fmt_km(km), 90, 990, 20, 'semi', WHITE, sa * 0.8, 'left', 0.1)
    chapter(c, t, '06', 'CUESTIÓN DE TAMAÑO')

# =====================================================================
# Scene 7 — Inside
SPH_PTS = R_.standard_normal((520, 3)); SPH_PTS /= np.linalg.norm(SPH_PTS, axis=1, keepdims=True)
SPH_BIT = R_.integers(0, 2, 520); SPH_PH = R_.uniform(0, 6.28, 520)

def tunnel(c, t, a, conv=0.0):
    if a <= 0: return
    n = 26
    for i in range(n):
        z = ((i / n) - (t * 0.22) % (1 / n) * 0) % 1.0
        z = (i + (t * 1.6) % 1.0) / n
        z = 1 - z
        depth = 0.05 + z * 3.0
        r = 360 / depth
        cxo = 960 + 40 * math.sin(t * 0.7 + z * 3) * (1 - conv)
        cyo = 540 + 30 * math.cos(t * 0.5 + z * 2) * (1 - conv)
        hue = z
        cc = (lerp(1, 0.55, hue), lerp(0.55, 0.3, hue), lerp(0.2, 1.0, hue))
        al = a * clamp(1 - z) * clamp(z * 4) * 0.9
        circle(c, cxo, cyo, r, cc, al * 0.5, fill=False, w=max(1, 14 / depth), blur=3)
        circle(c, cxo, cyo, r, cc, al, fill=False, w=max(1, 3 / depth))
    glow_dot(c, 960, 540, 120 + 260 * conv, (1, 0.9, 0.75), a * (0.35 + 0.65 * conv))
    circle(c, 960, 540, 3 + 4 * conv, WHITE, a)

def s7(c, t):
    d = DUR[7]
    t_ein = lk(7, 'Einstein'); t_sin = lk(7, 'singularidad'); t_pero = lk(7, 'Pero'); t_alg = lk(7, 'Algunos')
    t_otr = lk(7, 'Otros'); t_ver = lk(7, 'verdad')
    draw_stars(c, 500 + 4 * t, 400, 1.2, 0.35)
    # A/B tunnel
    aA = 1 - sstep(t_pero - 0.2, t_pero + 0.6, t)
    conv = ease((t - t_ein) / (t_sin - t_ein + 0.5))
    tunnel(c, t, aA, conv)
    text_anim(c, '¿QUÉ HAY ADENTRO?', 960, 960, 64, t, 0.3, lk(7, 'física') - 0.2, 'black', WHITE, track=0.08, glow=0.2)
    text_anim(c, 'LA FÍSICA SE ROMPE', 960, 960, 52, t, lk(7, 'rompe') - 0.2, t_ein - 0.3, 'black', RED, track=0.12, glow=0.3)
    text_anim(c, 'RELATIVIDAD GENERAL · EINSTEIN', 960, 960, 26, t, t_ein - 0.1, t_sin - 0.3, 'semi', CYAN, track=0.3)
    a = fade(t, t_sin - 0.2, t_pero + 0.4, 0.4, 0.5)
    text(c, 'SINGULARIDAD', 960, 950, 84, 'black', WHITE, a, track=0.12, glow=0.4)
    text(c, 'DENSIDAD INFINITA', 960, 1005, 26, 'semi', ACC, a, track=0.4)
    # C theories collide
    aC = fade(t, t_pero - 0.1, t_alg + 0.3, 0.6, 0.6)
    if aC > 0:
        k = ease((t - t_pero) / 2.4)
        gap = lerp(700, 330, k)
        text(c, 'RELATIVIDAD', 960 - gap, 520, 58, 'black', CYAN, aC, track=0.06, glow=0.3)
        text(c, 'LO MUY GRANDE', 960 - gap, 565, 20, 'semi', WHITE, aC * 0.7, track=0.3)
        text(c, 'CUÁNTICA', 960 + gap, 520, 58, 'black', ACC, aC, track=0.06, glow=0.3)
        text(c, 'LO MUY PEQUEÑO', 960 + gap, 565, 20, 'semi', WHITE, aC * 0.7, track=0.3)
        ca = sstep(t_pero + 2.2, t_pero + 2.6, t) * aC
        if ca > 0:
            pts = [(960, 360), (945, 430), (975, 480), (950, 540), (972, 600), (955, 680)]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                line(c, x0, y0, x1, y1, WHITE, ca, 3, glow=0.8)
            text(c, 'NOS FALTA UNA TEORÍA', 960, 820, 44, 'black', WHITE, ca, track=0.1)
    # D holographic sphere
    aD = fade(t, t_alg - 0.2, t_otr + 0.3, 0.7, 0.6)
    if aD > 0:
        yaw = t * 0.35; tilt = 0.35; R = 4.0; cd = 13
        cy_ = 500
        bh_simple(c, 960, cy_, 4.0 * 900 / 13 * 0.62, t, aD * 0.9)
        th = np.linspace(0, 2 * math.pi, 120)
        for lat in np.linspace(-1.3, 1.3, 9):
            pts = np.stack([R * math.cos(lat) * np.cos(th), np.full_like(th, R * math.sin(lat)), R * math.cos(lat) * np.sin(th)], -1)
            sx, sy, z = project(pts, cd, tilt, yaw, 900, 960, cy_)
            polyline(c, sx, sy, CYAN, aD * 0.45, 1.3)
        ph = np.linspace(-math.pi / 2, math.pi / 2, 60)
        for lon in np.linspace(0, math.pi, 10, endpoint=False):
            pts = np.stack([R * np.cos(ph) * math.cos(lon), R * np.sin(ph), R * np.cos(ph) * math.sin(lon)], -1)
            sx, sy, z = project(pts, cd, tilt, yaw, 900, 960, cy_)
            polyline(c, sx, sy, CYAN, aD * 0.45, 1.3)
            pts[..., 0] *= -1; pts[..., 2] *= -1
            sx, sy, z = project(pts, cd, tilt, yaw, 900, 960, cy_)
            polyline(c, sx, sy, CYAN, aD * 0.45, 1.3)
        sx, sy, z = project(SPH_PTS * R * 1.01, cd, tilt, yaw, 900, 960, cy_)
        f = skia.Font(E.FONTS['semi'], 13)
        for i in range(len(sx)):
            fr = z[i] < cd
            blink = 0.5 + 0.5 * math.sin(t * 3 + SPH_PH[i])
            aa = aD * (0.9 if fr else 0.25) * blink
            c.drawString('1' if SPH_BIT[i] else '0', float(sx[i]) - 4, float(sy[i]) + 4, f, skia.Paint(AntiAlias=True, Color4f=col(ACC if fr else CYAN, aa)))
        text(c, 'PRINCIPIO HOLOGRÁFICO', 960, 950, 58, 'black', WHITE, aD, track=0.08)
        text(c, 'LA INFORMACIÓN QUEDA GRABADA EN EL BORDE', 960, 1000, 22, 'semi', CYAN, aD, track=0.25)
    # E wormhole
    aE = fade(t, t_otr - 0.2, t_ver + 0.3, 0.7, 0.6)
    if aE > 0:
        yaw = t * 0.25; tilt = 0.32; cd = 15; b = 1.3
        zs = np.linspace(-2.4, 2.4, 40)
        rz = b * np.cosh(zs / b)
        cy_ = 500
        for i in range(36):
            an = i / 36 * 2 * math.pi
            pts = np.stack([rz * math.cos(an), zs * 1.6, rz * math.sin(an)], -1)
            sx, sy, z = project(pts, cd, tilt, yaw, 900, 960, cy_)
            polyline(c, sx, sy, (0.75, 0.55, 1.0), aE * 0.4, 1.3)
        th = np.linspace(0, 2 * math.pi, 120)
        for zz in np.linspace(-2.4, 2.4, 15):
            r = b * math.cosh(zz / b)
            pts = np.stack([r * np.cos(th), np.full_like(th, zz * 1.6), r * np.sin(th)], -1)
            sx, sy, z = project(pts, cd, tilt, yaw, 900, 960, cy_)
            polyline(c, sx, sy, (0.75, 0.55, 1.0) if abs(zz) > 0.2 else ACC, aE * (0.4 if abs(zz) > 0.2 else 0.9), 1.3 if abs(zz) > 0.2 else 2.5, glow=0.0 if abs(zz) > 0.2 else 0.6)
        # traveling particle through throat
        u = ((t - t_otr) * 0.35) % 1.0
        zz = lerp(2.4, -2.4, u); r = b * math.cosh(zz / b) * 0.0
        pp = np.array([[0.0, zz * 1.6, 0.0]])
        qx, qy, _ = project(pp, cd, tilt, yaw, 900, 960, cy_)
        glow_dot(c, qx[0], qy[0], 40, (1, 0.9, 0.7), aE)
        text(c, 'AGUJERO DE GUSANO', 960, 960, 58, 'black', WHITE, aE, track=0.08)
        text(c, 'UN ATAJO HACIA OTRA PARTE DEL UNIVERSO', 960, 1008, 22, 'semi', (0.8, 0.65, 1.0), aE, track=0.25)
    # F question
    aF = fade(t, t_ver - 0.1, d + 1, 0.8, 0.5)
    if aF > 0:
        sc = 1 + 0.04 * (t - t_ver)
        c.save(); c.translate(960, 600); c.scale(sc, sc)
        text(c, '?', 0, 0, 420, 'black', WHITE, aF * 0.95, glow=0.5)
        c.restore()
        text(c, 'NADIE LO SABE... TODAVÍA', 960, 900, 46, 'black', WHITE, aF * sstep(t_ver + 1.2, t_ver + 1.8, t), track=0.1)
    chapter(c, t, '07', 'LA SINGULARIDAD')

# =====================================================================
# Scene 8 — Outro
GN = 9000
_g = np.random.default_rng(9)
G_ARM = _g.integers(0, 2, GN)
G_R = np.concatenate([_g.exponential(3.2, GN - 1800) + 0.6, np.abs(_g.normal(0, 1.1, 1800))])
G_R = np.clip(G_R, 0.05, 14)
G_TH0 = G_ARM * math.pi + np.log(G_R + 0.5) * 2.4 + _g.normal(0, 0.32, GN) * (1 + 2.5 / (G_R + 0.6))
G_TH0[GN - 1800:] = _g.uniform(0, 2 * math.pi, 1800)
G_Y = _g.normal(0, 0.12, GN) * (1 + 1.5 * np.exp(-G_R))
G_COL = np.where(G_R < 2.0, 0, np.where(_g.random(GN) < 0.75, 1, 2))

def s8(c, t):
    d = DUR[8]
    t_mis = lk(8, 'misterio'); t_gus = lk(8, 'gustó'); t_sub = lk(8, 'suscríbete'); t_cam = lk(8, 'campanita'); t_ext = lk(8, 'extraño', end=True)
    draw_stars(c, 2000, 1100 + 3 * t, 1.0, 0.8)
    ga = 1 - 0.65 * sstep(t_gus - 0.5, t_gus + 0.8, t)
    th = G_TH0 + t * 0.12 / np.sqrt(G_R + 0.3)
    pts = np.stack([G_R * np.cos(th), G_Y, G_R * np.sin(th)], -1)
    cd = lerp(15, 30, ease(t / (t_gus + 2)))
    sx, sy, z = project(pts, cd, 0.95, 0.0, 900, 960, 500)
    glow_dot(c, 960, 500, 420 * 15 / cd, (1, 0.8, 0.55), 0.5 * ga)
    glow_dot(c, 960, 500, 160 * 15 / cd, (1, 0.9, 0.75), 0.7 * ga)
    for ci, cc in enumerate([(1, 0.85, 0.6), (0.65, 0.8, 1.0), (1, 0.6, 0.75)]):
        m = G_COL == ci
        P = [skia.Point(float(a_), float(b_)) for a_, b_ in zip(sx[m], sy[m])]
        p = skia.Paint(AntiAlias=True, Color4f=col(cc, 0.55 * ga), StrokeWidth=2.2 * 15 / cd + 0.8, StrokeCap=skia.Paint.kRound_Cap)
        p.setBlendMode(skia.BlendMode.kPlus)
        c.drawPoints(skia.Canvas.kPoints_PointMode, P, p)
    circle(c, 960, 500, 7 * 15 / cd, (0, 0, 0), ga)
    text_anim(c, 'DONDE EL TIEMPO SE DETIENE', 960, 960, 40, t, lk(8, 'tiempo') - 0.3, lk(8, 'Lugares') - 0.2, 'black', WHITE, track=0.1)
    a = fade(t, t_mis - 0.6, t_gus - 0.2, 0.7, 0.5)
    text(c, 'EL MAYOR MISTERIO', 960, 920, 70, 'black', WHITE, a, track=0.08, glow=0.2)
    text(c, 'DEL UNIVERSO', 960, 995, 46, 'black', ACC, a, track=0.3, glow=0.3)
    # subscribe
    sa = fade(t, t_gus - 0.2, t_ext + 1.0, 0.6, 0.6)
    if sa > 0:
        bxc, byc = 900, 560
        pop = 1 + 0.08 * (1 - eout((t - t_gus + 0.2) / 0.6))
        clicked = t > t_sub + 0.35
        press = 1 - 0.06 * fade(t, t_sub + 0.25, t_sub + 0.5, 0.08, 0.15)
        c.save(); c.translate(bxc, byc); c.scale(pop * press, pop * press)
        rr = skia.RRect.MakeRectXY(skia.Rect(-230, -52, 230, 52), 52, 52)
        glow = skia.Paint(AntiAlias=True, Color4f=col((0.9, 0.1, 0.1) if not clicked else (0.4, 0.4, 0.45), 0.5 * sa))
        glow.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 20)); c.drawRRect(rr, glow)
        c.drawRRect(rr, skia.Paint(AntiAlias=True, Color4f=col((0.86, 0.08, 0.1) if not clicked else (0.27, 0.27, 0.3), sa)))
        text(c, 'SUSCRIBIRSE' if not clicked else 'SUSCRITO', 0, 14, 38, 'xbold', WHITE, sa, track=0.08, shadow=False)
        c.restore()
        # bell
        ba = sa * sstep(t_sub + 0.5, t_sub + 1.0, t)
        if ba > 0:
            ring = math.sin((t - t_cam) * 22) * 0.35 * math.exp(-max(0, t - t_cam) * 1.6) if t > t_cam else 0
            c.save(); c.translate(1220, 545); c.rotate(math.degrees(ring))
            bp = skia.Path()
            bp.moveTo(-34, 22); bp.cubicTo(-30, 10, -28, -6, -26, -16); bp.cubicTo(-22, -40, 22, -40, 26, -16)
            bp.cubicTo(28, -6, 30, 10, 34, 22); bp.close()
            on = t > t_cam + 0.2
            c.drawPath(bp, skia.Paint(AntiAlias=True, Color4f=col(WHITE if on else (0.8, 0.8, 0.85), ba)))
            circle(c, 0, 30, 8, WHITE, ba); circle(c, 0, -40, 5, WHITE, ba)
            c.restore()
            if t > t_cam:
                for i in range(3):
                    an = -0.5 + i * 0.5
                    rr_ = 70 + 30 * ((t - t_cam) * 1.5 % 1)
                    q = clamp(1 - ((t - t_cam) * 1.5 % 1)) * ba * (1 - sstep(t_cam + 2.5, t_cam + 3.2, t))
                    line(c, 1220 + math.sin(an) * 55, 545 - math.cos(an) * 55 + 0, 1220 + math.sin(an) * rr_, 545 - math.cos(an) * rr_, ACC, q, 3)
        # cursor
        cx0, cy0 = 1500, 900
        tx_, ty_ = bxc + 120, byc + 20
        k = ease((t - t_sub + 0.9) / 1.0)
        k2 = ease((t - t_cam + 0.6) / 0.8)
        mx = lerp(lerp(cx0, tx_, k), 1235, k2); my = lerp(lerp(cy0, ty_, k), 565, k2)
        ca = sa * fade(t, t_sub - 1.0, t_cam + 1.8, 0.4, 0.5)
        if ca > 0:
            cp = skia.Path(); cp.moveTo(mx, my); cp.lineTo(mx, my + 44); cp.lineTo(mx + 11, my + 33); cp.lineTo(mx + 20, my + 52)
            cp.lineTo(mx + 28, my + 48); cp.lineTo(mx + 19, my + 30); cp.lineTo(mx + 33, my + 30); cp.close()
            c.drawPath(cp, skia.Paint(AntiAlias=True, Color4f=col(WHITE, ca)))
            c.drawPath(cp, skia.Paint(AntiAlias=True, Color4f=col((0, 0, 0), ca), Style=skia.Paint.kStroke_Style, StrokeWidth=2))
            for tc_ in (t_sub + 0.3, t_cam + 0.1):
                if tc_ < t < tc_ + 0.5:
                    circle(c, mx, my, 10 + 60 * (t - tc_), WHITE, ca * (1 - (t - tc_) / 0.5), fill=False, w=3)
        text_anim(c, 'EL PRÓXIMO DESTINO SERÁ AÚN MÁS EXTRAÑO', 960, 760, 30, t, lk(8, 'próximo') - 0.2, t_ext + 1.0, 'xbold', WHITE, track=0.12)
    ea = fade(t, t_ext + 1.0, d + 2, 0.8, 0.5)
    text(c, 'GRACIAS POR VER', 960, 560, 72, 'black', WHITE, ea, track=0.15, glow=0.2)
    line(c, 960 - 220 * eout((t - t_ext - 1) / 1.2), 610, 960 + 220 * eout((t - t_ext - 1) / 1.2), 610, ACC, ea, 3)

SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8]
