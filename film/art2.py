# The things that open on the project pages: screen, suitcase, balloons, pigeonholes, window, lorry board, woven bed, tool tray, film clapper, map, frame, ribbon; and small portraits of single objects.
from art import *
def quad(img, w, h, z, c, name, **k):
    o = mesh(name, [(-w/2, -h/2, z), (w/2, -h/2, z), (w/2, h/2, z), (-w/2, h/2, z)], [(0, 1, 2, 3)], picmat(name, img, alpha=False, **k), c, sm=False); uv = o.data.uv_layers.new()
    for i, p in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = p
    return o
def rails(c, w, h, t, d, m, z=0, bev=.02, m2=None):
    """Four bars round an opening of w by h."""
    for s in (-1, 1): box((w+2*t, t, d), (0, s*(h+t)/2, z), m, bev, col=c); box((t, h, d), (s*(w+t)/2, 0, z), m2 or m, bev, col=c)
def monitor():
    def b(c):
        body, dk = PAINT('#d9cdb2', .45), PAINT('#a79a7e', .55); W, Hh = 1.50, .94
        box((1.76, 1.22, .16), (0, 0, -.06), body, .075, seg=8, col=c); rails(c, W, Hh, .035, .06, dk, .03, .016); box((W, Hh, .01), (0, 0, .024), mat('crt', '#142b28', .28, coat=.7), .002, col=c)
        for k in range(9): box((.012, .05, .01), (-.70+k*.03, -.555, .022), dk, .003, col=c)
        cyl(.022, .02, (.74, -.555, .012), PAINT('#5d8a84', .4), .006, n=28, col=c); cyl(.022, .02, (.66, -.555, .012), PAINT('#b9736c', .4), .006, n=28, col=c); ball(.009, (.58, -.555, .024), mat('led', '#e9b45c', .4, emit=3), col=c)
    flat(b, 'monitor', 1800, 1260, 1.8, amb=.5)
def case():
    def b(c):
        lea, lin_, st_ = mat('leatherr', '#b5786a', .5, bump=.18, noise=60, coat=.1), mat('lining', '#eadbbd', .95, col2='#e0cfae', noise=9, bump=.12), mat('strap', '#6d4a38', .5, bump=.15, noise=70)
        for s in (-1, 1):
            x = s*.435; box((.85, 1.16, .05), (x, 0, -.03), lea, .05, seg=8, col=c)
            for q in (-1, 1): box((.85, .05, .11), (x, q*.555, .02), lea, .022, seg=6, col=c); box((.05, 1.16, .11), (x+q*.40, 0, .02), lea, .022, seg=6, col=c)
            box((.76, 1.06, .012), (x, 0, .0), lin_, .004, col=c)
            for u in (-1, 1):
                for v in (-1, 1): ball(.052, (x+u*.385, v*.54, .06), st_, (1, 1, .55), 3, c); ball(.012, (x+u*.385, v*.54, .088), BRASS(), (1, 1, .6), 2, c)
            box((.76, .10, .014), (x, -.47, .013), mat('pocket', '#d8b9a6', .9, bump=.15, noise=30), .005, col=c)
        for v in (-.32, .32): box((.10, .12, .03), (0, v, .07), BRASS(), .008, col=c)
    flat(b, 'case', 1800, 1240, 1.8, amb=.5)
def bigballoon(name, a, b_):
    reset(); c = bpy.data.collections.new('b'); n = 16; prof = [(.10, -.62), (.20, -.50), (.36, -.28), (.49, -.02), (.52, .16), (.47, .36), (.33, .52), (.15, .60), (0, .615)]; V, F = [], []
    from mathutils import geometry
    P = [Vector((r_, 0, z)) for r_, z in prof]; path = []
    for i in range(len(P)-1):
        p0, p1, p2, p3 = P[max(0, i-1)], P[i], P[i+1], P[min(len(P)-1, i+2)]
        for t in np.linspace(0, 1, 6, endpoint=False): path.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    path.append(P[-1]); m = n*8
    for q in path:
        for k in range(m): u = k/m*math.tau; g = 1-.03*abs(math.cos(u*n/2)); V.append((q.x*g*math.sin(u), -q.x*g*math.cos(u), q.z))
    ms = [mat('ba'+a, a, .8, bump=.04, noise=20), mat('bb'+b_, b_, .8, bump=.04, noise=20)]
    for which in (0, 1):
        f = [(i*m+k, i*m+(k+1) % m, (i+1)*m+(k+1) % m, (i+1)*m+k) for i in range(len(path)-1) for k in range(m) if ((k+4)//8) % 2 == which]; mesh('env%d' % which, V, f, ms[which], c)
    R = lambda z: float(np.interp(z, [q.z for q in path], [q.x for q in path])); pts = []; N_ = 36; cz, ax, az = .10, .405, .265
    v, f = [(0, -R(cz)*1.006, cz)], []
    for j in range(1, 13):
        for k in range(N_*2): t = k/(N_*2)*math.tau; x = math.cos(t)*ax*j/12; z = cz+math.sin(t)*az*j/12; r_ = R(z); v.append((x, -math.sqrt(max(r_*r_-x*x, 0))*1.0-.012, z))
    f += [(0, 1+k, 1+(k+1) % (N_*2)) for k in range(N_*2)]+[(1+(j-1)*N_*2+k, 1+j*N_*2+k, 1+j*N_*2+(k+1) % (N_*2), 1+(j-1)*N_*2+(k+1) % (N_*2)) for j in range(1, 12) for k in range(N_*2)]
    mesh('patch', v, f, mat('patchc', '#f3e5c6', .9, bump=.08, noise=40), c); ring = [v[1+11*N_*2+k] for k in range(N_*2)]; tube([(x, y-.004, z) for x, y, z in ring+ring[:1]], .008, mat('trim', '#c79a52', .5, metal=.4), c, 2)
    rp = mat('rope', '#b08a58', .95); wk = mat('basket', '#a9794c', .85, col2='#8b5f38', noise=40, bump=.7)
    for x in (-.075, .075):
        for y in (-.06, .06): tube([(x*1.2, y*1.2, -.61), (x, y, -.80)], .005, rp, c, 2)
    box((.17, .14, .12), (0, 0, -.86), wk, .022, col=c); box((.185, .155, .022), (0, 0, -.80), mat('bktrim', '#7d5a48', .6), .009, col=c); put(c, (0, 0, 0)); sun('#ffe9cd', 3.0, 40, -42, 6); shoot('balloon-'+name, 760, 1080, 1.62, 0, -.155, 40, .22, .6)
def cubby():
    def b(c):
        o, w = OAK(0), WAL(1); W, Hh = .56, .60
        box((1.84, .72, .02), (0, 0, -.12), mat('cubback', '#5b4230', .9), 0, col=c)
        for s in (-1, 1): box((1.92, .055, .30), (0, s*.345, 0), o, .012, col=c)
        for k in range(4): box((.05, .68, .28), (-.93+k*.62, 0, 0), o, .010, col=c)
        prism([(-.93, 0), (.93, 0), (.80, .06), (.30, .085), (0, .15), (-.30, .085), (-.80, .06)][::-1], .06, o, c, 0).rotation_euler = (-math.pi/2, 0, 0); q = [x for x in c.objects if x.name.startswith('prism')][0]; q.location = (0, .372, .02)
        for k in range(3): box((.24, .042, .006), (-.62+k*.62, -.345, .153), BRASS(), .003, col=c); box((.215, .03, .003), (-.62+k*.62, -.345, .157), CREAM(), .001, col=c)
    flat(b, 'cubby', 1900, 960, 2.0, cz=.04, amb=.42)
def cubby6():
    def b(c):
        o = OAK(0); B = .4425
        box((1.84, .90, .02), (0, 0, -.12), mat('cubback', '#5b4230', .9), 0, col=c)
        for s in (-1, 1): box((1.92, .055, .30), (0, s*(B+.0275), 0), o, .012, col=c)
        box((1.84, .05, .27), (0, 0, 0), o, .010, col=c)
        for k in range(4): box((.05, .90, .28), (-.93+k*.62, 0, 0), o, .010, col=c)
        prism([(-.93, 0), (.93, 0), (.80, .06), (.30, .085), (0, .15), (-.30, .085), (-.80, .06)][::-1], .06, o, c, 0).rotation_euler = (-math.pi/2, 0, 0); q = [x for x in c.objects if x.name.startswith('prism')][0]; q.location = (0, B+.0545, .02)
        for y, z in ((-B-.0275, .153), (0, .138)):
            for k in range(3): box((.24, .042, .006), (-.62+k*.62, y, z), BRASS(), .003, col=c); box((.215, .03, .003), (-.62+k*.62, y, z+.004), CREAM(), .001, col=c)
    flat(b, 'cubby6', 1900, 1200, 2.0, cz=.075, amb=.42)
def window():
    def b(c):
        fr = PAINT('#eee0c4', .6); W, Hh = 1.30, .92; rails(c, W, Hh, .075, .09, fr, .02, .016); rails(c, W+.002, Hh+.002, .018, .12, PAINT('#c98f6f', .7), .0, .006); box((1.66, .085, .16), (0, -.565, .05), fr, .018, col=c); prism([(-.80, .0), (.80, .0), (.72, .075), (-.72, .075)][::-1], .07, fr, c).rotation_euler = (-math.pi/2, 0, 0); [setattr(x, 'location', (0, .535, .03)) for x in c.objects if x.name.startswith('prism')]
    flat(b, 'window', 1800, 1300, 1.8, cz=-.01, amb=.5)
def shutter():
    def b(c):
        p, q = PAINT('#3f7470', .6), PAINT('#35625f', .65); rails(c, .53, .80, .06, .05, p, 0, .010)
        for k in range(20): box((.54, .032, .012), (0, -.38+k*.04, .0), q if k % 2 else p, .003, (.55, 0, 0), col=c)
        box((.54, .06, .05), (0, 0, 0), p, .010, col=c); cyl(.014, .03, (.285, -.06, .02), BRASS(), .004, n=20, col=c)
    flat(b, 'shutter', 650, 920, .92, amb=.5)
def charpai_top():
    def b(c):
        quad('tex-weave.png', 1.62, 1.06, 0, c, 'weave', bump='tex-weave-b.png', strength=.5); w = WAL(1)
        for s in (-1, 1): cyl(.042, 1.76, (-.88, s*.545, .02), w, .02, (0, math.pi/2, 0), 28, c); cyl(.042, 1.18, (s*.825, .59, .02), w, .02, (math.pi/2, 0, 0), 28, c)
        for sx in (-1, 1):
            for sy in (-1, 1): lathe([(.062, -.06), (.066, .03), (.05, .06), (.058, .085), (.03, .11), (0, .115)], (sx*.825, sy*.545, 0), WAL(2), 32, col=c); cyl(.02, .01, (sx*.825, sy*.545, .11), BRASS(), .003, n=20, col=c)
    flat(b, 'charpai', 1800, 1240, 1.8, amb=.5)
def truck():
    def b(c): quad('tex-truck.png', 1.70, 1.171, .03, c, 'truckp', rough=.5); rails(c, 1.69, 1.161, .045, .07, WAL(2), .02, .012); [cyl(.013, .01, (sx*.865, sy*.603, .055), BRASS(), .004, n=20, col=c) for sx in (-1, 1) for sy in (-1, 1)]
    flat(b, 'truck', 1800, 1260, 1.82, amb=.55)
def tray():
    def b(c):
        o, d = OAK(0), mat('felt', '#46635f', .98, bump=.15, noise=80); box((1.70, 1.12, .02), (0, 0, -.05), d, 0, col=c); rails(c, 1.66, 1.06, .055, .17, o, .02, .012, OAK(1)); box((1.68, .035, .13), (0, .0, .0), o, .006, col=c)
        for x in (-.28, .28): box((.035, .54, .13), (x, .27, 0), o, .006, col=c)
        box((.035, .54, .13), (0, -.27, 0), o, .006, col=c)
        for s in (-1, 1): box((.05, .05, .012), (s*.857, .557, .106), BRASS(), .003, col=c); box((.05, .05, .012), (s*.857, -.557, .106), BRASS(), .003, col=c)
    flat(b, 'tray', 1800, 1240, 1.82, amb=.45)
def clapboard(part):
    def stick(c, y, sg):
        k, w = PAINT('#2f4a50', .7), PAINT('#eee3cb', .6)
        box((1.62, .15, .05), (0, y, .02), w, .008, col=c)
        for i in range(6): x = -.70+i*.27; o = prism([(x-.045*sg-.02, -.074), (x+.075-.045*sg-.0, -.074), (x+.075+.045*sg+.02, .074), (x+.045*sg-.0, .074)][::-1], .004, k, c, 0); o.rotation_euler = (-math.pi/2, 0, 0); o.location = (0, y, .048)
    def b(c):
        k, w = PAINT('#2f4a50', .7), PAINT('#eee3cb', .6)
        if part == 'arm': stick(c, 0, 1); cyl(.028, .02, (-.76, 0, .045), BRASS(), .006, n=28, col=c)
        else: box((1.62, .92, .04), (0, -.10, 0), k, .012, col=c); stick(c, .42, -1); [box((1.50, .006, .004), (0, y, .022), w, 0, col=c) for y in (.10, -.18)]; [cyl(.016, .012, (sx*.76, -.51, .02), BRASS(), .004, n=20, col=c) for sx in (-1, 1)]
    flat(b, 'clap-'+part, 1800, 1200 if part == 'board' else 220, 1.75, cz=-.02 if part == 'board' else 0, amb=.5)
def mapp():
    def b(c):
        nx, ny = 120, 80; v = []; W, Hh = 1.70, 1.171
        for j in range(ny+1):
            for i in range(nx+1): u, w = i/nx, j/ny; z = .034*(1-abs(((u*4) % 2)-1))+.014*(1-abs(((w*2) % 2)-1)); v.append(((u-.5)*W, (w-.5)*Hh, z))
        o = mesh('map', v, [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)], picmat('mapm', 'tex-map.png', alpha=False), c, sm=False); uv = o.data.uv_layers.new()
        for l in o.data.loops: k = l.vertex_index; uv.data[l.index].uv = ((k % (nx+1))/nx, (k//(nx+1))/ny)
    flat(b, 'map', 1800, 1240, 1.76, amb=.5)
def frame():
    def b(c): rails(c, 1.46, .90, .035, .05, PAINT('#efe2c8', .8), .0, .006); rails(c, 1.52, .96, .10, .09, WAL(1), .0, .022, WAL(1)); rails(c, 1.515, .955, .012, .10, mat('gildf', '#c79a52', .4, metal=.6), .002, .004)
    flat(b, 'frame', 1800, 1240, 1.8, amb=.5)
def ribbon():
    def b(c):
        s1, s2 = mat('satin', '#a9584f', .35, coat=.3), mat('satin2', '#8c443d', .4, coat=.2)
        for s in (-1, 1): prism([(s*.05-.10, .0), (s*.05+.10, .0), (s*.24+.10, -.78), (s*.24, -.68), (s*.24-.10, -.78)][::-1], .008, s2, c).rotation_euler = (-math.pi/2, 0, 0)
        n = 26
        for k in range(n): a = k/n*math.tau; o = box((.16, .085, .010), (math.cos(a)*.25, math.sin(a)*.25, .02+.004*(k % 2)), s1, .004, (.35, 0, a), col=c)
        cyl(.235, .02, (0, 0, .03), mat('gilt', '#cfa257', .35, metal=.7, emit=.06), .008, n=60, col=c); cyl(.19, .012, (0, 0, .045), mat('gilt2', '#e2bd78', .4, metal=.6, emit=.08), .004, n=60, col=c); letters('AJ', (0, 0, .0585), .19, PAINT('#7d5426', .5), c, (0, 0, 0), .002)
    flat(b, 'ribbon', 700, 1000, 1.3, cz=-.26, amb=.55)
def solo(name, build, z, scale, rz=0):
    """One object on its own, seen a little from above."""
    reset(); c = bpy.data.collections.new('solo'); build(c); put(c, (0, 0, 0), rz); sun('#ffe6c6', 2.9, 44, -44, 8); area((2.4, -2.5, 1.5), (0, 0, z), 26, 2, '#dfe9ee'); cm = bpy.data.cameras.new('cam'); cm.type = 'ORTHO'; cm.ortho_scale = scale; o = link(bpy.data.objects.new('cam', cm)); o.location = (0, -6, z+1.7); o.rotation_euler = (Vector(o.location)-Vector((0, 0, z))).to_track_quat('Z', 'Y').to_euler(); bpy.context.scene.camera = o
    wd = bpy.data.worlds.new('w'); bpy.context.scene.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = rgba('#fff4e2'); wd.node_tree.nodes['Background'].inputs[1].default_value = .6; render(f'/home/user/film/out/solo-{name}.png', 640, 640, 32, True, .2)
SOLO = {'quiz': (quiz, .14, .40, .1), 'campus': (satchel, .11, .40, .25), 'genie': (genie, .10, .42, .25), 'fft': (abacus, .12, .36, .2), 'lpg': (gascyl, .13, .36, 0), 'hen': (hen, .15, .42, -.2), 'event': (clock, .13, .34, .15), 'air': (toyplane, .11, .44, .95), 'git': (branches, .12, .34, .2),
    'owl': (owl, .17, .50, .3), 'glass': (hourglass, .17, .44, 0), 'drill': (drill, .11, .36, .35), 'tin': (tin, .05, .28, .2), 'kite': (lambda c: kite(c), -.05, 1.5, 0), 'cart': (cart, 1.0, 2.6, -.2), 'tea': (tea, .09, .40, .3), 'stamp': (stamp, .08, .30, 0), 'horn': (megaphone, .13, .52, .5)}
JOBS = {'monitor': monitor, 'case': case, 'balloon-blue': lambda: bigballoon('blue', '#5f8f98', '#efe0c2'), 'balloon-rose': lambda: bigballoon('rose', '#c98f86', '#efe0c2'), 'balloon-gold': lambda: bigballoon('gold', '#d3a867', '#efe0c2'), 'cubby': cubby, 'cubby6': cubby6, 'window': window, 'shutter': shutter, 'charpai': charpai_top, 'truck': truck, 'tray': tray, 'clap-board': lambda: clapboard('board'), 'clap-arm': lambda: clapboard('arm'), 'map': mapp, 'frame': frame, 'ribbon': ribbon}
if __name__ == '__main__':
    for n in sys.argv[1:] or [*JOBS, *('solo-'+k for k in SOLO)]:
        try: (solo(n[5:], *SOLO[n[5:]]) if n.startswith('solo-') else JOBS[n]())
        except Exception as e: import traceback; print('FAIL', n, e, flush=True); traceback.print_exc()
