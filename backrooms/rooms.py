"""Procedural 'yellow rooms' raycaster (original look, drawn in code)."""
import math, numpy as np
from PIL import Image, ImageFilter
from engine import fft_blur

RW, RH = 960, 540
N = 128
rng = np.random.default_rng(2019)

# ---------------------------------------------------------------- map
MAP = np.zeros((N, N), np.uint8)
MAP[0, :] = MAP[-1, :] = MAP[:, 0] = MAP[:, -1] = 1
for k in range(0, N, 6):
    for horiz in (0, 1):
        i = 0
        while i < N:
            L = int(rng.integers(1, 6))
            if rng.random() < 0.62:
                if horiz: MAP[k, i:i + L] = 1
                else: MAP[i:i + L, k] = 1
            i += L + int(rng.integers(1, 4))
pill = rng.random((N, N)) < 0.012
MAP[pill] = 1
PATH = [(3.5, 3.5), (57.5, 3.5), (57.5, 27.5), (21.5, 27.5), (21.5, 57.5), (93.5, 57.5), (93.5, 93.5),
        (39.5, 93.5), (39.5, 117.5), (117.5, 117.5), (117.5, 9.5), (75.5, 9.5)]
SEG = []
acc = 0.0
for (x0, y0), (x1, y1) in zip(PATH, PATH[1:]):
    L = abs(x1 - x0) + abs(y1 - y0); SEG.append((acc, L, x0, y0, x1, y1)); acc += L
    n = int(L * 4) + 1
    for u in np.linspace(0, 1, n):
        cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        MAP[max(1, int(cy) - 1):int(cy) + 2, max(1, int(cx) - 1):int(cx) + 2] = 0
PLEN = acc

def path_pt(s):
    s = s % PLEN
    for a, L, x0, y0, x1, y1 in SEG:
        if s <= a + L:
            u = (s - a) / L
            return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    return PATH[-1]

def cam_at(s):
    pts = [path_pt(s + d) for d in (-1.2, -0.6, 0, 0.6, 1.2)]
    x = sum(p[0] for p in pts) / 5; y = sum(p[1] for p in pts) / 5
    a = [path_pt(s + d) for d in (1.6, 2.2, 2.8)]
    ax = sum(p[0] for p in a) / 3; ay = sum(p[1] for p in a) / 3
    return x, y, math.atan2(ay - y, ax - x)

# ---------------------------------------------------------------- textures
def _wall():
    T = 256
    y, x = np.mgrid[0:T, 0:T].astype(np.float32)
    base = np.array([0.80, 0.71, 0.37], np.float32)
    img = np.ones((T, T, 3), np.float32) * base
    stripe = 1 - 0.05 * (np.abs(((x % 32) - 16)) < 1.2)
    cx = (x % 32) - 16; cy = (y % 40) - 20
    diamond = np.abs(np.abs(cx) + np.abs(cy) * 0.8 - 9) < 1.1
    pat = stripe * (1 - 0.09 * diamond)
    n = fft_blur(rng.standard_normal((T, T)).astype(np.float32), 6); n /= n.std()
    grime = 1 + 0.035 * n
    stain = np.clip(fft_blur(rng.standard_normal((T, T)).astype(np.float32), (25, 10)) * 3, -1, 1)
    low = np.clip((y - 150) / 90, 0, 1)
    img *= (pat * grime * (1 - 0.18 * low * np.clip(stain + 0.5, 0, 1)))[..., None]
    img[236:] = np.array([0.36, 0.29, 0.15], np.float32) * (0.9 + 0.1 * np.random.default_rng(1).random((20, T, 1)))
    img[234:236] *= 0.6
    return img

def _carpet():
    T = 256
    r2 = np.random.default_rng(5)
    base = np.array([0.56, 0.49, 0.28], np.float32)
    fine = r2.standard_normal((T, T)).astype(np.float32)
    fine = fft_blur(fine, 1.1); fine /= fine.std()
    st = fft_blur(r2.standard_normal((T, T)).astype(np.float32), 14); st /= st.std()
    stains = np.clip(st - 1.0, 0, 1.5)
    v = 1 + 0.045 * fine - 0.25 * stains
    return (base * v[..., None]).astype(np.float32)

WALL = _wall(); CARPET = _carpet()
FOG = np.array([0.30, 0.26, 0.12], np.float32)

XS = (np.arange(RW, dtype=np.float32) + 0.5) / RW * 2 - 1
YS = np.arange(RH, dtype=np.float32)[:, None] + 0.5

def render(cx, cy, ang, light=1.0, bob=0.0, fov=1.2, tint=(1.0, 1.0, 1.0), panel_mask=None):
    dx, dy = math.cos(ang), math.sin(ang)
    pl = math.tan(fov / 2)
    px, py = -dy * pl, dx * pl
    rdx = (dx + px * XS).astype(np.float32); rdy = (dy + py * XS).astype(np.float32)
    rdx = np.where(np.abs(rdx) < 1e-6, 1e-6, rdx); rdy = np.where(np.abs(rdy) < 1e-6, 1e-6, rdy)
    mx = np.full(RW, int(cx)); my = np.full(RW, int(cy))
    ddx = np.abs(1 / rdx); ddy = np.abs(1 / rdy)
    sx = np.where(rdx < 0, -1, 1); sy = np.where(rdy < 0, -1, 1)
    sdx = np.where(rdx < 0, (cx - mx) * ddx, (mx + 1 - cx) * ddx)
    sdy = np.where(rdy < 0, (cy - my) * ddy, (my + 1 - cy) * ddy)
    hit = np.zeros(RW, bool); side = np.zeros(RW, np.int8)
    for _ in range(90):
        act = ~hit
        if not act.any(): break
        m = sdx < sdy
        ax = act & m; ay = act & ~m
        sdx[ax] += ddx[ax]; mx[ax] += sx[ax]; side[ax] = 0
        sdy[ay] += ddy[ay]; my[ay] += sy[ay]; side[ay] = 1
        mxc = np.clip(mx, 0, N - 1); myc = np.clip(my, 0, N - 1)
        hit |= act & (MAP[myc, mxc] == 1)
    dist = np.where(side == 0, sdx - ddx, sdy - ddy).astype(np.float32)
    dist = np.maximum(dist, 0.05)
    wx = np.where(side == 0, cy + dist * rdy, cx + dist * rdx); wx = wx - np.floor(wx)
    h = RH / 2 + bob
    HC, CAM = 1.3, 0.55
    lineH = RH / dist
    top = h - lineH * (HC - CAM)
    Y = YS
    ty = (Y - top) / (lineH * HC)
    wall = (ty >= 0) & (ty < 1)
    tyi = np.clip((ty * 256).astype(np.int32), 0, 255)
    txi = (wx * 256).astype(np.int32) % 256
    wc = WALL[tyi, np.broadcast_to(txi, tyi.shape)]
    hx = cx + dist * rdx; hy = cy + dist * rdy
    def lightpool(x, y):
        a = (1 + np.cos(2 * math.pi * (x / 1.5 - 0.5) / 2)) * 0.5
        b = (1 + np.cos(2 * math.pi * (y / 1.5 - 0.5) / 3)) * 0.5
        return 0.45 + 0.75 * (a * a * b)
    wl = lightpool(hx, hy)[None, :]
    wshade = np.where(side == 1, 0.84, 1.0)[None, :] * (1.10 - 0.35 * np.clip(ty, 0, 1) ** 1.5) * wl
    wf = np.exp(-dist * 0.075)[None, :]
    dyv = np.abs(Y - h) + 0.5
    flo = Y > h
    rowd = np.where(flo, CAM * RH / dyv, (HC - CAM) * RH / dyv)
    fx = cx + rowd * rdx[None, :]; fy = cy + rowd * rdy[None, :]
    cc = CARPET[((fy * 110).astype(np.int32)) % 256, ((fx * 110).astype(np.int32)) % 256]
    ff = np.exp(-rowd * 0.075)
    tfx = fx * 1.5; tfy = fy * 1.5
    ix = np.floor(tfx); iy = np.floor(tfy); ux = tfx - ix; uy = tfy - iy
    gw = np.clip(0.02 * rowd, 0.02, 0.12)
    grid = (ux < gw) | (uy < gw)
    panel = ((ix.astype(np.int64) % 2 == 0) & (iy.astype(np.int64) % 3 == 0) & (ux > 0.12) & (ux < 0.88) & (uy > 0.1) & (uy < 0.9))
    if panel_mask is not None:
        panel &= panel_mask(ix, iy)
    fl = lightpool(fx, fy)
    ceil_col = np.where(grid[..., None], np.array([0.50, 0.47, 0.35], np.float32), np.array([0.74, 0.71, 0.55], np.float32))
    img = np.where(wall[..., None], wc * (wshade * wf)[..., None] + FOG * (1 - wf)[..., None],
                   np.where(flo[..., None], cc * (fl * ff)[..., None] + FOG * (1 - ff)[..., None] * 0.8,
                            ceil_col * (ff * (0.55 + 0.45 * fl))[..., None] * 0.85 + FOG * (1 - ff)[..., None]))
    img = img * light
    em = (panel & ~flo & ~wall)
    img = np.where(em[..., None], np.array([1.2, 1.17, 1.02], np.float32) * (0.4 + 0.6 * ff[..., None]) * light, img)
    img = img * np.array(tint, np.float32)
    return img

def bloom(img, k=0.5):
    br = np.clip(img - 0.75, 0, None)
    pi = Image.fromarray(np.clip(br * 255, 0, 255).astype(np.uint8))
    b = np.asarray(pi.filter(ImageFilter.GaussianBlur(10))).astype(np.float32) / 255
    b2 = np.asarray(pi.resize((RW // 4, RH // 4)).filter(ImageFilter.GaussianBlur(8)).resize((RW, RH), Image.BILINEAR)).astype(np.float32) / 255
    return img + (b * 0.9 + b2 * 1.4) * k

def frame(s, t, light=1.0, tint=(1, 1, 1), shake=1.0, vhs=False):
    cx, cy, a = cam_at(s)
    bob = 3.0 * math.sin(s * 2 * math.pi * 0.9) * shake
    a += 0.012 * math.sin(t * 0.7) * shake
    img = bloom(render(cx, cy, a, light, bob, tint=tint))
    return np.clip(img * 255, 0, 255).astype(np.uint8)
