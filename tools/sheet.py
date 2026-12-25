from PIL import Image
import sys
# usage: sheet.py <stills_dir> <prefix> <t1> <t2> ...  -> <stills_dir>/sheet.jpg
d, pre = sys.argv[1], sys.argv[2]
fs=sys.argv[3:]; ims=[Image.open(f'{d}/{pre}_{f}.jpg') for f in fs]
W=960;H=540; cols=2; rows=(len(ims)+1)//2
s=Image.new('RGB',(W*cols,H*rows))
for i,im in enumerate(ims): s.paste(im,((i%cols)*W,(i//cols)*H))
s.save(f'{d}/sheet.jpg',quality=85)
