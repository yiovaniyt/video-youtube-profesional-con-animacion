import skia, numpy as np
import engine as E
from engine import *
from PIL import Image
E.init_assets()
import scenes_e as S
s = skia.Surface(W, H); c = s.getCanvas()
E.draw_stars(c, 2048, 1152, 1.0, 1)
S.draw_globe(c, 1350, 560, 470, lon0=-0.2, tilt=0.3, cloud_shift=0)
# cracks / stop sign
p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0, 0), (1100, 0)], [col((0,0,0),0.85), col((0,0,0),0)])); c.drawRect(skia.Rect(0,0,1100,H), p)
text(c, 'WHAT IF', 90, 320, 150, 'black', WHITE, 1, 'left')
text(c, 'EARTH', 90, 480, 170, 'black', WHITE, 1, 'left')
text(c, 'STOPPED?', 90, 650, 170, 'black', ACC, 1, 'left', glow=0.5)
rr = skia.RRect.MakeRectXY(skia.Rect(95, 720, 640, 800), 14, 14)
c.drawRRect(rr, skia.Paint(AntiAlias=True, Color4f=col(RED)))
text(c, '1,670 KM/H → 0', 367, 778, 48, 'black', WHITE, 1, shadow=False)
a = s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
Image.fromarray(a).resize((1280, 720), Image.LANCZOS).save('thumbnail.jpg', quality=93)
