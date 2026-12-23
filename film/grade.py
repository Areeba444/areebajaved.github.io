# Film finish: gentle saturation, warm highlights, and a soft glow round anything lit.
import sys; from PIL import Image, ImageFilter, ImageChops, ImageEnhance
def grade(src, dst, glow=.0, sat=1.14):
    im = ImageEnhance.Color(Image.open(src).convert('RGB')).enhance(sat); im = im.point([min(255, round(255*((i/255)**.95))) for i in range(256)]*3)
    k = im.width/1920
    if glow:
        m = im.convert('L').point(lambda v: 0 if v < 205 else min(255, (v-205)*6)); w = Image.composite(im, Image.new('RGB', im.size), m).resize((im.width//4, im.height//4), Image.BOX)
        for r, a in ((3, .5), (12, .55)): g = w.filter(ImageFilter.GaussianBlur(r*k*2)).resize(im.size, Image.BICUBIC); im = ImageChops.screen(im, g.point(lambda v: min(255, int(v*a*glow*2))))
    im.save(dst); return im
GLOW = {'s9': 1.0, 's5': 1.0}
if __name__ == '__main__':
    for n in sys.argv[1:]: b = n.split('-')[0]; grade(f'out/{n}.png', f'out/{n}-g.png', GLOW.get(b, 0), {'s6': 1.02, 's7': .94, 's5': 1.05}.get(b, 1.14))
