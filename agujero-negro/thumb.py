import skia, numpy as np
import engine as E
from engine import *
from PIL import Image
E.init_assets()
arr = E.bh_frame(5.0, 1300, 560, 230, tcx=2400, tcy=1000, disk=1.0, k=0.22, roll=-0.18, gain=1.15, lens=1.4)
s = skia.Surface(W, H); c = s.getCanvas(); np_to_canvas(c, arr)
p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0, 0), (1100, 0)], [col((0,0,0),0.85), col((0,0,0),0)])); c.drawRect(skia.Rect(0,0,1100,H), p)
text(c, '¿QUÉ PASA', 90, 330, 150, 'black', WHITE, 1, 'left', 0.0)
text(c, 'SI CAES', 90, 490, 150, 'black', WHITE, 1, 'left', 0.0)
text(c, 'AQUÍ?', 90, 650, 170, 'black', ACC, 1, 'left', 0.0, glow=0.5)
arrow(c, 640, 600, 980, 560, ACC, 1, 14, 50, glow=0.6)
text(c, 'AGUJERO NEGRO', 95, 780, 56, 'xbold', WHITE, 0.9, 'left', 0.2)
a = s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
Image.fromarray(a).resize((1280, 720), Image.LANCZOS).save('miniatura.jpg', quality=93)
