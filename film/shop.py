# The About page: a little bookshop at dusk, warm inside, with a golden tree in front.
from scenes import *
BERK = os.path.join(HERE, 'fonts/BerkshireSwash.ttf'); TEAL, TEAL2, TRIM = '#24504f', '#1b3f40', '#2f6260'
TALL = {'s1': (1060, -560, 830, 1800), 'sa': (1000, -640, 900, 1953)}  # what an upright screen sees, in pixels of the wide picture
def view(rx, ry, rw, rh):
    c = bpy.context.scene.camera.data; c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36*rw/1920; c.shift_x = (rx+rw/2-960)/rw; c.shift_y = -(ry+rh/2-540)/rw
def maps(n, p):
    import masks
    aux(f'{HERE}/out/{n}-aux.png', *((1080, round(1080*TALL[n[:2]][3]/TALL[n[:2]][2])) if p else (1920, 1080))); masks.passes(n, *((540, round(540*TALL[n[:2]][3]/TALL[n[:2]][2])) if p else (960, 540))); print('MAP', n, flush=True)
def letters(s, loc, size, m, c=None, rot=(math.pi/2, 0, 0), depth=.002):
    t = text(s, loc, size, m, rot, depth, BERK)
    if c: c.objects.link(t); bpy.context.scene.collection.objects.unlink(t)
    return t
BOOKPAL = ['#b8604c', '#c9904f', '#5f948f', '#dfc189', '#94a673', '#c47a6c', '#7f9bb0', '#e6d3ab', '#b07c50', '#d39d79', '#7da39a', '#bb5a4e']
def shelfbooks(x0, x1, z, y, r, hmax=.3):
    """One row of books as a few joined meshes, one for each colour."""
    x = x0; B = {}
    while x < x1:
        if r.random() < .03: x += r.uniform(.03, .06); continue
        w, h, d = r.uniform(.022, .055), hmax*r.uniform(.68, .97), r.uniform(.15, .2); lean = 0 if r.random() < .93 else .16; k = r.randrange(len(BOOKPAL)); B.setdefault(k, []).append((x, w, h, d, lean)); x += w+.003+lean*h
    for k, L in B.items():
        for x, w, h, d, a in L: box((w, d, h), (x+w/2+a*h/2, y-d/2, z+h/2), mat('bk%d' % k, BOOKPAL[k], .6), .006, (0, a, 0), 2)
def openbook(c, W=.62, H=.42, hump=.055, page='#ecd9ae', cover='#7b3f33', tex=None, lines=True):
    """An open book lying flat, x across, y up the page. Pages bulge towards the reader (z)."""
    pm = tex or mat('page', page, .85); cv = mat('leather'+cover, cover, .5, col2=None, bump=.25, noise=60); n = 22
    prof = lambda t: hump*(math.sin(min(1, t*3.2)*math.pi/2)**.8)*(1-.55*t**1.7)+.004
    for s in (-1, 1):
        v, f = [], []
        for i in range(n+1):
            t = i/n; x = s*t*W; z = prof(t); v += [(x, -H, z), (x, H, z), (x, -H, 0), (x, H, 0)]
        for i in range(n): a = i*4; q = (a, a+4, a+5, a+1); f += [q if s > 0 else q[::-1], (a, a+2, a+6, a+4), (a+1, a+5, a+7, a+3)]
        f.append((n*4, n*4+2, n*4+3, n*4+1)); o = mesh('pages', v, f, pm, c); uv = o.data.uv_layers.new()
        for l in o.data.loops: p = o.data.vertices[l.vertex_index].co; uv.data[l.index].uv = (.5+p.x/W*.49, .5+p.y/H*.49)
        for k in range(5): z = .008+k*.009; tube([(s*W+s*.001, -H+.004, z), (s*W+s*.001, H-.004, z)], .0008, mat('pgline', '#b99a66', .9), c, 2)
    o = box((W*2+.07, H*2+.06, .014), (0, 0, -.007), cv, .006, col=c)
    if lines:
        ink = mat('inkline', '#6b4a2c', .9); r = random.Random(3)
        for s in (-1, 1):
            for k in range(9): y = H*.62-k*H*.15; L = W*(.68 if k % 4 != 3 else .4); x0 = .16*W if s > 0 else -.86*W; m = 6; pts = [(x0+L*i/m, y, prof(abs(x0+L*i/m)/W)+.0012) for i in range(m+1)]; tube(pts, .0032, ink, c, 3)
def chalk(c):
    w = WAL(0); b = mat('board', '#26302f', .95, col2='#303c3a', noise=3)
    for s in (-1, 1):
        o = box((.62, .02, .8), (0, s*.13, .46), b, .003, (s*.16, 0, 0), col=c)
        for x in (-.32, .32): box((.045, .034, .98), (x, s*.13, .45), WAL(2), .008, (s*.16, 0, 0), col=c)
        for z in (.08, .87): box((.66, .034, .05), (0, s*(.13-(z-.46)*.161), z), w, .008, (s*.16, 0, 0), col=c)
    m = mat('chalk', '#efe7d6', 1, emit=.25); ry = (math.pi/2-.16, 0, 0); P = lambda x, z: (x, -(.13-(z-.46)*.161)-.0135, z); Q = lambda x, z: (x, -(.13-(z-.46)*.161)-.019, z)
    letters('Open', Q(0, .65), .25, m, c, ry, .0006)
    for k, L in enumerate((.36, .42, .3)): tube([P(-L/2, .40-k*.085), P(L/2, .402-k*.085)], .005, m, c, 2)
def pillarbox(c):
    p = PAINT('#a34a3c', .38); lathe([(.21, 0), (.21, .09), (.175, .11), (.168, .98), (.2, 1.0), (.215, 1.04), (.205, 1.09), (.13, 1.17), (.04, 1.2), (0, 1.205)], (0, 0, 0), p, 48, col=c)
    box((.2, .03, .036), (0, -.166, .84), mat('slot', '#2c1a16', .6), .012, col=c); box((.23, .03, .016), (0, -.176, .872), BRASS(), .006, col=c); box((.18, .014, .13), (0, -.166, .62), CREAM(), .006, col=c); letters('Letters', (0, -.176, .62), .058, mat('signink', '#2f1c0f', .8), c, depth=.0006)
def facade(tall=False):
    P, P2, T = mat('shopt', TEAL, .5, col2='#2b5a57', noise=2.2, coat=.2), PAINT(TEAL2, .45), PAINT(TRIM, .4); y = 8.2; brick = mat('stucco', '#6f8078', .95, col2='#5d6f69', noise=1.6, bump=.25)
    def seg(x0, x1, z0, z1, m=P, d=.22, yy=y, b=.012): return box((x1-x0, d, z1-z0), ((x0+x1)/2, yy+d/2, (z0+z1)/2), m, b)
    def panel(x0, x1, z0, z1, yy=y): seg(x0, x1, z0, z1, T, .03, yy-.03); seg(x0+.05, x1-.05, z0+.05, z1-.05, P2, .012, yy-.042, .004)
    # door from -3.62 to -2.72, window from -2.22 to 1.42
    seg(-9, -3.72, 0, 3.12); seg(-2.62, -2.22, 0, 3.12); seg(-2.22, 1.42, 0, .66); seg(1.42, 9, 0, 3.12); seg(-3.72, -2.62, 2.5, 3.12); seg(-2.22, 1.42, 2.42, 3.12)
    seg(-9, 9, 0, .16, P2, .3, y-.06)
    for a, b in ((-6.6, -5.35), (-5.2, -3.95), (2.0, 3.2), (3.35, 4.55), (4.7, 5.9)): panel(a, b, .3, .95); panel(a, b, 1.05, 2.4)
    for i in range(3): panel(-2.12+i*1.2, -2.12+i*1.2+1.1, .2, .58)
    for x in (-3.82, -2.42, 1.62): seg(x-.1, x+.1, 0, 2.5, T, .1, y-.1); seg(x-.13, x+.13, 2.42, 2.54, T, .15, y-.14); seg(x-.13, x+.13, 0, .22, T, .15, y-.14)
    # sign board and cornice
    seg(-4.0, 1.8, 2.56, 3.02, mat('signbd', TEAL2, .92), .07, y-.09); seg(-4.06, 1.86, 3.02, 3.1, T, .2, y-.2); seg(-9, 9, 3.1, 3.18, T, .28, y-.24); seg(-4.04, 1.84, 2.5, 2.565, T, .12, y-.13); seg(-9, 9, 3.18, 8, brick, .2, y+.02)
    gold = mat('goldleaf', '#e9c27c', .35, metal=.35, emit=.34); SX = -1.1 if not tall else -.24
    letters('About Areeba', (SX, y-.1, 2.775), .43, gold, None, depth=.008)
    for s in (-1, 1): tube([(SX+s*1.5, y-.1, 2.78), (SX+s*1.75, y-.1, 2.83), (SX+s*1.9, y-.1, 2.75), (SX+s*(2.3 if not tall else 2.0), y-.1, 2.79)], [.004, .011, .009, .002], gold); ball(.022, (SX+s*(2.36 if not tall else 2.06), y-.1, 2.79), gold)
    for x in (-2.9, -1.1, .7): tube([(x, y-.2, 3.12), (x, y-.42, 3.2), (x, y-.5, 3.1)], .012, P2); lathe([(.035, 0), (.085, -.07), (.08, -.07), (.03, -.004)], (x, y-.5, 3.1), PAINT('#c9a56a', .35), 24); l = area((x, y-.52, 3.02), (x, y-.05, 2.7), 7, .16, '#ffd9a0')
    # upstairs windows
    for x, lit in ((-3.2, 0), (-1.2, 1), (.8, 0), (3.6, 1)):
        seg(x-.5, x+.5, 3.62, 5, T, .06, y-.05); box((.8, .02, 1.3), (x, y-.05, 4.4), mat('up%d' % lit, '#ffcf8f' if lit else '#2c444c', .3, emit=.9 if lit else 0), 0); seg(x-.02, x+.02, 3.7, 5, T, .03, y-.075, .003); seg(x-.6, x+.6, 3.55, 3.64, T, .16, y-.13)
    # window frame
    for x in np.linspace(-2.22, 1.42, 5): seg(x-.028, x+.028, .66, 2.42, T, .08, y-.02, .008)
    for z in (.68, 1.98, 2.4): seg(-2.22, 1.42, z-.026, z+.026, T, .08, y-.02, .008)
    seg(-2.34, 1.54, .6, .68, T, .26, y-.18)
    # the room behind the glass
    wall = mat('inside', '#d8a566', .9, emit=.35); seg(-2.6, 1.8, 0, 3, wall, .05, 10.3); seg(-4.4, 2.2, 0, .1, OAK(0), 2.2, y+.2); seg(-4.4, 2.2, 2.9, 2.95, mat('ceil', '#e2bd86', .9), 2.2, y+.2); seg(1.75, 1.8, 0, 3, wall, 2.2, y+.2); seg(-4.4, -4.35, 0, 3, wall, 2.2, y+.2); seg(-4.4, -2.6, 0, 3, wall, .05, 10.3)
    r = random.Random(11); W_ = WAL(0)
    for i in range(6): seg(-2.6, 1.8, .55+i*.39, .58+i*.39, W_, .26, 9.98, .004)
    for x in np.linspace(-2.6, 1.8, 6): seg(x-.02, x+.02, .1, 2.6, WAL(2), .27, 9.97, .004)
    for i in range(6):
        for j in range(5): shelfbooks(-2.55+j*.88, -2.6+(j+1)*.88-.03, .58+i*.39, 10.22, r, .365 if i < 5 else .28)
    for i in range(5): seg(-4.3, -2.7, .5+i*.42, .53+i*.42, W_, .26, 9.98, .004); shelfbooks(-4.25, -2.72, .53+i*.42, 10.22, r, .385)
    seg(-2.2, 1.4, .66, .7, OAK(0), .62, y+.12)  # display shelf in the window
    for x, z, q in ((-1.55, 2.2, .1), (-.4, 2.32, .12), (.75, 2.2, .1)): tube([(x, 9.0, 2.9), (x, 9.0, z+.1)], .006, P2); ball(q, (x, 9.0, z), mat('globe', '#ffdba0', .4, emit=7), sub=4)
    area((-.4, 9.1, 2.85), (-.4, 9.2, 0), 95, 2.4, '#ffd299'); area((-3.2, 9.1, 2.8), (-3.2, 9.2, 0), 34, 1.0, '#ffd299'); area((-.4, 8.5, 2.3), (-.5, 6.0, 0), 60, 1.8, '#ffc687')
    # her four projects, standing in the window
    bz = .7 if not tall else 1.5
    if tall: seg(-.94, .28, 1.46, 1.5, OAK(0), .3, y+.14)
    shown = ((.30, '#2f6a70', .50), (.63, '#8f4a3c', .54), (.96, '#5f7548', .48), (1.24, '#46607a', .52)); f = 1 if not tall else .85
    if tall: shown = [(x, q, h*f) for x, (_, q, h) in zip((-.78, -.505, -.165, .11), shown)]
    for x, q, h in shown:
        box((.3*f, .05, h), (x, 8.44, bz+h/2), PAINT(q, .5), .008, (-.1, 0, 0)); g = mat('goldflat', '#e6c078', .4, metal=.5, emit=.12); ball(.045*f, (x, 8.413, bz+h/2), g, (1, .06, 1), 3)
        for z in (h*.2, h*.8): box((.22*f, .004, .008), (x, 8.41+.1*(z-h/2), bz+z), g, 0, (-.1, 0, 0))
    for k, (x, w) in enumerate(((-1.9, .2), (-1.55, .24), (-1.1, .2), (-.62, .22), (-.2, .2))): o = box((w, .04, w*1.45), (x, 8.5, .7+w*.72), PAINT(BOOKPAL[(k*3+1) % 12], .5), .006, (-.12, 0, 0))
    # door
    D = PAINT('#2f6260', .4); x0, x1 = -3.62, -2.72; xm = (x0+x1)/2
    seg(x0-.1, x0, .3, 2.1, T, .1, y-.03); seg(x1, x1+.1, .3, 2.1, T, .1, y-.03); seg(x0, x1, .3, .95, D, .06, y+.04); seg(x0, x0+.12, .95, 2.05, D, .06, y+.04); seg(x1-.12, x1, .95, 2.05, D, .06, y+.04); seg(x0, x1, 1.98, 2.08, D, .06, y+.04); seg(xm-.015, xm+.015, .95, 2, D, .04, y+.05, .003); seg(x0, x1, 1.45, 1.48, D, .04, y+.05, .003); panel(x0+.1, x1-.1, .38, .88, y+.05); ball(.035, (x1-.07, y-.0, 1.2), BRASS())
    n = 20; arch = [(xm+(.45)*math.cos(a), 2.08+.45*math.sin(a)) for a in np.linspace(0, math.pi, n)]; tube([(a, y-.02, b) for a, b in arch], .035, T); [tube([(xm, y, 2.08), (xm+.44*math.cos(a), y, 2.08+.44*math.sin(a))], .012, T, res=2) for a in np.linspace(0, math.pi, 6)[1:-1]]; bpts = [(xm-.55, 2.08)]+[(xm+.46*math.cos(a), 2.08+.46*math.sin(a)) for a in np.linspace(math.pi, 0, n)]+[(xm+.55, 2.08), (xm+.55, 2.62), (xm-.55, 2.62)]; prism([(a, b) for a, b in bpts], .1, P, bpy.context.scene.collection, y-.01)
    stone = mat('step', '#a89a8a', .9, col2='#8f8377', noise=6, bump=.25); box((1.5, .8, .15), (xm, y-.35, .075), stone, .025); box((1.25, .45, .15), (xm, y-.18, .225), stone, .025)
    # wall lantern
    at(lambda c: (box((.05, .12, .2), (0, .02, 0), P2, .01, col=c), tube([(0, 0, .05), (0, -.16, .12), (0, -.2, .02)], .01, P2, c), lathe([(.05, -.22), (.075, -.02), (.02, .03)], (0, -.2, 0), mat('lglass2', '#ffdf9f', .3, emit=9), 6, col=c)), (-2.42, y-.13, 1.95))
def sa(tall=False):
    reset(); HAZE.update(c='#7b8792', near=20, far=200, max=.6); sky('#46658a', '#8298ad', '#e2b592', 1.35, .22); sun('#b9cdf0', .55, 38, -40, 12)
    r = random.Random(4); pv = mat('paveb', '#6d6862', .95); mesh('lane', [(-9, -2, .0), (9, -2, .0), (9, 9, .0), (-9, 9, .0)], [(0, 1, 2, 3)], pv)
    for j in range(11):
        x = -8+(j % 2)*.4
        while x < 8: w = r.uniform(.62, .98); box((w-.02, .68, .04), (x+w/2, 1.5+j*.7, .012+r.uniform(-.004, .004)), mat('flag%d' % r.randrange(4), ['#8d857b', '#9b9185', '#7f7a74', '#a3988a'][r.randrange(4)], .85, col2=['#7d766e', '#8a8177', '#716d69', '#92887c'][r.randrange(4)], bump=.22, noise=7, coat=.08), .018, seg=2); x += w
    before = set(bpy.context.scene.objects); facade(tall)
    if tall:  # slide the shop along so its window stands behind her on an upright screen
        for o in set(bpy.context.scene.objects)-before: o.location.x += 2.6
        for x in (-3.2, -1.2, .8, 2.8, 4.8): box((.8, .02, 1.3), (x+2.6, 8.15, 6.6), mat('up0', '#2c444c', .3), 0)
    lm = leafmat('leaf-gold', '#9a6c3c', '#cf9f55', '#ecd09a', trans=.45, far=False)
    # golden tree on the right, its branches over the shop
    from oak import limb, oakbark
    V, F = [], []; TX, TY = (1.98, 6.9) if not tall else (3.5, 7.2); limb([(0, 0, -.1), (.04, 0, .5), (-.05, .02, 1.3), (.03, 0, 2.1), (.0, .05, 2.8)], [.3, .19, .165, .155, .12], V, F, 18); L = [([(-.03, 0, 1.9), (-.5, -.25, 2.55), (-1.5, -.5, 2.95), (-2.9, -.6, 3.2), (-4.4, -.7, 3.25)], [.12, .09, .065, .045, .02]), ([(.02, 0, 2.0), (.6, -.3, 2.6), (1.5, -.5, 2.95), (2.6, -.6, 3.2)], [.12, .085, .06, .03]), ([(0, 0, 2.5), (-.4, -.6, 3.1), (-.8, -1.4, 3.4)], [.1, .06, .03]), ([(-1.5, -.5, 2.95), (-2.1, -1.0, 2.95), (-2.9, -1.4, 2.95)], [.05, .03, .012]), ([(0, 0, 2.6), (.3, .1, 3.6), (.2, 0, 4.6)], [.1, .08, .04])]
    for k in range(5): a = k*1.257+.3; limb([(math.cos(a)*.1, math.sin(a)*.1, .4), (math.cos(a)*.28, math.sin(a)*.28, .07), (math.cos(a)*.5, math.sin(a)*.5, -.04)], [.1, .08, .02], V, F, 10)
    if tall: L = [([(x, y, z+(0 if i == 0 else .75)) for i, (x, y, z) in enumerate(p)], q) for p, q in L if p[0][0] > -1 or p[0][2] < 2.5]
    for p, q in L: limb(p, q, V, F, 12)
    o = mesh('oaktrunk', V, F, oakbark(True)); rm = o.modifiers.new('r', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = .018; rm.use_smooth_shade = True; sm = o.modifiers.new('s', 'SMOOTH'); sm.iterations = 4; o.location = (TX, TY, 0)
    puff = [leaves(f'autumn-shop{i}', 60, .34, .058, lm, 'leaf', False, .2) for i in range(4)]; rr = random.Random(9)
    for p, _ in L:
        for a, b in zip(p[1:], p[2:]):
            for t in np.linspace(0, 1, 5):
                q = Vector(a).lerp(Vector(b), t)
                for j in range(3): o = bpy.data.objects.new('p', puff[j % 4].data); o.location = Vector((TX, TY, 0))+q+Vector((rr.gauss(0, .22), rr.gauss(0, .2), rr.gauss(.08, .16))); o.rotation_euler = [rr.random()*6 for _ in range(3)]; o.scale = (rr.uniform(.6, 1.05),)*3; link(o)
    air('gold', 40, ((-3.4, 3), (4.2, 7.4), (.2, 2.9)), .05); fallen('gold', 400, .042, 'flat', pile=.03)
    # things to open
    PX = [(1.27, 6.2), (-1.5, 6.75), -.42, 6.45] if not tall else [(2.30, 6.7), (.86, 4.05), .80, 6.45]; BX = PX[2]+.55
    at(pillarbox, (*PX[0], .03), .12 if not tall else -.1, 1 if not tall else .92); at(chalk, (*PX[1], .03), .12, 1 if not tall else .86)
    def table(c): lathe([(.24, 0), (.22, .03), (.05, .06), (.035, .3), (.05, .55), (.09, .6)], (0, 0, 0), WAL(2), 28, col=c); cyl(.43, .04, (0, 0, .6), OAK(0), .015, n=48, col=c)
    at(table, (PX[2], 6.45, .03)); g = group('bigbook', lambda c: openbook(c, .46, .31, .05)); o = put(g, (PX[2], 6.42, .93), 0, 1, rx=1.02); box((.5, .03, .34), (PX[2], 6.62, .8), WAL(0), .01, (-.45, 0, 0))
    at(lambda c: lathe([(.05, 0), (.055, .015), (.012, .03), (.012, .1), (.03, .11), (.03, .13)], (0, 0, 0), BRASS(), 24, col=c), (BX-.14, 6.3, .67)); cyl(.02, .1, (BX-.14, 6.3, .8), CREAM(), .004); ball(.017, (BX-.14, 6.3, .925), mat('flame', '#ffd486', .5, emit=26), (1, 1, 1.9))
    for i, (x, y, s) in enumerate([(-4.05, 7.75, 1.5), (-2.45, 7.7, 1.25), (1.42, 7.75, 1.2)] if not tall else [(.42, 7.7, 1.2), (3.0, 7.7, 1.2)]):
        at(lambda c: pot(c, i+1), (x, y, .03), i, s)
        for k in range(9): put(daisy(k % 4, r=.036, h=.17), (x+rr.gauss(0, .09), y+rr.gauss(0, .07)-.03, .03+.31*s), rr.random()*6, rr.uniform(1.2, 1.7))
    area((-1.2, 3.0, 4.2), (-.6, 7.5, .6), 150, 3.5, '#a9bdd8'); her(skirt=False); rig(8); (view(*TALL['sa']) if tall else None)
