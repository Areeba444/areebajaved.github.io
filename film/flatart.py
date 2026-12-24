# Drawn pictures that become surfaces: the painted lorry board, the map and the woven bed. Muted versions of the real colours.
import math, random, numpy as np, cv2; from PIL import Image, ImageDraw, ImageFilter
H = lambda c: tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
def petal(d, cx, cy, r, w, a, col):
    p = []
    for t in np.linspace(0, 1, 14): u = math.sin(math.pi*t**.8)*w; p.append((t*r, u))
    for t in np.linspace(1, 0, 14): u = -math.sin(math.pi*t**.8)*w; p.append((t*r, u))
    c, s = math.cos(a), math.sin(a); d.polygon([(cx+x*c-y*s, cy+x*s+y*c) for x, y in p], fill=H(col))
def rosette(d, x, y, r, cols, n=8, a0=0):
    for k in range(n): petal(d, x, y, r, r*.30, a0+k*math.tau/n, cols[0])
    for k in range(n): petal(d, x, y, r*.70, r*.17, a0+k*math.tau/n, cols[1])
    d.ellipse((x-r*.26, y-r*.26, x+r*.26, y+r*.26), fill=H(cols[2])); d.ellipse((x-r*.13, y-r*.13, x+r*.13, y+r*.13), fill=H(cols[3]))
def truck(W=3600, Hh=2480):
    T, D, C, R, M, G = '#2d5a59', '#1f4344', '#f0dfbd', '#bf7462', '#d6a552', '#7d9a6a'; im = Image.new('RGB', (W, Hh), H(T)); d = ImageDraw.Draw(im); b = 330
    d.rectangle((60, 60, W-60, Hh-60), outline=H(M), width=16); d.rectangle((96, 96, W-96, Hh-96), outline=H(C), width=6)
    # border: rosettes with leaves between them
    def run(x0, y0, x1, y1, n):
        for k in range(n):
            t = (k+.5)/n; x, y = x0+(x1-x0)*t, y0+(y1-y0)*t; a = math.atan2(y1-y0, x1-x0)
            for s in (-1, 1):
                for q in (.38, .75): petal(d, x+math.cos(a)*s*62, y+math.sin(a)*s*62, 122, 17, a+(0 if s > 0 else math.pi)+q*(1 if s > 0 else -1), G); petal(d, x+math.cos(a)*s*62, y+math.sin(a)*s*62, 122, 17, a+(0 if s > 0 else math.pi)-q*(1 if s > 0 else -1), G)
            rosette(d, x, y, 82, (R, C, M, D) if k % 2 else (C, R, D, M), 8, k*.2)
    m = 205; run(480, m, W-480, m, 9); run(480, Hh-m, W-480, Hh-m, 9); run(m, 480, m, Hh-480, 5); run(W-m, 480, W-m, Hh-480, 5)
    for sx, x in ((1, 96), (-1, W-96)):
        for sy, y in ((1, 96), (-1, Hh-96)):
            for i, (r, c) in enumerate(((390, M), (360, R), (290, C), (262, T), (180, M), (150, D))): d.pieslice((x-r, y-r, x+r, y+r), *( (0, 90) if sx > 0 and sy > 0 else (90, 180) if sx < 0 and sy > 0 else (270, 360) if sx > 0 else (180, 270)), fill=H(c))
            for k in range(5): a = (k+.5)/5*math.pi/2; petal(d, x+sx*math.cos(a)*40, y+sy*math.sin(a)*40, 220, 30, math.atan2(sy*math.sin(a), sx*math.cos(a)), C if k % 2 else R)
    # panel to write on, with a scalloped edge
    x0, y0, x1, y1 = b+20, b+20, W-b-20, Hh-b-20; n, k = 44, 28
    for grow, col in ((34, M), (18, D), (0, C)):
        for i in range(n): x = x0+(i+.5)*(x1-x0)/n; r = (x1-x0)/n/2+grow; d.ellipse((x-r, y0-r, x+r, y0+r), fill=H(col)); d.ellipse((x-r, y1-r, x+r, y1+r), fill=H(col))
        for i in range(k): y = y0+(i+.5)*(y1-y0)/k; r = (y1-y0)/k/2+grow; d.ellipse((x0-r, y-r, x0+r, y+r), fill=H(col)); d.ellipse((x1-r, y-r, x1+r, y+r), fill=H(col))
        d.rectangle((x0-grow, y0-grow, x1+grow, y1+grow), fill=H(col))
    a = np.asarray(im, np.float32); rng = np.random.default_rng(2); nz = sum(cv2.resize(rng.normal(0, 1, (Hh//f, W//f)).astype(np.float32), (W, Hh), interpolation=cv2.INTER_CUBIC)*w for f, w in ((160, 5), (40, 3), (6, 2.4))); a = a+nz[..., None]*1.3
    wear = cv2.resize(rng.random((Hh//5, W//5)).astype(np.float32), (W, Hh), interpolation=cv2.INTER_CUBIC); wear = cv2.GaussianBlur(wear, (0, 0), 3); a = np.where((wear > .66)[..., None], a*.9+np.array(H('#8a6a48'))*.1, a); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((1800, 1240), Image.LANCZOS).save('tex-truck.png')
def worldmap(W=1800, Hh=1240):
    rng = np.random.default_rng(11); n = np.zeros((Hh, W), np.float32)
    for f, w in ((420, 1.0), (180, .55), (80, .28), (30, .13), (12, .06)): n += cv2.resize(rng.normal(0, 1, (Hh//f+3, W//f+3)).astype(np.float32), (W, Hh), interpolation=cv2.INTER_CUBIC)*w
    n = (n-n.mean())/n.std(); land = n > .02; sea, lnd, hill = np.array(H('#b9cfc6'), np.float32), np.array(H('#ecdcb6'), np.float32), np.array(H('#d6c795'), np.float32); s = cv2.GaussianBlur(land.astype(np.float32), (0, 0), 1.2)[..., None]; a = sea*(1-s)+lnd*s; h = np.clip((n-.75)*1.6, 0, 1)[..., None]*s; a = a*(1-h)+hill*h
    e = cv2.dilate(land.astype(np.uint8), np.ones((3, 3)))-cv2.erode(land.astype(np.uint8), np.ones((3, 3))); a[e > 0] = a[e > 0]*.45+np.array(H('#7b6a48'))*.55
    for k, o in ((9, .14), (19, .09), (31, .05)): r = cv2.dilate(land.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*k+1, 2*k+1))); q = (r-cv2.erode(r, np.ones((3, 3)))) > 0; a[q] = a[q]*(1-o*3)+np.array(H('#6f8f8c'))*o*3
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    for x in range(0, W, 150): d.line((x, 0, x, Hh), fill=(90, 90, 70, 26), width=2)
    for y in range(0, Hh, 155): d.line((0, y, W, y), fill=(90, 90, 70, 26), width=2)
    d.rectangle((34, 34, W-34, Hh-34), outline=(110, 82, 48, 190), width=5); d.rectangle((48, 48, W-48, Hh-48), outline=(110, 82, 48, 120), width=2)
    P = [(150, 250), (420, 130), (800, 215), (1080, 120), (1500, 260), (1670, 560), (1480, 850), (1040, 1130), (620, 1085), (250, 960)]; pts = []
    for i in range(len(P)-1):
        q0, q1, q2, q3 = P[max(0, i-1)], P[i], P[i+1], P[min(len(P)-1, i+2)]
        for t in np.linspace(0, 1, 24, endpoint=False): pts.append(tuple(.5*((2*b)+(c-a_)*t+(2*a_-5*b+4*c-dd)*t*t+(3*b-a_-3*c+dd)*t**3) for a_, b, c, dd in zip(q0, q1, q2, q3)))
    for i in range(0, len(pts)-3, 5): d.line(pts[i:i+4], fill=(160, 74, 58, 235), width=9, joint='curve')
    a = np.asarray(im, np.float32); X = np.arange(W)/W; Y = np.arange(Hh)/Hh; f = np.ones((Hh, W), np.float32)
    for k in range(4): m = (X >= k/4) & (X < (k+1)/4); u = (X[m]-k/4)*4; f[:, m] *= (.93+.11*(u if k % 2 else 1-u))[None]
    for k in range(2): m = (Y >= k/2) & (Y < (k+1)/2); u = (Y[m]-k/2)*2; f[m] *= (.95+.08*(u if k else 1-u))[:, None]
    for k in (1, 2, 3): f[:, round(W*k/4)-1:round(W*k/4)+2] *= .82
    f[Hh//2-1:Hh//2+2] *= .84; g = cv2.resize(rng.normal(0, 1, (Hh//3, W//3)).astype(np.float32), (W, Hh)); a = a*f[..., None]*(1+g[..., None]*.012); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save('tex-map.png')
def weave(W=1800, Hh=1240):
    Y, X = np.mgrid[0:Hh, 0:W].astype(np.float32); s = 23.; u, v = (X+Y)/s/1.414, (X-Y)/s/1.414; iu, iv = np.floor(u), np.floor(v); over = ((iu//2+iv//2) % 2) == 0; fu, fv = u-iu, v-iv
    cols = [np.array(H(c), np.float32) for c in ('#e6d3ab', '#e6d3ab', '#e6d3ab', '#a9604f', '#e6d3ab', '#e6d3ab', '#3e6f6c', '#e6d3ab')]; ci = lambda i: np.stack(cols)[(np.abs(i).astype(int)//3) % 8]
    sh = np.where(over, np.sin(np.pi*fu), np.sin(np.pi*fv)); a = np.where(over[..., None], ci(iu), ci(iv))*(.52+.5*sh**.6)[..., None]; rng = np.random.default_rng(4); a *= 1+rng.normal(0, .035, (Hh, W, 1)); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save('tex-weave.png'); Image.fromarray((np.clip(sh, 0, 1)*255).astype(np.uint8)).save('tex-weave-b.png')
if __name__ == '__main__': truck(); worldmap(); weave()
