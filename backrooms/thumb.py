import skia, numpy as np
import engine as E
from engine import *
from PIL import Image
import rooms
arr = rooms.frame(47.5, 0, 1.05, shake=0)
s = skia.Surface(W, H); c = s.getCanvas(); np_to_canvas(c, arr)
p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0, 0), (1150, 0)], [col((0,0,0),0.88), col((0,0,0),0)])); c.drawRect(skia.Rect(0,0,1150,H), p)
YEL = (1.0, 0.86, 0.35)
text(c, 'THIS PHOTO', 90, 330, 150, 'black', WHITE, 1, 'left')
text(c, 'BECAME A', 90, 480, 150, 'black', WHITE, 1, 'left')
text(c, 'NIGHTMARE', 90, 640, 165, 'black', YEL, 1, 'left', glow=0.5)
text(c, 'THE BACKROOMS', 95, 770, 56, 'xbold', WHITE, 0.9, 'left', 0.2)
# glowing eyes in the far hallway
for dx in (-16, 16):
    glow_dot(c, 1480 + dx, 560, 30, (1, 0.95, 0.7), 0.8)
    c.drawOval(skia.Rect(1480 + dx - 7, 556, 1480 + dx + 7, 564), skia.Paint(AntiAlias=True, Color4f=col((1, 1, 0.9), 1)))
circle(c, 1480, 560, 120, RED, 0.9, fill=False, w=10)
arrow(c, 1150, 760, 1360, 640, RED, 1, 14, 50, glow=0.5)
a = s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
Image.fromarray(a).resize((1280, 720), Image.LANCZOS).save('thumbnail.jpg', quality=93)
