# Makes the web files for a scene: the picture, and a still with her in it for sharing and for browsers without WebGL.
import sys; from PIL import Image, ImageChops, ImageDraw, ImageFilter; from grade import grade, GLOW
SAT = {'s6': 1.02, 's7': .94, 's5': 1.05}
def her_on(im):
    k = im.width/1920; h = Image.open('her.png').convert('RGBA'); s = 699/2247*k; h = h.resize((round(1588*s), round(2374*s)), Image.LANCZOS); im = im.copy(); im.paste(h, (round(1691*k-794*s), round(995*k-2312*s)), h); return im
# On stone and path the shadow right under her comes out pure black: lift it to a soft shadow colour.
SHADE = {'s5': (84, 70, 66), 's7': (96, 82, 66), 's8': (104, 104, 100)}; SRC = '/tmp/lift.png'
def soften(n, src):
    im = Image.open(src).convert('RGB')
    if n in SHADE:
        b = (1540, 930, 1830, 1016); o = Image.new('L', (290, 86)); ImageDraw.Draw(o).ellipse((8, 4, 282, 82), fill=255); r = im.crop(b); q = ImageChops.lighter(r, Image.new('RGB', r.size, SHADE[n])).filter(ImageFilter.GaussianBlur(3)); m = r.convert('L').point(lambda v: 255 if v < 48 else 0).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3)); m = ImageChops.multiply(m, o.filter(ImageFilter.GaussianBlur(4))); r.paste(q, (0, 0), m); im.paste(r, b[:2])
    im.save(SRC)
for n in sys.argv[1:]:
    src = f'out/{n}.png'; draft = '--draft' in sys.argv
    if n.startswith('--'): continue
    if draft: Image.open(f'out/{n}-d.png').resize((1920, 1080), Image.BICUBIC).save('/tmp/d.png'); src = '/tmp/d.png'
    soften(n, src)
    im = grade(SRC, f'/tmp/{n}-g.png', GLOW.get(n, 0), SAT.get(n, 1.14)); im.save(f'web/{n}.webp', quality=82, method=5); her_on(im).resize((1440, 810), Image.LANCZOS).save(f'web/still-{n}.webp', quality=74, method=5)
