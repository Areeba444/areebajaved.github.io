# Makes the web files for a scene: the picture, and a still with her in it for sharing and for browsers without WebGL.
import sys; from PIL import Image; from grade import grade, GLOW
SAT = {'s6': 1.02, 's7': .94, 's5': 1.05}
def her_on(im):
    k = im.width/1920; h = Image.open('her.png').convert('RGBA'); s = 699/2247*k; h = h.resize((round(1588*s), round(2374*s)), Image.LANCZOS); im = im.copy(); im.paste(h, (round(1691*k-794*s), round(995*k-2312*s)), h); return im
for n in sys.argv[1:]:
    src = f'out/{n}.png'; draft = '--draft' in sys.argv
    if n.startswith('--'): continue
    if draft: Image.open(f'out/{n}-d.png').resize((1920, 1080), Image.BICUBIC).save('/tmp/d.png'); src = '/tmp/d.png'
    im = grade(src, f'/tmp/{n}-g.png', GLOW.get(n, 0), SAT.get(n, 1.14)); im.save(f'web/{n}.webp', quality=82, method=5); her_on(im).resize((1440, 810), Image.LANCZOS).save(f'web/still-{n}.webp', quality=74, method=5)
