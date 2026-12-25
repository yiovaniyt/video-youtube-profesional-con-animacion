import json, wave, difflib, unicodedata, re
import os
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
W, H = 1920, 1080
SCRIPT = json.load(open(os.path.join(HERE, 'script.json')))
WORDS = json.load(open(os.path.join(HERE, 'audio/words.json')))
def vodur(i):
    w = wave.open(f'{HERE}/audio/vo{i}.wav'); return w.getnframes() / w.getframerate()
N = len(SCRIPT)
LEAD = [1.6] + [0.6] * (N - 1)
TAIL = [0.5] * (N - 1) + [6.0]
VO = [vodur(i) for i in range(N)]
DUR = [LEAD[i] + VO[i] + TAIL[i] for i in range(N)]
START = []
_s = 0.0
for d in DUR:
    START.append(_s); _s += d
TOTAL = _s
def norm(w):
    w = unicodedata.normalize('NFD', w.lower())
    w = ''.join(c for c in w if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]', '', w)
# align script words to whisper words
_ALIGN = []
for i in range(N):
    sw = [x for x in SCRIPT[i].split()]
    sn = [norm(x) for x in sw]
    wn = [norm(x['w']) for x in WORDS[i]]
    sm = difflib.SequenceMatcher(None, sn, wn, autojunk=False)
    times = [None] * len(sw)
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            times[a + k] = (WORDS[i][b + k]['s'], WORDS[i][b + k]['e'])
    # interpolate missing
    last = (0.0, 0.0)
    for k in range(len(times)):
        if times[k] is None:
            nxt = next((times[j] for j in range(k + 1, len(times)) if times[j]), (VO[i], VO[i]))
            times[k] = (last[1], nxt[0] if nxt[0] > last[1] else last[1])
        last = times[k]
    _ALIGN.append(list(zip(sw, times)))
def kw(i, word, occ=0, end=False):
    """global time when script word containing `word` is spoken in scene i"""
    n = norm(word); c = 0
    for w, (s, e) in _ALIGN[i]:
        if n in norm(w):
            if c == occ:
                return START[i] + LEAD[i] + (e if end else s)
            c += 1
    raise KeyError((i, word))
def lk(i, word, occ=0, end=False):
    """local (scene) time"""
    return kw(i, word, occ, end) - START[i]
if __name__ == '__main__':
    for i in range(N):
        print(i, round(START[i], 2), round(DUR[i], 2))
    print('TOTAL', TOTAL)
    print(lk(1, 'supernova'), lk(6, 'Sagitario'))
