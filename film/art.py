# The things that open: banner, book, covers, chalkboard, envelope. Flat, front-on, on a clear background.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from shop import *
def picmat(name, img, bump=None, rough=.85, alpha=True, strength=.35):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = N(m); p = nt.n['Principled BSDF']; p.inputs['Roughness'].default_value = rough; p.inputs['Specular IOR Level'].default_value = .25; t = nt.add('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{HERE}/{img}', check_existing=True); nt.link(t.outputs[0], p.inputs['Base Color'])
    if alpha: nt.link(t.outputs[1], p.inputs['Alpha'])
    if bump: b = nt.add('ShaderNodeTexImage'); b.image = bpy.data.images.load(f'{HERE}/{bump}', check_existing=True); b.image.colorspace_settings.name = 'Non-Color'; bp = nt.add('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = .02; nt.link(b.outputs[0], bp.inputs['Height']); nt.link(bp.outputs[0], p.inputs['Normal'])
    return m
def grid(fn, nu, nv, m, inset=0, name='grid'):
    v = [fn(i/nu, j/nv) for j in range(nv+1) for i in range(nu+1)]; f = [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; o = mesh(name, v, f, m); uv = o.data.uv_layers.new()
    for l in o.data.loops: k = l.vertex_index; uv.data[l.index].uv = (inset+(1-2*inset)*(k % (nu+1))/nu, (k//(nu+1))/nv)
    return o
def shoot(path, w, h, scale, cx=0, cz=0, samples=40, exposure=.25, amb=.55, tint='#ffffff'):
    """Front view: x to the right, z up, camera at -y."""
    c = bpy.data.cameras.new('cam'); c.type = 'ORTHO'; c.ortho_scale = scale; o = link(bpy.data.objects.new('cam', c)); o.location = (cx, -20, cz); o.rotation_euler = (math.pi/2, 0, 0); bpy.context.scene.camera = o; wd = bpy.data.worlds.new('w'); bpy.context.scene.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = rgba(tint); wd.node_tree.nodes['Background'].inputs[1].default_value = amb
    render(f'{HERE}/out/{path}.png', w, h, samples, True, exposure)
WBAN, HBAN = 3.0, 1.86
def banner(part):
    reset(); pm = picmat('parch', 'tex-banner.png', 'tex-banner-b.png'); wv = lambda u, v: .045*math.sin(u*7+v*1.5)+.03*math.sin(u*13+1-v*3)*(v)+.06*(2*u-1)**4*v
    if part == 'sheet':
        grid(lambda u, v: ((u-.5)*WBAN, -.05-wv(u, 1-v)*(1-v)**.7, -HBAN*(1-v)), 90, 60, pm)
        cyl(.05, WBAN+.36, (-(WBAN+.36)/2, 0, .02), WAL(2), .012, (0, math.pi/2, 0), 28)
        grid(lambda u, v: ((u-.5)*WBAN, -math.cos(v*math.pi*1.15-.1)*.062, .02+math.sin(v*math.pi*1.15-.1)*.062), 90, 16, pm)
        for s in (-1, 1):
            ball(.085, (s*(WBAN/2+.2), 0, .02), WAL(2)); lathe([(.05, 0), (.066, .02), (.05, .05)], (s*(WBAN/2+.1), 0, .02), WAL(2), 24, (0, s*math.pi/2, 0)); rp = mat('rope', '#b08a58', .95, col2='#8f6b40', noise=30, bump=.6); X = s*(WBAN/2+.02)
            for k in range(3):
                pts = [(X+s*0+math.cos(k*2.094+i*.62)*.015-s*.0*i, math.sin(k*2.094+i*.62)*.015-.0, .07+i*.05) for i in range(40)]; tube(pts, .014, rp, res=4)
            for q in (-.03, 0, .03): bpy.ops.mesh.primitive_torus_add(major_radius=.066, minor_radius=.014, location=(X+q, 0, .02), rotation=(0, math.pi/2, .12)); o = bpy.context.object; smooth(o); o.data.materials.append(rp)
    else:
        R0 = .105; grid(lambda u, v: ((u-.5)*(WBAN*.992)+.004*math.sin(v*9), math.cos(v*math.tau)*(R0+.006*math.sin(u*9)), math.sin(v*math.tau)*(R0+.006*math.sin(u*9))), 90, 40, picmat('parchr', 'tex-banner.png', 'tex-banner-b.png', alpha=False), .045)
        cyl(.045, WBAN+.3, (-(WBAN+.3)/2, 0, 0), WAL(2), .012, (0, math.pi/2, 0), 28); [ball(.075, (s*(WBAN/2+.17), 0, 0), WAL(2)) for s in (-1, 1)]
        for s in (-1, 1):
            for k in range(5): bpy.ops.mesh.primitive_torus_add(major_radius=.03+k*.017, minor_radius=.0035, location=(s*WBAN*.4965, 0, 0), rotation=(0, math.pi/2, 0)); o = bpy.context.object; o.data.materials.append(mat('rolledge', '#8a6238', .9))
    sun('#ffe6bd', 3.3, 42, -46, 3); lm = leafmat('leaf-gobo', '#4c8238', '#84b44d', '#c2d97e', far=False); r = random.Random(3)
    if part == 'sheet':
        for k in range(15): o = leaves(f'gobo{k}', 26, .34, .075, lm, 'leaf'); X, Z = r.choice([(-1.45, -.15), (-1.2, -.1), (1.3, -.2), (1.0, -.05), (1.45, -.75), (-1.5, -.9), (.2, .1)]); D = Vector((math.sin(math.radians(-46)), math.cos(math.radians(-46))*-.55, math.tan(math.radians(42)))).normalized()*2.2; o.location = Vector((X+r.uniform(-.2, .2), 0, Z+r.uniform(-.15, .15)))+D; o.visible_camera = False
    k = 1600/3.6; shoot('banner-'+part, 1600, round((HBAN+1.0 if part == 'sheet' else .34)*k), 3.6, 0, (-HBAN/2+.38) if part == 'sheet' else 0)
def flat(build, path, w, h, scale, **k):
    """Things that lie flat (z towards the reader) turned to face the camera."""
    reset(); c = bpy.data.collections.new('flat'); build(c); o = put(c, (0, 0, 0), 0, 1, rx=math.pi/2); l = area((-2.2, -3.2, 2.4), (0, 0, 0), 150, 1.1, '#ffe7c4'); area((2.5, -4, -1), (0, 0, 0), 40, 3, '#ffe9d2'); shoot(path, w, h, scale, **k)
def book(): flat(lambda c: (openbook(c, .66, .44, .06, cover='#6f3a2c', tex=picmat('pg', 'tex-page.png', 'tex-page-b.png', alpha=False, strength=.2), lines=False)), 'book', 1800, 1240, 1.45, amb=.5)
def cover(name, col):
    def b(c):
        lm = mat('lth'+col, col, .5, bump=.32, noise=42, coat=.12); g = mat('gilt', '#dcb673', .34, metal=.75, emit=.1); box((.66, .92, .05), (0, 0, 0), lm, .014, col=c); box((.045, .92, .058), (-.3, 0, 0), lm, .018, col=c); top = .0262
        for a, bb, w in ((.52, .80, .0045), (.49, .77, .0022)):
            for s in (-1, 1): box((a, w, .004), (.028, s*bb/2, top), g, 0, col=c); box((w, bb, .004), (.028+s*a/2, 0, top), g, 0, col=c)
        for sx in (-1, 1):
            for sy in (-1, 1):
                X, Y = .028+sx*.2, sy*.34
                for k in range(3): a0 = math.pi*(.25 if sx*sy > 0 else .75); L = .05+.012*k; an = (k-1)*.55; dx, dy = -sx*math.cos(math.pi/4+an), -sy*math.sin(math.pi/4+an); tube([(X+sx*.028, Y+sy*.028, top+.001), (X+sx*.028+dx*L*.55+dy*.01, Y+sy*.028+dy*L*.55-dx*.01, top+.002), (X+sx*.028+dx*L, Y+sy*.028+dy*L, top+.001)], [.0015, .006, .001], g, c, 5)
                ball(.009, (X+sx*.028, Y+sy*.028, top), g, (1, 1, .5), 2, c)
        for y in (-.3, -.1, .1, .3): box((.046, .012, .006), (-.3, y, .029), g, .002, col=c)
    flat(b, 'cover-'+name, 760, 1050, 1.0, cx=0, samples=36, amb=.45)
def slate():
    def b(c):
        box((1.5, 1.02, .02), (0, 0, -.01), mat('slateb', '#26322f', .95, col2='#33403c', noise=2.4, bump=.04), .002, col=c); r = random.Random(3)
        for s in (-1, 1): box((1.62, .085, .06), (0, s*.52, .01), OAK(0), .014, col=c); box((.085, 1.12, .062), (s*.77, 0, .01), OAK(1), .014, col=c)
        for sx in (-1, 1):
            for sy in (-1, 1): cyl(.014, .012, (sx*.77, sy*.52, .04), BRASS(), .004, n=20, col=c)
    flat(b, 'slate', 1800, 1240, 1.7, amb=.5)
def env(part):
    w, h = .8, .5
    def b(c):
        k = mat('kraft', '#c79f6d', .9, col2='#b98f5e', noise=5, bump=.12); k2 = mat('kraft2', '#a67c4d', .9)
        if part == 'back': box((w*2, h*2, .01), (0, 0, 0), k2, .004, col=c); prism([(-w, h), (w, h), (0, h+.62)][::-1], .008, k2, c).rotation_euler = (-math.pi/2, 0, 0)
        else:
            for pts, y in (([(-w, -h), (-w, h), (.06, -.02)], .012), ([(w, h), (w, -h), (-.06, -.02)], .012), ([(-w, -h), (w, -h), (0, .1)], .026)): o = prism(pts, .008, k, c, 0); o.rotation_euler = (-math.pi/2, 0, 0); o.location = (0, 0, y); o.scale = (1, 1, 1)
            cyl(.09, .022, (0, .04, .036), PAINT('#93403a', .4), .01, n=40, col=c); letters('AJ', (0, .038, .0605), .09, PAINT('#7c332e', .5), c, (0, 0, 0), .002)
    flat(b, 'env-'+part, 1500, 1040, 1.7, cz=.06, amb=.5)
def sprig():
    def b(c):
        r = random.Random(5); g = leafmat('sprigleaf', '#5d7f4b', '#6f9056', '#86a463', far=False)
        for k, (x, y, s, a) in enumerate(((-.26, .30, 1.0, .2), (.02, .40, 1.15, -.1), (.27, .26, .92, .4), (-.06, .14, .72, .8))):
            tube([(0+.02*(k-1.5), -.5, .01), (x*.35, -.12, .02), (x, y, .02)], .0085, g, c, 8); n = 15; R_ = .125*s; v, f = [], []
            for i in range(n):
                t = i/n*math.tau+a; ct, st_ = math.cos(t), math.sin(t); q = len(v); l = r.uniform(.9, 1.06)
                for u, w, z in ((.2, -.06, .0), (.5, -.12, .05), (.78, -.135, .05), (.94, -.09, .03), (1, 0, .015), (.94, .09, .03), (.78, .135, .05), (.5, .12, .05), (.2, .06, .0)): v.append((x+(u*l*ct-w*st_)*R_, y+(u*l*st_+w*ct)*R_, .035+z*R_))
                f.append(tuple(range(q, q+9)))
            mesh('petal', v, f, leafmat('sprigpetal', '#f3e8d4', '#fbf4e6', '#f8eedd', far=False, trans=.2), c); ball(R_*.3, (x, y, .043), mat('spriteye', '#d9a54c', .8, bump=.6, noise=90), (1, 1, .5), 3, c)
        for x, y, a, s in ((-.12, -.12, 2.5, .2), (.12, -.2, .6, .22), (-.07, -.3, 2.2, .16)):
            ct, st_ = math.cos(a)*s, math.sin(a)*s; up_ = [(u, .24*math.sin(math.pi*u**.8)) for u in np.linspace(0, 1, 9)]; pts = up_+[(u, -w) for u, w in up_[-2:0:-1]]; mesh('lf', [(x+ct*u-st_*w, y+st_*u+ct*w, .015+.03*abs(w)) for u, w in pts], [tuple(range(len(pts)))], g, c)
        tube([(-.05, -.38, .035), (0, -.385, .045), (.055, -.375, .035)], .012, mat('string', '#a8743f', .9), c)
    flat(b, 'sprig', 700, 860, 1.32, amb=.6)
JOBS = {'sprig': sprig, 'banner-sheet': lambda: banner('sheet'), 'banner-roll': lambda: banner('roll'), 'book': book, 'slate': slate, 'env-back': lambda: env('back'), 'env-front': lambda: env('front'), 'cover-about': lambda: cover('about', '#6f3a2c'), 'cover-gigbid': lambda: cover('gigbid', '#2b5f62'), 'cover-coach': lambda: cover('coach', '#4d6440'), 'cover-travel': lambda: cover('travel', '#3d5872'), 'cover-mohalla': lambda: cover('mohalla', '#87453a')}
if __name__ == '__main__':
    for n in sys.argv[1:] or JOBS: JOBS[n]()
