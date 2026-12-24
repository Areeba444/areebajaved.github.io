# Turns a render into something closer to a painting: strokes follow the shapes, edges stay clear.
import cv2, numpy as np, sys
def paint(im, r=6, q=9., keep=.28, sat=1.0):
    """Anisotropic Kuwahara filter. im: float RGB 0..1"""
    g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3); bl = lambda x: cv2.GaussianBlur(x, (0, 0), 3.2)
    E, F, G = bl(gx*gx), bl(gx*gy), bl(gy*gy); d = np.sqrt((E-G)**2+4*F*F); l1, l2 = (E+G+d)/2, (E+G-d)/2; A = np.clip((l1-l2)/(l1+l2+1e-9), 0, 1); th = .5*np.arctan2(2*F, E-G)+np.pi/2
    h, w = g.shape; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); c, s = np.cos(th).astype(np.float32), np.sin(th).astype(np.float32); a, b = (r*(1+.9*A)).astype(np.float32), (r/(1+.9*A)).astype(np.float32)
    N = 8; num = np.zeros_like(im); den = np.zeros((h, w), np.float32); rings = [(.33, 1.0), (.66, .8), (1.0, .5)]
    for k in range(N):
        m = np.zeros_like(im); m2 = np.zeros_like(im); W = 0
        for q_, wt in rings:
            for off in (-.25, 0, .25):
                t = (k+off)/N*2*np.pi; u, v = np.cos(t)*q_, np.sin(t)*q_; S = cv2.remap(im, (X+u*a*c-v*b*s).astype(np.float32), (Y+u*a*s+v*b*c).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); m += wt*S; m2 += wt*S*S; W += wt
        S = im; m += .8*S; m2 += .8*S*S; W += .8; m /= W; var = np.maximum(m2/W-m*m, 0).sum(2); al = 1/(1+(255*np.sqrt(var)*.35)**(q*.5)); num += m*al[..., None]; den += al
    o = num/(den[..., None]+1e-12); o = o*(1-keep)+im*keep; g2 = o.mean(2, keepdims=True); return np.clip(g2+(o-g2)*sat, 0, 1).astype(np.float32)
if __name__ == '__main__':
    im = cv2.cvtColor(cv2.imread(sys.argv[1]), cv2.COLOR_BGR2RGB).astype(np.float32)/255; r = float(sys.argv[3]) if len(sys.argv) > 3 else 6
    cv2.imwrite(sys.argv[2], cv2.cvtColor((paint(im, r)*255).astype(np.uint8), cv2.COLOR_RGB2BGR))
