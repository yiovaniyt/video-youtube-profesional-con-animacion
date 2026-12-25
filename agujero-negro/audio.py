import numpy as np, wave, math
from timing import START, LEAD, TOTAL, N, kw, lk
SR = 44100
L = int((TOTAL + 0.5) * SR)
rng = np.random.default_rng(1)
tt = np.arange(L) / SR

def rd(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    sr = w.getframerate()
    idx = np.arange(0, len(a) * SR / sr) * sr / SR
    return np.interp(idx, np.arange(len(a)), a).astype(np.float32)

def conv_reverb(x, sec=3.5, seed=0, wet=0.35):
    r = np.random.default_rng(seed)
    n = int(sec * SR)
    ir = r.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / SR * 6.5 / sec)
    ir[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
    ir /= np.sqrt((ir ** 2).sum())
    m = len(x) + n
    nf = 1 << (m - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[:len(x)]
    return x * (1 - wet) + y.astype(np.float32) * wet * 2.0

def onepole(x, a):
    """simple lowpass via cumulative filter (vectorized approximation using lfilter-like loop in chunks)"""
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)):
        s += a * (x[i] - s); y[i] = s
    return y

# ---------------------------------------------------------------- music
def note(m):
    return 440 * 2 ** ((m - 69) / 12)

def pad_voice(f, dur, detune=0.0):
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t, dtype=np.float32)
    for n in range(1, 10):
        amp = (1 / n) * math.exp(-n / 3.2)
        out += (amp * np.sin(2 * math.pi * f * (1 + detune) * n * t + rng.uniform(0, 6.28))).astype(np.float32)
    # slow vibrato-ish amplitude movement
    out *= (0.85 + 0.15 * np.sin(2 * math.pi * 0.13 * t + rng.uniform(0, 6))).astype(np.float32)
    return out

CH = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67],   # Am F C G
      [57, 60, 64, 71], [50, 57, 62, 65], [53, 57, 60, 67], [52, 56, 59, 64]]   # Am(add9) Dm F E
CD = 8.0
musL = np.zeros(L, np.float32); musR = np.zeros(L, np.float32)
k = 0; t0 = 0.0
while t0 < TOTAL:
    chord = CH[k % len(CH)]
    dur = CD + 3.0
    n0 = int(t0 * SR); nlen = int(dur * SR)
    env = np.ones(nlen, np.float32)
    a = int(2.5 * SR); r = int(3.0 * SR)
    env[:a] = np.linspace(0, 1, a) ** 1.5; env[-r:] = np.linspace(1, 0, r) ** 1.5
    for m in chord:
        f = note(m - 12)
        vl = pad_voice(f, dur, -0.003) * env; vr = pad_voice(f, dur, 0.003) * env
        e = min(L, n0 + nlen)
        musL[n0:e] += vl[:e - n0] * 0.12; musR[n0:e] += vr[:e - n0] * 0.12
    # bass
    fb = note(chord[0] - 24)
    b = np.sin(2 * math.pi * fb * np.arange(nlen) / SR).astype(np.float32) * env * 0.22
    e = min(L, n0 + nlen); musL[n0:e] += b[:e - n0]; musR[n0:e] += b[:e - n0]
    # shimmer bells
    for j in range(3):
        bt = t0 + rng.uniform(0.5, CD)
        m = rng.choice(chord) + 24
        bl = int(3.0 * SR); tb = np.arange(bl) / SR
        bell = (np.sin(2 * math.pi * note(m) * tb) + 0.3 * np.sin(2 * math.pi * note(m) * 2.01 * tb)) * np.exp(-tb * 1.6) * 0.05
        s = int(bt * SR); e = min(L, s + bl)
        if s < L:
            pan = rng.uniform(0.2, 0.8)
            musL[s:e] += bell[:e - s] * (1 - pan); musR[s:e] += bell[:e - s] * pan
    t0 += CD; k += 1
# gentle pulse during tense scenes (3..5)
p0, p1 = START[3], START[6]
for bt in np.arange(p0, p1, 1.0):
    bl = int(0.35 * SR); tb = np.arange(bl) / SR
    kick = np.sin(2 * math.pi * (55 * np.exp(-tb * 8) + 38) * tb) * np.exp(-tb * 9) * 0.25
    fade_ = min(1, (bt - p0) / 4, (p1 - bt) / 4)
    s = int(bt * SR); e = min(L, s + bl)
    musL[s:e] += kick[:e - s] * fade_; musR[s:e] += kick[:e - s] * fade_
musL = conv_reverb(musL, 4.0, 1, 0.45); musR = conv_reverb(musR, 4.0, 2, 0.45)
# intro swell / outro fade
mfade = np.minimum(1, tt / 3.0) * np.clip((TOTAL - tt) / 4.0, 0, 1)
musL *= mfade; musR *= mfade

# ---------------------------------------------------------------- sfx
sfxL = np.zeros(L, np.float32); sfxR = np.zeros(L, np.float32)
def put(sig, t, gain=1.0, pan=0.5):
    s = int(t * SR)
    if s >= L or s + len(sig) <= 0: return
    a = max(0, -s); s = max(0, s); e = min(L, s + len(sig) - a)
    sfxL[s:e] += sig[a:a + e - s] * gain * (1 - pan) * 2 * 0.5 * 2 ** 0.5
    sfxR[s:e] += sig[a:a + e - s] * gain * pan * 2 * 0.5 * 2 ** 0.5

def whoosh(dur=1.4, up=True):
    n = int(dur * SR); x = rng.standard_normal(n).astype(np.float32)
    tb = np.arange(n) / n
    cut = (0.01 + 0.25 * np.sin(math.pi * tb) ** 2)
    y = np.empty_like(x); s = 0.0
    for i in range(n):
        s += cut[i] * (x[i] - s); y[i] = s
    env = np.sin(math.pi * tb ** (0.7 if up else 1.4)) ** 2
    return y * env * 0.9

def boom(dur=4.0):
    n = int(dur * SR); tb = np.arange(n) / SR
    f = 30 + 45 * np.exp(-tb * 3)
    ph = 2 * math.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-tb * 1.1)
    nz = rng.standard_normal(n).astype(np.float32)
    y = np.empty_like(nz); acc = 0.0
    for i in range(0, n):
        acc += 0.02 * (nz[i] - acc); y[i] = acc
    return (s * 0.9 + y * 3.0 * np.exp(-tb * 2.5)).astype(np.float32)

def riser(dur=2.5):
    n = int(dur * SR); tb = np.arange(n) / SR
    f = 120 * (2 ** (tb / dur * 3))
    s = np.sin(2 * math.pi * np.cumsum(f) / SR) * (tb / dur) ** 2 * 0.3
    return s.astype(np.float32) + whoosh(dur, True) * (tb / dur)

def tick():
    n = int(0.03 * SR); tb = np.arange(n) / SR
    return (rng.standard_normal(n) * np.exp(-tb * 400) * 0.5 + np.sin(2 * math.pi * 3200 * tb) * np.exp(-tb * 250) * 0.4).astype(np.float32)

def ding(f=1318.5):
    n = int(2.0 * SR); tb = np.arange(n) / SR
    return ((np.sin(2 * math.pi * f * tb) + 0.4 * np.sin(2 * math.pi * f * 2.76 * tb) * np.exp(-tb * 3)) * np.exp(-tb * 2.2) * 0.35).astype(np.float32)

def click():
    n = int(0.04 * SR); tb = np.arange(n) / SR
    return (np.sin(2 * math.pi * 1800 * tb) * np.exp(-tb * 180) * 0.6).astype(np.float32)

W_ = whoosh()
for i in range(1, N):
    put(W_, START[i] - 0.7, 0.55, 0.3 + 0.4 * (i % 2))
put(boom(), kw(0, 'Esto') - 0.1, 0.55)
put(riser(2.6), kw(1, 'colapsa') - 2.0, 0.45)
put(boom(5), kw(1, 'supernova') - 0.05, 1.0)
put(whoosh(2.0), kw(1, 'supernova'), 0.6)
for s in np.arange(START[3] + 1.0, START[4], 1.0):
    put(tick(), s - 0.0, 0.18, 0.25)
put(boom(3), kw(4, 'imposible') - 0.05, 0.45)
put(riser(2.0), kw(5, 'espaguetificación') - 2.0, 0.35)
put(whoosh(2.5), kw(6, 'centro') - 0.2, 0.5); put(whoosh(3.0), kw(6, 'existen') - 0.2, 0.5)
put(whoosh(1.6), kw(7, 'teoría') - 1.0, 0.4)
put(boom(3), kw(7, 'verdad') - 0.1, 0.4)
put(click(), kw(8, 'suscríbete') + 0.3, 0.6); put(click(), kw(8, 'campanita') + 0.1, 0.6)
put(ding(), kw(8, 'campanita') + 0.15, 0.5)
sfxL = conv_reverb(sfxL, 2.0, 3, 0.25); sfxR = conv_reverb(sfxR, 2.0, 4, 0.25)

# ---------------------------------------------------------------- voice
vo = np.zeros(L, np.float32)
for i in range(N):
    v = rd(f'audio/vo{i}.wav'); s = int((START[i] + LEAD[i]) * SR)
    vo[s:s + len(v)] += v[:L - s]
vo = conv_reverb(vo, 0.6, 5, 0.06)
# ducking envelope
env = np.abs(vo); win = int(0.25 * SR)
env = np.convolve(env, np.ones(win) / win, 'same')
env = np.clip(env / (env.max() * 0.25), 0, 1)
duck = 1 - 0.5 * env
mL = musL * duck; mR = musR * duck
nm = max(np.abs(mL).max(), np.abs(mR).max())
mL /= nm; mR /= nm
vo /= np.abs(vo).max()
sn = max(np.abs(sfxL).max(), np.abs(sfxR).max())
outL = vo * 0.85 + mL * 0.26 + sfxL / sn * 0.45
outR = vo * 0.85 + mR * 0.26 + sfxR / sn * 0.45
pk = max(np.abs(outL).max(), np.abs(outR).max())
out = np.stack([outL, outR], 1) / pk * 0.9
w = wave.open('audio/mix.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print('mix written', len(out) / SR)
