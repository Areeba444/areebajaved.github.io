# The shared world: valley, lake, mountains, sky, trees, grass and flowers.
import bpy, math, random, time, sys, os
import numpy as np
from mathutils import Vector, Matrix, Euler
R = random.Random(7)
HERE = os.path.dirname(os.path.abspath(__file__))
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)
def rgba(h): return (*lin(h), 1)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear(); COLS.clear()
MATS, COLS = {}, {}
HAZE = {'c': '#cfe0e2', 'near': 40, 'far': 420, 'max': .75}

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
def link(o, col=None):
    (col or bpy.context.scene.collection).objects.link(o); return o
def mesh(name, v, f, m=None, col=None, sm=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], [tuple(int(i) for i in q) for q in f]); me.update()
    o = bpy.data.objects.new(name, me)
    if m: me.materials.append(m)
    if sm: smooth(o)
    if col is not False: link(o, col)
    return o

# ---------- noise
_p = np.random.RandomState(3).rand(256, 256)
def vn(x, y):
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x-xi, y-yi
    fx, fy = fx*fx*(3-2*fx), fy*fy*(3-2*fy); g = lambda a, b: _p[a & 255, b & 255]
    return (g(xi, yi)*(1-fx)+g(xi+1, yi)*fx)*(1-fy)+(g(xi, yi+1)*(1-fx)+g(xi+1, yi+1)*fx)*fy
def fbm(x, y, o=4):
    s, a = 0, .5
    for i in range(o): s = s+a*vn(x*2**i+i*17.3, y*2**i+i*9.1); a *= .5
    return s
def st(a, b, x): x = np.clip((x-a)/(b-a), 0, 1); return x*x*(3-2*x)

# ---------- materials
class N:
    def __init__(s, m): s.t = m.node_tree; s.n = s.t.nodes; s.l = s.t.links
    def add(s, k, **p):
        n = s.n.new(k)
        for a, b in p.items():
            if a.startswith('i_'): n.inputs[a[2:].replace('_', ' ')].default_value = b
            else: setattr(n, a, b)
        return n
    def link(s, a, b): s.l.new(a, b)
def haze(nt, shader):
    cd = nt.add('ShaderNodeCameraData'); mr = nt.add('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value = HAZE['near']; mr.inputs['From Max'].default_value = HAZE['far']; mr.inputs['To Max'].default_value = HAZE['max']
    nt.link(cd.outputs['View Distance'], mr.inputs['Value'])
    e = nt.add('ShaderNodeEmission'); e.inputs['Color'].default_value = rgba(HAZE['c']); mx = nt.add('ShaderNodeMixShader')
    nt.link(mr.outputs['Result'], mx.inputs[0]); nt.link(shader, mx.inputs[1]); nt.link(e.outputs[0], mx.inputs[2]); return mx.outputs[0]
def mat(name, col, rough=.6, sub=0, col2=None, noise=4, metal=0, coat=0, emit=0, far=False, bump=0):
    k = (name, col, col2)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = N(m); b = nt.n['Principled BSDF']
    b.inputs['Base Color'].default_value = rgba(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if sub: b.inputs['Subsurface Weight'].default_value = sub; b.inputs['Subsurface Radius'].default_value = (.08, .05, .04)
    if emit: b.inputs['Emission Color'].default_value = rgba(col); b.inputs['Emission Strength'].default_value = emit
    if col2 or bump:
        tc = nt.add('ShaderNodeTexCoord'); nz = nt.add('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = noise; nz.inputs['Detail'].default_value = 4
        nt.link(tc.outputs['Object'], nz.inputs['Vector'])
        if col2:
            cr = nt.add('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .35; cr.color_ramp.elements[1].position = .65
            cr.color_ramp.elements[0].color = rgba(col); cr.color_ramp.elements[1].color = rgba(col2)
            nt.link(nz.outputs[0], cr.inputs[0]); nt.link(cr.outputs[0], b.inputs['Base Color'])
        if bump:
            bp = nt.add('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; nt.link(nz.outputs[0], bp.inputs['Height']); nt.link(bp.outputs[0], b.inputs['Normal'])
    if far: nt.link(haze(nt, b.outputs[0]), nt.n['Material Output'].inputs[0])
    MATS[k] = m; return m
def leafmat(name, a, b, c, far=True, trans=.35):
    k = (name, a, b, c)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = N(m); p = nt.n['Principled BSDF']; p.inputs['Roughness'].default_value = .55; p.inputs['Specular IOR Level'].default_value = .25
    g = nt.add('ShaderNodeNewGeometry'); oi = nt.add('ShaderNodeObjectInfo'); mth = nt.add('ShaderNodeMath'); mth.operation = 'MULTIPLY_ADD'; mth.inputs[1].default_value = .6
    ob = nt.add('ShaderNodeMath'); ob.operation = 'MULTIPLY'; ob.inputs[1].default_value = .4
    nt.link(oi.outputs['Random'], ob.inputs[0]); nt.link(g.outputs['Random Per Island'], mth.inputs[0]); nt.link(ob.outputs[0], mth.inputs[2])
    cr = nt.add('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].color = rgba(a); e[1].color = rgba(c); q = e.new(.5); q.color = rgba(b)
    nt.link(mth.outputs[0], cr.inputs[0]); nt.link(cr.outputs[0], p.inputs['Base Color'])
    t = nt.add('ShaderNodeBsdfTranslucent'); nt.link(cr.outputs[0], t.inputs[0]); mx = nt.add('ShaderNodeMixShader'); mx.inputs[0].default_value = trans
    nt.link(p.outputs[0], mx.inputs[1]); nt.link(t.outputs[0], mx.inputs[2]); out = mx.outputs[0]
    if far: out = haze(nt, out)
    nt.link(out, nt.n['Material Output'].inputs[0]); MATS[k] = m; return m

# ---------- shapes
def box(sz, loc=(0, 0, 0), m=None, bev=.02, rot=(0, 0, 0), seg=4, col=None):
    x, y, z = [s/2 for s in sz]; v = [(a*x, b*y, c*z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    o = mesh('box', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, col)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, min(sz)*.49); b.segments = seg; b.harden_normals = False
    o.location = loc; o.rotation_euler = rot; return o
def lathe(prof, loc=(0, 0, 0), m=None, n=40, rot=(0, 0, 0), scale=1, col=None):
    v, f = [], []
    for r, z in prof:
        for i in range(n): a = i/n*math.tau; v.append((r*math.cos(a), r*math.sin(a), z))
    for j in range(len(prof)-1):
        for i in range(n): k = (i+1) % n; f.append((j*n+i, j*n+k, (j+1)*n+k, (j+1)*n+i))
    if prof[0][0] > 1e-4: f.append(tuple(range(n-1, -1, -1)))
    if prof[-1][0] > 1e-4: f.append(tuple((len(prof)-1)*n+i for i in range(n)))
    o = mesh('lathe', v, f, m, col); o.location = loc; o.rotation_euler = rot; o.scale = (scale,)*3; return o
def cyl(r, h, loc=(0, 0, 0), m=None, bev=.01, rot=(0, 0, 0), n=40, col=None):
    b = min(bev, r*.45, h*.45); p = [(r-b*(1-math.sin(t)), b*(1-math.cos(t))) for t in np.linspace(0, math.pi/2, 5)]
    return lathe(p+[(a, h-z) for a, z in reversed(p)], loc, m, n, rot, col=col)
def ball(r, loc=(0, 0, 0), m=None, sc=(1, 1, 1), sub=3, col=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc); o = bpy.context.object; o.scale = sc; smooth(o)
    if m: o.data.materials.append(m)
    if col:
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o)
    return o
def tube(pts, rad, m=None, col=None, res=10):
    c = bpy.data.curves.new('tube', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 4; c.resolution_u = res; c.use_fill_caps = True
    s = c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); rad = rad if hasattr(rad, '__len__') else [rad]*len(pts)
    for b, p, r in zip(s.bezier_points, pts, rad): b.co = p; b.radius = r; b.handle_left_type = b.handle_right_type = 'AUTO'
    o = bpy.data.objects.new('tube', c)
    if m: c.materials.append(m)
    link(o, col); return o
def text(s, loc, size, m, rot=(math.pi/2, 0, 0), depth=.006, font=None, align='CENTER'):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.extrude = depth; c.align_x = align; c.align_y = 'CENTER'; c.bevel_depth = depth*.3
    if font: c.font = bpy.data.fonts.load(font, check_existing=True)
    c.materials.append(m); o = link(bpy.data.objects.new('t', c)); o.location = loc; o.rotation_euler = rot; return o
def group(name, build):
    if name not in COLS:
        c = bpy.data.collections.new(name); build(c); COLS[name] = c
    return COLS[name]
def put(col, loc, rz=0, s=1, rx=0, ry=0):
    o = bpy.data.objects.new(col.name, None); o.instance_type = 'COLLECTION'; o.instance_collection = col; o.location = loc; o.rotation_euler = (rx, ry, rz); o.scale = (s,)*3 if not hasattr(s, '__len__') else s
    return link(o)

# ---------- plants
def leaves(name, n, rad, size, m, shape='leaf', col=None, shell=.35):
    v, f = [], []; r = random.Random(hash(name) % 999)
    for i in range(n):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); p = d*rad*(shell+(1-shell)*r.random()**.5)
        q = (d+Vector((r.uniform(-.7, .7), r.uniform(-.7, .7), r.uniform(-.3, .9)))).normalized().to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(r.uniform(0, 6.28), 3, 'Z')
        s = size*r.uniform(.7, 1.25); b = len(v)
        if shape == 'leaf': pts = [(-1, 0, 0), (-.45, .42, .1), (.3, .4, .1), (1, 0, -.08), (.3, -.4, .1), (-.45, -.42, .1)]; fs = [(0, 1, 2, 3), (0, 3, 4, 5)]
        else:
            pts = [(0, 0, -.12)]; fs = []
            for k in range(5):
                a = k*1.2566; c, t = math.cos(a), math.sin(a); j = len(pts)
                pts += [(c*.55-t*.38, t*.55+c*.38, .08), (c*1.0, t*1.0, .16), (c*.55+t*.38, t*.55-c*.38, .08)]; fs.append((0, j+2, j+1, j))
        v += [p+q @ (Vector(x)*s) for x in pts]; f += [tuple(b+i for i in g) for g in fs]
    return mesh(name, v, f, m, col, sm=False)
BARK = lambda: mat('bark', '#6a5244', .85, col2='#8a6f5c', noise=9, far=True, bump=.35)
def tree(kind, seed=1, h=4.2, spread=1.0):
    """A stylised tree: curved trunk, a few branches, a canopy made of leaf puffs."""
    pal = {'green': ('#4f7a4a', '#7fa565', '#a9c481'), 'autumn': ('#c2855a', '#dcae7a', '#f0d6a8'), 'blossom': ('#d9a3ac', '#efc6c8', '#fbe9e4'), 'olive': ('#5f7d57', '#8ba878', '#bccb9d')}[kind]
    def build(c):
        r = random.Random(seed*31); bk = BARK(); lm = leafmat('leaf-'+kind, *pal)
        puff = [leaves(f'{kind}{seed}{i}', 170 if kind != 'blossom' else 300, .62, .115 if kind != 'blossom' else .05, lm, 'leaf' if kind != 'blossom' else 'flower', c) for i in range(3)]
        lean = r.uniform(-.25, .25); top = Vector((lean*2, r.uniform(-.2, .2), h*.52))
        tube([(0, 0, -.2), (lean*.3, 0, h*.18), (lean*1.2, 0, h*.36), tuple(top)], [.26, .17, .15, .1], bk, c)
        for k in range(5): a = k*1.26+r.random(); tube([(0, 0, .22), (math.cos(a)*.25, math.sin(a)*.25, .04), (math.cos(a)*.5, math.sin(a)*.5, -.08)], [.1, .08, .02], bk, c)
        heads = []
        for k in range(8):
            a = k/8*math.tau*1.0+r.uniform(-.3, .3); e = r.uniform(.9, 1.75)*spread; z = h*r.uniform(.55, .82); p = Vector((top.x+math.cos(a)*e, math.sin(a)*e, z)); heads.append((p, r.uniform(.75, 1.0)))
            s = Vector((lean*1.1, 0, h*r.uniform(.33, .46))); mid = (s+p)/2+Vector((0, 0, .18)); tube([tuple(s), tuple(mid), tuple(p)], [.085, .06, .02], bk, c)
        heads += [(Vector((top.x, 0, h*.86)), 1.15), (Vector((top.x+.6*spread, .2, h*.95)), .9), (Vector((top.x-.6*spread, -.1, h*.93)), .95)]
        for p, s in heads:
            for j in range(17):
                d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .8))).normalized()*s*r.uniform(.35, .95); o = bpy.data.objects.new('p', puff[j % 3].data); o.location = p+d; o.rotation_euler = (r.random()*6, r.random()*6, r.random()*6); o.scale = (r.uniform(.6, .95)*s,)*3; c.objects.link(o)
        for q in puff: q.location = heads[0][0]
    return group(f'tree-{kind}-{seed}-{spread}', build)
def grassclump(i, pal=('#5d7f4b', '#86a463', '#b4c486')):
    def build(c):
        r = random.Random(i); v, f = [], []
        for k in range(46):
            a, d = r.random()*6.28, r.random()**.6*.16; x, y = math.cos(a)*d, math.sin(a)*d; hh = r.uniform(.1, .26); w = r.uniform(.004, .008); la, lb = r.uniform(-.09, .09), r.uniform(-.09, .09); t = r.random()*3.14; cx, cy = math.cos(t)*w, math.sin(t)*w; b = len(v)
            v += [(x-cx, y-cy, 0), (x+cx, y+cy, 0), (x+la*.35-cx*.8, y+lb*.35-cy*.8, hh*.55), (x+la*.35+cx*.8, y+lb*.35+cy*.8, hh*.55), (x+la, y+lb, hh)]; f += [(b, b+1, b+3, b+2), (b+2, b+3, b+4)]
        mesh('g', v, f, leafmat('grass'+pal[0], *pal, trans=.3), c)
    return group(f'grass{i}{pal[0]}', build)
def daisy(i=0, petal='#fbf6ee', eye='#e8b95a', n=13, r=.045, h=.24):
    def build(c):
        rr = random.Random(i); st_ = leafmat('stem', '#5d7f4b', '#6f9056', '#86a463'); v, f = [], []
        lx, ly = rr.uniform(-.05, .05), rr.uniform(-.05, .05); top = Vector((lx, ly, h)); tube([(0, 0, 0), (lx*.4, ly*.4, h*.5), tuple(top)], [.004, .0035, .003], st_, c, 6)
        q = Euler((rr.uniform(-.9, -.1), rr.uniform(-.4, .4), 0)).to_matrix().inverted()
        q = Euler((rr.uniform(.2, .9), rr.uniform(-.4, .4), 0)).to_matrix()
        for k in range(n):
            a = k/n*math.tau; c_, s_ = math.cos(a), math.sin(a); b = len(v)
            for x, y, z in [(.25, -.09, 0), (.75, -.17, .06), (1, 0, .02), (.75, .17, .06), (.25, .09, 0)]: v.append(top+q @ (Vector((x*c_-y*s_, x*s_+y*c_, z))*r))
            f += [(b, b+1, b+2, b+3, b+4)]
        mesh('petal', v, f, leafmat('petal'+petal, petal, petal, petal, trans=.25), c); e = ball(r*.32, top+q @ Vector((0, 0, r*.05)), mat('eye'+eye, eye, .8, bump=.6, noise=90), (1, 1, .55), 2, c); e.rotation_euler = q.to_euler()
    return group(f'daisy{i}{petal}{r}', build)
def sunflower(i=0, h=.95):
    def build(c):
        rr = random.Random(i+50); g = leafmat('sfstem', '#56774a', '#6a8c56', '#86a463'); lean = rr.uniform(-.08, .08); top = Vector((lean, -.03, h)); tube([(0, 0, 0), (lean*.2, .01, h*.5), tuple(top)], [.014, .012, .01], g, c)
        q = Euler((rr.uniform(.9, 1.25), rr.uniform(-.3, .3), 0)).to_matrix(); v, f = [], []
        for ring, (n, L, z) in enumerate([(17, .15, .0), (15, .13, .012)]):
            for k in range(n):
                a = (k+ring*.5)/n*math.tau; c_, s_ = math.cos(a), math.sin(a); b = len(v); l = L*rr.uniform(.88, 1.08)
                for x, y, zz in [(.05, -.012, 0), (.5*l+.05, -.024, .012), (l, 0, rr.uniform(-.01, .02)), (.5*l+.05, .024, .012), (.05, .012, 0)]: v.append(top+q @ Vector((x*c_-y*s_, x*s_+y*c_, zz+z)))
                f.append((b, b+1, b+2, b+3, b+4))
        mesh('sfp', v, f, leafmat('sfpetal', '#e0a94f', '#efc56f', '#f6dc9c', trans=.3), c); e = ball(.066, top+q @ Vector((0, 0, .008)), mat('sfeye', '#5a4032', .9, col2='#7b5a42', noise=60, bump=.8), (1, 1, .38), 3, c); e.rotation_euler = q.to_euler()
        for k in range(4):
            z = h*(.25+.15*k); a = k*2.4+rr.random(); o = leaves(f'sfl{i}{k}', 1, .001, .13, g, 'leaf', c); o.location = (math.cos(a)*.1, math.sin(a)*.1, z)
    return group(f'sunflower{i}', build)

# ---------- valley
def height(x, y, kind='lake'):
    n = fbm(x*.11+5, y*.11+3, 3)-.44
    if kind == 'lake':
        near = -1.35*st(6.6, 13.2, y+x*.05+n*2.2)+n*.3*st(2, 7, y); far = 2.2*st(70, 84, y+n*16)+ st(84, 170, y)*(9+n*20)
        return np.where(y < 45, near, -1.35+far)
    if kind == 'meadow': return n*.5*st(3, 9, y)+st(18, 80, y)*(3+n*9)+st(80, 170, y)*(6+n*16)
    return n*.0*y
def valley(kind='lake', g=('#7f9b5c', '#a7b978'), size=240):
    ys = np.concatenate([np.linspace(-3, 14, 60), np.geomspace(14.4, 230, 90)]); xs = np.sinh(np.linspace(-3.6, 3.6, 150))*9
    X, Y = np.meshgrid(xs, ys); Z = height(X, Y, kind); V = np.stack([X, Y, Z], -1).reshape(-1, 3); w = len(xs)
    i, j = np.meshgrid(np.arange(w-1), np.arange(len(ys)-1)); a = (j*w+i).ravel(); F = np.stack([a, a+1, a+w+1, a+w], 1)
    mesh('valley', V, F, mat('meadow', g[0], .95, col2=g[1], noise=.35, far=True))
def mountains(layers=(('#7fa0a0', 190, 46, 1), ('#94b1b4', 260, 78, 2), ('#aec6cb', 340, 112, 3)), snow=True):
    for c, y0, hh, sd in layers:
        xs, ys = np.linspace(-420, 420, 260), np.linspace(0, 120, 46); X, Y = np.meshgrid(xs, ys)
        ridge = 1-np.abs(fbm(X*.012+sd*31, Y*.012+sd*7, 5)*2-.95); Z = st(0, 70, Y)*hh*(.35+.95*ridge*fbm(X*.006+sd*9, Y*0+sd, 2)*1.6); Z = Z*(1-.15*st(90, 120, Y))+fbm(X*.06, Y*.06, 3)*4
        w = len(xs); i, j = np.meshgrid(np.arange(w-1), np.arange(len(ys)-1)); a = (j*w+i).ravel()
        mesh('mt', np.stack([X, Y+y0, Z-4], -1).reshape(-1, 3), np.stack([a, a+1, a+w+1, a+w], 1), mat('mt'+c, c, .95, col2=None, far=True))
def lake(col='#8fb9bf', z=-.5):
    m = bpy.data.materials.new('water'); m.use_nodes = True; nt = N(m); b = nt.n['Principled BSDF']; b.inputs['Base Color'].default_value = rgba(col); b.inputs['Roughness'].default_value = .07; b.inputs['Specular IOR Level'].default_value = .6
    tc = nt.add('ShaderNodeTexCoord'); mp = nt.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.5, 1.7, 1); nz = nt.add('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.4; nz.inputs['Detail'].default_value = 3; bp = nt.add('ShaderNodeBump'); bp.inputs['Strength'].default_value = .10; bp.inputs['Distance'].default_value = .3
    nt.link(tc.outputs['Object'], mp.inputs[0]); nt.link(mp.outputs[0], nz.inputs['Vector']); nt.link(nz.outputs[0], bp.inputs['Height']); nt.link(bp.outputs[0], b.inputs['Normal'])
    mesh('lake', [(-300, 6, z), (300, 6, z), (300, 110, z), (-300, 110, z)], [(0, 1, 2, 3)], m)
def cloud(loc, s=1, seed=1, col='#fdf3ea'):
    r = random.Random(seed); m = mat('cloud'+col, col, 1, emit=.42); o0 = None; objs = []
    for k in range(13): t = k/12*2-1; rad = (1-abs(t)**1.6*.75)*r.uniform(.75, 1.1); objs.append(ball(rad*s*4, (loc[0]+t*s*11, loc[1]+r.uniform(-2, 2)*s, loc[2]+rad*s*2.2+r.uniform(-.4, .8)*s), None, (1, 1, .82), 3))
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.object
    rm = o.modifiers.new('r', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = .55*s; sm = o.modifiers.new('s', 'SMOOTH'); sm.iterations = 6
    tx = bpy.data.textures.new('c', 'CLOUDS'); tx.noise_scale = 2.6*s; d = o.modifiers.new('d', 'DISPLACE'); d.texture = tx; d.strength = 1.5*s; sm2 = o.modifiers.new('s2', 'SMOOTH'); sm2.iterations = 3
    o.data.materials.clear(); o.data.materials.append(m); smooth(o); rm.use_smooth_shade = True; return o
def sky(top='#8fb8d0', mid='#c4dbe0', low='#f6e3d2', strength=1.0, midpos=.16):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = N(w); bg = nt.n['Background']; bg.inputs[1].default_value = strength
    tc = nt.add('ShaderNodeTexCoord'); s = nt.add('ShaderNodeSeparateXYZ'); cr = nt.add('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = .0; e[0].color = rgba(low); e[1].position = .55; e[1].color = rgba(top); q = e.new(midpos); q.color = rgba(mid)
    nt.link(tc.outputs['Generated'], s.inputs[0]); nt.link(s.outputs[2], cr.inputs[0]); nt.link(cr.outputs[0], bg.inputs[0])
def sun(col='#ffe2bd', e=3.6, el=34, az=-55, soft=2.5):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = e; l.color = lin(col); l.angle = math.radians(soft); o = link(bpy.data.objects.new('sun', l))
    d = Vector((math.sin(math.radians(az)), math.cos(math.radians(az))*-.55, math.tan(math.radians(el)))).normalized(); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
def area(loc, target, e, size, col='#ffffff'):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = lin(col); o = link(bpy.data.objects.new('a', l)); o.location = loc; o.rotation_euler = (Vector(loc)-Vector(target)).to_track_quat('Z', 'Y').to_euler(); return o
def camera(loc=(0, 0, 1.45), look=(0, 10, 1.55), lens=33, f=None, focus=5):
    c = bpy.data.cameras.new('cam'); c.lens = lens; o = link(bpy.data.objects.new('cam', c)); o.location = loc; o.rotation_euler = (Vector(loc)-Vector(look)).to_track_quat('Z', 'Y').to_euler(); bpy.context.scene.camera = o; c.clip_end = 1500
    if f: c.dof.use_dof = True; c.dof.aperture_fstop = f; c.dof.focus_distance = focus
    return o
def scatter(cols, n, xr, yr, keep=lambda x, y: True, kind='lake', s=(.8, 1.3), seed=1, z=0):
    r = random.Random(seed); k = 0
    while k < n:
        y = yr[0]+(yr[1]-yr[0])*r.random()**1.5; x = r.uniform(*xr)*(.35+y*.12); k += 1
        if not keep(x, y): continue
        put(cols[r.randrange(len(cols))], (x, y, float(height(np.array(x), np.array(y), kind))+z), r.random()*6.28, r.uniform(*s))
def render(path, w=1920, h=1080, samples=40, transparent=False, exposure=0, look='AgX - Medium High Contrast'):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 2; s.cycles.transmission_bounces = 3; s.cycles.transparent_max_bounces = 6; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 4
    s.render.resolution_x = w; s.render.resolution_y = h; s.render.film_transparent = transparent; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure; s.render.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); print('DONE', path, round(time.time()-t), 's', flush=True)

# ---------- the film set: the camera and her place never change, only the world does
HER = (1.8, 4.2); CAM = (0, 0, 1.12)
def her(shadow_only=True, z=0, skirt=True):
    m = bpy.data.materials.new('her'); m.use_nodes = True; nt = N(m); im = nt.add('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(HERE, 'her.png'), check_existing=True)
    tr = nt.add('ShaderNodeBsdfTransparent'); mx = nt.add('ShaderNodeMixShader'); nt.link(im.outputs['Alpha'], mx.inputs[0]); nt.link(tr.outputs[0], mx.inputs[1])
    if shadow_only: nt.link(nt.n['Principled BSDF'].outputs[0], mx.inputs[2])
    else: e = nt.add('ShaderNodeEmission'); nt.link(im.outputs['Color'], e.inputs[0]); nt.link(e.outputs[0], mx.inputs[2])
    nt.link(mx.outputs[0], nt.n['Material Output'].inputs[0])
    H = 1.72; h = H*2374/2247; w = H*1588/2247; o = mesh('her', [(-w/2, 0, -H*62/2247), (w/2, 0, -H*62/2247), (w/2, 0, h-H*62/2247), (-w/2, 0, h-H*62/2247)], [(0, 1, 2, 3)], m, sm=False)
    uv = o.data.uv_layers.new(); [setattr(uv.data[i], 'uv', p) for i, p in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)])]
    o.location = (*HER, z); o.visible_camera = not shadow_only; o.visible_glossy = False; o.visible_diffuse = False
    if not skirt: o.visible_shadow = False; return o
    b = ball(.34, (HER[0], HER[1]+.05, z+.12), mat('skirt', '#a9b99a'), (1, .7, .5)); b.visible_camera = False; b.visible_glossy = False
    return o
def rig(f=5.6): return camera(CAM, (0, 10, CAM[2]), 32, f, 4.9)
def aux(path, w=960, h=540):
    """Depth in red, plants in green, water in blue: lets the page move the picture like a real place."""
    m = bpy.data.materials.new('aux'); m.use_nodes = True; nt = N(m); cd = nt.add('ShaderNodeCameraData'); oi = nt.add('ShaderNodeObjectInfo')
    d = nt.add('ShaderNodeMath'); d.operation = 'DIVIDE'; d.inputs[0].default_value = 2.0; nt.link(cd.outputs['View Z Depth'], d.inputs[1])
    g = nt.add('ShaderNodeMath'); g.operation = 'COMPARE'; g.inputs[1].default_value = 1; g.inputs[2].default_value = .1; b = nt.add('ShaderNodeMath'); b.operation = 'COMPARE'; b.inputs[1].default_value = 2; b.inputs[2].default_value = .1
    nt.link(oi.outputs['Object Index'], g.inputs[0]); nt.link(oi.outputs['Object Index'], b.inputs[0]); c = nt.add('ShaderNodeCombineXYZ'); nt.link(d.outputs[0], c.inputs[0]); nt.link(g.outputs[0], c.inputs[1]); nt.link(b.outputs[0], c.inputs[2])
    e = nt.add('ShaderNodeEmission'); nt.link(c.outputs[0], e.inputs[0]); nt.link(e.outputs[0], nt.n['Material Output'].inputs[0])
    for o in bpy.data.objects:
        k = o.name.split('.')[0]; dn = o.data.name if o.data else ''
        o.pass_index = 2 if k == 'lake' else 1 if (dn.split('.')[0] in ('g', 'petal', 'sfp') or dn.startswith(('green', 'olive', 'autumn', 'blossom', 'sfl'))) else 0
    s = bpy.context.scene; bpy.context.view_layer.material_override = m; w0 = s.world; nw = bpy.data.worlds.new('k'); nw.use_nodes = True; nw.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); s.world = nw
    s.render.engine = 'CYCLES'; s.render.image_settings.file_format = 'PNG'; dof = s.camera.data.dof.use_dof; s.camera.data.dof.use_dof = False; s.cycles.samples = 4; s.cycles.max_bounces = 0; s.cycles.use_denoising = False; s.render.resolution_x = w; s.render.resolution_y = h; s.view_settings.view_transform = 'Raw'; s.view_settings.look = 'None'; s.view_settings.exposure = 0; s.render.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); print('AUX', path, round(time.time()-t), 's', flush=True)
    bpy.context.view_layer.material_override = None; s.world = w0; s.camera.data.dof.use_dof = dof
def go(name, scene, exposure=0):
    q = sys.argv[1] if len(sys.argv) > 1 else 'draft'; scene()
    render(f'{HERE}/out/{name}.png', *((960, 540, 16) if q == 'draft' else (1920, 1080, 44)), exposure=exposure)
    if q != 'draft' or 'aux' in sys.argv: aux(f'{HERE}/out/{name}-aux.png')
