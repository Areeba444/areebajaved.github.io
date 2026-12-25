import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from props import *
GZ = lambda x, y, k: float(height(np.array(x*1.), np.array(y*1.), k))
clear = lambda x, y: (x-HER[0])**2+(y-HER[1])**2 > .16
def light(sk, sn, hz, st_=1.0, mp=.16):
    HAZE.update(c=hz[0], near=hz[1], far=hz[2], max=hz[3]); sky(*sk, st_, mp); sun(*sn)
def trees(lst, kind):
    for i, (x, y, k, s) in enumerate(lst): put(tree(k, 1+i % 3), (x, y, GZ(x, y, kind)-.1), i*1.7, s)
def far_trees(kinds, kind='lake', n=70, seed=4, y=(80, 118), s=(1.3, 2.4), w=78):
    r = random.Random(seed)
    for i in range(n): x, q = r.uniform(-w, w), r.uniform(*y); put(tree(kinds[i % len(kinds)], 1+i % 3), (x, q, GZ(x, q, kind)-.3), r.random()*6, r.uniform(*s))
def grass(kind='lake', n=5200, keep=lambda x, y: True, far=17, pal=('#5d7f4b', '#86a463', '#b4c486'), seed=2): scatter([grassclump(i, pal) for i in range(4)], n, (-3.6, 3.6), (1.7, far), keep=lambda x, y: clear(x, y) and keep(x, y), kind=kind, seed=seed)
def flowers(kind='lake', n=420, keep=lambda x, y: True, petal='#fbf6ee', seed=5, thr=.5): scatter([daisy(i, petal) for i in range(4)], n, (-3.4, 3.4), (1.9, 13), keep=lambda x, y: clear(x, y) and keep(x, y) and vn(np.array(x*.8+seed), np.array(y*.8)) > thr, kind=kind, seed=seed, s=(.8, 1.4))
def boxout(*bs): return lambda x, y: not any(a < x < b and c < y < d for a, b, c, d in bs)
def path(cx, w, kind, a='#c9b79a', b='#d9cab0', y=(1.2, 60)):
    ys = np.geomspace(*y, 90); v, f = [], []
    for q in ys:
        for t in np.linspace(-1, 1, 9): x = cx(q)+t*w*(1+.12*math.sin(q*1.7+t)); v.append((x, q, GZ(x, q, kind)+.012-.02*abs(t)**6))
    for i in range(len(ys)-1):
        for j in range(8): k = i*9+j; f.append((k, k+1, k+10, k+9))
    mesh('path', v, f, mat('path', a, .95, col2=b, noise=3, far=True, bump=.3)); return lambda x, y: abs(x-cx(y)) > w*.97
def air(kind, n, box_, size, seed=3):
    """Loose leaves or petals caught in the air."""
    r = random.Random(seed); m = MATS[[k for k in MATS if k[0] == 'leaf-'+kind][0]]; q = [leaves(f'{kind}-air{i}', 1, .001, size, m, 'leaf' if kind != 'blossom' else 'flower', False) for i in range(3)]
    for k in range(n): o = bpy.data.objects.new('p', q[k % 3].data); o.location = [r.uniform(*b) for b in box_]; o.rotation_euler = [r.random()*6 for _ in range(3)]; o.scale = (r.uniform(.7, 1.3),)*3; link(o)
def fallen(kind, n, size, gk, keep=lambda x, y: True, seed=6, pile=.03):
    r = random.Random(seed); m = MATS[[k for k in MATS if k[0] == 'leaf-'+kind][0]]; q = [leaves(f'{kind}-fall{i}', 9, .16, size, m, 'leaf' if kind != 'blossom' else 'flower', False) for i in range(4)]
    for k in range(n):
        y = 1.8+13*r.random()**1.5; x = r.uniform(-3.4, 3.4)*(.35+y*.12)
        if not clear(x, y) or not keep(x, y): continue
        o = bpy.data.objects.new('p', q[k % 4].data); o.location = (x, y, GZ(x, y, gk)+pile+.02); o.rotation_euler = (0, 0, r.random()*6); o.scale = (1.4, 1.4, .18); link(o)

def turn(deg):
    """Turns everything built so far a little round the camera, so an upright picture looks down the middle of the place."""
    M = Matrix.Rotation(math.radians(-deg), 4, 'Z'); bpy.context.view_layer.update()
    for o in [o for o in bpy.context.scene.objects if o.parent is None]: o.matrix_world = M @ o.matrix_world
def lakeside(D=0):
    r = random.Random(17)  # tall daisies on the bank
    for i in range(34): x = r.choice((1.45, 1.8, 2.85))+D+r.gauss(0, .24); put(daisy(i % 4, r=.05, h=.34), (x, r.uniform(5.5, 6.8), -.02), r.random()*6, r.uniform(.75, 1.35))
    at(lambda c: dock(c, 6.2, 1.0), (.05+D, 6.25, .03), -.12); at(rowboat, (2.35+D, 13.4, -.62), .5, 1.35); at(lamp_post_small, (.66+D, 6.5, 0), 0)
def lamp_post_small(c): lamppost(c, 1.35, 2.2)
def s1():  # opening: the lake in the morning
    light(('#559fd0', '#a9d5e8', '#fde2c6'), ('#ffd6a2', 4.6, 27, -60), ('#d5e2e4', 60, 900, .7)); valley('lake', ('#83a05c', '#b0bf7a')); lake()
    mountains((('#6f938c', 185, 42, 1), ('#86a5a9', 260, 74, 2), ('#a5bfc9', 350, 108, 3))); cloud((-95, 330, 122), 2.6, 3); cloud((52, 380, 128), 3.0, 5); cloud((210, 380, 110), 2.2, 8); cloud((-20, 420, 150), 1.7, 11)
    put(tree('blossom', 2, 4.6, 1.15), (4.9, 9.4, -.1), .4, 1.2); trees([(-15, 24, 'green', 1.0), (-22, 27, 'autumn', 1.2), (-10.5, 21, 'olive', .8), (17, 25, 'green', 1.2)], 'lake'); far_trees(['green', 'olive', 'autumn', 'blossom', 'green'])
    lakeside(); keep = boxout((-.62, .68, 6.0, 13))
    grass(keep=keep); flowers(keep=keep)
def s2(tall=False):  # GigBid: the sorting desk
    light(('#5fa6d2', '#b4dae6', '#fbe8d0'), ('#ffdcb0', 4.4, 36, -50), ('#dbe7e2', 30, 320, .7)); valley('meadow', ('#86a25f', '#b2c17e'))
    mountains((('#86a59a', 185, 40, 4), ('#a3bdbd', 270, 66, 5))); cloud((-60, 300, 95), 2.2, 4); cloud((95, 330, 118), 2.6, 9)
    trees([(-6.5, 13, 'olive', 1.0), (-11, 19, 'green', 1.2), (6.2, 11.5, 'green', 1.1), (10, 18, 'olive', 1.2), (-2.6, 24, 'blossom', 1.1), (3.2, 27, 'green', 1.2), (-17, 28, 'autumn', 1.3), (17, 28, 'autumn', 1.2)], 'meadow'); far_trees(['green', 'olive', 'green', 'autumn'], 'meadow', 50, 7, (36, 75), (1.0, 1.8), 52)
    at(cabinet, (.98, 6.35, 0) if not tall else (1.06, 6.5, 0), -.12); O = (.22, 4.75, 0) if not tall else (.77, 4.15, 0)
    at(desk, O, .14, 1.0); g = Matrix.Rotation(.14, 3, 'Z'); D = lambda x, y, z=.7: tuple(Vector(O)+g @ Vector((x, y, z)))
    at(stamp, D(.02, -.12), 0, 1.15); at(pad, D(-.2, -.13), .3); at(lamp, D(-.42, .1), .2, 1.1); at(pencils, D(.44, .14), 0, 1.1)
    for k in range(6): put(envelope(*ENV[k % 5]), D(.3+.004*(k % 2), -.06, .706+k*.0075), .16+.09*((k % 3)-1), 1, math.pi/2)
    P = [Vector(p) for p in [(-3.4, 12, 4.4), (-.4, 10.5, 4.0), (2.0, 9.0, 3.4), (1.9, 7.4, 2.6), (.95, 6.4, 2.12)]] if not tall else [Vector(p) for p in [(3.4, 12, 6.6), (1.1, 10.5, 5.4), (2.3, 9.2, 4.0), (1.9, 7.8, 3.0), (1.05, 6.5, 2.12)]]; r = random.Random(9)
    for k in range(15):
        t = k/14*(len(P)-1); i = min(int(t), len(P)-2); u = t-i; q = [P[max(0, i-1)], P[i], P[i+1], P[min(len(P)-1, i+2)]]; p = .5*((2*q[1])+(q[2]-q[0])*u+(2*q[0]-5*q[1]+4*q[2]-q[3])*u*u+(3*q[1]-q[0]-3*q[2]+q[3])*u**3)
        put(envelope(*ENV[k % 5]), p, r.uniform(-.5, .5), 1.25, r.uniform(-.5, .5), r.uniform(-.7, .7))
    keep = boxout((-.35, .8, 4.4, 5.1), (.1, 1.85, 6, 6.8)) if not tall else boxout((.15, 1.3, 3.8, 4.5), (.2, 1.95, 6.1, 6.9)); grass('meadow', keep=keep); flowers('meadow', keep=keep, seed=11)
def s3(tall=False):  # TrajectoryCoach: a quiet desk under a tree, and an owl that waits
    light(('#5fa9c6', '#a6d2da', '#fde3ba'), ('#ffcb85', 5.6, 33, -66), ('#f0e6c6', 16, 200, .8)); valley('meadow', ('#809a58', '#b3bd77')); mountains((('#93aea0', 185, 44, 7), ('#aec4be', 270, 70, 2)))
    put(tree('olive', 3, 5.0, 1.45), (3.1, 7.4, -.1), 2.2, 1.35); trees([(-7, 14, 'green', 1.2), (-12, 21, 'olive', 1.3), (-3.2, 21, 'olive', 1.2), (2.5, 25, 'green', 1.2), (9.5, 17, 'green', 1.3), (-19, 27, 'green', 1.3)], 'meadow'); far_trees(['olive', 'green', 'olive', 'blossom'], 'meadow', 60, 9, (34, 78), (1.0, 1.9), 52)
    a = -.1; k_ = 1 if not tall else .9; O = Vector((.56, 4.95, 0)) if not tall else Vector((.83, 4.8, 0)); g = Matrix.Rotation(a, 3, 'Z'); D = lambda x, y, z=.7: tuple(O+g @ Vector((x*k_, y, z)))
    at(lambda c: desk(c, 1.5*k_, .66), O, a); at(computer, D(-.12, .06), a+.06, 1.12); at(lambda c: books(c, 4, 2), D(.53, .06), a, 1.0); at(owl, D(.53, .05, .862), a+.4, 1.5); at(hourglass, D(-.55, .04), 0, 1.05); at(mug, D(.3, -.2), 1.0, 1.05)
    at(lambda c: books(c, 5, 5, .3), (-.42, 4.7, 0) if not tall else (.44, 3.45, .0), .3, 1.1); at(lambda c: lamppost(c, 2.3, 1.2), (-.62, 7.6, 0) if not tall else (.36, 7.6, 0))
    for k in range(9): y = 7.2+k*1.25; x = -.1+.8*math.sin(k*.85)+1.0*tall; at(lambda c: cyl(.26, .05, (0, 0, 0), mat('stone', '#c9c5b6', .9, col2='#dad6c8', noise=6, bump=.3), .02, n=11, col=c), (x, y, GZ(x, y, 'meadow')-.0), k, 1, 'stone')
    keep = boxout((-.24, 1.4, 4.6, 5.35), (-.65, -.2, 4.45, 4.95)) if not tall else boxout((.1, 1.6, 4.45, 5.2), (.2, .7, 3.2, 3.75)); grass('meadow', keep=keep, pal=('#6b8648', '#97aa62', '#c6cb87')); flowers('meadow', 300, keep, seed=17)
def s4(tall=False):  # Travel: suitcases, a signpost and a balloon over the lake
    light(('#4f9ed6', '#a5d5ea', '#fdeedb'), ('#ffe0b5', 4.8, 40, -48), ('#d6e6ea', 60, 800, .65)); valley('lake', ('#8aa560', '#b8c581')); lake('#86b7c4'); mountains((('#7a9f94', 185, 34, 5), ('#8fb0b4', 260, 62, 6), ('#aec8d1', 350, 96, 4)))
    cloud((-70, 330, 100), 2.8, 6); cloud((150, 360, 92), 2.6, 2); cloud((30, 420, 142), 2.0, 12); trees([(-14, 23, 'olive', 1.0), (15, 24, 'blossom', 1.1), (-21, 26, 'green', 1.2), (8.6, 14, 'green', 1.05)], 'lake'); far_trees(['green', 'green', 'olive', 'autumn'], n=60)
    B = [(.9, 30, 6.7), (-7.6, 62, 13.2), (19, 74, 15.5)] if not tall else [(3.1, 30, 8.0), (9.6, 62, 24), (19, 74, 21)]
    at(balloon, B[0], .4, 2.2); at(lambda c: balloon(c, ('#dfe9e6', '#d9a98f', '#dfe9e6', '#8fb3a5')), B[1], .9, 2.3); at(lambda c: balloon(c, ('#f3e6d3', '#8fa7bd', '#f3e6d3', '#e3c08d')), B[2], 0, 2.3)
    at(lambda c: signpost(c, [('Paris', 1, -.12), ('London', -1, .15), ('Islamabad', 1, .08), ('Rome', -1, -.12)]), (1.25, 6.2, 0) if not tall else (1.50, 6.5, 0), 0, 1.05)
    X, Y = (.35, 5.3) if not tall else (.60, 5.3); at(lambda c: suitcase(c, .74, .44, .24, '#5d8a84', '#8f6b50'), (X, Y, 0), .16); at(lambda c: suitcase(c, .62, .34, .22, '#d9a99c', '#7d5a48'), (X-.02, Y+.02, .45), -.1); at(lambda c: suitcase(c, .46, .25, .2, '#e6cc9c', '#7d5a48'), (X+.03, Y+.03, .8), .2)
    at(lambda c: suitcase(c, .5, .62, .22, '#8fa7bd', '#4e5f6b'), (-.35, 5.5, 0) if not tall else (.95, 4.15, 0), -.22)
    for p, a, z in (((2.30, 8, 1.13), -1.1, 2.4), ((-.75, 9.5, 3.2), -.8, 2.0), ((-2.6, 9, 3.0), -.9, 2.0)) if not tall else (((2.5, 8, 2.62), -1.1, 2.4), ((.9, 9.5, 4.6), -.8, 2.0), ((4.0, 9, 4.4), -.9, 2.0)): at(plane, p, a, z)
    keep = boxout((-.65, .8, 5.1, 5.75)) if not tall else boxout((.15, 1.05, 5.05, 5.6), (.6, 1.3, 3.95, 4.4)); grass(keep=keep); flowers(keep=keep, seed=23)
def s5(tall=False):  # Digital Mohalla: the lane
    light(('#5f93b0', '#b9ccc9', '#ffc894'), ('#ffb978', 3.4, 17, -38), ('#ecd2b8', 18, 200, .75), .8, .3); valley('flat', ('#8b9e66', '#b1b880')); mountains((('#9db3aa', 185, 46, 3), ('#b7c8c6', 270, 72, 6)))
    pv = mat('paving', '#cdbfa8', .92, col2='#dccfb9', noise=2.5, bump=.2); mesh('lane', [(-9, -2, .004), (9, -2, .004), (9, 60, .004), (-9, 60, .004)], [(0, 1, 2, 3)], pv); r = random.Random(3)
    for j in range(26):
        for i in range(17):
            if r.random() < .93: box((.47, .47, .03), (-4+i*.5+(j % 2)*.25, 1.6+j*.5, .012), mat('tile%d' % (r.randrange(3)), ['#cbbda6', '#d8cab4', '#c2b49f'][r.randrange(3)], .9, bump=.15, noise=7), .015, seg=2)
    H = [(-4.6, 9.5, 1.15, ('#dcb7a4', '#f4ecdf', '#5d8a84')), (-4.7, 13.7, 1.2, ('#d9d3bb', '#f7f1e6', '#7f9fae')), (-4.4, 18.2, 1.25, ('#a9bfb2', '#f4ecdf', '#8a5f4c')), (4.5, 8.7, -1.15, ('#a9c0c6', '#f7f1e6', '#8c6b66')), (4.4, 13.0, -1.2, ('#e6cfa6', '#f7f1e6', '#5d8a84')), (4.2, 17.6, -1.25, ('#d6aaa0', '#f7f1e6', '#567a80'))]
    for k, (x, y, a, c) in enumerate(H): at(lambda q: house(q, 3.7, 4.4, 3.4, *c, seed=k+1), (x+(1.2 if x < 0 else -1.2), y, 0), a*(1.0), 1, f'h{k}')
    at(lambda q: house(q, 4.4, 4.7, 3.4, '#e9dcc4', '#fbf6ee', '#5d8a84', 9), (.6, 25, 0), 0, 1, 'hend'); trees([(-7.4, 24, 'green', 1.3), (7, 24, 'olive', 1.3), (-2.9, 29, 'blossom', 1.3), (4.4, 30, 'green', 1.4)], 'flat')
    for k, (y, z) in enumerate([(8.2, 3.7), (11.2, 4.0), (15, 4.2), (19, 4.3)]): bulbs((-3.2, y, z), (3.1, y+.6, z), 14, .55, .042+.006*k, 3.4)
    qx = 0 if not tall else -.30; at(charpai, (.86+qx, 6.0, .02), -.06); at(tea, (1.22+qx, 5.95, .41), .3, 1.25); at(tin, (.55+qx, 5.92, .41), .2, 1.35); S_ = (-.08, 5.15) if not tall else (.02, 4.1); at(lambda c: cyl(.19, .42, (0, 0, 0), WAL(2), .02, col=c), (*S_, .02)); at(drill, (S_[0], S_[1]-.02, .44), .35, 1.55); at(ladder, (-1.3, 8.0, .02) if not tall else (-.72, 8.4, .02), .5, 1.0); at(cart, (.42, 9.6, .02), -.16, 1.05)
    at(bat, (1.76, 5.98, .02), 0); ball(.036, (1.2, 5.3, .06), PAINT('#b9574c', .4)); at(lambda c: kite(c), (.42, 15, 4.75), .2, 1.15); at(lambda c: kite(c, '#5d8a84', '#f4ecdf'), (-.75, 19, 4.95), -.3, 1.3); at(lambda c: pot(c, 1), (2.05, 7.7, .02), 0, 1.3); at(lambda c: pot(c, 2, '#8fa7a0', 'blossom'), (2.75, 6.2, .02), 0, 1.25); at(lambda c: pot(c, 3, '#b9785c', 'blossom'), (-.55, 6.6, .02), 0, 1.2); at(lambda c: pot(c, 4, '#c99a7c'), (1.75, 8.4, .02), 0, 1.5)
    if tall: turn(8.5)
def clapper(c):
    k, w = PAINT('#35525a', .5), CREAM(); box((.34, .025, .22), (0, 0, .11), k, .008, col=c); box((.36, .03, .045), (.0, 0, .25), w, .004, col=c); o = box((.36, .03, .045), (.01, 0, .33), w, .004, (0, -.3, 0), col=c)
    for i in range(4):
        prism([(-.15+i*.09, .229), (-.105+i*.09, .229), (-.085+i*.09, .271), (-.13+i*.09, .271)], .004, k, c, -.019); q = prism([(-.15+i*.09, -.021), (-.105+i*.09, -.021), (-.125+i*.09, .021), (-.17+i*.09, .021)], .004, k, c, -.019); q.location = (.01, 0, .33); q.rotation_euler = (0, -.3, 0)
    for z, L in ((.17, .27), (.12, .27), (.07, .15)): box((L, .004, .006), (-(.27-L)/2, -.0135, z), w, 0, col=c)
    tube([(-.05, .02, 0), (-.05, .09, 0)], .008, k, c, 2); tube([(.1, .02, 0), (.1, .09, 0)], .008, k, c, 2)
def cart(c):
    w = OAK(0); box((1.5, .8, .05), (0, 0, .72), w, .012, col=c); k = mat('tyre', '#4a4a48', .7); m = PAINT('#5d8a84', .4); r = random.Random(5)
    for y in (-.4, .4): box((1.5, .03, .11), (0, y, .77), PAINT('#5d8a84', .45), .01, col=c)
    for x in (-.75, .75): box((.03, .8, .11), (x, 0, .77), PAINT('#5d8a84', .45), .01, col=c)
    for x in (-.5, .5):
        for y in (-.36, .36):
            bpy.ops.mesh.primitive_torus_add(major_radius=.27, minor_radius=.022, location=(x, y, .29), rotation=(math.pi/2, 0, 0), major_segments=40, minor_segments=10); o = bpy.context.object; smooth(o); o.data.materials.append(k); [q.objects.unlink(o) for q in o.users_collection]; c.objects.link(o)
            cyl(.03, .05, (x, y+.025, .29), BRASS(), .005, (math.pi/2, 0, 0), 16, c); [tube([(x, y, .29), (x+.265*math.cos(a), y, .29+.265*math.sin(a))], .004, BRASS(), c, 2) for a in np.linspace(0, math.tau, 13)[:-1]]
        cyl(.016, .74, (x, .37, .29), WAL(1), .003, (math.pi/2, 0, 0), 12, c); box((.05, .05, .42), (x, 0, .5), WAL(2), .006, col=c)
    for (x, q, n, R_) in ((-.5, '#e0a25e', 22, .05), (-.12, '#a9b56a', 22, .046), (.24, '#c9736a', 24, .042), (.56, '#e6c67a', 20, .05)):
        for j in range(n): lay = 0 if j < n*.6 else 1 if j < n*.9 else 2; rr = (.15, .09, .02)[lay]; a = j*2.4; ball(R_, (x+math.cos(a)*rr*r.uniform(.3, 1), math.sin(a)*rr*1.9*r.uniform(.3, 1)-.05, .8+lay*.062), PAINT(q, .45), (1, 1, 1), 3, c)
    for x in (-.7, .7):
        for y in (-.36, .36): cyl(.016, 1.15, (x, y, .74), WAL(2), .003, n=12, col=c)
    pal = ['#f4ecdf', '#d9a79f']; n = 10
    for i in range(n):
        x0, x1 = -.85+i*.17, -.85+(i+1)*.17; o = mesh('awn', [(x0, -.55, 1.8), (x1, -.55, 1.8), (x1, 0, 2.05), (x0, 0, 2.05), (x1, .55, 1.86), (x0, .55, 1.86), (x0, -.56, 1.69), (x1, -.56, 1.69), ((x0+x1)/2, -.56, 1.65)], [(0, 1, 2, 3), (3, 2, 4, 5), (6, 8, 7, 1, 0)], mat('awn'+pal[i % 2], pal[i % 2], .8), c, sm=False); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .012
def tin(c):
    p = PAINT('#c9786c', .3); lathe([(.07, 0), (.075, .006), (.075, .105), (.07, .11), (.066, .108), (.066, .02), (0, .02)], (0, 0, 0), p, 40, col=c); cyl(.0765, .012, (0, 0, .05), CREAM(), .003, col=c); r = random.Random(2)
    for k in range(16): cyl(.017, .004, (r.uniform(-.04, .04), r.uniform(-.04, .04), .092+k*.0022), BRASS(), .001, (r.uniform(-.4, .4), r.uniform(-.4, .4), 0), 20, c)
    for k in range(3): cyl(.017, .004, (.11+k*.025, -.03+k*.02, k*.001), BRASS(), .001, n=20, col=c)
def bat(c): o = box((.108, .035, .52), (0, .06, .27), wood('willow', '#d9bd8e', '#ead3a8', 2), .014, (.16, 0, .1), col=c); tube([(.0, .015, .52), (0, -.035, .82)], .016, PAINT('#5d8a84', .7), c, 2)
def kite(c, a='#c9786c', b='#f0d9a8'):
    for pts, q in (([(0, -.5), (0, .5), (-.5, 0)], a), ([(0, -.5), (.5, 0), (0, .5)], b)): prism(pts, .008, PAINT(q, .7), c)
    prism([(0, -.5), (.1, -.72), (-.1, -.72)], .008, PAINT(b, .7), c); tube([(0, 0, 0), (.6, -2, -1.5), (1.2, -5, -4)], .004, CREAM(), c)
def hen(c):
    f = mat('hen', '#f4ece0', .85, bump=.2, noise=30); ball(.1, (0, 0, .13), f, (1.15, .85, .95), 4, c); ball(.052, (-.095, 0, .235), f, (1, .95, 1.1), 4, c); tube([(-.07, 0, .15), (-.095, 0, .22)], [.066, .05], f, c); tube([(.08, 0, .16), (.15, 0, .23), (.165, 0, .27)], [.06, .035, .012], f, c); r = mat('comb', '#c9786c', .6)
    for k in range(3): ball(.017, (-.112+k*.02, 0, .295-abs(k-1)*.006), r, (1, .6, 1.2), 2, c)
    lathe([(.013, 0), (0, .035)], (-.142, 0, .232), mat('foot', '#d9a765', .6), 10, (0, -math.pi/2, 0), col=c); ball(.009, (-.122, -.041, .247), mat('pupil', '#1c1512', .1, coat=1), col=c); ball(.055, (.02, -.07, .14), mat('henw', '#e6d8c4', .9, bump=.3, noise=30), (1.2, .4, .8), 3, c)
    for s in (-1, 1): cyl(.006, .05, (0, s*.03, 0), mat('foot', '#d9a765', .6), .001, n=8, col=c)
def genie(c): m = BRASS(); lathe([(.05, 0), (.052, .008), (.02, .03), (.022, .045), (.085, .075), (.1, .105), (.075, .135), (.03, .15), (.012, .165), (.014, .18), (0, .192)], (0, 0, 0), m, 40, col=c); tube([(-.08, 0, .1), (-.16, 0, .11), (-.2, 0, .155)], [.03, .016, .012], m, c); tube([(.085, 0, .125), (.15, 0, .14), (.15, 0, .07), (.08, 0, .08)], .008, m, c)
def gascyl(c): p = PAINT('#a8695a', .35); lathe([(.075, 0), (.08, .01), (.085, .03), (.085, .17), (.07, .205), (.03, .222), (.02, .225)], (0, 0, 0), p, 36, col=c); cyl(.013, .03, (0, 0, .222), BRASS(), .003, col=c); lathe([(.05, .215), (.05, .262), (.045, .262), (.045, .215)], (0, 0, 0), p, 28, col=c)
def clock(c):
    p = PAINT('#5d8a84', .3); cyl(.095, .06, (0, .03, .115), p, .015, (math.pi/2, 0, 0), 40, c); cyl(.08, .005, (0, -.028, .115), CREAM(), .001, (math.pi/2, 0, 0), 40, c); k = mat('hand', '#2f4a4c', .6); box((.008, .004, .055), (0, -.036, .138), k, .001, col=c); box((.045, .004, .007), (.02, -.036, .115), k, .001, col=c)
    for s in (-1, 1): ball(.034, (s*.055, 0, .22), BRASS(), (1, 1, .8), 3, c); cyl(.009, .04, (s*.055, 0, 0), BRASS(), .002, n=12, col=c)
    for i in range(12): a = i*math.pi/6; ball(.0045, (math.sin(a)*.066, -.034, .115+math.cos(a)*.066), k, (1, .4, 1), 1, c)
def tower(c):
    w = CREAM(); lathe([(.05, 0), (.036, .06), (.032, .17), (.05, .19)], (0, 0, 0), w, 28, col=c); lathe([(.05, .19), (.072, .25), (.072, .252)], (0, 0, 0), mat('towerg', '#5d8a94', .15, coat=1), 10, col=c); cyl(.078, .014, (0, 0, .252), PAINT('#a8695a'), .004, col=c); cyl(.002, .05, (0, 0, .265), BRASS(), 0, n=8, col=c)
    for k in range(4): pass
def toyplane(c):
    p, q = PAINT('#d3e2e0', .3), PAINT('#c9786c', .3); z = .115; ball(.042, (0, 0, z), p, (2.7, .9, .95), 4, c); ball(.03, (-.035, 0, z+.026), mat('towerg', '#5d8a94', .15, coat=1), (1.1, .75, .8), 3, c)
    for w, x, y in ((.085, -.01, .34), (.05, .1, .14)): box((w, y, .012), (x, 0, z+(.004 if y > .2 else .014)), q, .005, col=c)
    box((.05, .01, .075), (.105, 0, z+.045), q, .004, (0, .35, 0), col=c); ball(.014, (-.115, 0, z), BRASS(), col=c); box((.006, .12, .014), (-.122, 0, z), WAL(1), .003, (.5, 0, 0), col=c); tube([(0, 0, 0), (0, 0, z-.03)], .005, BRASS(), c, 2); cyl(.05, .012, (0, 0, 0), WAL(0), .003, col=c)
def branches(c):
    m = OAK(2); tube([(0, 0, 0), (0, 0, .24)], .008, m, c, 2); tube([(0, 0, .05), (.07, 0, .1), (.07, 0, .17), (0, 0, .215)], .006, m, c); tube([(0, 0, .09), (-.065, 0, .13), (-.065, 0, .22)], .006, m, c); cyl(.06, .02, (0, 0, -.004), WAL(0), .006, col=c)
    for x, z, q in [(0, .05, '#5d8a84'), (0, .09, '#5d8a84'), (0, .15, '#5d8a84'), (0, .235, '#5d8a84'), (.07, .1, '#d9a79f'), (.07, .165, '#d9a79f'), (-.065, .14, '#e3c58d'), (-.065, .22, '#e3c58d')]: ball(.0185, (x, 0, z), PAINT(q, .3), (1, 1, 1), 3, c)
def abacus(c):
    for s in (-1, 1): box((.02, .035, .24), (s*.13, 0, .12), WAL(2), .006, col=c); box((.28, .035, .02), (0, 0, .01+(s+1)*.11), WAL(0), .006, col=c)
    for j in range(5):
        cyl(.0025, .25, (-.125, 0, .05+j*.036), BRASS(), 0, (0, math.pi/2, 0), 8, c); n = [5, 6, 4, 6, 5][j]
        for k in range(n): x = -.105+k*.021+(.055+.02*math.sin(j*1.6) if k > [1, 3, 2, 4, 2][j] else 0); ball(.0145, (x, 0, .05+j*.036), PAINT(['#5d8a84', '#d9a79f', '#e3c58d', '#8fa7bd', '#b9736c'][j], .3), (.68, 1, 1), 3, c)
def quiz(c): books(c, 2, 3, .24); o = box((.15, .012, .19), (0, .03, .175), CREAM(), .004, (-.18, 0, 0), col=c); t = text('?', (0, .008, .178), .15, mat('ink2', '#2f4a4c', .7), (math.pi/2-.18, 0, 0), .003, FONT); c.objects.link(t); bpy.context.scene.collection.objects.unlink(t)
def satchel(c): p = mat('leather', '#a8785a', .5, bump=.15, noise=60, coat=.1); q = PAINT('#7d5a48', .5); box((.27, .1, .19), (0, 0, .095), p, .03, seg=5, col=c); box((.275, .03, .13), (0, -.045, .135), p, .014, (.06, 0, 0), col=c); [box((.022, .012, .13), (s*.07, -.068, .1), q, .004, col=c) for s in (-1, 1)]; [box((.03, .012, .022), (s*.07, -.074, .06), BRASS(), .003, col=c) for s in (-1, 1)]; tube([(-.05, 0, .185), (-.04, 0, .23), (.04, 0, .23), (.05, 0, .185)], .009, q, c)
SHELF = [('quiz', quiz), ('campus', satchel), ('genie', genie), ('fft', abacus), ('lpg', gascyl), ('hen', hen), ('event', clock), ('air', toyplane), ('git', branches)]
SH = dict(o=(.76, 5.2, 0), a=-.1, W=1.5, z=(.36, .84, 1.32), s=1.56, k=1.12)
def shelf_spots(): g = Matrix.Rotation(SH['a'], 3, 'Z'); return [(n, tuple(Vector(SH['o'])+SH['k']*(g @ Vector((-.5+(i % 3)*.5, -.02, SH['z'][2-i//3]))))) for i, (n, _) in enumerate(SHELF)]
def shelf(c):
    o, W = OAK(2), SH['W']
    for s in (-1, 1): box((.05, .34, 1.86), (s*W/2, 0, .93), o, .012, col=c)
    for z in (.36, .84, 1.32): box((W, .34, .04), (0, 0, z-.02), OAK(0), .01, col=c)
    box((W+.16, .42, .05), (0, 0, 1.87), OAK(0), .015, col=c); box((W, .015, 1.5), (0, .165, 1.1), PAINT('#e9ede2', .8), 0, col=c); prism([(-W/2, 0), (W/2, 0), (W/2-.1, .1), (0, .15), (-W/2+.1, .1)], .04, OAK(0), c, -.2).location.z = 1.895
def s6(tall=False):  # More projects: nine things on a shelf
    light(('#6cabc9', '#c3dde0', '#fde2be'), ('#ffd39a', 4.6, 32, -58), ('#e6e4d4', 24, 280, .75)); valley('meadow', ('#92a05f', '#bdbb7c')); mountains((('#93aba1', 185, 38, 8), ('#b1c4c2', 270, 62, 1))); cloud((-50, 300, 88), 2.0, 14); cloud((110, 330, 100), 2.4, 4)
    trees([(-6.4, 12, 'autumn', 1.1), (5.6, 10.5, 'autumn', 1.15), (-11, 18, 'olive', 1.2), (10, 17, 'green', 1.2), (-2.4, 20, 'autumn', 1.1), (3.4, 23, 'olive', 1.2), (-18, 26, 'autumn', 1.3)], 'meadow'); far_trees(['olive', 'autumn', 'green', 'olive'], 'meadow', 56, 12, (34, 76), (1.0, 1.8), 52)
    SH.update(o=(.76, 5.2, 0), k=1.12) if not tall else SH.update(o=(.885, 4.85, 0), k=.985); at(shelf, SH['o'], SH['a'], SH['k'])
    for (n, p), (_, b) in zip(shelf_spots(), SHELF): at(b, p, SH['a']+{'genie': .25, 'air': .95, 'hen': -.2}.get(n, 0), SH['s']*SH['k'], 'sh-'+n)
    at(lambda c: pot(c, 6, '#b9785c'), (-.42, 5.0, 0) if not tall else (.31, 3.75, 0), 0, 1.2 if not tall else .68); at(lambda c: pot(c, 8, '#8fa7a0', 'blossom'), (2.9, 6.4, 0), 0, 1.4)
    keep = boxout((-.2, 1.7, 4.9, 5.6), (-.6, -.25, 4.8, 5.2)) if not tall else boxout((0, 1.7, 4.55, 5.2), (.3, .75, 3.5, 3.9)); grass('meadow', keep=keep, pal=('#6f8449', '#9aa661', '#c4c587')); flowers('meadow', 260, keep, seed=29); fallen('autumn', 200, .045, 'meadow', keep); air('autumn', 16, ((-1.5, 3), (4.5, 9), (1.4, 3.2)), .05)
def toolbox(c):
    w, d = OAK(0), WAL(2); L, W, H = .62, .3, .15
    box((L, W, .02), (0, 0, .01), d, .004, col=c)
    for s in (-1, 1): box((L, .02, H), (0, s*(W/2-.01), H/2), w, .005, col=c); prism([(-W/2, 0), (W/2, 0), (W/2, H), (.045, .36), (-.045, .36), (-W/2, H)], .022, w, c).rotation_euler = (0, 0, math.pi/2)
    for o, s in zip([o for o in c.objects if o.name.startswith('prism')], (-1, 1)): o.location = (s*(L/2-.0)+.0, 0, 0)
    cyl(.018, L+.05, (-(L+.05)/2, 0, .325), d, .004, (0, math.pi/2, 0), 20, c); r = random.Random(4)
    for k, (x, q, h) in enumerate(((-.22, '#b9736c', .30), (-.14, '#5d8a84', .34), (-.06, '#e3c58d', .29), (.03, '#8fa7bd', .33), (.12, '#7d5a48', .28), (.2, '#a9b56a', .31))):
        y = -.07 if k % 2 else .06; tube([(x, y, .03), (x+r.uniform(-.02, .02), y, h-.08)], .011, OAK(2), c, 4); (cyl(.02, .09, (x, y, h-.09), PAINT(q, .4), .006, n=20, col=c) if k % 3 else box((.075, .03, .035), (x, y, h-.04), mat('steel', '#a9b1b3', .35, metal=.6), .006, col=c))
    box((.2, .004, .075), (0, -W/2-.002, .078), CREAM(), .003, col=c)
def s7(tall=False):  # Experience and skills: the autumn avenue
    light(('#7fb2c6', '#d3ddcf', '#ffdcae'), ('#ffd09a', 5.4, 29, -44), ('#eedfc4', 14, 190, .8)); valley('meadow', ('#a39b5c', '#c4b478')); mountains((('#a9b5a4', 185, 40, 9), ('#c3cbc0', 270, 66, 4)))
    cx = lambda y: .98+.022*(y-5)**2*.35-.25*math.sin(y*.22); keep = path(cx, .95, 'meadow')
    for k in range(9):
        y = 8+k*4.6
        for s in (-1, 1): x = cx(y)+s*(3.3+.12*k); put(tree(['autumn', 'autumn', 'olive', 'autumn', 'blossom', 'autumn'][(k*2+(s > 0)) % 6], 1+(k+(s > 0)) % 3, 4.6, 1.1), (x, y, GZ(x, y, 'meadow')-.1), k*2.1+s, 1.12)
    far_trees(['autumn', 'olive', 'autumn', 'green'], 'meadow', 60, 3, (30, 76), (1.0, 1.8), 52)
    for y, s in ((7.6, -1), (14.5, 1), (21, -1)): at(lamppost, (cx(y)+s*1.25, y, GZ(cx(y)+s*1.25, y, 'meadow')), 0, 1, 'lpost')
    if tall: turn(7)
    b = Vector((.1, 5.7, 0)) if not tall else Vector((.98, 5.5, 0)); g = Matrix.Rotation(.22, 3, 'Z'); D = lambda x, y, z: tuple(b+Vector((x, y, z)))
    at(bench, b, .22); at(satchel, D(-.28, -.1, .45), .32, 1.45); at(lambda c: books(c, 3, 4, .24), D(.26, .02, .45), .25); at(mug, D(.52, .02, .45), .8, 1.1)
    T = (.98, 5.0, .01) if not tall else (.62, 3.95, .01); at(toolbox, T, -.18, 1.12)
    ca, sa = math.cos(math.radians(7)), math.sin(math.radians(7)); on = keep if not tall else lambda x, y: keep(x*ca-y*sa, x*sa+y*ca)  # the path was turned, so ask where it was
    k2 = lambda x, y: on(x, y) and (boxout((-.65, .85, 5.4, 6.0)) if not tall else boxout((.25, 1.75, 5.2, 5.85), (.25, 1.0, 3.7, 4.25)))(x, y); grass('meadow', keep=k2, pal=('#76874b', '#a3a963', '#cfc88c')); fallen('autumn', 620, .05, 'meadow'); air('autumn', 34, ((-2.4, 3.2), (4.2, 11), (.9, 3.6)), .055)
def megaphone(c):
    p, q = PAINT('#c9786c', .35), CREAM(); lathe([(.035, 0), (.045, .02), (.05, .08), (.075, .17), (.125, .27), (.15, .30), (.155, .30), (.128, .262), (.07, .16), (.03, .06)], (.17, 0, .135), p, 48, (0, -math.pi/2+.12, 0), col=c)
    lathe([(.148, .285), (.158, .300), (.150, .308), (.140, .292)], (.17, 0, .135), q, 48, (0, -math.pi/2+.12, 0), col=c); lathe([(.028, -.045), (.042, -.045), (.036, 0), (.04, .02), (.02, .02)], (.17, 0, .135), q, 32, (0, -math.pi/2+.12, 0), col=c)
    tube([(.09, 0, .10), (.10, 0, .02), (.05, 0, .01), (.02, 0, .10)], .011, mat('mhandle', '#4e5f6b', .5), c)
def s8(tall=False):  # Education and leadership: spring
    light(('#63aada', '#bcdfec', '#fdeee2'), ('#ffe6cb', 4.4, 38, -52), ('#ecebe8', 16, 210, .75)); valley('meadow', ('#8fab69', '#bccb8e')); mountains((('#9bb7b0', 185, 40, 2), ('#b9cfd2', 270, 64, 8))); cloud((-40, 300, 92), 2.2, 15); cloud((80, 330, 112), 2.4, 7)
    cx = lambda y: .9-.35*math.sin(y*.2); keep = path(cx, .7, 'meadow', '#d8cbb4', '#e6dcc8')
    for k in range(8):
        y = 8.4+k*4.8
        for s in (-1, 1): x = cx(y)+s*(3.5+.15*k); put(tree('blossom', 1+(k+(s > 0)) % 3, 4.6, 1.15), (x, y, GZ(x, y, 'meadow')-.1), k*1.9+s, 1.1)
    far_trees(['blossom', 'green', 'olive', 'green'], 'meadow', 60, 5, (30, 76), (1.0, 1.8), 52)
    if tall: turn(7)
    PX, PY = (.42, 5.4) if not tall else (.50, 5.5); CX, CY = (1.18, 5.7) if not tall else (1.36, 5.75); MX, MY = (-.28, 5.35) if not tall else (.63, 3.75)
    at(lambda c: (cyl(.3, .06, (0, 0, .68), mat('stone', '#d8d3c6', .9, col2='#e6e2d6', noise=6, bump=.2), .02, col=c), lathe([(.2, 0), (.2, .06), (.12, .1), (.1, .35), (.12, .62), (.2, .68)], (0, 0, 0), mat('stone', '#d8d3c6', .9, col2='#e6e2d6', noise=6, bump=.2), 32, col=c)), (PX, PY, 0), 0, 1.05); z = .77575
    ST = lambda: mat('stone', '#d8d3c6', .9, col2='#e6e2d6', noise=6, bump=.2)
    at(lambda c: books(c, 5, 3, .34), (PX, PY, z), .15); at(gradcap, (PX, PY, z+.205), .1, 1.25); at(lambda c: cyl(.26, .4, (0, 0, 0), ST(), .03, col=c), (CX, CY, 0)); at(clapper, (CX, CY-.02, .4), -.15, 1.35)
    at(lambda c: cyl(.21, .30, (0, 0, 0), ST(), .03, col=c), (MX, MY, 0)); at(megaphone, (MX, MY, .30), .5, 1.3); at(lambda c: pot(c, 5, '#c99a7c', 'blossom'), (-.80, 6.3, 0) if not tall else (.15, 6.6, 0), 0, 1.3)
    bunting((-3.0, 8.6, 3.0), (.9, 9.2, 2.85), 14, .3); bunting((.9, 9.2, 2.85), (4.4, 8.6, 3.0), 14, .3)
    clear = boxout((.1, .75, 5.1, 5.75), (-.52, -.04, 5.1, 5.6), (.92, 1.44, 5.4, 6), (-1.02, -.58, 6.05, 6.55)) if not tall else boxout((.18, .82, 5.2, 5.85), (.40, .86, 3.52, 3.98), (1.10, 1.62, 5.45, 6.05), (-.07, .37, 6.35, 6.85))
    ca, sa = math.cos(math.radians(7)), math.sin(math.radians(7)); on = keep if not tall else lambda x, y: keep(x*ca-y*sa, x*sa+y*ca)  # the path was turned, so ask where it was
    k2 = lambda x, y: on(x, y) and clear(x, y); grass('meadow', keep=k2, pal=('#66894f', '#90ae6b', '#bdcf92')); flowers('meadow', 420, k2, seed=37); fallen('blossom', 330, .022, 'meadow'); air('blossom', 60, ((-2.4, 3.2), (3.4, 11), (.8, 3.6)), .024)
def s9(tall=False):  # Contact: the same lake at dusk, with paper lanterns
    light(('#1f5a80', '#7fb0b8', '#ffbd8c'), ('#ffb27a', 1.2, 10, -40), ('#a8b4ac', 40, 620, .8), .8, .34); valley('lake', ('#5f7f58', '#86986a')); lake('#5f8a96'); mountains((('#4d7278', 185, 34, 1), ('#65878d', 260, 56, 2), ('#8aa3a5', 350, 80, 3)))
    put(tree('blossom', 2, 4.6, 1.15), (4.9, 9.4, -.1), .4, 1.2); trees([(-15, 24, 'green', 1.0), (-22, 27, 'autumn', 1.2), (-10.5, 21, 'olive', .8), (17, 25, 'green', 1.2)], 'lake'); far_trees(['green', 'olive', 'autumn', 'blossom', 'green'])
    D = 0 if not tall else .55; lakeside(D); r = random.Random(21); L = lambda p, s, g=1.5: at(lambda c: lantern_paper(c, g), p, r.random()*6, s, 'lant')
    signs = ((835, 346), (1031, 262), (1228, 322)) if not tall else ((1187, 117), (1452, 69), (1221, 402))
    def clear(x, y, z, s):  # no small lantern half hidden behind one of the three that open
        k = 1706.7/y; cx, b = 960+k*x, 540-k*(z-1.12); return tall or not any(abs(cx-a) < 74+.155*s*k and b > c-6 and b-.412*s*k < c+190 for a, c in signs)
    for k in range(46):
        y = 9+70*r.random()**1.4; x = r.uniform(-.62, .66)*y; z = 1.2+r.uniform(.1, .30)*y; s = r.uniform(1.0, 1.6)*(1+y*.012); L((x, y, z if clear(x, y, z, s) else -90), s).rotation_euler = (r.uniform(-.12, .12), r.uniform(-.12, .12), 0)
    for k in range(15): y = 12+34*r.random(); L((r.uniform(-.5, .4)*y, y, -.49), r.uniform(1.0, 1.4))
    for p in ((-.2, 6.6, .06), (.66, 8.1, .06), (.28, 10.4, .06)): L((p[0]+D, p[1], p[2]), .95)
    L((2.2+D, 13.2, -.2), .95); area((-1, 7, 2.6), (1.4, 4.6, .8), 60, 1.6, '#ffc48a')
    if tall: turn(3)
    X = lambda px, y: (px-960)/1706.7*y
    for (px, top), s, tw, logo in zip(signs, (1.30, 1.30, 1.30), (.10, -.06, .08), ('mail', 'linkedin', 'github')):  # the three that open, each with its sign
        y = 5.1; x = X(px, y); z = 1.12+(540-top)/1706.7*y-.412*s; at(lambda c: lantern_paper(c, 1.7, logo), (x, y, z), math.atan2(-x, y)+tw, s, 'lant-'+logo)
    keep = boxout((-.62+D, .68+D, 6.0, 13)); grass(keep=keep, pal=('#4f7048', '#749058', '#a3b379')); flowers(keep=keep)
EXPO = dict(s1=.15, s2=.1, s3=.05, s4=.1, s5=.1, s6=.1, s7=.05, s8=.05, s9=.35)
if __name__ == '__main__':
    q = sys.argv[1]
    for n in sys.argv[2:]:
        t = time.time(); reset(); globals()[n](); her(); rig(); print(n, 'built', round(time.time()-t), 's', flush=True)
        if q == "final": render(f'out/{n}.png', 1920, 1080, 20, exposure=EXPO[n]); aux(f'out/{n}-aux.png', 1920, 1080)
        else: render(f'out/{n}-d.png', 768, 432, 12, exposure=EXPO[n])
