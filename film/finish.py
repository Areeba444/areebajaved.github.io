# Last step for every scene: soft contact shadow, painted finish, colour, and the small web files.
import sys, os, numpy as np, cv2; from PIL import Image, ImageFilter, ImageDraw, ImageEnhance, ImageChops
from paint import paint; from grade import grade
TALL = {'s1': (1060, -560, 830, 1800), 'sa': (1000, -640, 900, 1953), **{f's{k}': (1000, -640, 900, 1953) for k in range(2, 10)}}; FULL = (0, 0, 1920, 1080)
LOOK = {'s1': (.97, .04), 's1g': (.80, .25), 'sa': (1.06, .75), 's2': (1.02, 0), 's3': (1.0, 0), 's4': (1.04, 0), 's5': (1.03, .8), 's6': (1.0, 0), 's7': (.94, 0), 's8': (1.06, 0), 's9': (1.0, .8)}
SHADE = {'s5': (84, 70, 66), 's7': (96, 82, 66), 's8': (104, 104, 100)}  # on stone and path the shadow right under her comes out pure black: lift it to a soft shadow colour
def rect(n): return TALL[n[:2]] if n.endswith('p') else FULL
def scene(n):
    b = n[:-1] if n.endswith('p') else n; R = rect(n); im = Image.open(f'out/{n}.png').convert('RGB'); k = im.width/R[2]
    if os.path.exists(f'out/{n}-patch.png'): im.paste(Image.open(f'out/{n}-patch.png').convert('RGB'), (1150, 400))
    if b == 'sa':  # she stands on stone: a soft shadow under her hem
        m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m); X, Y = (1691-R[0])*k, (990-R[1])*k
        for rx, ry, a in ((190, 34, 70), (150, 22, 150), (118, 13, 215)): q = Image.new('L', im.size, 0); ImageDraw.Draw(q).ellipse((X-rx*k, Y-ry*k, X+rx*k, Y+ry*k), fill=a); m = ImageChops.lighter(m, q)
        im = Image.composite(Image.new('RGB', im.size, (26, 24, 30)), im, m.filter(ImageFilter.GaussianBlur(11*k)))
    if b in ('s1', 's1g'):  # the ground is bare and dark where she stands: put grass from beside her there, with a light shadow
        P = lambda x, y: (round((x-R[0])*k), round((y-R[1])*k)); x0, y0 = P(1530, 925); x1, y1 = P(1880, 1050); dx = round(400*k); q = im.crop((x0-dx, y0, x1-dx, y1)); w, h = q.size; m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).ellipse((w*.07, h*.12, w*.95, h*.90), fill=255); im.paste(q, (x0, y0), m.filter(ImageFilter.GaussianBlur(9*k)))
        d = Image.new('L', im.size, 0); (cx, cy) = P(1712, 990); ImageDraw.Draw(d).ellipse((cx-165*k, cy-26*k, cx+165*k, cy+26*k), fill=120); im = Image.composite(Image.new('RGB', im.size, (26, 44, 14) if b == 's1' else (48, 34, 12)), im, d.filter(ImageFilter.GaussianBlur(12*k)))
    if b in SHADE:
        B = [round(v*k) for v in (1530-R[0], 925-R[1], 1860-R[0], 1025-R[1])]; q = im.crop(B); w, h = q.size; o = Image.new('L', (w, h)); ImageDraw.Draw(o).ellipse((w*.02, h*.03, w*.98, h*.97), fill=255); f = lambda v: max(3, round(v*k)//2*2+1)
        s = ImageChops.lighter(q, Image.new('RGB', q.size, SHADE[b])).filter(ImageFilter.GaussianBlur(3*k)); m = q.convert('L').point(lambda v: 255 if v < 48 else 0).filter(ImageFilter.MaxFilter(f(5))).filter(ImageFilter.GaussianBlur(3*k)); q.paste(s, (0, 0), ImageChops.multiply(m, o.filter(ImageFilter.GaussianBlur(4*k)))); im.paste(q, B[:2])
    a = np.asarray(im, np.float32)/255; a = np.clip(a*(np.array([1.0, 1.075, 1.09], np.float32) if b == 's1g' else 1), 0, 1).astype(np.float32); a = paint(a, 6.2*(k if n.endswith('p') else 1), keep=.24); Image.fromarray((a*255).astype(np.uint8)).save('/tmp/pt.png')
    sat, glow = LOOK[b]; o = grade('/tmp/pt.png', f'/tmp/{n}-f.png', glow, sat); o = ImageEnhance.Contrast(o).enhance(1.04); o.save(f'web/{n}.webp', quality=80, method=5); print(n, o.size); return o
def still(n, o):
    R = rect(n); k = o.width/R[2]; h = Image.open('her.png').convert('RGBA'); s = 699/2247*k; h = h.resize((round(1588*s), round(2374*s)), Image.LANCZOS); o = o.copy(); o.paste(h, (round((1691-R[0])*k-794*s), round((995-R[1])*k-2312*s)), h); w = 1440 if R is FULL else 810; o.resize((w, round(o.height*w/o.width)), Image.LANCZOS).save(f'web/still-{n}.webp', quality=72, method=5)
def pack(n):
    R = rect(n); d = Image.open(f'out/{n}-aux.png').split()[0]; r, g, b = Image.open(f'out/{n}-mask.png').convert('RGB').split(); A = Image.new('L', (960, 1080)); Z = Image.new('L', r.size)
    if n == 's2': b.paste(0, (0, round(r.height*.32), r.width, r.height))
    if n == 's2p': b.paste(0, (0, round(r.height*.40), r.width, r.height))
    if n[:2] in ('s1', 'sa'): b = g = Z
    b = b.point(lambda v: 255 if v > 30 else 0).filter(ImageFilter.MaxFilter(15)); solid = b.point(lambda v: 255 if v > 30 else 0); r = ImageChops.subtract(r, solid); g = ImageChops.subtract(g, solid)
    A.paste(g.resize((480, 270), Image.BOX).filter(ImageFilter.GaussianBlur(1.5)), (480, 540)); A.paste(b.resize((480, 270), Image.BOX).filter(ImageFilter.GaussianBlur(1.6)), (0, 810)); A.paste(d.resize((960, 540), Image.BOX).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1)), (0, 0)); A.paste(r.resize((480, 270), Image.BOX).filter(ImageFilter.GaussianBlur(1)), (0, 540))
    k = 255*2/4.2; q = d.width/R[2]; x, y, w, h = 1440, 780, 480, 270; o = d.crop((round((x-R[0])*q), round((y-R[1])*q), round((x+w-R[0])*q), round((y+h-R[1])*q))).resize((w, h)).point(lambda v: max(0, min(255, round((v-k*1.03)*14)))); A.paste(o, (480, 810)); A.save(f'web/{n}-a.webp', quality=88, method=6)
def art():
    S = lambda im, n, w, q=84: im.resize((w, round(im.height*w/im.width)), Image.LANCZOS).save(f'web/{n}.webp', quality=q, method=6)
    b = Image.open('out/banner-sheet.png'); a = np.asarray(b, np.float32).copy(); H, W = a.shape[:2]; Y, X = np.mgrid[0:H, 0:W]; m = np.clip(1.25-np.maximum(np.abs(X/W-.5)/.40, np.abs(Y/H-.64)/.30)**3, 0, 1)[..., None]*.92*(Y > H*.31)[..., None]  # worn and lighter in the middle, so the ink reads well
    soft = cv2.GaussianBlur(a[..., :3], (0, 0), 60); flat_ = np.array([214, 178, 126], np.float32)+(a[..., :3]-soft)*.9+(soft-soft[int(H*.4):int(H*.9), int(W*.15):int(W*.85)].mean((0, 1)))*.34; a[..., :3] = a[..., :3]*(1-m)+flat_*m; S(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'banner', 1500); r = Image.open('out/banner-roll.png'); W, H = r.size; c = Image.new('RGBA', (W, H+60), (0, 0, 0, 0)); g = np.zeros((H+60, W, 4), np.uint8); g[..., :3] = (44, 24, 8); ramp = np.clip((np.arange(H+60)-6)/70, 0, 1)**2*150; g[:, 150:-150, 3] = ramp[:, None]; g[H//2+60:, :, 3] = 0; c.alpha_composite(Image.fromarray(g).filter(ImageFilter.GaussianBlur(5))); c.alpha_composite(r, (0, 60)); S(c, 'roll', 1500)
    b = Image.open('out/book.png'); a = np.asarray(b, np.float32).copy(); h, w = a.shape[:2]; x = np.abs(np.arange(w)-w/2)/(w*.455); f = 1-.50*np.exp(-(x/.035)**1.2)-.16*np.exp(-(x/.16)**2)+.05*np.exp(-((x-.34)/.16)**2)-.10*np.clip((x-.86)/.14, 0, 1)
    pg = np.zeros((h, w), np.float32); pg[74:1166, 80:1720] = 1; a[..., :3] *= (1+(f-1)[None]*pg)[..., None]; y0, y1 = 74, 1166
    for s in (0, 1):
        for i in range(6): X = (80+i*3) if s == 0 else (1719-i*3); a[y0+3:y1-3, X, :3] *= .74 if i % 2 == 0 else 1.05
    S(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'book', 1700); S(Image.open('out/slate.png'), 'slate', 1500)
    for n in ('back', 'front'): S(Image.open(f'out/env-{n}.png'), 'env-'+n, 1200)
    for n in ('about', 'gigbid', 'coach', 'travel', 'mohalla'): q = np.asarray(Image.open(f'out/cover-{n}.png'), np.float32).copy(); gold = np.clip((q[..., 0]-q[..., 2]-60)/50, 0, 1)*(q[..., 1] > 130); q[..., :3] *= (.80+.20*gold)[..., None]; S(Image.fromarray(q.astype(np.uint8)), 'cover-'+n, 620)
    S(Image.open('out/sprig.png'), 'sprig', 420); p = Image.open('tex-page.png'); p = p.rotate(90, expand=True); S(p, 'page', 900, 80)
    for n, (s, x, y, u) in dict(gigbid=('s2', 1190, 560, 250), coach=('s3', 1250, 590, 230), travel=('s4', 1120, 372, 300), mohalla=('s5', 1080, 600, 270)).items(): im = Image.open(f'out/{s}.png').convert('RGB').crop((x-u, y-round(u*1.2), x+u, y+round(u*1.2))).resize((800, 960), Image.LANCZOS); a = paint(np.asarray(im, np.float32)/255, 6); Image.fromarray((a*255).astype(np.uint8)).resize((360, 432), Image.LANCZOS).save(f'web/cameo-{n}.webp', quality=80, method=6)
def things():
    """The objects of the project pages, straight from the pictures."""
    S = lambda n, w, q=84: Image.open(f'out/{n}.png').resize((w, round(Image.open(f'out/{n}.png').height*w/Image.open(f'out/{n}.png').width)), Image.LANCZOS).save(f'web/{n}.webp', quality=q, method=6)
    for n, w in {'monitor': 1500, 'case': 1500, 'cubby6': 1500, 'window': 1500, 'charpai': 1500, 'truck': 1500, 'tray': 1500, 'map': 1500, 'frame': 1500, 'clap-board': 1400, 'clap-arm': 1400, 'shutter': 540, 'ribbon': 360, 'balloon-blue': 640, 'balloon-rose': 640, 'balloon-gold': 640}.items(): os.path.exists(f'out/{n}.png') and S(n, w, 82)
    import glob; [S(os.path.basename(f)[:-4], 440, 84) for f in glob.glob('out/solo-*.png')]
if __name__ == '__main__':
    for n in sys.argv[1:]:
        if n == 'art': art(); continue
        if n == 'things': things(); continue
        o = scene(n)
        if not n.startswith('s1g'): still(n, o); pack(n)
