import sys, os, math, subprocess, numpy as np, skia
HERE = os.path.dirname(os.path.abspath(__file__))
from timing import START, DUR, TOTAL, FPS, W, H, N
import engine as E
XF = 0.5
_inited = False
def init():
    global _inited, SCN
    if not _inited:
        E.init_assets(); import scenes_br; SCN = scenes_br.SCENES; _inited = True
def render_scene(i, t):
    surf = skia.Surface(W, H)
    c = surf.getCanvas(); c.clear(skia.ColorBLACK)
    SCN[i](c, t)
    return surf.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.float32)
def frame(fi):
    init()
    g = fi / FPS
    i = max(k for k in range(N) if START[k] <= g + 1e-9)
    t = g - START[i]
    img = render_scene(i, t)
    # crossfade with neighbour
    if i + 1 < N and START[i + 1] - g < XF / 2:
        w = 0.5 - (START[i + 1] - g) / XF
        img = img * (1 - w) + render_scene(i + 1, g - START[i + 1]) * w
    elif i > 0 and t < XF / 2:
        w = 0.5 + t / XF
        img = img * w + render_scene(i - 1, g - START[i - 1]) * (1 - w)
    # global fades
    img *= min(1.0, g / 0.8) * min(1.0, (TOTAL - g) / 1.5)
    return E.post(np.clip(img, 0, 255).astype(np.uint8), fi)
def render_chunk(args):
    a, b, out = args
    init()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-tune', 'film', out], stdin=subprocess.PIPE)
    for fi in range(a, b):
        p.stdin.write(frame(fi).tobytes())
    p.stdin.close(); p.wait()
    return out
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        from PIL import Image
        os.makedirs(os.path.join(HERE, 'stills'), exist_ok=True)
        for tok in sys.argv[2:]:
            g = float(tok)
            Image.fromarray(frame(int(g * FPS))).resize((960, 540)).save(f'{HERE}/stills/br_{tok}.jpg', quality=88)
    elif sys.argv[1] == 'video':
        from multiprocessing import Pool
        os.makedirs('segs', exist_ok=True)
        nf = int(math.ceil(TOTAL * FPS)); CH = 240
        jobs = [(a, min(nf, a + CH), f'segs/seg{a // CH:04d}.mp4') for a in range(0, nf, CH)]
        jobs = [j for j in jobs if not os.path.exists(j[2])]
        with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as pool:
            for o in pool.imap_unordered(render_chunk, jobs):
                print('done', o, flush=True)
