# Packs depth, plants, water, floating things and the grass in front of her into one small grey image per scene.
import sys; from PIL import Image, ImageFilter, ImageChops
HER = (1.8, 4.2)
OCC = (1440, 780, 480, 270)
def pack(n):
    d = Image.open(f'out/{n}-aux.png').split()[0]; r, g, b = Image.open(f'out/{n}-mask.png').convert('RGB').split()
    if n == 's2': b.paste(0, (0, 172, 960, 540))
    b = b.point(lambda v: 255 if v > 30 else 0).filter(ImageFilter.MaxFilter(15)); r = ImageChops.subtract(r, b.point(lambda v: 255 if v > 30 else 0)); g = ImageChops.subtract(g, b.point(lambda v: 255 if v > 30 else 0))
    A = Image.new('L', (960, 1080)); A.paste(d.resize((960, 540), Image.BOX).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1)), (0, 0))
    A.paste(r.resize((480, 270), Image.BOX).filter(ImageFilter.GaussianBlur(1)), (0, 540)); A.paste(g.resize((480, 270), Image.BOX).filter(ImageFilter.GaussianBlur(1.5)), (480, 540)); A.paste(b.resize((480, 270), Image.BOX).filter(ImageFilter.GaussianBlur(1.6)), (0, 810))
    k = 255*2/HER[1]; x, y, w, h = OCC; o = d.resize((1920, 1080)) if d.width != 1920 else d; o = o.crop((x, y, x+w, y+h)).point(lambda v: max(0, min(255, round((v-k*1.03)*14)))); A.paste(o, (480, 810)); A.save(f'web/{n}-a.webp', quality=88, method=6)
for n in sys.argv[1:]: pack(n)
