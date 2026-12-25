import numpy as np, wave, math
from scipy.signal import butter, sosfilt
from timing import START, LEAD, TOTAL, N, kw, lk
SR = 44100
L = int((TOTAL + 0.5) * SR)
rng = np.random.default_rng(7)
tt = np.arange(L) / SR

def rd(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    sr = w.getframerate(); idx = np.arange(0, len(a) * SR / sr) * sr / SR
    return np.interp(idx, np.arange(len(a)), a).astype(np.float32)

def conv_reverb(x, sec=3.5, seed=0, wet=0.35):
    r = np.random.default_rng(seed); n = int(sec * SR)
    ir = r.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / SR * 6.5 / sec)
    ir[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR)); ir /= np.sqrt((ir ** 2).sum())
    nf = 1 << (len(x) + n - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[:len(x)]
    return x * (1 - wet) + y.astype(np.float32) * wet * 2.0

def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x).astype(np.float32)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x).astype(np.float32)
def note(m): return 440 * 2 ** ((m - 69) / 12)

# ---------------------------------------------------------------- dark drone music
def pad(f, dur, det):
    t = np.arange(int(dur * SR)) / SR; o = np.zeros_like(t, dtype=np.float32)
    for n in range(1, 8):
        o += ((1 / n) * math.exp(-n / 2.5) * np.sin(2 * math.pi * f * (1 + det) * n * t + rng.uniform(0, 6.28))).astype(np.float32)
    return o * (0.8 + 0.2 * np.sin(2 * math.pi * 0.09 * t + rng.uniform(0, 6))).astype(np.float32)
CH = [[45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 58], [40, 47, 52, 56]]  # Am, F, Gm(b), E (minor/tense)
CD = 10.0
musL = np.zeros(L, np.float32); musR = np.zeros(L, np.float32)
k = 0; t0 = 0.0
while t0 < TOTAL:
    ch = CH[k % 4]; dur = CD + 4; n0 = int(t0 * SR); nl = int(dur * SR)
    env = np.ones(nl, np.float32); a = int(3.5 * SR); r = int(4 * SR)
    env[:a] = np.linspace(0, 1, a) ** 1.5; env[-r:] = np.linspace(1, 0, r) ** 1.5
    e = min(L, n0 + nl)
    for m in ch:
        musL[n0:e] += (pad(note(m - 12), dur, -0.004) * env)[:e - n0] * 0.11
        musR[n0:e] += (pad(note(m - 12), dur, 0.004) * env)[:e - n0] * 0.11
    b = np.sin(2 * math.pi * note(ch[0] - 24) * np.arange(nl) / SR).astype(np.float32) * env * 0.25
    musL[n0:e] += b[:e - n0]; musR[n0:e] += b[:e - n0]
    for j in range(2):  # sparse detuned music-box notes
        bt = t0 + rng.uniform(1, CD); m = int(rng.choice(ch)) + 24
        bl = int(3.5 * SR); tb = np.arange(bl) / SR
        bell = (np.sin(2 * math.pi * note(m) * tb) + 0.25 * np.sin(2 * math.pi * note(m) * 3.01 * tb)) * np.exp(-tb * 1.3) * 0.045
        s = int(bt * SR); e2 = min(L, s + bl)
        if s < L:
            pan = rng.uniform(0.2, 0.8); musL[s:e2] += bell[:e2 - s] * (1 - pan); musR[s:e2] += bell[:e2 - s] * pan
    t0 += CD; k += 1
# heartbeat pulse in tense parts (reply, lore)
for p0, p1 in [(START[2] + 10, START[3]), (START[3] + 20, START[4])]:
    for bt in np.arange(p0, p1, 1.1):
        for off, g in ((0, 1), (0.22, 0.6)):
            bl = int(0.3 * SR); tb = np.arange(bl) / SR
            kick = np.sin(2 * math.pi * (50 * np.exp(-tb * 9) + 36) * tb) * np.exp(-tb * 10) * 0.3 * g
            fd = min(1, (bt - p0) / 3, (p1 - bt) / 3); s = int((bt + off) * SR); e = min(L, s + bl)
            musL[s:e] += kick[:e - s] * fd; musR[s:e] += kick[:e - s] * fd
musL = conv_reverb(musL, 5.0, 1, 0.5); musR = conv_reverb(musR, 5.0, 2, 0.5)
mf = np.minimum(1, tt / 3.0) * np.clip((TOTAL - tt) / 4.0, 0, 1)
musL *= mf; musR *= mf

# ---------------------------------------------------------------- fluorescent hum (room scenes)
hum = np.zeros(L, np.float32)
for h, a in [(60, 0.5), (120, 1.0), (180, 0.35), (240, 0.25), (360, 0.12)]:
    hum += (a * np.sin(2 * math.pi * h * tt + rng.uniform(0, 6))).astype(np.float32)
buzz = bp(rng.standard_normal(L).astype(np.float32), 2000, 6000) * (0.5 + 0.5 * np.sign(np.sin(2 * math.pi * 120 * tt)))
hum = hum * 0.6 + buzz * 0.25
hum *= (0.85 + 0.15 * np.sin(2 * math.pi * 0.3 * tt)).astype(np.float32)
gate = np.zeros(L, np.float32)
for i, lvl in [(0, 1.0), (2, 0.9), (5, 0.7), (8, 1.0)]:
    a, b = START[i], START[i + 1] if i + 1 < N else TOTAL
    gate += ((tt > a) & (tt < b)).astype(np.float32) * lvl
gate = lp(gate, 1.5, 1)
# lights-out at end
tl = kw(8, 'look') - 0.2
gate *= np.clip(1 - (tt - tl) / 1.0, 0, 1) ** 1 * (tt > tl) + (tt <= tl)
hum *= gate

# ---------------------------------------------------------------- sfx
sfxL = np.zeros(L, np.float32); sfxR = np.zeros(L, np.float32)
def put(sig, t, gain=1.0, pan=0.5):
    s = int(t * SR)
    if s >= L or s + len(sig) <= 0: return
    a = max(0, -s); s = max(0, s); e = min(L, s + len(sig) - a)
    sfxL[s:e] += sig[a:a + e - s] * gain * (1 - pan) * 1.41
    sfxR[s:e] += sig[a:a + e - s] * gain * pan * 1.41
def whoosh(dur=1.4):
    n = int(dur * SR); x = rng.standard_normal(n).astype(np.float32); tb = np.arange(n) / n
    y = lp(x, 900) * 0.6 + lp(x, 300) * 1.2
    return y * np.sin(math.pi * tb ** 0.8) ** 2
def boom(dur=4.0):
    n = int(dur * SR); tb = np.arange(n) / SR
    s = np.sin(2 * math.pi * np.cumsum(28 + 40 * np.exp(-tb * 3)) / SR) * np.exp(-tb * 1.1)
    return (s * 0.9 + lp(rng.standard_normal(n).astype(np.float32), 200) * 3 * np.exp(-tb * 2.5)).astype(np.float32)
def riser(dur=2.5):
    n = int(dur * SR); tb = np.arange(n) / SR
    s = np.sin(2 * math.pi * np.cumsum(90 * 2 ** (tb / dur * 3)) / SR) * (tb / dur) ** 2 * 0.3
    return s.astype(np.float32) + whoosh(dur) * (tb / dur)
def flick(n=6, seed=0):  # fluorescent tube flicker clicks
    r = np.random.default_rng(seed); out = np.zeros(int(1.2 * SR), np.float32)
    for j in range(n):
        s = int(r.uniform(0, 1.0) * SR); m = int(0.025 * SR); tb = np.arange(m) / SR
        out[s:s + m] += (r.standard_normal(m) * np.exp(-tb * 300) * 0.6 + np.sin(2 * math.pi * 120 * tb) * 0.4).astype(np.float32)
    return out
def type_click():
    m = int(0.02 * SR); tb = np.arange(m) / SR
    return (rng.standard_normal(m) * np.exp(-tb * 500) * 0.5).astype(np.float32)
def click():
    m = int(0.04 * SR); tb = np.arange(m) / SR
    return (np.sin(2 * math.pi * 1800 * tb) * np.exp(-tb * 180) * 0.6).astype(np.float32)
def stinger(dur=3.0):  # dissonant screech for scares
    n = int(dur * SR); tb = np.arange(n) / SR
    s = sum(np.sin(2 * math.pi * f * tb * (1 + 0.003 * np.sin(2 * math.pi * 5 * tb))) for f in (311, 330, 466, 494))
    return (s * np.exp(-tb * 1.5) * (1 - np.exp(-tb * 30)) * 0.12).astype(np.float32)

W_ = whoosh()
for i in range(1, N): put(W_, START[i] - 0.7, 0.5, 0.3 + 0.4 * (i % 2))
g = lambda i, w, o=0: kw(i, w, o)
put(flick(7, 1), g(0, 'exits') - 0.1, 0.5)
put(riser(2.5), g(0, 'story') - 3.4, 0.4)
put(boom(5), g(0, 'story') - 1.0, 0.9)
for j in range(14): put(type_click(), START[1] + lk(1, 'thread') - 0.6 + j * 0.07 + rng.uniform(0, 0.03), 0.25, 0.4)
put(boom(3), g(1, 'next') - 0.3, 0.35)
put(flick(8, 2), g(2, 'wandering') - 0.2, 0.55)
put(riser(2.0), g(2, 'definitely') - 2.0, 0.4)
put(stinger(), g(2, 'definitely') - 0.4, 0.7); put(boom(4), g(2, 'definitely') - 0.4, 0.8)
for w in ['zero', 'parking', 'tunnels']: put(boom(2), g(3, w) - 0.4, 0.3)
put(stinger(4), g(3, 'creatures') - 0.4, 0.5)
for j in range(12): put(type_click(), START[6] + lk(6, 'archives') + j * 0.1, 0.25, 0.6)
put(boom(4), g(6, 'Oshkosh') - 0.3, 0.6)
put(click(), g(6, '2002') - 0.4, 0.6)
put(riser(2.5), g(7, 'Hollywood') - 2.5, 0.4); put(boom(5), g(7, 'Hollywood') - 0.5, 0.8)
put(riser(2.2), g(7, 'four') - 0.4, 0.3)
put(flick(9, 3), g(8, 'hum') - 0.2, 0.6)
put(stinger(4), g(8, 'look') - 0.3, 0.55); put(boom(5), g(8, 'look') + 0.6, 0.7)
put(click(), g(8, 'Subscribe') + 1.1, 0.6)
sfxL = conv_reverb(sfxL, 2.5, 3, 0.3); sfxR = conv_reverb(sfxR, 2.5, 4, 0.3)

# ---------------------------------------------------------------- voice + mix
vo = np.zeros(L, np.float32)
for i in range(N):
    v = rd(f'audio/vo{i}.wav'); s = int((START[i] + LEAD[i]) * SR); vo[s:s + len(v)] += v[:L - s]
vo = conv_reverb(vo, 0.8, 5, 0.08)
env = np.convolve(np.abs(vo), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
duck = 1 - 0.5 * np.clip(env / (env.max() * 0.25), 0, 1)
nm = max(np.abs(musL).max(), np.abs(musR).max()); mL = musL * duck / nm; mR = musR * duck / nm
vo /= np.abs(vo).max(); hum /= np.abs(hum).max() + 1e-9
sn = max(np.abs(sfxL).max(), np.abs(sfxR).max())
outL = vo * 0.85 + mL * 0.28 + hum * 0.06 + sfxL / sn * 0.45
outR = vo * 0.85 + mR * 0.28 + hum * 0.06 + sfxR / sn * 0.45
out = np.stack([outL, outR], 1); out = out / np.abs(out).max() * 0.9
w = wave.open('audio/mix.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print('mix written', len(out) / SR)
