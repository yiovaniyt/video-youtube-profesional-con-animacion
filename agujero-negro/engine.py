"""Shared drawing engine: starfield, black hole renderer, text, helpers."""
import math, numpy as np, skia
import os
HERE = os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageFilter
from timing import W, H

rng0 = np.random.default_rng(7)

# ---------------------------------------------------------------- utils
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def sstep(a, b, x):
    t = clamp((x - a) / (b - a)) if b != a else (1.0 if x >= b else 0.0)
    return t * t * (3 - 2 * t)

def ease(t):  # easeInOutCubic
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2

def eout(t):
    t = clamp(t); return 1 - (1 - t) ** 3

def lerp(a, b, t):
    return a + (b - a) * t

def loglerp(a, b, t):
    return math.exp(lerp(math.log(a), math.log(b), t))

def fade(t, t0, t1, fi=0.5, fo=0.5):
    """1 inside [t0,t1] with fades"""
    return sstep(t0, t0 + fi, t) * (1 - sstep(t1 - fo, t1, t))

def np_sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def fft_blur(img, sigma, wrap=True):
    """gaussian blur via FFT (wraps). img: 2D float"""
    h, w = img.shape
    fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.rfftfreq(w)[None, :]
    if np.isscalar(sigma):
        sy = sx = sigma
    else:
        sy, sx = sigma
    k = np.exp(-2 * (math.pi ** 2) * ((fy * sy) ** 2 + (fx * sx) ** 2))
    return np.fft.irfft2(np.fft.rfft2(img) * k, s=(h, w))

# ---------------------------------------------------------------- fonts
FONTS = {
    'black': skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'),
    'xbold': skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'),
    'bold': skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'),
    'semi': skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'),
    'med': skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/Inter-Medium.otf'),
    'light': skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/InterDisplay-Light.otf'),
}
for k, v in list(FONTS.items()):
    if v is None:
        FONTS[k] = skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/Inter-Bold.otf')

def col(rgb, a=1.0):
    r, g, b = rgb
    return skia.Color4f(r, g, b, clamp(a))

WHITE = (1, 1, 1)
ACC = (1.0, 0.66, 0.25)      # warm orange accent
CYAN = (0.45, 0.85, 1.0)
RED = (1.0, 0.32, 0.25)

def text(c, s, x, y, size, font='bold', color=WHITE, a=1.0, align='center', track=0.0, glow=0.0, shadow=True):
    """draw string with tracking (letter spacing, in em). y = baseline."""
    if a <= 0.003:
        return 0
    f = skia.Font(FONTS[font], size)
    f.setSubpixel(True); f.setEdging(skia.Font.Edging.kSubpixelAntiAlias)
    sp = track * size
    widths = [f.measureText(ch) for ch in s]
    total = sum(widths) + sp * (len(s) - 1)
    if align == 'center':
        x0 = x - total / 2
    elif align == 'right':
        x0 = x - total
    else:
        x0 = x
    def run(paint):
        xx = x0
        if sp == 0:
            c.drawString(s, xx, y, f, paint)
        else:
            for ch, wd in zip(s, widths):
                c.drawString(ch, xx, y, f, paint); xx += wd + sp
    if shadow:
        p = skia.Paint(AntiAlias=True, Color4f=col((0, 0, 0), a * 0.55))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, size * 0.12))
        run(p)
    if glow > 0:
        p = skia.Paint(AntiAlias=True, Color4f=col(color, a * glow))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, size * 0.25))
        run(p)
    p = skia.Paint(AntiAlias=True, Color4f=col(color, a))
    run(p)
    return total

def text_anim(c, s, x, y, size, t, t0, t1, font='bold', color=WHITE, align='center', track=0.0, glow=0.0, rise=24, fi=0.6, fo=0.5):
    a = fade(t, t0, t1, fi, fo)
    if a <= 0:
        return
    dy = (1 - eout((t - t0) / fi)) * rise
    text(c, s, x, y + dy, size, font, color, a, align, track, glow)

def line(c, x0, y0, x1, y1, color=WHITE, a=1.0, w=2.0, glow=0.0, cap=True):
    if a <= 0.003: return
    p = skia.Paint(AntiAlias=True, Color4f=col(color, a), StrokeWidth=w, Style=skia.Paint.kStroke_Style)
    if cap: p.setStrokeCap(skia.Paint.kRound_Cap)
    if glow:
        g = skia.Paint(p); g.setColor4f(col(color, a * glow)); g.setStrokeWidth(w * 3)
        g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, w * 3)); c.drawLine(x0, y0, x1, y1, g)
    c.drawLine(x0, y0, x1, y1, p)

def circle(c, x, y, r, color=WHITE, a=1.0, fill=True, w=2.0, blur=0.0, dash=None, blend=None):
    if a <= 0.003 or r <= 0: return
    p = skia.Paint(AntiAlias=True, Color4f=col(color, a))
    if not fill:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if dash: p.setPathEffect(skia.DashPathEffect.Make(dash, 0))
    if blend: p.setBlendMode(blend)
    c.drawCircle(x, y, r, p)

def glow_dot(c, x, y, r, color, a=1.0):
    """soft additive glow"""
    if a <= 0.003 or r <= 0: return
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, y), r, [col(color, a), col(color, a * 0.35), col(color, 0)], [0, 0.25, 1]))
    p.setBlendMode(skia.BlendMode.kPlus)
    c.drawCircle(x, y, r, p)

def arrow(c, x0, y0, x1, y1, color=WHITE, a=1.0, w=3.0, head=14, glow=0.0):
    if a <= 0.003: return
    ang = math.atan2(y1 - y0, x1 - x0)
    L = math.hypot(x1 - x0, y1 - y0)
    hd = min(head, L * 0.5)
    bx, by = x1 - math.cos(ang) * hd * 0.8, y1 - math.sin(ang) * hd * 0.8
    line(c, x0, y0, bx, by, color, a, w, glow)
    path = skia.Path()
    path.moveTo(x1, y1)
    path.lineTo(x1 - math.cos(ang - 0.45) * hd, y1 - math.sin(ang - 0.45) * hd)
    path.lineTo(x1 - math.cos(ang + 0.45) * hd, y1 - math.sin(ang + 0.45) * hd)
    path.close()
    c.drawPath(path, skia.Paint(AntiAlias=True, Color4f=col(color, a)))

def callout(c, px, py, lx, ly, title, sub, t, t0, t1, color=ACC, align='left'):
    """dot at (px,py), leader line to (lx,ly), label."""
    a = fade(t, t0, t1, 0.4, 0.5)
    if a <= 0: return
    k = eout((t - t0) / 0.7)
    circle(c, px, py, 6, color, a); circle(c, px, py, 14 * (1 + 0.15 * math.sin(t * 4)), color, a * 0.5, fill=False, w=1.5)
    mx, my = lerp(px, lx, k), lerp(py, ly, k)
    line(c, px, py, mx, my, color, a * 0.9, 2)
    ex = lx + (220 if align == 'left' else -220) * eout((t - t0 - 0.3) / 0.6)
    line(c, lx, ly, ex, ly, color, a * 0.9 * (k > 0.99), 2)
    tx = lx + 4 if align == 'left' else lx - 4
    al = 'left' if align == 'left' else 'right'
    ta = a * sstep(t0 + 0.4, t0 + 0.9, t)
    text(c, title, tx, ly - 16, 34, 'xbold', WHITE, ta, al, 0.02)
    if sub:
        text(c, sub, tx, ly + 40, 24, 'med', color, ta, al, 0.06)

def chapter(c, t, num, name, t0=0.3, dur=4.5):
    a = fade(t, t0, t0 + dur, 0.6, 0.8)
    if a <= 0: return
    k = eout((t - t0) / 0.9)
    x, y = 90, 110
    line(c, x, y - 32, x + 60 * k, y - 32, ACC, a, 3)
    text(c, num, x, y + 6, 26, 'semi', ACC, a, 'left', 0.2, shadow=True)
    text(c, name, x + 52, y + 6, 26, 'semi', WHITE, a, 'left', 0.2)

# ---------------------------------------------------------------- starfield
TW, TH = 4096, 2304

def make_starfield(seed=3):
    rng = np.random.default_rng(seed)
    img = np.zeros((TH, TW, 3), np.float32)
    # nebula
    neb = np.zeros((TH // 4, TW // 4), np.float32)
    def noise(sig, amp):
        n = rng.standard_normal((TH // 4, TW // 4)).astype(np.float32)
        n = fft_blur(n, sig); n /= (n.std() + 1e-6); return n * amp
    n1 = noise(60, 1.0) + noise(25, 0.5) + noise(10, 0.25)
    n2 = noise(80, 1.0) + noise(30, 0.4) + noise(8, 0.2)
    d1 = np.clip(n1 - 0.6, 0, None) ** 1.6
    d2 = np.clip(n2 - 0.8, 0, None) ** 1.6
    nebc = (d1[..., None] * np.array([0.10, 0.12, 0.35], np.float32) * 0.22 +
            d2[..., None] * np.array([0.35, 0.10, 0.30], np.float32) * 0.16)
    nebc = np.array(Image.fromarray(np.clip(nebc * 255 * 4, 0, 255).astype(np.uint8)).resize((TW, TH), Image.BICUBIC)).astype(np.float32) / 255 / 4
    img += nebc
    # dust lane milky band
    yy = np.linspace(-1, 1, TH)[:, None]; xx = np.linspace(-1, 1, TW)[None, :]
    band = np.exp(-((yy - 0.25 * xx) / 0.28) ** 2)
    dens = (band * (0.5 + 0.5 * np.clip(n1.repeat(4, 0).repeat(4, 1)[:TH, :TW] * 0.5 + 0.5, 0, 1)))
    img += dens[..., None] * np.array([0.05, 0.045, 0.055], np.float32)
    # stars
    def stars(n, bmin, bmax, extra_band=False):
        xs = rng.uniform(0, TW, n); ys = rng.uniform(0, TH, n)
        if extra_band:
            ys = (0.5 + 0.5 * (0.25 * (xs / TW * 2 - 1)) + rng.normal(0, 0.14, n)) * TH
            ys = np.mod(ys, TH)
        b = bmin + (bmax - bmin) * rng.random(n) ** 6
        temp = rng.random(n)
        cols = np.where(temp[:, None] < 0.25, [0.75, 0.85, 1.0], np.where(temp[:, None] < 0.75, [1.0, 0.97, 0.92], np.where(temp[:, None] < 0.92, [1.0, 0.85, 0.65], [1.0, 0.7, 0.5])))
        return xs, ys, b, cols
    for (n, bmin, bmax, band_) in [(26000, 0.04, 0.5, False), (22000, 0.03, 0.4, True)]:
        xs, ys, b, cols = stars(n, bmin, bmax, band_)
        xi = xs.astype(int) % TW; yi = ys.astype(int) % TH
        np.add.at(img, (yi, xi), (cols * b[:, None]).astype(np.float32))
    # bright stars with glow
    xs, ys, b, cols = stars(420, 0.6, 3.0)
    for x, y, bb, cc in zip(xs, ys, b, cols):
        r = int(2 + bb * 3)
        x0, y0 = int(x), int(y)
        ys_, xs_ = np.mgrid[-r * 3:r * 3 + 1, -r * 3:r * 3 + 1]
        d2 = (xs_ ** 2 + ys_ ** 2).astype(np.float32)
        k = bb * (np.exp(-d2 / (0.6 + 0.25 * bb) ** 2) + 0.06 * np.exp(-d2 / (r * 1.4) ** 2))
        yi = (y0 + ys_) % TH; xi = (x0 + xs_) % TW
        img[yi, xi] += k[..., None] * np.array(cc, np.float32)
    img = np.clip(img, 0, 1)
    return (img ** (1 / 1.15) * 255).astype(np.uint8)

STAR = None
STAR_SK = None

def init_assets():
    global STAR, STAR_SK
    import os
    p = os.path.join(HERE, 'cache_star.npy')
    if os.path.exists(p):
        STAR = np.load(p)
    else:
        STAR = make_starfield(); np.save(p, STAR)
    STAR = np.clip(STAR.astype(np.float32) * 1.35, 0, 255).astype(np.uint8)
    rgba = np.dstack([STAR, np.full(STAR.shape[:2], 255, np.uint8)])
    STAR_SK = skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType)
    _init_grid()
    _init_disknoise()

def draw_stars(c, cx, cy, zoom=1.0, a=1.0, rot=0.0):
    """cx,cy center in texture coords; zoom: screen px per texture px"""
    if a <= 0: return
    hw = W / 2 / zoom + 4; hh = H / 2 / zoom + 4
    cx = min(max(cx, hw), TW - hw); cy = min(max(cy, hh), TH - hh)
    c.save()
    c.translate(W / 2, H / 2); c.rotate(rot); c.scale(zoom, zoom); c.translate(-cx, -cy)
    p = skia.Paint(AntiAlias=True); p.setAlphaf(a)
    # tile 3x3 for wrap
    c.drawImage(STAR_SK, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p)
    c.restore()

# ---------------------------------------------------------------- black hole (numpy)
GX = GY = None
DN = None

def _init_grid():
    global GX, GY
    GY, GX = np.mgrid[0:H, 0:W].astype(np.float32)

def _init_disknoise():
    global DN
    rng = np.random.default_rng(11)
    n = rng.standard_normal((256, 2048)).astype(np.float32)
    a = fft_blur(n, (1.2, 40)); a /= a.std()
    b = fft_blur(rng.standard_normal((256, 2048)).astype(np.float32), (4, 120)); b /= b.std()
    d = 0.5 + 0.22 * a + 0.18 * b
    DN = np.clip(d, 0, 1.4).astype(np.float32)

CMAP_X = np.array([0, 0.08, 0.25, 0.5, 0.75, 1.0, 1.6], np.float32)
CMAP_C = np.array([[0, 0, 0], [0.25, 0.03, 0.0], [0.75, 0.22, 0.03], [1.0, 0.55, 0.18], [1.0, 0.82, 0.5], [1.0, 0.95, 0.85], [1, 1, 1]], np.float32)

def cmap(v):
    out = np.empty(v.shape + (3,), np.float32)
    for k in range(3):
        out[..., k] = np.interp(v, CMAP_X, CMAP_C[:, k])
    return out

def sample_tex(sx, sy):
    xi = np.abs(((sx.astype(np.int32)) + TW) % (2 * TW - 2) - (TW - 1))
    yi = np.abs(((sy.astype(np.int32)) + TH) % (2 * TH - 2) - (TH - 1))
    return STAR[yi, xi]

def bh_frame(t, bx, by, R, tcx=2048, tcy=1152, zoom=1.0, disk=1.0, k=0.2, roll=0.0, lens=1.25,
             star_a=1.0, rin=1.6, rout=4.6, gain=1.0, bloom=True, redshift=0.0):
    """Full-frame black hole render. Returns uint8 HxWx3.
    R: shadow radius (px). disk: opacity of accretion disk."""
    dx = GX - bx; dy = GY - by
    r2 = dx * dx + dy * dy + 1e-3
    r = np.sqrt(r2)
    thE = lens * R
    f = 1 - (thE * thE) / r2
    sx = tcx + dx * f / zoom; sy = tcy + dy * f / zoom
    bg = sample_tex(sx, sy).astype(np.float32) / 255.0 * star_a
    shadow = np_sstep(R * 0.985, R * 1.015, r)
    img = bg * shadow[..., None]
    if disk > 0.001:
        # region of interest
        ext = rout * R * 1.08
        x0 = int(max(0, bx - ext)); x1 = int(min(W, bx + ext))
        y0 = int(max(0, by - max(ext * k, 2.2 * R) - 4)); y1 = int(min(H, by + max(ext * k, 2.2 * R) + 4))
        if x1 > x0 and y1 > y0:
            sub = (slice(y0, y1), slice(x0, x1))
            ddx = dx[sub]; ddy = dy[sub]; rr = r[sub]
            cr, sr = math.cos(roll), math.sin(roll)
            ux = ddx * cr + ddy * sr; uy = -ddx * sr + ddy * cr
            omega = 0.9
            # ---- front/direct disk
            pz = uy / k
            rho = np.sqrt(ux * ux + pz * pz) / R
            phi = np.arctan2(pz, ux)
            def disk_val(rho, phi):
                rn = np.clip((rho - rin) / (rout - rin), 0, 1)
                prof = np_sstep(rin, rin + 0.12, rho) * (1 - np_sstep(rout * 0.75, rout, rho)) * np.exp(-rn * 2.2)
                ang = (phi / (2 * math.pi) - omega * t / np.maximum(rho, 0.5) ** 1.5 * 0.35) % 1.0
                ni = (rn * 255).astype(np.int32); ai = (ang * 2047).astype(np.int32)
                nz = DN[ni, ai]
                dop = 1 + 0.7 * np.cos(phi - math.pi)
                return prof * nz * dop
            v = disk_val(rho, phi) * gain * 1.6
            hide = (uy < 0) & (rr < R * 1.0)
            v = np.where(hide, 0, v)
            # ---- lensed back image (halo over top and below)
            u = (rr - R * 1.02) / (R * 0.95)
            rho_h = rin + np.clip(u, 0, 1.5) * (rout - rin) * 0.75
            phi_h = np.arctan2(uy, ux)
            top = np.clip(-uy / rr, 0, 1); bot = np.clip(uy / rr, 0, 1)
            wgt = (np_sstep(0.0, 0.35, top) * 1.0 + np_sstep(0.0, 0.5, bot) * 0.45) * (u > 0)
            vh = disk_val(rho_h, np.arctan2(np.abs(uy), ux)) * wgt * gain * 1.25
            # photon ring
            ring = np.exp(-((rr - R * 1.035) / (R * 0.018 + 0.8)) ** 2) * (0.9 + 0.5 * (-ux / rr)) * 0.9 * gain
            # composite: halo behind front disk
            tot = vh + ring
            add_back = cmap(np.clip(tot, 0, 1.6))
            front = cmap(np.clip(v, 0, 1.6))
            af = np.clip(v * 2.5, 0, 1)[..., None]
            region = img[sub]
            region = region + add_back * disk
            region = region * (1 - af * disk) + front * af * disk
            if redshift:
                pass
            img[sub] = region
    if bloom:
        img = add_bloom(img)
    return np.clip(img * 255, 0, 255).astype(np.uint8)

def add_bloom(img, strength=0.55):
    small = img[::4, ::4]
    br = np.clip(small - 0.55, 0, None)
    if br.max() < 0.01:
        return img
    pi = Image.fromarray(np.clip(br * 255, 0, 255).astype(np.uint8))
    b1 = np.asarray(pi.filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
    b2 = np.asarray(pi.filter(ImageFilter.GaussianBlur(22))).astype(np.float32) / 255
    b = b1 * 0.8 + b2 * 1.2
    bi = Image.fromarray(np.clip(b * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    return img + np.asarray(bi).astype(np.float32) / 255 * strength

def np_to_canvas(c, arr, a=1.0):
    h, w = arr.shape[:2]
    rgba = np.empty((h, w, 4), np.uint8); rgba[..., :3] = arr; rgba[..., 3] = 255
    im = skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType)
    p = skia.Paint(); p.setAlphaf(a)
    c.drawImageRect(im, skia.Rect(0, 0, W, H), skia.SamplingOptions(skia.FilterMode.kLinear), p)

# simple 2D black hole (skia) for diagram scenes
def bh_simple(c, x, y, R, t=0, a=1.0, ring=ACC):
    glow_dot(c, x, y, R * 2.6, (1.0, 0.45, 0.12), a * 0.35)
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, y), R * 1.25, [col((1, 0.8, 0.5), a), col(ring, a * 0.9), col((0.6, 0.15, 0.0), 0)], [0.78, 0.83, 1.0]))
    p.setBlendMode(skia.BlendMode.kPlus)
    c.drawCircle(x, y, R * 1.25, p)
    circle(c, x, y, R, (0, 0, 0), a)

# ---------------------------------------------------------------- 3D projection helper
def project(pts, cam_dist, tilt, yaw, fov=900, cx=W / 2, cy=H / 2):
    """pts: (...,3) world (x,y,z) with y up. returns screen x,y and depth"""
    x, y, z = pts[..., 0], pts[..., 1], pts[..., 2]
    cyw, syw = math.cos(yaw), math.sin(yaw)
    x1 = x * cyw - z * syw; z1 = x * syw + z * cyw
    ct, st = math.cos(tilt), math.sin(tilt)
    y2 = y * ct - z1 * st; z2 = y * st + z1 * ct
    zc = z2 + cam_dist
    zc = np.maximum(zc, 1e-3)
    return cx + x1 * fov / zc, cy - y2 * fov / zc, zc

def polyline(c, xs, ys, color, a=1.0, w=1.5, glow=0.0):
    if a <= 0.003 or len(xs) < 2: return
    path = skia.Path(); path.moveTo(float(xs[0]), float(ys[0]))
    for xx, yy in zip(xs[1:], ys[1:]):
        path.lineTo(float(xx), float(yy))
    p = skia.Paint(AntiAlias=True, Color4f=col(color, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w)
    if glow:
        g = skia.Paint(p); g.setStrokeWidth(w * 4); g.setColor4f(col(color, a * glow))
        g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, w * 3)); c.drawPath(path, g)
    c.drawPath(path, p)

# ---------------------------------------------------------------- post
VIG = None
GRAIN = None

def post(arr, fi):
    global VIG, GRAIN
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        VIG = (1 - 0.38 * np.clip(d - 0.45, 0, None) ** 1.5).astype(np.float32)[..., None]
        rng = np.random.default_rng(5)
        GRAIN = [rng.integers(-5, 6, (H, W, 1), dtype=np.int16) for _ in range(6)]
    rgb = arr[..., :3].astype(np.float32) * VIG
    rgb = rgb.astype(np.int16) + GRAIN[fi % 6]
    return np.clip(rgb, 0, 255).astype(np.uint8)
