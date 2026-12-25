"""The three signs painted on the contact lanterns, as ink masks: white is ink. e-mail is an envelope with a wax seal."""
import numpy as np, cv2, os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); S = 2048

def svg(d, box=24, pad=.0):
    """Fills a simple SVG path (absolute and relative m l h v c s z) with the even-odd rule."""
    import re
    t = re.findall(r'[a-zA-Z]|-?\d*\.\d+|-?\d+', d); i = 0; x = y = 0; sx = sy = 0; subs = []; cur = []; cmd = ''; last = None
    def num(n):
        nonlocal i; v = [float(q) for q in t[i:i+n]]; i += n; return v
    while i < len(t):
        if t[i].isalpha(): cmd = t[i]; i += 1
        r = cmd.islower(); c = cmd.lower()
        if c == 'z': subs.append(cur); cur = []; x, y = sx, sy; last = None; continue
        if c == 'm': a, b = num(2); x, y = (x+a, y+b) if r else (a, b); sx, sy = x, y; cur = [(x, y)]; cmd = 'l' if r else 'L'; last = None; continue
        if c == 'l': a, b = num(2); x, y = (x+a, y+b) if r else (a, b)
        elif c == 'h': a, = num(1); x = x+a if r else a
        elif c == 'v': a, = num(1); y = y+a if r else a
        elif c in 'cs':
            if c == 'c': x1, y1, x2, y2, a, b = num(6)
            else: x2, y2, a, b = num(4); x1, y1 = ((2*x-last[0])-(x if r else 0), (2*y-last[1])-(y if r else 0)) if last else ((0, 0) if r else (x, y))
            if r: x1 += x; y1 += y; x2 += x; y2 += y; a += x; b += y
            for k in range(1, 25): u = k/24; w = 1-u; cur.append((w**3*x+3*w*w*u*x1+3*w*u*u*x2+u**3*a, w**3*y+3*w*w*u*y1+3*w*u*u*y2+u**3*b))
            last = (x2, y2); x, y = a, b; continue
        cur.append((x, y)); last = None
    if cur: subs.append(cur)
    m = np.zeros((S, S), np.uint8); q = [np.round(np.array(s)/box*S).astype(np.int32) for s in subs if len(s) > 2]; cv2.fillPoly(m, q, 255, cv2.LINE_AA); return m
def mail():
    im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im); P = lambda *p: [(a*S, b*S) for a, b in p]; line = int(.045*S)
    d.rounded_rectangle(P((.02, .17), (.98, .83)), .05*S, fill=255); d.line(P((.02, .20), (.5, .565), (.98, .20)), fill=0, width=line, joint='curve'); d.line(P((.05, .80), (.375, .50)), fill=0, width=line); d.line(P((.95, .80), (.625, .50)), fill=0, width=line)
    r = .118; d.ellipse(P((.5-r-.035, .545-r-.035), (.5+r+.035, .545+r+.035)), fill=0); d.ellipse(P((.5-r, .545-r), (.5+r, .545+r)), fill=255); return np.array(im)
def brush(m, seed):
    """A hand did this: corners a little soft, edges a little uneven, ink a little thin in places."""
    r = np.random.default_rng(seed); n = lambda k: cv2.resize(r.random((k, k)).astype(np.float32), (S, S), interpolation=cv2.INTER_CUBIC)-.5
    p = int(.06*S); m = cv2.copyMakeBorder(m, p, p, p, p, cv2.BORDER_CONSTANT, value=0); m = cv2.resize(m, (S, S), interpolation=cv2.INTER_AREA)
    y, x = np.mgrid[0:S, 0:S].astype(np.float32); m = cv2.remap(m, x+n(7)*.016*S+n(30)*.0035*S, y+n(7)*.016*S+n(30)*.0035*S, cv2.INTER_LINEAR)
    f = cv2.GaussianBlur(m.astype(np.float32)/255, (0, 0), .009*S); f = np.clip((f-.5+n(120)*.06)*9+.5, 0, 1); streak = cv2.GaussianBlur(cv2.resize(r.random((300, 24)).astype(np.float32), (S, S), interpolation=cv2.INTER_CUBIC), (0, 0), 6)
    return np.clip(f*(.93+.07*np.clip((streak-.25)*3, 0, 1)), 0, 1)
LINKEDIN = 'M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z'
GITHUB = 'M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12'
if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    for n, m, s in (('mail', mail(), 3), ('linkedin', svg(LINKEDIN), 5), ('github', svg(GITHUB), 8)):
        a = (brush(m, s)*255).astype(np.uint8); Image.fromarray(a).resize((1024, 1024), Image.LANCZOS).save(os.path.join(HERE, 'out', f'logo-{n}.png'))
