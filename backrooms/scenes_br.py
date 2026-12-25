import math, numpy as np, skia
from PIL import Image, ImageFilter
from engine import *
import engine as E
import rooms
from timing import lk, DUR, START, W, H

YEL = (1.0, 0.86, 0.35)
SPEED = 0.8
_rng = np.random.default_rng(13)

def img_rect(c, arr, x0, y0, x1, y1, a=1.0):
    h, w = arr.shape[:2]
    rgba = np.empty((h, w, 4), np.uint8); rgba[..., :3] = arr; rgba[..., 3] = 255
    im = skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType)
    p = skia.Paint(); p.setAlphaf(clamp(a))
    c.drawImageRect(im, skia.Rect(x0, y0, x1, y1), skia.SamplingOptions(skia.FilterMode.kLinear), p)

def flicker(t, t0, dur, seed=0, low=0.2):
    if not (t0 <= t < t0 + dur): return 1.0
    k = int((t - t0) * 14)
    r = np.random.default_rng(seed * 1000 + k).random()
    return low if r < 0.45 else (0.7 if r < 0.6 else 1.0)

def walk(c, sc, t, light=1.0, tint=(1, 1, 1), a=1.0):
    g = START[sc] + t
    arr = rooms.frame(SPEED * g, g, light, tint)
    img_rect(c, arr, 0, 0, W, H, a)
    return arr

def darken(c, a):
    if a > 0: c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color4f=col((0, 0, 0), a)))

_cache = {}
def still(key, s, blur=0, dark=1.0, sepia=False):
    if key not in _cache:
        arr = rooms.frame(s, 0, 1.0, shake=0)
        im = Image.fromarray(arr)
        if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
        a = np.asarray(im).astype(np.float32) * dark
        if sepia:
            g = a.mean(-1, keepdims=True)
            a = a * 0.55 + g * np.array([1.08, 0.98, 0.78]) * 0.45
            a = a * 1.05 + 8
        _cache[key] = np.clip(a, 0, 255).astype(np.uint8)
    return _cache[key]

def rrect(c, x0, y0, x1, y1, r, color, a=1.0, stroke=0, blur=0):
    p = skia.Paint(AntiAlias=True, Color4f=col(color, a))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r), p)

def caption(c, s, t, t0, t1, y=960, size=58, color=WHITE, glow=0.25):
    text_anim(c, s, 960, y, size, t, t0, t1, 'black', color, track=0.06, glow=glow)

def counter(v):
    return f'{int(v):,}'

# =====================================================================
def s0(c, t):
    d = DUR[0]
    tx = lk(0, 'exits')
    L = flicker(t, tx - 0.1, 0.9, 1)
    walk(c, 0, t, L)
    ts = lk(0, 'story') - 1.0
    darken(c, 0.55 * sstep(ts - 0.5, ts + 0.8, t))
    small = [('wallpaper', 'YELLOW WALLPAPER'), ('Damp', 'DAMP CARPET'), ('buzz', 'THE ENDLESS HUM'), ('windows', 'NO WINDOWS'), ('exits', 'NO EXITS')]
    for i, (w, s) in enumerate(small):
        t0 = lk(0, w) - 0.15
        t1 = lk(0, small[i + 1][0]) - 0.2 if i + 1 < len(small) else lk(0, 'rooms') + 1.2
        text_anim(c, s, 960, 980, 46, t, t0, t1, 'black', WHITE, track=0.25, fi=0.3, fo=0.25, glow=0.2)
    caption(c, 'IT ALL STARTED WITH ONE PHOTO', t, lk(0, 'single') - 0.3, lk(0, '2026') - 0.4, 560, 64, WHITE)
    caption(c, '2026: A HIT HORROR MOVIE', t, lk(0, '2026') - 0.3, ts - 0.2, 560, 72, YEL, 0.4)
    a = fade(t, ts, d + 1, 0.9, 0.5)
    if a > 0:
        k = eout((t - ts) / 1.4)
        sc = 1.08 - 0.08 * k
        c.save(); c.translate(960, 540); c.scale(sc, sc)
        text(c, 'THE BACKROOMS', 0, 30, 150, 'black', YEL, a, track=0.06, glow=0.45)
        c.restore()
        text(c, "HOW ONE PHOTO BECAME THE INTERNET'S SCARIEST PLACE", 960, 640, 28, 'semi', WHITE, a * sstep(ts + 0.6, ts + 1.4, t), track=0.2)

# =====================================================================
def post_card(c, x0, y0, x1, y1, name, date, body, a, photo=None, photo_k=0):
    rrect(c, x0 + 6, y0 + 10, x1 + 6, y1 + 10, 14, (0, 0, 0), a * 0.5, blur=16)
    rrect(c, x0, y0, x1, y1, 14, (0.12, 0.12, 0.14), a * 0.95)
    rrect(c, x0, y0, x1, y1, 14, WHITE, a * 0.12, stroke=1.5)
    circle(c, x0 + 46, y0 + 46, 22, (0.3, 0.32, 0.36), a)
    text(c, name, x0 + 84, y0 + 42, 26, 'xbold', (0.55, 0.85, 0.55), a, 'left', shadow=False)
    text(c, date, x0 + 84, y0 + 72, 20, 'med', WHITE, a * 0.55, 'left', shadow=False)
    yy = y0 + 122
    for ln in body:
        text(c, ln, x0 + 40, yy, 30, 'med', WHITE, a * 0.92, 'left', shadow=False); yy += 42
    if photo is not None and photo_k > 0:
        pw, ph = 560 * photo_k, 315 * photo_k
        px0 = x1 - 40 - 560; py0 = y0 + 40
        img_rect(c, photo, px0, py0, px0 + pw, py0 + ph, a * photo_k)
        rrect(c, px0, py0, px0 + pw, py0 + ph, 4, WHITE, a * 0.25 * photo_k, stroke=1.5)

def s1(c, t):
    d = DUR[1]
    img_rect(c, still('bg1', 30, blur=14, dark=0.32), 0, 0, W, H)
    text_anim(c, 'MAY 12, 2019', 960, 520, 96, t, 0.4, lk(1, 'anonymous') - 0.2, 'black', WHITE, track=0.08, glow=0.2)
    t_thr = lk(1, 'thread') - 0.6
    a = fade(t, t_thr, d + 1, 0.6, 0.5)
    if a > 0:
        dy = (1 - eout((t - t_thr) / 0.8)) * 40
        c.save(); c.translate(0, dy)
        rrect(c, 120, 70, 1800, 118, 10, (0.2, 0.2, 0.24), a * 0.9)
        text(c, '/x/  ·  PARANORMAL', 150, 104, 24, 'xbold', YEL, a, 'left', 0.12, shadow=False)
        text(c, 'ANONYMOUS IMAGEBOARD', 1770, 104, 20, 'semi', WHITE, a * 0.6, 'right', 0.2, shadow=False)
        pk = eout((t - t_thr - 0.9) / 0.8)
        post_card(c, 120, 140, 1800, 520, 'Anonymous', '05/12/19 (Sun)  No.21428517',
                  ['post disquieting images', "that just feel 'off'"], a, still('photo', 47.5, sepia=True), pk)
        c.restore()
    for w, s, x, y in [('Yellowed', 'YELLOWED WALLPAPER', 1240, 545), ('Stained', 'STAINED CARPET', 1240, 545), ('Harsh', 'HARSH LIGHTS', 1240, 545)]:
        pass
    tags = [('Yellowed', 'YELLOWED WALLPAPER'), ('Stained', 'STAINED CARPET'), ('Harsh', 'HARSH LIGHTS'), ('people', 'NO PEOPLE'), ('explanation', 'NO EXPLANATION')]
    for i, (w, s) in enumerate(tags):
        t0 = lk(1, w) - 0.1
        text_anim(c, s, 160, 380 + i * 34, 24, t, t0, lk(1, 'next') - 0.3, 'xbold', YEL, 'left', 0.12, fi=0.3)
    t_nx = lk(1, 'next') - 0.3
    a2 = fade(t, t_nx, d + 1, 0.6, 0.5)
    if a2 > 0:
        dy = (1 - eout((t - t_nx) / 0.8)) * 60
        c.save(); c.translate(0, dy)
        post_card(c, 220, 590, 1700, 900, 'Anonymous', '05/13/19 (Mon)',
                  ["If you're not careful and you noclip out of reality in the", 'wrong areas, you\'ll end up in the Backrooms...'], a2)
        c.restore()
    chapter(c, t, '01', 'THE PHOTO', t0=lk(1, 'anonymous'))

# =====================================================================
def noclip_diag(c, t, t0, t1):
    a = fade(t, t0, t1, 0.5, 0.5)
    if a <= 0: return
    x0, y0 = 1380, 120
    rrect(c, x0, y0, x0 + 440, y0 + 300, 18, (0.05, 0.05, 0.07), a * 0.8)
    rrect(c, x0, y0, x0 + 440, y0 + 300, 18, WHITE, a * 0.15, stroke=1.5)
    line(c, x0 + 220, y0 + 40, x0 + 220, y0 + 210, YEL, a, 8)
    u = ((t - t0) * 0.45) % 1.0
    px = x0 + 60 + 320 * u
    line(c, x0 + 60, y0 + 125, x0 + 380, y0 + 125, WHITE, a * 0.4, 2)
    glow_dot(c, px, y0 + 125, 30, (0.6, 1, 0.7), a); circle(c, px, y0 + 125, 9, (0.7, 1, 0.8), a)
    text(c, 'NOCLIP', x0 + 220, y0 + 252, 30, 'black', WHITE, a, track=0.15)
    text(c, 'A GAME GLITCH: WALKING THROUGH WALLS', x0 + 220, y0 + 282, 16, 'semi', YEL, a, track=0.12)

def s2(c, t):
    d = DUR[2]
    t_wa = lk(2, 'wandering') - 0.2
    L = flicker(t, t_wa, 2.2, 2, 0.15) * (1 - 0.55 * sstep(t_wa, t_wa + 2.5, t))
    walk(c, 2, t, L, tint=(1.0, 0.97, 0.9))
    darken(c, 0.25)
    t_clip = lk(2, 'clip') - 0.2
    noclip_diag(c, t, t_clip, lk(2, 'moist') - 0.2)
    phr = [('clip', 'NOCLIP OUT OF REALITY', WHITE), ('moist', 'OLD MOIST CARPET', WHITE), ('madness', 'THE MADNESS OF MONO-YELLOW', YEL),
           ('hum', 'MAX HUM-BUZZ', WHITE)]
    for i, (w, s, cc) in enumerate(phr):
        t0 = lk(2, w) - 0.2
        t1 = lk(2, phr[i + 1][0]) - 0.25 if i + 1 < len(phr) else lk(2, 'six') - 0.2
        caption(c, s, t, t0, t1, 560, 76, cc)
    t6 = lk(2, 'six') - 0.2; t10 = lk(2, 'ten') - 0.3
    a = fade(t, t6, t_wa, 0.5, 0.5)
    if a > 0:
        v = 6e8 * eout((t - t6) / 2.2)
        text(c, counter(v), 960, 470, 120, 'black', YEL, a, track=0.02, glow=0.4)
        text(c, 'SQUARE MILES OF EMPTY ROOMS', 960, 530, 30, 'semi', WHITE, a, track=0.3)
        ka = sstep(t10, t10 + 0.5, t)
        for i in range(10):
            ki = sstep(t10 + i * 0.12, t10 + i * 0.12 + 0.3, t)
            x = 960 + (i - 4.5) * 92
            p = skia.Paint(AntiAlias=True)
            p.setShader(skia.GradientShader.MakeRadial((x - 10, 650), 46, [col((0.45, 0.75, 1.0), a * ki), col((0.1, 0.35, 0.7), a * ki)]))
            c.drawCircle(x, 660, 36 * (0.6 + 0.4 * ki), p)
            circle(c, x - 8, 652, 14 * ki, (0.3, 0.75, 0.35), a * ki * 0.85)
        text(c, '≈ 10 × ALL THE LAND ON EARTH', 960, 760, 40, 'black', WHITE, a * ka, track=0.08)
    t_def = lk(2, 'definitely') - 0.4
    a = fade(t, t_def, d + 1, 0.3, 0.5)
    if a > 0:
        jit = 3 * math.sin(t * 70)
        text(c, 'IT HAS DEFINITELY HEARD YOU', 960 + jit, 560, 72, 'black', RED, a, track=0.08, glow=0.6)
    chapter(c, t, '02', 'THE REPLY')

# =====================================================================
EYES = [(_rng.uniform(150, 1770), _rng.uniform(150, 930), _rng.uniform(0, 6), _rng.uniform(0.6, 1.3)) for _ in range(16)]
LEVELS = [('LEVEL 0', 'THE YELLOW ROOMS', (0.85, 0.75, 0.38), 'zero'), ('LEVEL 1', 'ENDLESS PARKING GARAGE', (0.55, 0.57, 0.6), 'parking'),
          ('LEVEL 2', 'HOT, NARROW TUNNELS', (0.7, 0.33, 0.2), 'tunnels')]

def slab(c, cx, cy, wd, dp, th, color, a):
    # isometric slab: top diamond + two side faces
    hw, hd = wd / 2, dp / 2
    top = [(cx, cy - hd), (cx + hw, cy), (cx, cy + hd), (cx - hw, cy)]
    def poly(pts, cc, al):
        p = skia.Path(); p.moveTo(*pts[0])
        for q in pts[1:]: p.lineTo(*q)
        p.close(); c.drawPath(p, skia.Paint(AntiAlias=True, Color4f=col(cc, al)))
    r, g, b = color
    poly([(cx - hw, cy), (cx, cy + hd), (cx, cy + hd + th), (cx - hw, cy + th)], (r * 0.55, g * 0.55, b * 0.55), a)
    poly([(cx + hw, cy), (cx, cy + hd), (cx, cy + hd + th), (cx + hw, cy + th)], (r * 0.4, g * 0.4, b * 0.4), a)
    poly(top, color, a)
    # grid on top
    for k in range(1, 6):
        u = k / 6
        line(c, lerp(top[3][0], top[0][0], u), lerp(top[3][1], top[0][1], u), lerp(top[2][0], top[1][0], u), lerp(top[2][1], top[1][1], u), (0, 0, 0), a * 0.15, 1.2)
        line(c, lerp(top[0][0], top[1][0], u), lerp(top[0][1], top[1][1], u), lerp(top[3][0], top[2][0], u), lerp(top[3][1], top[2][1], u), (0, 0, 0), a * 0.15, 1.2)

def s3(c, t):
    d = DUR[3]
    c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color4f=col((0.04, 0.035, 0.03))))
    glow_dot(c, 960, 300, 900, (0.5, 0.42, 0.15), 0.18)
    caption(c, 'FAN STORIES EXPLODE', t, 0.4, lk(3, 'SCP') - 0.4, 540, 64, WHITE)
    a = fade(t, lk(3, 'SCP') - 0.3, lk(3, 'zero') - 0.2, 0.4, 0.4)
    text(c, 'FAN WIKIS', 960, 500, 80, 'black', YEL, a, track=0.06, glow=0.3)
    text(c, 'INSPIRED BY THE SCP FOUNDATION', 960, 560, 28, 'semi', WHITE, a, track=0.25)
    t_cr = lk(3, 'creatures') - 0.4
    t0 = lk(3, 'zero') - 0.4
    if t > t0 - 0.2:
        nshow = 0
        for i, (_, _, _, w) in enumerate(LEVELS):
            if t > lk(3, w) - 0.4: nshow = i + 1
        t_h = lk(3, 'Hundreds') - 0.3
        extra = int(clamp((t - t_h) / 2.5) * 6) if t > t_h else 0
        pan = 0
        for i in range(1, nshow): pan = max(pan, 0)
        target = (nshow - 1) * 200 + extra * 120
        # smooth pan: recompute from times
        pan = 0
        pan += 720 * ease((t - t_h) / 3.0)
        dim = 1 - 0.6 * sstep(t_cr, t_cr + 1.0, t)
        for i in range(3 + 6):
            if i < 3:
                lab, sub, cc, w = LEVELS[i]
                ti = lk(3, w) - 0.4
            else:
                lab, sub, cc = f'LEVEL {i}' if i < 8 else 'LEVEL 100+', '', (0.35, 0.3, 0.25)
                ti = t_h + (i - 3) * 0.4
            k = eout((t - ti) / 0.8)
            if k <= 0: continue
            y = 400 + i * 200 - pan + (1 - k) * 80
            if y < -200 or y > H + 200: continue
            slab(c, 820, y, 700, 300, 46, cc, k * dim * (1 if i < 3 else 0.7))
            text(c, lab, 1260, y + 10, 46, 'black', WHITE, k * dim, 'left', 0.05)
            if sub: text(c, sub, 1260, y + 50, 24, 'semi', cc, k * dim, 'left', 0.2)
    a = fade(t, t_cr, d + 1, 0.8, 0.4)
    if a > 0:
        for (x, y, ph, sz) in EYES:
            blink = 1.0 if math.sin(t * 1.3 + ph * 3) > -0.85 else 0.0
            ap = a * sstep(0, 1, (t - t_cr) * 1.5 - ph * 0.15) * blink
            for dx in (-14 * sz, 14 * sz):
                glow_dot(c, x + dx, y, 22 * sz, (1, 0.95, 0.75), ap * 0.6)
                p = skia.Paint(AntiAlias=True, Color4f=col((1, 1, 0.9), ap))
                c.drawOval(skia.Rect(x + dx - 6 * sz, y - 3 * sz, x + dx + 6 * sz, y + 3 * sz), p)
        caption(c, 'AND THE CREATURES SAID TO LIVE INSIDE', t, t_cr + 0.4, d + 1, 980, 40, WHITE)
    chapter(c, t, '03', 'THE LORE', t0=0.3)

# =====================================================================
def vhs(arr, t):
    f = arr.astype(np.float32)
    g = f.mean(-1, keepdims=True); f = f * 0.7 + g * 0.3
    f[:, 4:, 0] = f[:, :-4, 0]; f[:, :-3, 2] = f[:, 3:, 2]
    f[::2] *= 0.82
    r = np.random.default_rng(abs(int(t * 30)))
    f += r.normal(0, 7, f.shape[:2])[..., None]
    by = int((t * 140) % (arr.shape[0] + 60)) - 30
    y0, y1 = max(0, by), min(arr.shape[0], by + 18)
    if y1 > y0:
        f[y0:y1] = np.roll(f[y0:y1], int(r.integers(6, 20)), axis=1) * 1.25
    return np.clip(f, 0, 255).astype(np.uint8)

def s4(c, t):
    d = DUR[4]
    c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color4f=col((0.03, 0.03, 0.035))))
    g = START[4] + t
    arr = vhs(rooms.frame(SPEED * g, g, 0.95, tint=(1.0, 0.95, 0.85)), t)
    x0, y0, x1, y1 = 110, 190, 1110, 752
    rrect(c, x0 - 40, y0 - 40, x1 + 40, y1 + 90, 34, (0.16, 0.15, 0.15), 1)
    rrect(c, x0 - 40, y0 - 40, x1 + 40, y1 + 90, 34, WHITE, 0.08, stroke=2)
    img_rect(c, arr, x0, y0, x1, y1)
    rrect(c, x0, y0, x1, y1, 18, (0, 0, 0), 0.6, stroke=10)
    for k in range(3):
        circle(c, x1 - 40 - k * 46, y1 + 46, 12, (0.3, 0.3, 0.3), 1)
    p = skia.Path(); p.moveTo(x0 + 40, y0 + 36); p.lineTo(x0 + 40, y0 + 72); p.lineTo(x0 + 70, y0 + 54); p.close()
    c.drawPath(p, skia.Paint(AntiAlias=True, Color4f=col(WHITE, 0.9)))
    text(c, 'PLAY', x0 + 84, y0 + 66, 34, 'semi', WHITE, 0.9, 'left', 0.1, shadow=False)
    tc = int(t * 30)
    text(c, f'SP  00:{tc // 1800:02d}:{(tc // 30) % 60:02d}', x1 - 30, y1 - 30, 30, 'semi', WHITE, 0.9, 'right', 0.08, shadow=False)
    cx = 1250
    stats = [('2022', 'JANUARY 2022', 'A SHORT VIDEO ON YOUTUBE', WHITE), ('sixteen', 'AGE 16', 'KANE PARSONS', YEL)]
    for i, (w, big, sub, cc) in enumerate(stats):
        t0 = lk(4, w) - 0.3
        a = fade(t, t0, d + 1, 0.5, 0.5)
        k = eout((t - t0) / 0.7)
        text(c, big, cx + (1 - k) * 40, 260 + i * 170, 64, 'black', cc, a, 'left', 0.04)
        text(c, sub, cx + (1 - k) * 40, 305 + i * 170, 22, 'semi', WHITE, a * 0.8, 'left', 0.25)
    t9 = lk(4, 'ninety') - 0.3
    a = fade(t, t9, d + 1, 0.5, 0.5)
    if a > 0:
        v = 9e7 * eout((t - t9) / 2.0)
        text(c, counter(v) + '+', cx, 600, 64, 'black', WHITE, a, 'left', 0.02)
        text(c, 'VIEWS ON THE FIRST VIDEO', cx, 645, 22, 'semi', YEL, a, 'left', 0.25)
    t2 = lk(4, 'series') - 0.2
    a = fade(t, t2, d + 1, 0.5, 0.5)
    if a > 0:
        v = 2e8 * eout((t - t2) / 2.0)
        text(c, '~' + counter(v), cx, 770, 64, 'black', WHITE, a, 'left', 0.02)
        text(c, 'VIEWS ON THE SERIES', cx, 815, 22, 'semi', YEL, a, 'left', 0.25)
    text_anim(c, 'IS THIS REAL?', 610, 900, 40, t, lk(4, 'real') - 0.2, t9 - 0.2, 'black', RED, track=0.1, glow=0.3)
    chapter(c, t, '04', 'THE VIDEO')

# =====================================================================
def s5(c, t):
    d = DUR[5]
    walk(c, 5, t, 0.85, tint=(0.92, 0.96, 1.0))
    darken(c, 0.3)
    tl = lk(5, 'liminal') - 0.3
    a = fade(t, tl, lk(5, 'brain') - 0.3, 0.5, 0.5)
    text(c, 'LIMINAL SPACES', 960, 470, 110, 'black', YEL, a, track=0.06, glow=0.4)
    for i, (w, s) in enumerate([('hallways', 'HALLWAYS'), ('malls', 'EMPTY MALLS'), ('schools', 'SCHOOLS AT NIGHT')]):
        t0 = lk(5, w) - 0.2
        aa = a * sstep(t0, t0 + 0.4, t)
        text(c, s, 960 + (i - 1) * 470, 590, 34, 'xbold', WHITE, aa, track=0.15)
    text_anim(c, 'BUILT FOR PASSING THROUGH. NEVER FOR STAYING.', 960, 680, 30, t, lk(5, 'passing') - 0.3, lk(5, 'brain') - 0.3, 'semi', WHITE, track=0.15)
    text_anim(c, 'SOMETHING IS WRONG...', 960, 560, 80, t, lk(5, 'wrong') - 0.3, lk(5, 'uncanny') - 0.6, 'black', WHITE, track=0.06, glow=0.2)
    text_anim(c, 'BUT YOU CAN\'T SAY WHAT', 960, 630, 32, t, lk(5, 'say') - 0.2, lk(5, 'uncanny') - 0.6, 'semi', YEL, track=0.25)
    tu = lk(5, 'uncanny') - 0.4
    ti = lk(5, 'imagination') - 0.8
    a = fade(t, tu, ti, 0.5, 0.5)
    if a > 0:
        text(c, 'THE UNCANNY VALLEY', 960, 420, 90, 'black', WHITE, a, track=0.05, glow=0.2)
        text(c, 'OF PLACES', 960, 485, 40, 'black', YEL, a, track=0.4)
        ga = a * sstep(lk(5, 'Familiar') - 0.4, lk(5, 'Familiar'), t)
        x0, x1, y = 460, 1460, 680
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([(x0, y), (x1, y)], [col((0.45, 0.8, 1.0), ga), col(RED, ga)]))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y - 8, x1, y + 8), 8, 8), p)
        text(c, 'FAMILIAR', x0, y + 56, 26, 'xbold', (0.55, 0.85, 1.0), ga, 'left', 0.2)
        text(c, 'THREATENING', x1, y + 56, 26, 'xbold', RED, ga * sstep(lk(5, 'Strange') - 0.4, lk(5, 'Strange'), t), 'right', 0.2)
        nx = 960 + 120 * math.sin(t * 1.7) * sstep(lk(5, 'Strange') - 0.5, lk(5, 'Strange') + 0.5, t)
        circle(c, nx, y, 16, WHITE, ga); glow_dot(c, nx, y, 50, WHITE, ga * 0.5)
    caption(c, 'YOUR IMAGINATION FILLS IN THE REST', t, ti, d + 1, 560, 56, WHITE)
    chapter(c, t, '05', 'WHY IT SCARES US')

# =====================================================================
def s6(c, t):
    d = DUR[6]
    c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color4f=col((0.03, 0.04, 0.06))))
    for x in range(0, W, 60): line(c, x, 0, x, H, CYAN, 0.04, 1)
    for y in range(0, H, 60): line(c, 0, y, W, y, CYAN, 0.04, 1)
    t_cr = lk(6, 'cracked') - 0.4
    a = fade(t, 0.3, lk(6, 'archives') - 0.4, 0.5, 0.5)
    if a > 0:
        yr = 2019 + int(clamp((t - lk(6, '2024') + 1.2) / 1.2) * 5)
        text(c, str(yr), 960, 560, 200, 'black', WHITE if yr < 2024 else YEL, a, track=0.04, glow=0.3)
        text(c, 'NOBODY KNEW WHERE THE PHOTO CAME FROM' if yr < 2024 else 'INTERNET DETECTIVES CRACK THE CASE', 960, 650, 28, 'semi', WHITE, a, track=0.2)
    ta = lk(6, 'archives') - 0.3; to = lk(6, 'Oshkosh') - 0.3
    a = fade(t, ta, to + 0.2, 0.5, 0.4)
    if a > 0:
        rrect(c, 410, 380, 1510, 470, 45, (0.12, 0.13, 0.16), a)
        rrect(c, 410, 380, 1510, 470, 45, WHITE, a * 0.2, stroke=2)
        q = 'Dsc00161.jpg'
        n = int(clamp((t - ta - 0.3) / 1.2) * len(q))
        circle(c, 470, 425, 16, WHITE, a * 0.8, fill=False, w=3); line(c, 482, 437, 496, 451, WHITE, a * 0.8, 3)
        text(c, q[:n] + ('|' if int(t * 3) % 2 else ''), 520, 438, 36, 'semi', WHITE, a, 'left', 0.02, shadow=False)
        text(c, 'SEARCHING OLD WEB ARCHIVES...', 960, 540, 24, 'semi', CYAN, a * (0.5 + 0.5 * math.sin(t * 6)), track=0.25)
        for i in range(5):
            ra = a * sstep(ta + 1.6 + i * 0.25, ta + 1.9 + i * 0.25, t)
            rrect(c, 410, 590 + i * 62, 410 + 1100 * (0.5 + 0.1 * ((i * 7) % 5)), 616 + i * 62, 6, WHITE, ra * 0.12)
    tw = lk(6, '2002') - 0.4
    a = fade(t, to, tw + 0.2, 0.5, 0.4)
    if a > 0:
        k = eout((t - to) / 0.6)
        x, y = 960, 470 - (1 - k) * 120
        glow_dot(c, 960, 520, 300, YEL, a * 0.25)
        circle(c, 960, 528, 46 * k, YEL, a * 0.4, fill=False, w=2)
        circle(c, 960, 528, 90 * k, YEL, a * 0.2, fill=False, w=2)
        p = skia.Path(); p.moveTo(x, y + 58); p.cubicTo(x - 40, y + 10, x - 40, y - 40, x, y - 40); p.cubicTo(x + 40, y - 40, x + 40, y + 10, x, y + 58); p.close()
        c.drawPath(p, skia.Paint(AntiAlias=True, Color4f=col(RED, a)))
        circle(c, x, y - 4, 14, WHITE, a)
        text(c, 'OSHKOSH, WISCONSIN', 960, 690, 72, 'black', WHITE, a, track=0.05)
        text(c, '44.02° N  ·  88.54° W  ·  A HOBBY SHOP BLOG', 960, 745, 26, 'semi', YEL, a, track=0.2)
    a = fade(t, tw, d + 1, 0.6, 0.5)
    if a > 0:
        k = eout((t - tw) / 0.9)
        c.save(); c.translate(960, 500); c.rotate(-4 + 4 * (1 - k)); c.scale(0.9 + 0.1 * k, 0.9 + 0.1 * k)
        rrect(c, -380, -260, 380, 300, 6, (0, 0, 0), a * 0.5, blur=20)
        rrect(c, -380, -260, 380, 300, 6, (0.95, 0.94, 0.9), a)
        img_rect(c, still('photo', 47.5, sepia=True), -350, -230, 350, 164, a)
        text(c, 'JUNE 12, 2002', 0, 228, 38, 'black', (0.15, 0.15, 0.15), a, shadow=False, track=0.05)
        text(c, 'DSC00161.JPG  ·  AN OLD FURNITURE STORE', 0, 266, 18, 'semi', (0.3, 0.3, 0.3), a, shadow=False, track=0.15)
        c.restore()
        text_anim(c, 'AN ORDINARY PHOTO. A MODERN LEGEND.', 960, 960, 44, t, lk(6, 'ordinary') - 0.3, d + 1, 'black', WHITE, track=0.06)
    chapter(c, t, '06', 'THE REAL ROOM')

# =====================================================================
def s7(c, t):
    d = DUR[7]
    c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color4f=col((0.03, 0.03, 0.03))))
    for i, ph in enumerate((0.0, 2.1)):
        ang = math.sin(t * 0.6 + ph) * 0.5
        bx = 960 + (i * 2 - 1) * 520
        p = skia.Paint(AntiAlias=True)
        path = skia.Path(); path.moveTo(bx, H + 50)
        path.lineTo(bx + math.sin(ang - 0.12) * 1500, H + 50 - math.cos(ang - 0.12) * 1500)
        path.lineTo(bx + math.sin(ang + 0.12) * 1500, H + 50 - math.cos(ang + 0.12) * 1500); path.close()
        p.setShader(skia.GradientShader.MakeRadial((bx, H + 50), 1500, [col(YEL, 0.22), col(YEL, 0)]))
        p.setBlendMode(skia.BlendMode.kPlus); c.drawPath(path, p)
    caption(c, 'HOLLYWOOD', t, lk(7, 'Hollywood') - 0.6, lk(7, 'A24') - 0.3, 560, 130, YEL, 0.5)
    tb = lk(7, 'A24') - 0.3; tt = lk(7, 'ten') - 0.4
    a = fade(t, tb, tt, 0.5, 0.5)
    if a > 0:
        text(c, 'BACKROOMS', 960, 520, 130, 'black', WHITE, a, track=0.12, glow=0.3)
        text(c, '(2026)', 960, 590, 34, 'semi', YEL, a, track=0.4)
        text(c, 'DIRECTED BY KANE PARSONS  ·  AGE ~20', 960, 680, 28, 'semi', WHITE, a * sstep(lk(7, 'directed') - 0.3, lk(7, 'directed'), t), track=0.2)
    a = fade(t, tt, d + 1, 0.5, 0.5)
    if a > 0:
        base = 860
        k1 = eout((t - tt) / 1.0)
        bw = 220
        h1 = 18 * k1
        rrect(c, 560, base - h1, 560 + bw, base, 6, (0.6, 0.6, 0.65), a)
        text(c, '$10M', 560 + bw / 2, base - h1 - 24, 56, 'black', WHITE, a)
        text(c, 'BUDGET', 560 + bw / 2, base + 50, 24, 'semi', WHITE, a * 0.8, track=0.3)
        tf = lk(7, 'four') - 0.4
        k2 = eout((t - tf) / 2.2)
        h2 = 620 * k2
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([(0, base), (0, base - 620)], [col((0.8, 0.6, 0.15), a), col(YEL, a)]))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(1140, base - h2, 1140 + bw, base), 6, 6), p)
        text(c, f'${int(400 * k2)}M+', 1140 + bw / 2, base - h2 - 24, 56, 'black', YEL, a * sstep(tf, tf + 0.2, t), glow=0.3)
        text(c, 'WORLDWIDE BOX OFFICE', 1140 + bw / 2, base + 50, 24, 'semi', WHITE, a * 0.8 * sstep(tf, tf + 0.2, t), track=0.3)
        tg = lk(7, 'biggest') - 0.3
        text_anim(c, "BIGGEST OPENING IN A24'S HISTORY", 960, 150, 46, t, tg, d + 1, 'black', WHITE, track=0.06)
    chapter(c, t, '07', 'HOLLYWOOD')

# =====================================================================
def s8(c, t):
    d = DUR[8]
    th = lk(8, 'hum') - 0.2; tl = lk(8, 'look') - 0.4; tsub = lk(8, 'Subscribe') - 0.3
    L = flicker(t, th, 2.0, 8, 0.3)
    L *= 1 - sstep(tl, tl + 1.2, t) * 0.92
    if t < tsub + 1:
        walk(c, 8, t, L, tint=(1.0, 0.95, 0.85), a=1 - sstep(tsub - 0.3, tsub + 0.5, t))
    caption(c, 'A FORGOTTEN PHOTO → A WORLDWIDE PHENOMENON'.replace('→', '·'), t, 0.4, lk(8, 'remind') - 0.3, 560, 48, WHITE)
    caption(c, "THE SCARIEST PLACES AREN'T HAUNTED HOUSES", t, lk(8, 'remind') - 0.2, lk(8, 'ordinary') - 0.4, 560, 56, WHITE)
    caption(c, 'ALONE IN AN EMPTY HALLWAY', t, lk(8, 'next') - 0.2, lk(8, 'listen') - 0.3, 560, 64, WHITE)
    caption(c, 'THE ORDINARY ONES...', t, lk(8, 'ordinary') - 0.3, lk(8, 'next') - 0.3, 520, 80, WHITE)
    text_anim(c, 'WHEN EVERYONE ELSE IS GONE', 960, 600, 36, t, lk(8, 'everyone') - 0.2, lk(8, 'next') - 0.3, 'semi', YEL, track=0.25)
    caption(c, 'LISTEN CAREFULLY', t, lk(8, 'listen') - 0.2, th + 0.5, 560, 64, WHITE)
    a = fade(t, tl + 0.2, tsub, 0.4, 0.4)
    if a > 0:
        jit = 2 * math.sin(t * 80)
        text(c, "DON'T LOOK BACK", 960 + jit, 560, 110, 'black', RED, a, track=0.08, glow=0.6)
    sa = fade(t, tsub, d + 2, 0.5, 0.5)
    if sa > 0:
        clicked = t > tsub + 1.4
        rrect(c, 730, 460, 1190, 564, 52, (0.86, 0.08, 0.1) if not clicked else (0.27, 0.27, 0.3), sa)
        text(c, 'SUBSCRIBE' if not clicked else 'SUBSCRIBED', 960, 528, 40, 'xbold', WHITE, sa, track=0.08, shadow=False)
        text_anim(c, 'MORE STORIES FROM THE STRANGEST CORNERS OF THE INTERNET', 960, 660, 26, t, tsub + 0.8, d + 2, 'semi', YEL, track=0.15)
        if t > d - 3.0:
            text(c, 'THANKS FOR WATCHING', 960, 820, 44, 'black', WHITE, sa * sstep(d - 3.0, d - 2.2, t), track=0.12)

SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8]
