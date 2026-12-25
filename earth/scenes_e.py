import math, numpy as np, skia
from engine import *
import engine as E
import globe as G
from timing import lk, DUR, START, W, H

BLUE = (0.45, 0.75, 1.0)
GREEN = (0.45, 0.95, 0.55)
rng = np.random.default_rng(21)

def draw_globe(c, cx, cy, R, a=1.0, glow=0.5, **kw):
    R = int(R)
    g = G.globe(R, **kw)
    rgba = (np.clip(g, 0, 1) * 255).astype(np.uint8)
    im = skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    if glow > 0:
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeRadial((cx, cy), R * 1.18, [col(BLUE, 0), col(BLUE, 0), col(BLUE, 0.55 * glow * a), col(BLUE, 0)], [0, 0.8, 0.86, 1.0]))
        c.drawCircle(cx, cy, R * 1.2, p)
    p = skia.Paint(); p.setAlphaf(clamp(a))
    c.drawImageRect(im, skia.Rect(cx - R, cy - R, cx + R, cy + R), skia.SamplingOptions(skia.FilterMode.kLinear), p)

def proj(lat, lon, lon0, tilt, cx, cy, R):
    ct, st = math.cos(tilt), math.sin(tilt)
    X = np.cos(lat) * np.sin(lon - lon0); Yw = np.sin(lat); Zw = np.cos(lat) * np.cos(lon - lon0)
    return cx + R * X, cy + R * (-Yw * ct + Zw * st), Yw * st + Zw * ct

def space(c, t, drift=0.0, a=1.0):
    E.draw_stars(c, 2048 + t * 6 + drift, 1152, 1.0, a)

def caption(c, s, t, t0, t1, y=950, size=60, color=WHITE, glow=0.25, x=960, align='center'):
    text_anim(c, s, x, y, size, t, t0, t1, 'black', color, align, track=0.05, glow=glow)

def small(c, s, t, t0, t1, y, color=ACC, size=28, x=960, align='center'):
    text_anim(c, s, x, y, size, t, t0, t1, 'semi', color, align, track=0.22)

def rrect(c, x0, y0, x1, y1, r, color, a=1.0, stroke=0):
    p = skia.Paint(AntiAlias=True, Color4f=col(color, a))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r), p)

def poly(c, pts, color, a=1.0):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); c.drawPath(p, skia.Paint(AntiAlias=True, Color4f=col(color, a)))

def spin_arrow(c, cx, cy, R, t, a):
    if a <= 0: return
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color4f=col(ACC, a), StrokeCap=skia.Paint.kRound_Cap)
    rect = skia.Rect(cx - R * 1.22, cy - R * 0.32, cx + R * 1.22, cy + R * 0.32)
    c.drawArc(rect, 20, 140, False, p)
    ang = math.radians(20)
    hx, hy = cx + R * 1.22 * math.cos(ang), cy + R * 0.32 * math.sin(ang)
    poly(c, [(hx + 16, hy - 16), (hx - 6, hy + 18), (hx + 26, hy + 12)], ACC, a)

# =====================================================================
def s0(c, t):
    d = DUR[0]
    space(c, t)
    ts = lk(0, 'stopped') + 0.05
    w = 0.22
    lon = -1.6 + w * min(t, ts)
    shake = 0
    if t > ts: shake = 14 * math.exp(-(t - ts) * 2.5) * math.sin(t * 60)
    tt = lk(0, 'terrifying') - 0.3
    R = 360 - 40 * ease((t - tt) / 2.5)
    cy = 540 - 110 * ease((t - tt) / 2.5)
    draw_globe(c, 960 + shake, cy, R, lon0=lon, tilt=0.35, cloud_shift=t * 0.004)
    spin_arrow(c, 960 + shake, cy, R, t, fade(t, 0.8, ts, 0.6, 0.1))
    a = fade(t, lk(0, 'thousand') - 0.4, lk(0, 'spinning') - 0.2, 0.4, 0.4)
    if a > 0:
        v = 1000 * eout((t - lk(0, 'thousand') + 0.4) / 1.4)
        text(c, f'{int(v):,}+ MPH', 960, 140, 110, 'black', WHITE, a, track=0.03, glow=0.3)
        text(c, "AND YOU CAN'T FEEL A THING", 960, 200, 28, 'semi', ACC, a * sstep(lk(0, 'feel') - 0.3, lk(0, 'feel'), t), track=0.25)
    caption(c, 'EARTH IS SPINNING', t, lk(0, 'spinning') - 0.3, lk(0, 'happen') - 0.3, 150, 80, WHITE)
    if ts - 0.05 < t < ts + 0.25:
        c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color4f=col(RED, 0.35 * (1 - (t - ts) / 0.3))))
    caption(c, 'WHAT IF IT SUDDENLY STOPPED?', t, lk(0, 'happen') - 0.3, lk(0, 'single') - 0.3, 150, 76, WHITE)
    caption(c, 'IN ONE SINGLE SECOND', t, lk(0, 'single') - 0.3, tt, 150, 80, RED, 0.4)
    a = fade(t, tt + 0.3, d + 1, 0.8, 0.5)
    if a > 0:
        text(c, 'WHAT IF EARTH', 960, 900, 92, 'black', WHITE, a, track=0.04)
        text(c, 'STOPPED SPINNING?', 960, 1000, 96, 'black', ACC, a, track=0.04, glow=0.4)

# =====================================================================
def s1(c, t):
    d = DUR[1]
    space(c, t + 30)
    cx, cy, R, tilt = 640, 560, 400, 0.3
    lon = -1.35 + 0.05 * t
    draw_globe(c, cx, cy, R, lon0=lon, tilt=tilt, grid=0.6, cloud_shift=t * 0.004)
    rows = [('equator', 0.0, 'EQUATOR', '1,670 KM/H', ACC), ('York', math.radians(40.7), 'NEW YORK', '~1,270 KM/H', WHITE),
            ('poles', math.radians(88), 'THE POLES', '~0 KM/H', BLUE)]
    for i, (w, la, lab, val, cc) in enumerate(rows):
        t0 = lk(1, w) - 0.4
        a = fade(t, t0, lk(1, 'feel') - 0.2, 0.5, 0.5)
        if a <= 0: continue
        if w == 'equator':
            lat = np.zeros(200); lo = np.linspace(-math.pi, math.pi, 200) + lon
            x, y, z = proj(lat, lo, lon, tilt, cx, cy, R)
            k = eout((t - t0) / 1.0)
            pts = [(x[j], y[j]) for j in range(200) if z[j] > 0]
            n = int(len(pts) * k)
            if n > 1:
                pa = skia.Path(); pa.moveTo(*pts[0])
                for q in pts[1:n]: pa.lineTo(*q)
                c.drawPath(pa, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4, Color4f=col(ACC, a)))
        px, py, _ = proj(la, lon + 0.25, lon, tilt, cx, cy, R)
        px, py = float(px), float(py)
        glow_dot(c, px, py, 26, cc, a); circle(c, px, py, 8, cc, a)
        ly = {'equator': 680, 'York': 400, 'poles': 190}[w]
        line(c, px, py, 1160, ly, cc, a * 0.7, 2)
        text(c, lab, 1180, ly - 12, 30, 'semi', cc, a, 'left', 0.2)
        text(c, val, 1180, ly + 62, 76, 'black', WHITE, a, 'left', 0.02)
    a = fade(t, lk(1, 'sound') - 0.3, lk(1, 'Farther') - 0.2, 0.4, 0.4)
    if a > 0:
        rrect(c, 1180, 790, 1690, 860, 35, RED, a * 0.9)
        text(c, 'FASTER THAN SOUND', 1435, 838, 30, 'xbold', WHITE, a, track=0.12, shadow=False)
    caption(c, 'EVERYTHING SPINS WITH US', t, lk(1, 'feel') - 0.3, d + 1, 960, 64, WHITE)
    small(c, 'THE LAND  ·  THE OCEANS  ·  THE AIR', t, lk(1, 'land') - 0.2, d + 1, 1015, ACC, 30)
    chapter(c, t, '01', 'THE SPEED')

# =====================================================================
BLD = [(-760, 160, 300), (-560, 120, 200), (-380, 180, 380), (-150, 140, 250), (80, 200, 420), (330, 130, 230), (520, 170, 330)]
DEB = [(rng.uniform(-900, 900), rng.uniform(0, 1), rng.uniform(4, 16), rng.uniform(0, 6)) for _ in range(140)]

def ground_scene(c, t, tb, k_out=1.0):
    # sky
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, 760)], [col((0.12, 0.25, 0.5)), col((0.55, 0.65, 0.8))]))
    c.drawRect(skia.Rect(0, 0, W, 760), p)
    gy = 760
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0, gy), (0, H)], [col((0.28, 0.3, 0.22)), col((0.12, 0.13, 0.1))]))
    c.drawRect(skia.Rect(0, gy, W, H), p)
    dt = max(0.0, t - tb)
    vx = 1400 * (1 - math.exp(-dt * 6)) if dt > 0 else 0
    off = 0 if dt <= 0 else 420 * (dt - (1 - math.exp(-dt * 3)) / 3)
    # speed lines
    if dt > 0:
        for j in range(40):
            y = 80 + (j * 97) % 900
            x = ((j * 331 + off * 2.2) % (W + 800)) - 400
            line(c, x, y, x - 260, y, WHITE, 0.25 * clamp(dt * 3), 2)
    for i, (x, w, h) in enumerate(BLD):
        lift = min(1.0, dt * 0.6) * (i % 3) * 40
        rot = 22 * ((i % 2) * 2 - 1) * clamp(dt - 0.3)
        X = ((960 + x + 400 + off * (0.9 + 0.08 * (i % 3))) % (W + 800)) - 400
        c.save(); c.translate(X + w / 2, gy - lift); c.rotate(rot)
        rrect(c, -w / 2, -h, w / 2, 0, 4, (0.2, 0.22, 0.28), 1)
        for r_ in range(int(h // 40) - 1):
            for q in range(int(w // 40)):
                rrect(c, -w / 2 + 14 + q * 40, -h + 18 + r_ * 40, -w / 2 + 34 + q * 40, -h + 40 + r_ * 40, 2, (1, 0.85, 0.5), 0.75)
        c.restore()
    for j in range(6):
        X = ((960 - 860 + 400 + j * 330 + off * 1.05) % (W + 800)) - 400
        c.save(); c.translate(X, gy); c.rotate(35 * clamp(dt - 0.2))
        rrect(c, -8, -90, 8, 0, 3, (0.35, 0.25, 0.15), 1)
        circle(c, 0, -120, 48, (0.18, 0.42, 0.22), 1)
        c.restore()
    # car
    X = ((960 + 180 + 400 + off * 1.1) % (W + 800)) - 400
    c.save(); c.translate(X, gy - 6 - min(dt * 30, 60)); c.rotate(dt * 90)
    rrect(c, -90, -50, 90, -10, 12, (0.85, 0.2, 0.2), 1); rrect(c, -50, -78, 45, -46, 12, (0.85, 0.2, 0.2), 1)
    circle(c, -50, -8, 16, (0.1, 0.1, 0.1), 1); circle(c, 50, -8, 16, (0.1, 0.1, 0.1), 1)
    c.restore()
    if dt > 0:
        for (x, yy, s, ph) in DEB:
            X = ((x + off * (2.0 + 2 * yy)) % (W + 400)) - 200
            Y = gy - yy * 500 * clamp(dt) - 20
            c.save(); c.translate(X, Y); c.rotate(dt * 200 + ph * 60)
            rrect(c, -s, -s * 0.6, s, s * 0.6, 2, (0.35, 0.3, 0.22), clamp(dt * 2))
            c.restore()
    return vx

def s2(c, t):
    d = DUR[2]
    tb = lk(2, 'brakes') + 0.1
    ground_scene(c, t, tb)
    tw = lk(2, 'Within') - 0.3
    c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color4f=col((0, 0, 0), 0.25 + 0.6 * sstep(tw, tw + 1.5, t))))
    caption(c, 'EARTH SLAMS ON THE BRAKES', t, 0.5, lk(2, 'nothing') - 0.2, 200, 76, WHITE)
    caption(c, 'THE PLANET STOPS...', t, lk(2, 'planet') - 0.3, lk(2, 'Buildings') - 0.3, 200, 76, WHITE)
    small(c, "...BUT NOTHING ON IT DOES", t, lk(2, 'nothing') - 0.2, lk(2, 'Buildings') - 0.3, 270, ACC, 36)
    caption(c, 'EVERYTHING KEEPS MOVING EAST  →', t, lk(2, 'east') - 0.6, lk(2, 'bullet') - 0.6, 200, 70, WHITE)
    a = fade(t, lk(2, 'bullet') - 0.5, lk(2, 'Rocks') - 0.2, 0.4, 0.4)
    if a > 0:
        text(c, '≈ 1,670 KM/H', 960, 230, 120, 'black', ACC, a, track=0.03, glow=0.4)
        text(c, 'AS FAST AS A BULLET', 960, 300, 34, 'semi', WHITE, a, track=0.25)
    caption(c, 'FORESTS TORN FROM THE GROUND', t, lk(2, 'Rocks') - 0.2, tw, 200, 70, WHITE)
    caption(c, 'THE WORLD AS WE KNOW IT... GONE', t, tw + 0.4, d + 1, 540, 76, RED, 0.4)
    chapter(c, t, '02', 'THE SUDDEN STOP')

# =====================================================================
NP = 900
PLAT = np.arcsin(rng.uniform(-0.97, 0.97, NP)); PLON = rng.uniform(-math.pi, math.pi, NP); PPH = rng.uniform(0, 1, NP)

def winds(c, t, cx, cy, R, lon0, tilt, a, speed=0.9):
    if a <= 0: return
    L = 0.22
    lo = PLON + t * speed * 0.9
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.4, StrokeCap=skia.Paint.kRound_Cap)
    for j in range(6):
        u = j / 6
        x0, y0, z0 = proj(PLAT, lo - L * u, lon0, tilt, cx, cy, R * 1.015)
        x1, y1, z1 = proj(PLAT, lo - L * (u + 1 / 6), lon0, tilt, cx, cy, R * 1.015)
        p.setColor4f(col(WHITE, a * (1 - u) * 0.75))
        pa = skia.Path()
        cl = np.cos(PLAT)
        for k in np.nonzero((z0 > 0.05) & (z1 > 0.05) & (cl > 0.2))[0]:
            pa.moveTo(float(x0[k]), float(y0[k])); pa.lineTo(float(x1[k]), float(y1[k]))
        c.drawPath(pa, p)

def wave_panel(c, t, t0, a):
    if a <= 0: return
    k = clamp((t - t0) / 6)
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, H)], [col((0.05, 0.08, 0.15), a), col((0.2, 0.25, 0.35), a)]))
    c.drawRect(skia.Rect(0, 0, W, H), p)
    # coastline city silhouette
    for i in range(24):
        x = 700 + i * 55; h = 40 + (i * 37) % 120
        rrect(c, x, 820 - h, x + 45, 820, 2, (0.12, 0.13, 0.16), a)
    rrect(c, 0, 820, W, H, 0, (0.18, 0.17, 0.14), a)
    front = -200 + 2300 * ease(clamp((t - t0) / 6.5))
    for layer, (hh, cc, sp) in enumerate([(520, (0.1, 0.35, 0.6), 1.0), (430, (0.15, 0.5, 0.75), 1.3)]):
        fr = front - layer * 90
        pa = skia.Path(); pa.moveTo(-50, H)
        for x in range(-50, int(fr) + 10, 16):
            u = clamp((fr - x) / 380) ** 0.55
            h = hh * u * (0.92 + 0.08 * math.sin(x * 0.012 + t * 3 * sp))
            pa.lineTo(x, 860 - h)
        pa.lineTo(fr, 860); pa.lineTo(fr, H); pa.close()
        c.drawPath(pa, skia.Paint(AntiAlias=True, Color4f=col(cc, a * (0.95 if layer == 0 else 0.85))))
    for j in range(40):
        u = j / 40
        x = front - 380 * u ** 2 - 10
        y = 860 - 520 * clamp((front - x) / 380) ** 0.55 + 10 * math.sin(t * 9 + j)
        circle(c, x, y, 10 + (j % 4) * 3, WHITE, a * 0.55)

def s3(c, t):
    d = DUR[3]
    to = lk(3, 'oceans') - 0.6
    space(c, t + 60)
    cx, cy, R, tilt, lon = 960, 600, 420, 0.3, -0.4
    draw_globe(c, cx, cy, R, lon0=lon, tilt=tilt, cloud_shift=t * 0.03)
    winds(c, t, cx, cy, R, lon, tilt, sstep(lk(3, 'Winds') - 0.6, lk(3, 'Winds') + 0.6, t))
    a = fade(t, lk(3, 'Winds') - 0.3, to, 0.4, 0.4)
    if a > 0:
        text(c, '1,000+ KM/H WINDS', 960, 120, 96, 'black', WHITE, a, track=0.03, glow=0.3)
        text(c, 'STRONGER THAN ANY HURRICANE EVER RECORDED', 960, 180, 28, 'semi', ACC, a * sstep(lk(3, 'hurricane') - 0.4, lk(3, 'hurricane'), t), track=0.2)
    caption(c, 'THE AIR KEEPS MOVING TOO', t, 0.5, lk(3, 'Winds') - 0.3, 130, 72, WHITE)
    wa = fade(t, to, d + 1, 0.6, 0.5)
    wave_panel(c, t, to, wa)
    caption(c, 'GIANT WALLS OF WATER', t, lk(3, 'Gigantic') - 0.3, d + 1, 160, 90, WHITE, 0.35)
    small(c, 'FLOODING THE CONTINENTS FROM WEST TO EAST', t, lk(3, 'flooding') - 0.3, d + 1, 230, ACC, 30)
    chapter(c, t, '03', 'WIND AND WAVES')

# =====================================================================
VOLC = [0.3, 1.2, 2.2, 3.4, 4.3, 5.4]

def s4(c, t):
    d = DUR[4]
    c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color4f=col((0.03, 0.02, 0.02))))
    sh = 6 * math.sin(t * 47) * (0.5 + 0.5 * math.sin(t * 3))
    cx, cy = 960 + sh, 560
    layers = [(400, (0.32, 0.22, 0.15)), (380, (0.75, 0.3, 0.1)), (220, (1.0, 0.55, 0.15)), (110, (1.0, 0.85, 0.5))]
    for R, cc in layers:
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeRadial((cx, cy), R, [col(cc), col(tuple(x * 0.7 for x in cc))]))
        c.drawCircle(cx, cy, R, p)
    glow_dot(c, cx, cy, 500, (1, 0.4, 0.1), 0.25 + 0.15 * math.sin(t * 5))
    ta = lk(4, 'heat') - 0.3
    # cracks
    k = sstep(lk(4, 'earthquakes') - 0.4, lk(4, 'earthquakes') + 1.2, t)
    if k > 0:
        r2 = np.random.default_rng(3)
        for j in range(9):
            ang = j * 0.7 + 0.2; x0, y0 = cx + 400 * math.cos(ang), cy + 400 * math.sin(ang)
            pts = [(x0, y0)]
            for s in range(5):
                rr = 400 - (s + 1) * 34 * k
                aa = ang + r2.uniform(-0.08, 0.08)
                pts.append((cx + rr * math.cos(aa), cy + rr * math.sin(aa)))
            for q0, q1 in zip(pts, pts[1:]): line(c, *q0, *q1, (1, 0.9, 0.6), 0.9, 3, glow=0.4)
    kv = sstep(lk(4, 'volcanoes') - 0.4, lk(4, 'volcanoes') + 0.4, t)
    for j, ang in enumerate(VOLC):
        if kv <= 0: break
        x, y = cx + 400 * math.cos(ang), cy + 400 * math.sin(ang)
        nx, ny = math.cos(ang), math.sin(ang)
        poly(c, [(x - ny * 40, y + nx * 40), (x + nx * 60, y + ny * 60), (x + ny * 40, y - nx * 40)], (0.3, 0.2, 0.15), kv)
        for q in range(8):
            u = ((t * 1.2 + q / 8 + j * 0.13) % 1)
            px = x + nx * (60 + 160 * u) + (q - 4) * 6 * u * 3
            py = y + ny * (60 + 160 * u) + (q % 3 - 1) * 8 * u * 3
            glow_dot(c, px, py, 30 * (1 - u) + 6, (1, 0.5, 0.1), kv * (1 - u))
    # seismograph
    sa = sstep(lk(4, 'earthquakes') - 0.6, lk(4, 'earthquakes'), t)
    if sa > 0:
        rrect(c, 0, 960, W, H, 0, (0, 0, 0), 0.6 * sa)
        pa = skia.Path(); pa.moveTo(0, 1020)
        for x in range(0, W, 4):
            amp = 50 * (0.3 + 0.7 * abs(math.sin(x * 0.004 + t))) * sstep(lk(4, 'earthquakes') - 0.6, lk(4, 'earthquakes') + 1.5, t)
            pa.lineTo(x, 1020 + amp * math.sin(x * 0.21 + t * 30) * math.sin(x * 0.033 - t * 4))
        c.drawPath(pa, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Color4f=col(RED, sa)))
    caption(c, 'SHAKEN TO ITS CORE', t, 0.4, ta, 110, 80, WHITE)
    caption(c, 'ALL THAT MOTION → HEAT', t, ta, lk(4, 'Powerful') - 0.3, 110, 76, ACC, 0.35)
    caption(c, 'GLOBAL EARTHQUAKES', t, lk(4, 'Powerful') - 0.2, lk(4, 'volcanoes') - 0.4, 110, 80, WHITE)
    caption(c, 'VOLCANOES ERUPTING WORLDWIDE', t, lk(4, 'volcanoes') - 0.3, d + 1, 110, 76, RED, 0.35)
    chapter(c, t, '04', 'THE SHAKING', t0=0.3, dur=3.0)

# =====================================================================
def s5(c, t):
    d = DUR[5]
    space(c, t + 90)
    cx, cy, R, tilt, lon = 760, 560, 400, 0.45, 0.3 + 0.03 * t
    draw_globe(c, cx, cy, R, lon0=lon, tilt=tilt, cloud_shift=t * 0.003)
    ka = fade(t, lk(5, 'poles') - 0.4, lk(5, 'Strangely') - 0.3, 0.6, 0.5)
    if ka > 0:
        for la, cc, w in [(math.radians(75), GREEN, 7), (0.0, RED, 7), (math.radians(-75), GREEN, 7)]:
            lo = np.linspace(-math.pi, math.pi, 240) + lon
            x, y, z = proj(np.full(240, la), lo, lon, tilt, cx, cy, R)
            pa = skia.Path(); first = True
            for j in range(240):
                if z[j] > 0:
                    if first: pa.moveTo(x[j], y[j]); first = False
                    else: pa.lineTo(x[j], y[j])
                else: first = True
            c.drawPath(pa, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color4f=col(cc, ka)))
        text(c, 'SAFEST: NEAR THE POLES', 1250, 340, 44, 'black', GREEN, ka, 'left', 0.03)
        text(c, 'THE SPIN WAS SLOWEST THERE', 1250, 385, 22, 'semi', WHITE, ka * 0.85, 'left', 0.22)
        text(c, 'DEADLIEST: THE EQUATOR', 1250, 600, 44, 'black', RED, ka * sstep(lk(5, 'slowest') - 0.3, lk(5, 'slowest'), t), 'left', 0.03)
    caption(c, 'AND THAT WAS ONLY DAY ONE', t, lk(5, 'first') - 0.4, lk(5, 'Strangely') - 0.3, 1000, 60, WHITE)
    a = fade(t, lk(5, 'Strangely') - 0.3, d + 1, 0.5, 0.5)
    if a > 0:
        x0, y0 = 1420, 560
        rrect(c, x0 - 200, y0 - 30, x0 + 200, y0 + 150, 26, (0.85, 0.87, 0.9), a)
        rrect(c, x0 - 160, y0 + 10, x0 + 160, y0 + 70, 10, (0.1, 0.12, 0.15), a)
        v = 0.3 * eout((t - lk(5, 'weigh') + 0.3) / 1.5)
        text(c, f'+{v:.1f}%', x0, y0 + 60, 46, 'black', GREEN, a, shadow=False)
        text(c, 'HEAVIER AT THE EQUATOR', x0, y0 + 220, 32, 'black', WHITE, a, track=0.06)
        text(c, 'NO MORE SPIN PUSHING YOU OUTWARD', x0, y0 + 262, 20, 'semi', ACC, a, track=0.2)
    chapter(c, t, '05', 'WHO SURVIVES?')

# =====================================================================
def s6(c, t):
    d = DUR[6]
    space(c, t + 120)
    tf = lk(6, 'flow') - 0.6
    a = fade(t, 0.2, tf, 0.5, 0.6)
    if a > 0:
        cx, cy = 960, 560
        k = 1 - ease((t - lk(6, 'Without') + 0.5) / 1.5) * 0
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3, Color4f=col(WHITE, a * 0.5), PathEffect=skia.DashPathEffect.Make([12, 10], 0))
        c.drawCircle(cx, cy, 340, p)
        p2 = skia.Paint(AntiAlias=True)
        p2.setShader(skia.GradientShader.MakeRadial((cx - 100, cy - 100), 520, [col((0.2, 0.5, 0.85), a), col((0.05, 0.18, 0.4), a)]))
        bul = 1 + 0.12 * sstep(lk(6, 'bulge') - 0.6, lk(6, 'bulge') + 0.6, t)
        c.drawOval(skia.Rect(cx - 340 * bul, cy - 340 / bul ** 0.4, cx + 340 * bul, cy + 340 / bul ** 0.4), p2)
        ka = a * sstep(lk(6, 'twenty') - 0.4, lk(6, 'twenty'), t)
        arrow(c, cx + 340, cy, cx + 340 * bul + 8, cy, ACC, ka, 4, 14)
        arrow(c, cx - 340, cy, cx - 340 * bul - 8, cy, ACC, ka, 4, 14)
        text(c, '+21 KM', cx + 340 * bul + 30, cy + 14, 52, 'black', ACC, ka, 'left')
        text(c, '(EXAGGERATED)', cx + 340 * bul + 32, cy + 52, 18, 'semi', WHITE, ka * 0.7, 'left', 0.2)
        caption(c, 'EARTH BULGES AT THE EQUATOR', t, 0.5, lk(6, 'oceans') - 0.3, 120, 70, WHITE)
        caption(c, 'THE SPIN HOLDS THE OCEANS THERE', t, lk(6, 'oceans') - 0.3, tf, 120, 70, WHITE)
    a2 = fade(t, tf, d + 1, 0.6, 0.5)
    if a2 > 0:
        mix = ease((t - tf - 0.6) / 7.0)
        tilt = 0.25 + 0.3 * ease((t - tf) / 4)
        draw_globe(c, 960, 590, 400, a2, lon0=0.8 + 0.06 * t, tilt=tilt, mix=mix, clouds=0.5, cloud_shift=t * 0.003)
        caption(c, 'THE WATER FLOWS TO THE POLES', t, tf + 0.3, lk(6, 'polar') - 0.3, 110, 70, WHITE)
        caption(c, 'TWO GIANT POLAR OCEANS', t, lk(6, 'polar') - 0.3, lk(6, 'supercontinent') - 0.5, 110, 76, BLUE, 0.3)
        caption(c, 'ONE SUPERCONTINENT AROUND THE EQUATOR', t, lk(6, 'supercontinent') - 0.4, d + 1, 110, 66, ACC, 0.35)
    chapter(c, t, '06', 'THE GREAT FLOOD')

# =====================================================================
def s7(c, t):
    d = DUR[7]
    space(c, t + 150, a=0.7)
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((-150, 540), 900, [col((1, 0.95, 0.75)), col((1, 0.7, 0.25), 0.6), col((1, 0.5, 0.1), 0)], [0, 0.25, 1]))
    c.drawRect(skia.Rect(0, 0, W, H), p)
    circle(c, -150, 540, 260, (1, 0.96, 0.85), 1)
    heat = 0.85 * sstep(lk(7, 'bake') - 0.5, lk(7, 'bake') + 1.5, t)
    cx, cy, R = 1180, 560, 380
    draw_globe(c, cx, cy, R, lon0=-0.3, tilt=0.2, sun=(-1, 0, 0.12), heat=heat, night=0.05, clouds=0.6 * (1 - heat))
    a = fade(t, lk(7, 'year') - 0.4, lk(7, 'bake') - 0.5, 0.5, 0.5)
    if a > 0:
        n = int(1 + 364 * eout((t - lk(7, 'year') + 0.4) / 2.2))
        rrect(c, 1450, 180, 1800, 470, 20, WHITE, a * 0.95)
        rrect(c, 1450, 180, 1800, 250, 20, RED, a)
        text(c, 'DAY', 1625, 232, 34, 'black', WHITE, a, track=0.3, shadow=False)
        text(c, str(n), 1625, 400, 130, 'black', (0.1, 0.1, 0.12), a, shadow=False)
        caption(c, '1 DAY = 1 YEAR', t, lk(7, 'year') - 0.4, lk(7, 'Six') - 0.3, 130, 90, WHITE, 0.3)
    caption(c, '6 MONTHS OF DAY', t, lk(7, 'daylight') - 0.6, lk(7, 'bake') - 0.5, 130, 72, ACC, 0.3, x=700)
    small(c, '6 MONTHS OF NIGHT', t, lk(7, 'darkness') - 0.4, lk(7, 'bake') - 0.5, 200, BLUE, 36, x=700)
    a = fade(t, lk(7, 'bake') - 0.4, lk(7, 'hurricanes') - 0.4, 0.5, 0.5)
    if a > 0:
        text(c, 'SCORCHING', 600, 160, 70, 'black', (1, 0.5, 0.2), a, glow=0.4)
        text(c, 'FROZEN SOLID', 1560, 960, 60, 'black', BLUE, a * sstep(lk(7, 'freeze') - 0.4, lk(7, 'freeze'), t), glow=0.3)
    a = fade(t, lk(7, 'hurricanes') - 0.3, d + 1, 0.5, 0.5)
    if a > 0:
        hx, hy = 470, 500
        c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color4f=col((0, 0, 0), a * 0.45)))
        for arm in range(4):
            pa = skia.Path()
            for j in range(60):
                rr = 12 + j * 3.2; th = arm * math.pi / 2 + j * 0.09 + t * 1.5
                q = (hx + rr * math.cos(th), hy + rr * math.sin(th))
                if j == 0: pa.moveTo(*q)
                else: pa.lineTo(*q)
            c.drawPath(pa, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=14, StrokeCap=skia.Paint.kRound_Cap, Color4f=col(WHITE, a * 0.85)))
        k = sstep(lk(7, 'disappear') - 0.2, lk(7, 'disappear') + 0.4, t)
        circle(c, hx, hy, 230, RED, a * k, fill=False, w=14)
        line(c, hx - 160, hy + 160, hx - 160 + 320 * k, hy + 160 - 320 * k, RED, a, 14)
        text(c, 'NO MORE HURRICANES', hx, 860, 54, 'black', WHITE, a, track=0.05)
        text(c, 'THEY NEED THE SPIN TO SWIRL', hx, 905, 22, 'semi', ACC, a, track=0.22)
    chapter(c, t, '07', 'ONE DAY, ONE YEAR')

# =====================================================================
SW = [(rng.uniform(0, 1), rng.uniform(-1, 1), rng.uniform(0.6, 1.4)) for _ in range(160)]

def s8(c, t):
    d = DUR[8]
    space(c, t + 180)
    cx, cy, R = 1080, 560, 230
    tw = lk(8, 'weaker') - 0.3
    fs = 1 - 0.85 * sstep(tw, tw + 2.5, t)
    # field lines
    fa = sstep(lk(8, 'magnetic') - 1.5, lk(8, 'magnetic'), t) * 0.9
    for k in range(1, 7):
        L = R * (1.3 + k * 0.55) * (0.6 + 0.4 * fs)
        pa = skia.Path()
        for sgn in (1, -1):
            first = True
            for j in range(80):
                th = -math.pi / 2 + math.pi * j / 79
                r_ = L * math.cos(th) ** 2
                if r_ < R: continue
                q = (cx + sgn * r_ * math.cos(th), cy + r_ * math.sin(th))
                if first: pa.moveTo(*q); first = False
                else: pa.lineTo(*q)
        c.drawPath(pa, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Color4f=col((0.45, 0.85, 1.0), fa * fs * (1 - k * 0.1))))
    # solar wind
    sa = sstep(lk(8, 'radiation') - 3.0, lk(8, 'radiation') - 1.0, t)
    shield = R * (2.6 * fs + 1.05 * (1 - fs))
    for (u, v, sp) in SW:
        x = ((u + t * 0.25 * sp) % 1) * 1500 - 300
        y = cy + v * 360
        dx = x - cx; dy = y - cy
        dist = math.hypot(dx, dy)
        if dist < shield and dx < 0:
            if fs > 0.3: y = cy + math.copysign(math.sqrt(max(0, shield ** 2 - dx ** 2)), dy if dy != 0 else 1)
            else:
                if dist < R: continue
        line(c, x - 40, y, x, y, (1, 0.85, 0.4), sa * 0.8, 2.5)
    draw_globe(c, cx, cy, R, lon0=0.5, tilt=0.35, glow=0.5 * fs + 0.1)
    # core cutaway inset
    a = fade(t, 0.4, lk(8, 'weaker') - 0.5, 0.5, 0.5)
    if a > 0:
        ix, iy = 380, 560
        for rr, cc in [(200, (0.75, 0.3, 0.1)), (120, (1.0, 0.6, 0.15)), (55, (1, 0.9, 0.6))]:
            circle(c, ix, iy, rr, cc, a)
        for j in range(5):
            pa = skia.Path(); th0 = j * 1.26 + t * 1.2
            for q in range(40):
                th = th0 + q * 0.06; rr = 75 + 30 * math.sin(q * 0.3 + t * 2)
                pt = (ix + rr * math.cos(th), iy + rr * math.sin(th))
                if q == 0: pa.moveTo(*pt)
                else: pa.lineTo(*pt)
            c.drawPath(pa, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color4f=col((1, 0.95, 0.7), a * 0.8)))
        text(c, 'MOLTEN IRON CURRENTS', ix, iy + 270, 30, 'black', ACC, a * sstep(lk(8, 'molten') - 0.4, lk(8, 'molten'), t), track=0.08)
    caption(c, 'DEEP INSIDE THE PLANET', t, 0.4, lk(8, 'magnetic') - 0.3, 120, 70, WHITE)
    caption(c, 'OUR MAGNETIC SHIELD', t, lk(8, 'magnetic') - 0.3, tw, 120, 76, (0.45, 0.85, 1.0), 0.3)
    caption(c, 'IF IT WEAKENS...', t, tw, lk(8, 'radiation') - 0.3, 120, 76, WHITE)
    caption(c, 'MORE SOLAR RADIATION', t, lk(8, 'radiation') - 0.3, lk(8, 'stripped') - 0.5, 120, 76, ACC, 0.35)
    caption(c, 'THE AIR SLOWLY STRIPPED AWAY', t, lk(8, 'stripped') - 0.5, d + 1, 120, 72, RED, 0.35)
    chapter(c, t, '08', 'THE INVISIBLE SHIELD', t0=0.3, dur=3.0)

# =====================================================================
def s9(c, t):
    d = DUR[9]
    space(c, t + 210)
    cx, cy = 960, 560
    tr = lk(9, 'relax') - 0.4; tsub = lk(9, 'Subscribe') - 0.3
    R = 300 + 40 * ease((t - tr) / 3)
    ga = 1 - sstep(tsub - 0.3, tsub + 0.6, t)
    mo = t * 0.35
    mx, my = cx + 620 * math.cos(mo), cy + 140 * math.sin(mo)
    if math.sin(mo) < 0: circle(c, mx, my, 50, (0.75, 0.75, 0.78), ga)
    draw_globe(c, cx, cy, R, ga, lon0=-1.2 + 0.25 * t, tilt=0.35, cloud_shift=t * 0.004)
    if math.sin(mo) >= 0: circle(c, mx, my, 50, (0.75, 0.75, 0.78), ga)
    caption(c, 'THE GOOD NEWS?', t, 0.4, lk(9, 'never') - 0.5, 130, 80, WHITE)
    caption(c, "IT WILL (ALMOST) NEVER HAPPEN", t, lk(9, 'never') - 0.5, lk(9, 'tides') - 0.6, 130, 76, GREEN, 0.3)
    a = fade(t, lk(9, 'tides') - 0.5, lk(9, 'dinosaurs') - 0.4, 0.5, 0.5)
    if a > 0:
        text(c, '+2 MILLISECONDS', 960, 130, 90, 'black', WHITE, a * sstep(lk(9, 'milliseconds') - 0.6, lk(9, 'milliseconds') - 0.2, t), glow=0.3)
        text(c, 'LONGER DAYS EVERY CENTURY  ·  THANKS TO THE MOON', 960, 190, 26, 'semi', ACC, a, track=0.2)
        text(c, 'MOON TIDES', mx, my + 90, 20, 'semi', WHITE, a, track=0.2)
    a = fade(t, lk(9, 'dinosaurs') - 0.4, tr, 0.5, 0.5)
    if a > 0:
        ccx, ccy = 1560, 560
        circle(c, ccx, ccy, 150, (0.08, 0.08, 0.1), a * 0.9); circle(c, ccx, ccy, 150, WHITE, a, fill=False, w=5)
        for h in range(12):
            an = h / 12 * 2 * math.pi
            line(c, ccx + 125 * math.sin(an), ccy - 125 * math.cos(an), ccx + 140 * math.sin(an), ccy - 140 * math.cos(an), WHITE, a, 4)
        an = (t - lk(9, 'dinosaurs')) * 2
        line(c, ccx, ccy, ccx + 110 * math.sin(an), ccy - 110 * math.cos(an), ACC, a, 6)
        line(c, ccx, ccy, ccx + 70 * math.sin(an / 12), ccy - 70 * math.cos(an / 12), WHITE, a, 8)
        text(c, '23.5 HOURS', ccx, ccy + 230, 60, 'black', WHITE, a)
        text(c, 'A DAY IN THE AGE OF DINOSAURS', ccx, ccy + 275, 20, 'semi', ACC, a, track=0.2)
    caption(c, 'BILLIONS OF YEARS OF SPINNING', t, tr, tsub - 0.3, 130, 72, WHITE)
    sa = fade(t, tsub, d + 2, 0.5, 0.5)
    if sa > 0:
        clicked = t > tsub + 1.4
        rrect(c, 730, 460, 1190, 564, 52, (0.86, 0.08, 0.1) if not clicked else (0.27, 0.27, 0.3), sa)
        text(c, 'SUBSCRIBE' if not clicked else 'SUBSCRIBED', 960, 528, 40, 'xbold', WHITE, sa, track=0.08, shadow=False)
        text_anim(c, "MORE MIND-BENDING 'WHAT IF' JOURNEYS", 960, 660, 28, t, tsub + 0.8, d + 2, 'semi', ACC, track=0.15)
        if t > d - 3.0:
            text(c, 'THANKS FOR WATCHING', 960, 820, 44, 'black', WHITE, sa * sstep(d - 3.0, d - 2.2, t), track=0.12)

SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9]
