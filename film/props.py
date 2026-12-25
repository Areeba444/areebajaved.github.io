# Hand-built props. Units are metres; every prop stands on z=0 and faces the camera (-y).
from world import *
FONT = os.path.join(HERE, 'fonts/VarelaRound.ttf')
def wood(name, a, b, axis=0, rough=.55):
    k = ('wood', name, axis)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = N(m); p = nt.n['Principled BSDF']; p.inputs['Roughness'].default_value = rough; p.inputs['Coat Weight'].default_value = .12; p.inputs['Coat Roughness'].default_value = .4
    tc = nt.add('ShaderNodeTexCoord'); mp = nt.add('ShaderNodeMapping'); s = [9, 9, 9]; s[axis] = .7; mp.inputs['Scale'].default_value = s
    nz = nt.add('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 5; nz.inputs['Distortion'].default_value = .6
    cr = nt.add('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .32; cr.color_ramp.elements[1].position = .7; cr.color_ramp.elements[0].color = rgba(a); cr.color_ramp.elements[1].color = rgba(b)
    bp = nt.add('ShaderNodeBump'); bp.inputs['Strength'].default_value = .18; bp.inputs['Distance'].default_value = .01
    nt.link(tc.outputs['Object'], mp.inputs[0]); nt.link(mp.outputs[0], nz.inputs['Vector']); nt.link(nz.outputs[0], cr.inputs[0]); nt.link(cr.outputs[0], p.inputs['Base Color']); nt.link(nz.outputs[0], bp.inputs['Height']); nt.link(bp.outputs[0], p.inputs['Normal'])
    MATS[k] = m; return m
OAK = lambda ax=0: wood('oak%d' % ax, '#a87b52', '#c99f73', ax)
WAL = lambda ax=0: wood('walnut%d' % ax, '#6e4f3a', '#8f6b50', ax)
BRASS = lambda: mat('brass', '#c9a56a', .28, metal=1)
CREAM = lambda: mat('cream', '#f4ecdf', .7, sub=.1)
PAINT = lambda c, r=.42: mat('paint'+c, c, r, coat=.25)
def at(build, loc, rz=0, s=1, name=None):
    """Build a prop into its own collection and stand it somewhere."""
    c = group(name or f'prop{len(COLS)}', build); return put(c, loc, rz, s)
def prism(pts, d, m, c, y=0):
    n = len(pts); v = [(x, y, z) for x, z in pts]+[(x, y+d, z) for x, z in pts]; f = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)]
    o = mesh('prism', v, f, m, c, sm=False); b = o.modifiers.new('b', 'BEVEL'); b.width = min(.004, d*.3); b.segments = 2; return o

def envelope(col='#f3e9d8', seal='#b9736c', open_=False):
    def b(c):
        w, h, t = .115, .078, .006; p = PAINT(col, .8); d = mat('fold'+col, col, .9, col2=None)
        box((w*2, t, h*2), (0, 0, 0), p, .004, col=c); prism([(-w*.985, h*.97), (w*.985, h*.97), (0, -h*.18)], .003, p, c, -t/2-.0035)
        for s in (-1, 1): prism([(s*w*.985, -h*.96), (s*w*.985, h*.8), (s*w*.12, -h*.05)], .0015, p, c, -t/2-.0014)
        cyl(.02, .007, (0, -t/2-.003, -h*.1), PAINT(seal, .35), .003, (math.pi/2, 0, 0), 24, c)
    return group(f'env{col}{seal}', b)
ENV = [('#f3e9d8', '#b9736c'), ('#dfe8e2', '#5d8a84'), ('#f0dcd6', '#b9736c'), ('#d5e2ea', '#4f7886'), ('#f6e8c9', '#b98a4f')]
def cabinet(c, nx=5, nz=5, W=1.5, H=1.42, D=.34, z0=.32):
    o, w = OAK(0), OAK(2); t = .035; r = random.Random(4)
    box((W+.12, D+.08, .06), (0, 0, z0+H+.03), o, .02, col=c); box((W+.06, D+.04, .06), (0, 0, z0-.03), o, .02, col=c); box((W, .02, H), (0, D/2-.01, z0+H/2), WAL(0), 0, col=c)
    for i in range(nx+1): box((t if 0 < i < nx else t*1.6, D, H), (-W/2+i*W/nx, 0, z0+H/2), w, .006, col=c)
    for j in range(1, nz): box((W, D-.01, t*.8), (0, 0, z0+j*H/nz), o, .006, col=c)
    for sx in (-1, 1):
        for sy in (-1, 1): lathe([(.018, 0), (.026, .05), (.022, .2), (.036, z0-.06)], (sx*(W/2-.05), sy*(D/2-.05), 0), WAL(2), 20, col=c)
    prism([(-.42, 0), (.42, 0), (.3, .13), (0, .19), (-.3, .13)], .05, o, c, -.03).location.z = z0+H+.06
    e = envelope(*ENV[0])
    for i in range(nx):
        for j in range(nz):
            for k in range(r.choice([0, 1, 1, 2, 2])):
                q = envelope(*r.choice(ENV)); u = bpy.data.objects.new('e', None); u.instance_type = 'COLLECTION'; u.instance_collection = q; u.location = (-W/2+(i+.5)*W/nx+r.uniform(-.015, .015), -D/2+.05+k*.05+r.uniform(0, .03), z0+j*H/nz+.105); u.rotation_euler = (r.uniform(-.28, -.1), r.uniform(-.14, .14), r.uniform(-.12, .12)); u.scale = (.98,)*3; c.objects.link(u)
def desk(c, W=1.15, D=.56, H=.7, m=None):
    m = m or OAK; box((W, D, .045), (0, 0, H-.0225), m(0), .015, col=c); box((W-.14, D-.12, .11), (0, 0, H-.1), m(0), .01, col=c)
    for sx in (-1, 1):
        for sy in (-1, 1): lathe([(.016, 0), (.028, .04), (.022, .1), (.03, H*.55), (.036, H-.05)], (sx*(W/2-.08), sy*(D/2-.07), 0), m(2), 20, col=c)
    box((.36, .012, .075), (0, -D/2+.055, H-.1), m(0), .006, col=c); ball(.014, (0, -D/2+.04, H-.1), BRASS(), col=c)
def stamp(c):
    lathe([(.052, 0), (.055, .012), (.05, .028), (.026, .04), (.02, .07), (.024, .1), (.036, .125), (.038, .15), (.026, .172), (0, .178)], (0, 0, 0), WAL(2), 32, col=c); cyl(.05, .008, (0, 0, -.004), PAINT('#5d8a84'), .002, col=c)
def pad(c): box((.17, .12, .025), (0, 0, .0125), PAINT('#3f5f62', .4), .01, col=c); box((.145, .095, .012), (0, 0, .028), mat('ink', '#5d8a84', .9), .004, col=c)
def letterbox(c, col='#4f7f80'):
    p = PAINT(col, .32); lathe([(.2, 0), (.2, .05), (.165, .07), (.16, .95), (.185, .97), (.2, 1.0), (.195, 1.05), (.12, 1.12), (.04, 1.14), (0, 1.145)], (0, 0, 0), p, 48, col=c)
    box((.18, .03, .032), (0, -.158, .82), mat('slot', '#24383a', .6), .012, col=c); box((.21, .02, .012), (0, -.168, .85), BRASS(), .005, col=c); box((.13, .012, .1), (0, -.16, .62), CREAM(), .006, col=c)
def mug(c, col='#e9c9c2'):
    p = PAINT(col, .3); lathe([(.036, 0), (.041, .006), (.043, .09), (.040, .095), (.037, .09), (.035, .012), (0, .01)], (0, 0, 0), p, 32, col=c); tube([(.041, 0, .075), (.072, 0, .07), (.072, 0, .035), (.041, 0, .025)], .006, p, c)
def pencils(c):
    mug(c, '#a8bfb0'); r = random.Random(3)
    for k, q in enumerate(['#d99a7c', '#6f9aa0', '#e3b96f', '#8fae88', '#c78b8b']): a = k*1.25; x, y = math.cos(a)*.022, math.sin(a)*.022; tube([(x*.5, y*.5, .015), (x*1.9, y*1.9, .17+.012*k)], .0045, PAINT(q), c, 2)
def books(c, n=4, seed=1, w=.26):
    r = random.Random(seed); z = 0; pal = ['#5d8a84', '#d9a79f', '#e3c58d', '#7f9fae', '#8fa880', '#b9736c']
    for k in range(n):
        h = r.uniform(.03, .05); W, D = w*r.uniform(.85, 1.05), w*.72*r.uniform(.9, 1.05); a = r.uniform(-.25, .25); q = pal[(k+seed) % 6]; g = Matrix.Rotation(a, 3, 'Z')
        box((W, D, .005), (0, 0, z+.0025), PAINT(q), .002, (0, 0, a), col=c); box((W, D, .005), (0, 0, z+h-.0025), PAINT(q), .002, (0, 0, a), col=c); o = box((W-.012, D-.012, h-.008), g @ Vector((0, .003, z+h/2)), CREAM(), .002, (0, 0, a), col=c); box((W, .008, h), g @ Vector((0, -D/2+.002, z+h/2)), PAINT(q), .003, (0, 0, a), col=c); z += h
    return z
def hourglass(c, H=.34):
    glass = bpy.data.materials.get('glass') or bpy.data.materials.new('glass'); glass.use_nodes = True; b = glass.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.93, .98, .98, 1); b.inputs['Roughness'].default_value = .04; b.inputs['Alpha'].default_value = .2; b.inputs['Coat Weight'].default_value = 1
    for z in (0, H-.026): cyl(.092, .026, (0, 0, z), WAL(0), .008, col=c)
    for k in range(3): a = k*2.094+.5; lathe([(.007, 0), (.011, .06), (.006, H/2), (.011, H-.1), (.007, H-.05)], (math.cos(a)*.074, math.sin(a)*.074, .024), BRASS(), 14, col=c)
    h = H/2-.028; p = [(.012+.052*math.sin(min(1, abs(t)*1.25)*math.pi/2)**1.3 if abs(t) < .8 else .064*math.cos((abs(t)-.8)/.2*1.0), H/2+t*h) for t in np.linspace(-1, 1, 33)]
    lathe(p, (0, 0, 0), glass, 40, col=c); s = mat('sand', '#e6c691', .9, bump=.3, noise=200)
    lathe([(.056, H/2-h+.003), (.058, H/2-h+.03), (.03, H/2-h+.055), (0, H/2-h+.07)], (0, 0, 0), s, 32, col=c); lathe([(.006, H/2+.005), (.03, H/2+.04), (.046, H/2+.065), (0, H/2+.062)], (0, 0, 0), s, 32, col=c); cyl(.0025, h*.85, (0, 0, H/2-h*.8), s, 0, n=8, col=c)
def owl(c, a='#a88b74', b='#efe2cf', w='#8c7060'):
    f = mat('owl', a, .85, col2=w, noise=14, bump=.4); l = mat('owlb', b, .9, bump=.3, noise=30); ball(.1, (0, 0, .105), f, (1, .92, 1.1), 4, c); ball(.085, (0, -.026, .095), l, (.88, .9, 1.0), 4, c)
    for s in (-1, 1):
        ball(.046, (s*.038, -.068, .158), l, (1, .5, 1), 4, c); ball(.031, (s*.036, -.083, .158), mat('eyew', '#fffaf0', .15, coat=1), (1, .55, 1), 4, c); ball(.021, (s*.034, -.0955, .159), mat('iris', '#7a5236', .1, coat=1), (1, .4, 1), 4, c); ball(.0135, (s*.034, -.1015, .16), mat('pupil', '#1c1512', .08, coat=1), (1, .4, 1), 3, c); ball(.004, (s*.034-.006, -.1065, .168), mat('glint', '#ffffff', .1, emit=1.5), col=c)
        o = ball(.06, (s*.092, .004, .1), mat('owlw', w, .9, bump=.4, noise=20), (.35, .8, 1.25), 3, c); o.rotation_euler = (0, s*-.18, 0); lathe([(.022, 0), (.014, .03), (0, .052)], (s*.052, -.01, .2), f, 12, (0, s*.35, 0), col=c)
        for k in (-1, 0, 1): ball(.011, (s*.035+k*.012, -.072, .008), mat('foot', '#d9a765', .6), (.7, 1.5, .7), 2, c)
    lathe([(.013, 0), (.009, .018), (0, .034)], (0, -.09, .15), mat('foot', '#d9a765', .6), 12, (math.pi*.78, 0, 0), col=c)
def screen_mat(name, c, e=.7): return mat(name, c, .3, emit=e, coat=.4)
def computer(c):
    p = PAINT('#e6ddcc', .45); box((.5, .3, .39), (0, .02, .29), p, .045, seg=6, col=c); box((.24, .2, .05), (0, .02, .07), p, .015, col=c); box((.36, .26, .045), (0, .02, .0225), p, .018, col=c)
    box((.41, .02, .29), (0, -.128, .305), mat('bez', '#3b4f52', .4), .03, seg=6, col=c); box((.365, .012, .245), (0, -.136, .305), screen_mat('scr', '#24403f', .18), .02, seg=5, col=c); r = random.Random(5)
    for k in range(13): h = r.uniform(.02, .075); box((.006, .004, h), (-.155+k*.0125, -.1445, .285+h/2), screen_mat('tick', '#a9d0c2', 1.1), .002, col=c)
    box((.34, .003, .0035), (0, -.1445, .28), screen_mat('tick', '#a9d0c2', 1.1), 0, col=c); o = ball(.013, (.098, -.144, .31), screen_mat('dot', '#f0c287', 2.2), (1, .3, 1), 3, c)
    for k in range(3): h = [.04, .06, .03][k]; box((.006, .004, h), (.135+k*.0125, -.1445, .285+h/2), screen_mat('tick', '#a9d0c2', 1.1), .002, col=c)
    box((.44, .15, .022), (0, -.29, .012), p, .008, col=c)
    for j in range(4):
        for i in range(12): box((.028, .024, .012), (-.187+i*.034, -.337+j*.031, .027), CREAM() if (i+j) % 7 else PAINT('#9fbcb2'), .004, seg=2, col=c)
def lamp(c, col='#5d8a84', on=True):
    p = PAINT(col, .35); lathe([(.075, 0), (.078, .012), (.06, .022), (.012, .03)], (0, 0, 0), p, 32, col=c); tube([(0, 0, .02), (-.05, 0, .16), (-.02, 0, .3), (.05, 0, .36)], .007, BRASS(), c); lathe([(.028, .09), (.034, .07), (.075, .0), (.071, .0), (.03, .066)], (.075, 0, .29), p, 32, (0, .5, 0), col=c)
    if on: ball(.026, (.09, 0, .315), mat('bulb', '#ffe2ac', .5, emit=9), col=c)
def suitcase(c, W=.62, H=.4, D=.2, col='#5d8a84', strap='#8f6b50'):
    p = mat('case'+col, col, .5, bump=.1, noise=120, coat=.1); s = PAINT(strap, .5); box((W, D, H), (0, 0, H/2), p, .05, seg=6, col=c); box((W+.006, .012, H+.006), (0, 0, H/2), s, .005, col=c)
    for x in (-.3, .3): box((.035, D+.012, H+.012), (x*W, 0, H/2), s, .01, col=c); box((.05, .012, .035), (x*W, -D/2-.01, H*.74), BRASS(), .004, col=c)
    tube([(-.08, 0, H), (-.07, 0, H+.05), (.07, 0, H+.05), (.08, 0, H)], .012, s, c)
    for sx in (-1, 1):
        for sz in (0, 1): ball(.036, (sx*(W/2-.024), -D/2+.024, sz*(H-.048)+.024), s, (1, 1, 1), 3, c)
def signpost(c, arms, H=2.05):
    cyl(.045, H, (0, 0, 0), WAL(2), .02, col=c); ball(.06, (0, 0, H+.02), BRASS(), col=c); z = H-.2; pal = ['#f0e3d0', '#a9c3b5', '#e3bdb2', '#b8cfd8', '#ecd5a6']
    for k, (s, d, a) in enumerate(arms):
        L = .34+.045*len(s); m = Matrix.Rotation(a, 3, 'Z'); pts = [(0, -.075), (L*d, -.075), ((L+.09)*d, 0), (L*d, .075), (0, .075)]; pts = pts if d > 0 else pts[::-1]
        pts = [(x-.07*d, y) for x, y in pts]; o = prism(pts, .03, PAINT(pal[k % 5], .6), c, -.075); o.location = (0, 0, z); o.rotation_euler = (0, 0, a); t = text(s, m @ Vector(((L/2)*d-.03*d, -.082, 0))+Vector((0, 0, z-.005)), .125, mat('ink2', '#2f4a4c', .7), (math.pi/2, 0, a), .0002, FONT.replace('VarelaRound', 'BerkshireSwash')); c.objects.link(t); bpy.context.scene.collection.objects.unlink(t); z -= .21
def balloon(c, pal=('#f3e6d3', '#6f9ea0', '#f3e6d3', '#d9a79f')):
    R_ = 1.0; prof = [(R_*max(.0, math.sin(t))*(1 if t < 1.6 else 1-(t-1.6)*.09), .25-R_*1.12*math.cos(math.pi-t) if False else math.cos(t)*R_*1.08) for t in np.linspace(.02, 2.55, 34)]; n = 64; v, f, mi = [], [], []
    for r, z in prof:
        for i in range(n): a = i/n*math.tau; q = r*(1+.025*abs(math.sin(a*8))); v.append((q*math.cos(a), q*math.sin(a), z))
    for j in range(len(prof)-1):
        for i in range(n): k = (i+1) % n; f.append(((j+1)*n+i, (j+1)*n+k, j*n+k, j*n+i)); mi.append((i//4) % len(pal))
    o = mesh('balloon', v, f, None, c); [o.data.materials.append(mat('bal'+p, p, .6, sub=.1, far=True)) for p in pal]
    for p, k in zip(o.data.polygons, mi): p.material_index = k
    zb = prof[-1][1]; rb = prof[-1][0]; box((.3, .3, .22), (0, 0, zb-.62), wood('wick', '#a9804f', '#c79f6c', 0), .05, seg=5, col=c); box((.33, .33, .04), (0, 0, zb-.51), WAL(0), .015, col=c)
    for a in range(8): t = a*math.pi/4+.39; tube([(math.cos(t)*rb, math.sin(t)*rb, zb), (math.cos(t)*.17, math.sin(t)*.17, zb-.5)], .006, WAL(2), c, 2)
def plane(c, col='#f6efe4'):
    m = PAINT(col, .8); m2 = PAINT('#dfe6e2', .8); v = [(0, -.2, 0), (0, .14, .0), (-.1, .14, .035), (-.012, .14, .035), (0, .14, -.045), (.1, .14, .035), (.012, .14, .035)]
    o = mesh('plane', v, [(0, 3, 2), (0, 5, 6), (0, 4, 3), (0, 6, 4)], m, c, sm=False); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .002
def rowboat(c, col='#5d8a84'):
    n, k = 22, 9; v, f = [], []
    for i in range(n):
        t = i/(n-1)*2-1; w = .46*(1-abs(t)**2.6)**.7+.012; keel = .02+.2*abs(t)**3; top = .36+.16*abs(t)**2.4
        for j in range(k): a = j/(k-1)*2-1; v.append((t*1.35, w*math.sin(a*1.35)/math.sin(1.35)*(1+.12*abs(a)), keel+(top-keel)*(abs(a)**2.3)))
    for i in range(n-1):
        for j in range(k-1): f.append((i*k+j, (i+1)*k+j, (i+1)*k+j+1, i*k+j+1))
    o = mesh('hull', v, f, PAINT(col, .4), c); o.data.materials.append(OAK(0)); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .035; s.offset = 1; s.material_offset = 1; s2 = o.modifiers.new('u', 'SUBSURF'); s2.levels = s2.render_levels = 1
    for j in (0, k-1): tube([v[i*k+j] for i in range(0, n, 3)], .022, CREAM(), c)
    for x in (-.55, .05, .6): w = .46*(1-abs(x/1.35)**2.6)**.7; box((.17, w*1.85, .025), (x, 0, .27), OAK(1), .008, col=c)
    tube([(-.7, -.5, .5), (.5, .1, .42)], .016, OAK(0), c, 2)
def dock(c, L=4.6, W=1.05):
    r = random.Random(2)
    for k in range(int(L/.17)): box((W+r.uniform(-.03, .03), .155, .04), (r.uniform(-.01, .01), k*.17, 0), wood('dk%d' % (k % 3), ['#9a7d62', '#8a705a', '#a88a6c'][k % 3], ['#b89a7c', '#a78b72', '#c4a686'][k % 3], 0, .8), .012, (r.uniform(-.01, .01), r.uniform(-.008, .008), r.uniform(-.01, .01)), col=c)
    for s in (-1, 1): box((.06, L, .08), (s*(W/2-.12), L/2-.08, -.06), WAL(1), .01, col=c)
    for y in (.1, L*.5, L-.2):
        for s in (-1, 1): cyl(.055, 1.9, (s*(W/2+.02), y, -1.5), WAL(2), .02, col=c); cyl(.062, .03, (s*(W/2+.02), y, .4), CREAM(), .01, col=c)
def lantern_paper(c, glow=5, logo=None):
    m = bpy.data.materials.new('paperglow'); m.use_nodes = True; nt = N(m); b = nt.n['Principled BSDF']; tc = nt.add('ShaderNodeTexCoord'); s = nt.add('ShaderNodeSeparateXYZ'); cr = nt.add('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].color = rgba('#ffb45e'); e[1].color = rgba('#d8733c'); e[0].position = .1; e[1].position = .95
    nt.link(tc.outputs['Generated'], s.inputs[0]); nt.link(s.outputs[2], cr.inputs[0]); col = cr.outputs[0]; b.inputs['Emission Strength'].default_value = glow
    if logo:  # painted on the side that faces you: ink lets less of the light through
        W, H = .214, .206; o = nt.add('ShaderNodeSeparateXYZ'); nt.link(tc.outputs['Object'], o.inputs[0]); uv = nt.add('ShaderNodeCombineXYZ')
        def ma(op, x, y=0, z=0):
            q = nt.add('ShaderNodeMath'); q.operation = op
            for i, v in enumerate((x, y, z)): (nt.link(v, q.inputs[i]) if hasattr(v, 'node') else setattr(q.inputs[i], 'default_value', v))
            return q.outputs[0]
        # round the paper: equal steps along the curve, so the sign is not squeezed at the sides
        ang = ma('ARCTAN2', o.outputs[0], ma('MULTIPLY', o.outputs[1], -1)); nt.link(ma('MULTIPLY_ADD', ang, .150/W, .5), uv.inputs[0]); nt.link(ma('MULTIPLY_ADD', o.outputs[2], 1/W, .5-H/W), uv.inputs[1])
        im = nt.add('ShaderNodeTexImage'); im.image = bpy.data.images.load(f'{HERE}/out/logo-{logo}.png'); im.image.colorspace_settings.name = 'Non-Color'; im.extension = 'CLIP'; nt.link(uv.outputs[0], im.inputs[0])
        mx = nt.add('ShaderNodeMix'); mx.data_type = 'RGBA'; A = [i for i in mx.inputs if i.type == 'RGBA']; nt.link(im.outputs[0], mx.inputs[0]); nt.link(col, A[0]); A[1].default_value = rgba('#4a1f12'); col = [q for q in mx.outputs if q.type == 'RGBA'][0]
        nt.link(ma('MULTIPLY_ADD', im.outputs[0], -glow*.86, glow), b.inputs['Emission Strength'])
    nt.link(col, b.inputs['Base Color']); nt.link(col, b.inputs['Emission Color'])
    lathe([(.105, 0), (.125, .06), (.15, .2), (.155, .3), (.13, .37), (.07, .405), (0, .412)] if not logo else smooth_lantern(), (0, 0, 0), m, 20 if not logo else 72, col=c); cyl(.108, .012, (0, 0, -.006), WAL(0), .004, col=c)
def smooth_lantern():
    """The same outline with softer turns, for the big ones close by."""
    z = np.linspace(0, .412, 40); r = np.interp(z, [0, .06, .2, .3, .37, .405, .412], [.105, .125, .15, .155, .13, .07, .0]); k = np.ones(5)/5; q = np.convolve(np.pad(r, 2, 'edge'), k, 'valid'); q[0], q[-1] = .105, 0; q[-2] = min(q[-2], .055); return [(float(a), float(b)) for a, b in zip(q, z)]
def bench(c, W=1.35):
    for k in range(4): box((W, .085, .028), (0, -.16+k*.1, .43), OAK(0), .01, col=c)
    for k in range(3): box((W, .025, .085), (0, .2+k*.02, .56+k*.115), OAK(0), .01, (-.16, 0, 0), col=c)
    m = PAINT('#3f5f62', .4)
    for s in (-1, 1):
        x = s*(W/2-.14); tube([(x, -.2, 0), (x, -.17, .22), (x, -.19, .41)], .018, m, c); tube([(x, .22, 0), (x, .17, .22), (x, .19, .42), (x, .26, .84)], .018, m, c); tube([(x, -.2, .41), (x, .19, .41)], .018, m, c, 2); tube([(x, .23, .64), (x, .02, .66), (x, -.17, .64), (x, -.19, .41)], .016, m, c)
def lamppost(c, H=2.5, on=2.5):
    m = PAINT('#3f5f62', .4); lathe([(.11, 0), (.11, .06), (.07, .1), (.05, .3), (.032, .4), (.028, H-.4), (.045, H-.36), (.045, H-.33)], (0, 0, 0), m, 28, col=c); lathe([(.055, H-.33), (.1, H-.05), (.1, H-.04), (.05, H-.31)], (0, 0, 0), mat('lglass', '#ffe6b8', .3, emit=on), 6, col=c); lathe([(.13, H-.05), (.12, H-.02), (.05, H+.06), (.02, H+.08), (.018, H+.12), (0, H+.14)], (0, 0, 0), m, 24, col=c)
def ladder(c, H=2.0, W=.4):
    for s in (-1, 1): box((.045, .03, H), (s*W/2, 0, H/2), OAK(2), .008, col=c)
    for k in range(7): cyl(.014, W, (-W/2, 0, .2+k*.27), OAK(0), .003, (0, math.pi/2, 0), 16, c)
def drill(c):
    p = PAINT('#5d8a84', .4); cyl(.034, .17, (-.05, 0, .16), p, .012, (0, math.pi/2, 0), 28, c); cyl(.024, .05, (.12, 0, .16), mat('steel', '#a9b2b4', .3, metal=1), .008, (0, math.pi/2, 0), 24, c); cyl(.006, .09, (.165, 0, .16), mat('steel', '#a9b2b4', .3, metal=1), .001, (0, math.pi/2, 0), 12, c); box((.05, .045, .13), (-.01, 0, .085), PAINT('#3f5f62'), .014, (0, .14, 0), col=c); box((.1, .06, .045), (-.015, 0, .022), p, .012, col=c)
def pot(c, seed=1, col='#b9785c', plant='olive'):
    lathe([(.09, 0), (.13, .2), (.145, .2), (.148, .25), (.125, .25), (.12, .22), (0, .21)], (0, 0, 0), mat('terra'+col, col, .85, bump=.2, noise=20), 32, col=c); r = random.Random(seed)
    pal = {'olive': ('#5f7d57', '#8ba878', '#bccb9d'), 'blossom': ('#d9a3ac', '#efc6c8', '#fbe9e4')}; lm = leafmat('leaf-olive', *pal['olive'])
    for k in range(5): o = leaves(f'olive-pot{seed}{k}', 60, .12, .05, lm, 'leaf', c); o.location = (r.uniform(-.08, .08), r.uniform(-.08, .08), .32+r.uniform(0, .16))
    if plant == 'blossom':
        for k in range(3): o = leaves(f'blossom-pot{seed}{k}', 26, .15, .032, leafmat('leaf-blossom', *pal['blossom']), 'flower', c, .8); o.location = (r.uniform(-.06, .06), r.uniform(-.06, .06), .36+r.uniform(0, .14))
def charpai(c):
    for x in (-.8, .8):
        for y in (-.36, .36): lathe([(.022, 0), (.035, .04), (.026, .1), (.038, .2), (.03, .3), (.042, .42), (.03, .46)], (x, y, 0), WAL(2), 20, col=c)
    for y in (-.36, .36): cyl(.026, 1.6, (-.8, y, .38), OAK(0), .005, (0, math.pi/2, 0), 20, c)
    for x in (-.8, .8): cyl(.026, .72, (x, .36, .38), OAK(1), .005, (math.pi/2, 0, 0), 20, c)
    w, w2 = mat('rope', '#eadfc6', .95), mat('rope2', '#c98f7d', .95)
    for k in range(38): tube([(-.79+k*.0427, -.35, .392), (-.79+k*.0427, 0, .372), (-.79+k*.0427, .35, .392)], .0125, w if k % 6 else w2, c, 4)
    for k in range(17): tube([(-.79, -.34+k*.0425, .394), (0, -.34+k*.0425, .376), (.79, -.34+k*.0425, .394)], .0105, w if k % 4 else w2, c, 4)
def tea(c):
    cyl(.17, .012, (0, 0, 0), BRASS(), .005, col=c); lathe([(.05, .012), (.075, .04), (.078, .08), (.05, .12), (.03, .128), (.032, .135), (.01, .15), (.012, .165), (0, .17)], (-.04, .03, 0), PAINT('#5d8a84', .25), 32, col=c); tube([(.03, .03, .06), (.07, .03, .08), (.09, .03, .12)], [.014, .01, .007], PAINT('#5d8a84', .25), c); tube([(-.11, .03, .1), (-.16, .03, .09), (-.15, .03, .05), (-.1, .03, .045)], .006, PAINT('#5d8a84', .25), c)
    for x, y in ((.08, -.06), (0, -.1)): lathe([(.022, .012), (.03, .05), (.028, .05), (.02, .02), (0, .02)], (x, y, 0), PAINT('#f0dcd6', .25), 24, col=c)
def house(c, W, H, D, col, trim='#f4ecdf', door='#5d8a84', seed=1, lit=True, floors=2):
    r = random.Random(seed); w = mat('wall'+col, col, .9, col2=None, bump=.12, noise=6); t = mat('trim'+trim, trim, .8); box((W, D, H), (0, D/2, H/2), w, .03, col=c); box((W+.14, D+.1, .1), (0, D/2-.02, H+.02), t, .03, col=c); box((W+.04, D, .3), (0, D/2, H+.2), w, .02, col=c); box((W+.12, D+.08, .06), (0, D/2-.01, H+.36), t, .02, col=c)
    fh = H/floors; g = mat('glow', '#ffc27a', .5, emit=1.15 if lit else .3); dk = mat('winoff', '#5b7478', .25, coat=.6)
    def win(x, z, ww, hh, on):
        a = [(-ww/2, 0), (ww/2, 0), (ww/2, hh*.7)]+[(ww/2*math.cos(q), hh*.7+ww/2*math.sin(q)*.8) for q in np.linspace(0, math.pi, 12)[1:-1]]+[(-ww/2, hh*.7)]
        o = prism([(p*1.22, q*1.1-.03) for p, q in a], .05, t, c, -.035); o.location = (x, 0, z); o = prism(a, .03, g if on else dk, c, -.045); o.location = (x, 0, z); box((.018, .02, hh*.98), (x, -.055, z+hh*.52), t, .003, col=c); box((ww, .02, .018), (x, -.055, z+hh*.45), t, .003, col=c); box((ww*1.35, .12, .035), (x, -.05, z-.04), t, .01, col=c)
        for s in (-1, 1): o = box((ww*.42, .025, hh*.8), (x+s*ww*.86, -.05, z+hh*.38), PAINT(door, .5), .006, (0, 0, s*.25), col=c)
    a = [(-.36, 0), (.36, 0), (.36, 1.35)]+[(.36*math.cos(q), 1.35+.36*math.sin(q)) for q in np.linspace(0, math.pi, 14)[1:-1]]+[(-.36, 1.35)]; dx = r.choice([-1, 1])*W*.2
    o = prism([(p*1.2, q*1.045) for p, q in a], .08, t, c, -.05); o.location = (dx, 0, 0); o = prism(a, .04, PAINT(door, .45), c, -.07); o.location = (dx, 0, .02); box((.012, .02, 1.6), (dx, -.075, .85), t, .002, col=c)
    for s in (-1, 1):
        for z in (.35, .95): box((.24, .015, .42), (dx+s*.17, -.074, z), PAINT(door, .3), .02, col=c)
        ball(.022, (dx+s*.045, -.09, .85), BRASS(), col=c)
    win(-dx*1.15, .95, .5, .85, True)
    for f_ in range(1, floors):
        z = f_*fh; box((W*.86, .55, .08), (0, -.24, z+.02), t, .02, col=c)
        for k in range(int(W*.86/.105)): lathe([(.018, 0), (.03, .1), (.016, .2), (.03, .32), (.018, .42)], (-W*.43+.05+k*.105, -.47, z+.06), t, 10, col=c)
        box((W*.86, .07, .05), (0, -.47, z+.5), t, .015, col=c)
        for s in (-1, 1): win(s*W*.24, z+.55, .46, .9, r.random() > .35)
    cyl(.3, .55, (W*.25, D*.6, H+.4), PAINT('#8fb0b6', .6), .06, col=c)
def bulbs(a, b, n=12, sag=.5, r=.032, e=14, wire='#4a4a44'):
    a, b = Vector(a), Vector(b); P = lambda t: a.lerp(b, t)-Vector((0, 0, sag*4*t*(1-t))); tube([tuple(P(t)) for t in np.linspace(0, 1, 9)], .005, mat('wire', wire, .7)); m = mat('sbulb', '#ffc878', .4, emit=e)
    for k in range(1, n): p = P(k/n); ball(r, (p.x, p.y, p.z-.05), m, (1, 1, 1.2), 2); cyl(.013, .035, (p.x, p.y, p.z-.02), mat('wire', wire, .7), .002, n=10)
def bunting(a, b, n=14, sag=.35, pal=('#e3bdb2', '#f4ecdf', '#a9c3b5', '#b8cfd8')):
    a, b = Vector(a), Vector(b); P = lambda t: a.lerp(b, t)-Vector((0, 0, sag*4*t*(1-t))); tube([tuple(P(t)) for t in np.linspace(0, 1, 9)], .006, CREAM())
    for k in range(n): p, q = P((k+.12)/n), P((k+.88)/n); m = (p+q)/2-Vector((0, .02*(k % 2), .2)); o = mesh('flag', [tuple(p), tuple(q), tuple(m)], [(0, 1, 2)], mat('flag'+pal[k % len(pal)], pal[k % len(pal)], .85), sm=False); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .004
def gradcap(c):
    m = mat('felt', '#35525a', .9, bump=.1, noise=80); lathe([(.1, 0), (.105, .07), (.09, .085), (0, .09)], (0, 0, 0), m, 32, col=c); box((.3, .3, .012), (0, 0, .092), m, .004, (0, 0, .78), col=c); ball(.012, (0, 0, .102), BRASS(), col=c); tube([(0, 0, .102), (.1, -.09, .1), (.135, -.12, .06), (.137, -.122, .0)], .004, BRASS(), c); lathe([(.006, .0), (.015, -.05), (0, -.05)][::-1], (.137, -.122, .0), BRASS(), 12, col=c)
