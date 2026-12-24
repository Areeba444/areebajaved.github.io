# Old paper: a brown sheet with stains, fibres, creases and torn, darkened edges.
import numpy as np, sys; from PIL import Image, ImageFilter
def noise(w, h, f, seed, o=5):
    r = np.random.RandomState(seed); s = np.zeros((h, w), np.float32); a = 1
    for i in range(o):
        n = f*2**i; g = r.rand(max(2, int(n*h/w))+2, n+2).astype(np.float32); s += a*np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC)); a *= .5
    return (s-s.min())/(s.max()-s.min())
def st(a, b, x): x = np.clip((x-a)/(b-a), 0, 1); return x*x*(3-2*x)
def sheet(w, h, dark='#7a4d2a', mid='#b98a55', light='#d9b27a', edge=(1, 1, 1, 1), tear=.02, seed=1, burn=.8, creases=()):
    c = [np.array([int(x[i:i+2], 16) for i in (1, 3, 5)], np.float32) for x in (dark, mid, light)]
    n = noise(w, h, 3, seed); m = noise(w, h, 14, seed+1); f = noise(w, h, 90, seed+2, 3); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); X /= w; Y /= w; H = h/w
    e = np.full((h, w), 9., np.float32); j = noise(w, h, 26, seed+3, 5); big = noise(w, h, 5, seed+4, 3)
    for on, d in zip(edge, (Y, 1-X, H-Y, X)):
        if on: e = np.minimum(e, d)
    e = e-tear*(.15+1.1*j**1.4*(.4+big)); a = st(0, .0016, e)
    v = .62*n+.38*m; col = c[1]+(c[2]-c[1])*st(.35, .75, v)[..., None]+(c[0]-c[1])*(.55*st(.42, .12, v))[..., None]
    col *= (.93+.12*f)[..., None]; b = burn*(st(.075, 0, e)*.55+st(.018, 0, e)*.5); col = col*(1-b[..., None])+c[0]*.62*b[..., None]
    r = np.random.RandomState(seed+9); g = Image.new('L', (w, h), 0); from PIL import ImageDraw; D = ImageDraw.Draw(g)
    for i in range(int(420*H)): x, y, t, l = r.rand()*w, r.rand()*h, r.rand()*6.3, r.rand()*w*.018; D.line((x, y, x+np.cos(t)*l, y+np.sin(t)*l), fill=int(40+90*r.rand()), width=max(1, w//1600))
    fib = np.asarray(g.filter(ImageFilter.GaussianBlur(.7)), np.float32)/255; col = col*(1-.32*fib[..., None])
    for ax, p in creases:  # old folds
        q = (X if ax else Y/H)-p-.004*(m-.5); L_ = np.exp(-(q/.0011)**2); S_ = np.exp(-((q-.0032)/.004)**2); fade = (.45+.55*n)[..., None]; col = col*(1-.16*S_[..., None]*fade)+(col*.72+72)*0+L_[..., None]*fade*14
    im = np.dstack([np.clip(col, 0, 255), a*255]).astype(np.uint8); bump = np.clip((.5*m+.3*f+.2*n)*255, 0, 255).astype(np.uint8); return Image.fromarray(im, 'RGBA'), Image.fromarray(bump)
if __name__ == '__main__':
    im, b = sheet(2400, 1500, edge=(0, 1, 0, 1), tear=.014, dark='#6f4a2c', mid='#b08553', light='#d3ad78', creases=((1, .335), (1, .668), (0, .52))); im.save('tex-banner.png'); b.save('tex-banner-b.png')
    im, b = sheet(1600, 1240, '#a37a48', '#dcbd8b', '#edd6aa', edge=(1, 1, 1, 1), tear=.008, seed=20, burn=.55); im.save('tex-page.png'); b.save('tex-page-b.png')
