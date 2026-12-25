import sys, os, subprocess, importlib
proj, lang, src = sys.argv[1], sys.argv[2], sys.argv[3]
OUT = os.path.dirname(os.path.abspath(__file__))
proj, src = os.path.abspath(proj), os.path.abspath(src)
sys.path.insert(0, proj); os.chdir(proj)
T = importlib.import_module('timing')
TITLES = {
 'es': {1: ('ASÍ NACE UN', 'AGUJERO NEGRO'), 3: ('AQUÍ EL TIEMPO', 'SE DETIENE'), 5: ('LA MUERTE MÁS RARA', 'DEL UNIVERSO'),
        6: ('¿QUÉ TAN GRANDE PUEDE', 'SER UN AGUJERO NEGRO?'), 7: ('¿QUÉ HAY DENTRO DE', 'UN AGUJERO NEGRO?')},
 'en': {1: ('HOW A BLACK HOLE', 'IS BORN'), 3: ('TIME STOPS', 'RIGHT HERE'), 5: ('THE WEIRDEST WAY', 'TO DIE IN SPACE'),
        6: ('HOW BIG CAN A', 'BLACK HOLE GET?'), 7: ("WHAT'S INSIDE", 'A BLACK HOLE?')}}
END = {'es': 'VÍDEO COMPLETO EN MI CANAL', 'en': 'FULL VIDEO ON MY CHANNEL'}
def ts(x):
    x = max(0, x); h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f"{h}:{m:02d}:{s:05.2f}"
HDR = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,Inter Display Black,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,0,6,8,60,60,0,1
Style: Cap,Inter Display Black,86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,7,4,8,70,70,0,1
Style: End,Inter Display Black,58,&H0040A8FF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,2,0,1,5,3,8,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ORANGE = r'{\c&H40A8FF&}'
for sc, (l1, l2) in TITLES[lang].items():
    t0 = T.START[sc] + 0.3
    vo_end = T.START[sc] + T.LEAD[sc] + T.VO[sc]
    t1 = vo_end + 2.2
    dur = t1 - t0
    ev = []
    ev.append(f"Dialogue: 0,{ts(0)},{ts(dur)},Title,,0,0,0,,{{\\pos(540,250)\\fad(250,0)}}{l1}\\N{ORANGE}{l2}")
    words = [(w, s + T.START[sc] + T.LEAD[sc] - t0, e + T.START[sc] + T.LEAD[sc] - t0) for w, (s, e) in T._ALIGN[sc]]
    # chunks of up to 3 words, break after punctuation
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w[0][-1] in ',.:?!;' or len(' '.join(x[0] for x in cur)) > 18:
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for ci, ch in enumerate(chunks):
        for k, (w, s, e) in enumerate(ch):
            nxt = ch[k + 1][1] if k + 1 < len(ch) else (chunks[ci + 1][0][1] if ci + 1 < len(chunks) else e + 0.4)
            parts = []
            for j, (ww, _, _) in enumerate(ch):
                ww = ww.upper()
                parts.append(ORANGE + ww + r'{\c&HFFFFFF&}' if j == k else ww)
            pop = r'{\fscx108\fscy108\t(0,90,\fscx100\fscy100)}' if k == 0 else ''
            ev.append(f"Dialogue: 1,{ts(s)},{ts(max(nxt, s + 0.05))},Cap,,0,0,0,,{{\\pos(540,1330)}}{pop}{' '.join(parts)}")
    ev.append(f"Dialogue: 1,{ts(vo_end - t0 + 0.2)},{ts(dur)},End,,0,0,0,,{{\\pos(540,1360)\\fad(200,0)}}{END[lang]}")
    ass = f'{OUT}/{lang}_{sc}.ass'
    open(ass, 'w').write(HDR + '\n'.join(ev) + '\n')
    out = f'{OUT}/short_{lang}_{sc}.mp4'
    fc = (f"[0:v]split[a][b];[a]scale=-2:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.18:saturation=1.2[bg];"
          f"[b]scale=1080:-2[fg];[bg][fg]overlay=0:560,ass={ass}[v];"
          f"[0:a]afade=t=in:d=0.3,afade=t=out:st={dur-1.0:.2f}:d=1.0[au]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-t', f'{dur:.3f}', '-i', src, '-filter_complex', fc,
                    '-map', '[v]', '-map', '[au]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    print(out, round(dur, 1))
