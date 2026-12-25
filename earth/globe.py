"""Stylised drawn globe (vector coastline mask + procedural shading)."""
import math, numpy as np
import os
HERE = os.path.dirname(os.path.abspath(__file__))
from engine import fft_blur
LAND = np.load(os.path.join(HERE, 'land.npy')).astype(np.float32) / 255  # 1024x2048
TH, TW = LAND.shape
r = np.random.default_rng(4)
lat = (0.5 - (np.arange(TH) + 0.5) / TH)[:, None] * 180
LATG = np.broadcast_to(lat, (TH, TW))
n1 = fft_blur(r.standard_normal((TH, TW)).astype(np.float32), 6); n1 /= n1.std()
n2 = fft_blur(r.standard_normal((TH, TW)).astype(np.float32), 30); n2 /= n2.std()
# land colours: green / desert / ice by latitude + noise
al = np.abs(LATG)
desert = np.exp(-((al - 24) / 9) ** 2) * np.clip(0.6 + 0.4 * n2, 0, 1)
green = np.array([0.30, 0.55, 0.28]); sand = np.array([0.80, 0.68, 0.42]); ice = np.array([0.93, 0.96, 1.0])
LANDC = green * (1 - desert[..., None]) + sand * desert[..., None]
LANDC = LANDC * (1 + 0.08 * n1[..., None])
icem = np.clip((al - 66) / 6, 0, 1)[..., None]
LANDC = LANDC * (1 - icem) + ice * icem
OCEAN = np.array([0.06, 0.24, 0.52])
SHALLOW = np.array([0.12, 0.42, 0.68])
# distance-to-coast proxy for shallow water
coast = fft_blur(LAND, 6)
# new map: equatorial supercontinent, polar oceans
NEWLAND = np.clip(((38 + 7 * n2 + 3 * n1) - al) / 3, 0, 1).astype(np.float32)
# clouds
c1 = fft_blur(r.standard_normal((TH, TW)).astype(np.float32), (14, 28)); c1 /= c1.std()
c2 = fft_blur(r.standard_normal((TH, TW)).astype(np.float32), (4, 8)); c2 /= c2.std()
cc = c1 + 0.3 * c2 - 0.75
CLOUD = (np.clip(cc * 0.8, 0, 0.8) * np.clip((80 - al) / 15, 0, 1)).astype(np.float32)
CLOUD = fft_blur(CLOUD, 1.5)

def globe(R, lon0=0.0, tilt=0.35, sun=(-0.6, -0.3, 0.75), mix=0.0, clouds=0.8, cloud_shift=0.0,
          heat=0.0, night=0.12, ss=1, grid=0.0, lit=True):
    """returns float RGBA (2R x 2R) in 0..1, premultiplied colour"""
    D = 2 * R
    y, x = (np.mgrid[0:D, 0:D].astype(np.float32) + 0.5 - R) / R
    rr = x * x + y * y
    inside = rr < 1
    z = np.sqrt(np.clip(1 - rr, 0, 1))
    # tilt about x axis (view from above equator by tilt)
    ct, st = math.cos(tilt), math.sin(tilt)
    Y = -y * ct + z * st; Z = y * st + z * ct; X = x
    la = np.arcsin(np.clip(Y, -1, 1)); lo = np.arctan2(X, Z) + lon0
    u = ((lo / (2 * math.pi) + 0.5) % 1.0) * TW; v = (0.5 - la / math.pi) * TH
    ui = np.clip(u.astype(np.int32), 0, TW - 1); vi = np.clip(v.astype(np.int32), 0, TH - 1)
    land = LAND[vi, ui]
    if mix > 0: land = land * (1 - mix) + NEWLAND[vi, ui] * mix
    cst = coast[vi, ui] if mix < 1 else NEWLAND[vi, ui]
    oc = OCEAN + (SHALLOW - OCEAN) * np.clip(cst * 1.6, 0, 1)[..., None]
    col = oc * (1 - land[..., None]) + LANDC[vi, ui] * land[..., None]
    if grid > 0:
        g = (np.abs(((np.degrees(la) + 90) % 15) - 7.5) > 7.2) | (np.abs(((np.degrees(lo) + 360) % 15) - 7.5) > 7.2)
        col = col + g[..., None] * 0.25 * grid
    if clouds > 0:
        cu = ((u + cloud_shift * TW) % TW).astype(np.int32)
        cl = CLOUD[vi, np.clip(cu, 0, TW - 1)] * clouds
        col = col * (1 - cl[..., None]) + cl[..., None] * 0.97
    if lit:
        sx, sy, sz = sun; n = math.sqrt(sx * sx + sy * sy + sz * sz)
        d = (x * sx + y * sy + z * sz) / n  # screen-space normal dot sun
        l = np.clip(d * 1.2 + 0.1, 0, 1) ** 0.9
        shade = night + (1 - night) * l
        col = col * shade[..., None]
        if heat > 0:  # day side scorched orange-red, night side icy blue
            hot = np.clip(d, 0, 1)[..., None]; cold = np.clip(-d, 0, 1)[..., None]
            col = col * (1 - heat * 0.5) + heat * (hot * np.array([1.0, 0.35, 0.08]) * 0.9 + cold * np.array([0.55, 0.75, 1.0]) * 0.5)
        # specular glint
        hx, hy, hz = sx / n, sy / n, sz / n + 1; hn = math.sqrt(hx * hx + hy * hy + hz * hz)
        spec = np.clip((x * hx + y * hy + z * hz) / hn, 0, 1) ** 60 * (1 - land) * 0.5
        col = col + spec[..., None]
    # limb darkening + atmosphere tint
    col = col * (0.75 + 0.25 * z[..., None]) + np.array([0.3, 0.55, 1.0]) * (1 - z[..., None]) ** 3 * 0.35
    a = np.clip((1 - np.sqrt(rr)) * R * 1.5, 0, 1) * inside
    out = np.zeros((D, D, 4), np.float32)
    out[..., :3] = np.clip(col, 0, 1) * a[..., None]; out[..., 3] = a
    return out
