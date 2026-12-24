# The opening scene: one huge old tree in a daisy meadow. The same place is rendered twice, by day and at golden hour.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from shop import *
TX, TY = .75, 11.2
def oakbark(gold=False):
    m = bpy.data.materials.new('oakbark'); m.use_nodes = True; nt = N(m); p = nt.n['Principled BSDF']; p.inputs['Roughness'].default_value = .85; p.inputs['Specular IOR Level'].default_value = .2
    tc = nt.add('ShaderNodeTexCoord'); mp = nt.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (3.2, 3.2, .55); nz = nt.add('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.4; nz.inputs['Detail'].default_value = 6; nz.inputs['Distortion'].default_value = 1.1
    nt.link(tc.outputs['Object'], mp.inputs[0]); nt.link(mp.outputs[0], nz.inputs['Vector']); cr = nt.add('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = .34; e[1].position = .68; e[0].color = rgba('#4d3a35'); e[1].color = rgba('#a98a70'); q = e.new(.5); q.color = rgba('#7c6153'); nt.link(nz.outputs[0], cr.inputs[0])
    g = nt.add('ShaderNodeNewGeometry'); sp = nt.add('ShaderNodeSeparateXYZ'); nt.link(g.outputs['Normal'], sp.inputs[0]); po = nt.add('ShaderNodeSeparateXYZ'); nt.link(tc.outputs['Object'], po.inputs[0])
    n2 = nt.add('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.7; nt.link(tc.outputs['Object'], n2.inputs['Vector'])
    ma = nt.add('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = .55; nt.link(sp.outputs[2], ma.inputs[0]); nt.link(n2.outputs[0], ma.inputs[2]); mr = nt.add('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .72; mr.inputs['From Max'].default_value = .98; mr.inputs['To Max'].default_value = .7; nt.link(ma.outputs[0], mr.inputs[0])
    mx = nt.add('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.link(mr.outputs[0], mx.inputs[0]); nt.link(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = rgba('#8a8f4c' if gold else '#7f9c4c'); nt.link(mx.outputs[2], p.inputs['Base Color'])
    bp = nt.add('ShaderNodeBump'); bp.inputs['Strength'].default_value = .75; bp.inputs['Distance'].default_value = .07; nt.link(nz.outputs[0], bp.inputs['Height']); nt.link(bp.outputs[0], p.inputs['Normal']); return m
def limb(pts, rad, V, F, n=14, sub=10):
    """A smooth tapering tube along points, added to one big mesh."""
    P = [Vector(p) for p in pts]; path, rr = [], []
    for i in range(len(P)-1):
        a, b, c, d = P[max(0, i-1)], P[i], P[i+1], P[min(len(P)-1, i+2)]
        for k in range(sub): t = k/sub; path.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)); rr.append(rad[i]*(1-t)+rad[i+1]*t)
    path.append(P[-1]); rr.append(rad[-1]); up = Vector((.13, .91, .2)).normalized(); b0 = len(V)
    for i, p in enumerate(path):
        t = (path[min(i+1, len(path)-1)]-path[max(i-1, 0)]).normalized(); u = up.cross(t).normalized(); w = t.cross(u)
        for k in range(n): a = k/n*math.tau; V.append(p+(u*math.cos(a)+w*math.sin(a))*rr[i])
    for i in range(len(path)-1):
        for k in range(n): j = (k+1) % n; F.append((b0+i*n+k, b0+i*n+j, b0+(i+1)*n+j, b0+(i+1)*n+k))
    F.append(tuple(b0+k for k in range(n-1, -1, -1))); F.append(tuple(b0+(len(path)-1)*n+k for k in range(n)))
LIMBS = [  # points relative to the foot of the trunk, radii
    ([(-.35, -.2, 2.0), (-1.7, -1.0, 2.95), (-3.3, -2.1, 3.12), (-4.9, -2.9, 3.35), (-6.6, -3.3, 3.95)], [.55, .37, .27, .19, .10]),
    ([(.4, -.2, 2.1), (1.6, -.9, 3.0), (2.9, -1.6, 3.35), (4.4, -2.3, 3.75), (6.2, -2.8, 4.4)], [.5, .34, .25, .17, .09]),
    ([(-.2, .1, 2.6), (-.9, .2, 4.1), (-2.2, .3, 5.4), (-3.6, 0, 6.6)], [.5, .38, .26, .12]), ([(.2, .1, 2.6), (.9, .2, 4.3), (2.0, .4, 5.6), (3.2, .2, 6.8)], [.5, .36, .24, .12]),
    ([(0, -.2, 2.4), (.1, -1.0, 3.9), (.2, -2.2, 5.0), (.1, -3.8, 5.6)], [.45, .33, .22, .12]), ([(-1.7, -1.0, 2.95), (-2.5, -.4, 3.9), (-4.0, 0, 4.6)], [.24, .17, .08]), ([(1.6, -.9, 3.0), (2.5, .1, 4.0), (4.0, .4, 4.7)], [.22, .16, .08]),
    ([(-3.3, -2.1, 3.12), (-4.0, -3.2, 3.5), (-5.0, -4.2, 3.6)], [.15, .1, .05]), ([(2.9, -1.6, 3.35), (3.6, -2.9, 3.5), (4.3, -4.0, 3.6)], [.14, .1, .05])]
def oak(gold=False):
    V, F = [], []; r = random.Random(12)
    limb([(0, 0, -.4), (.05, 0, .7), (-.03, 0, 1.6), (.02, 0, 2.5), (0, .1, 3.4)], [1.2, .92, .78, .84, .62], V, F, 26)
    for k in range(9):
        a = k/9*math.tau+r.uniform(-.2, .2); c, s = math.cos(a), math.sin(a); e = r.uniform(1.7, 2.5); w = r.uniform(-.35, .35)
        limb([(c*.55, s*.55, 1.25), (c*.95, s*.95, .5), (c*1.35-s*w*.5, s*1.35+c*w*.5, .12), (c*e-s*w, s*e+c*w, -.12)], [.34, .33, .22, .07], V, F)
    for p, q in LIMBS: limb(p, q, V, F)
    o = mesh('oaktrunk', V, F, oakbark(gold)); rm = o.modifiers.new('r', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = .045; rm.use_smooth_shade = True; sm = o.modifiers.new('s', 'SMOOTH'); sm.iterations = 5
    tx = bpy.data.textures.new('b', 'CLOUDS'); tx.noise_scale = .34; tx.noise_depth = 3; d = o.modifiers.new('d', 'DISPLACE'); d.texture = tx; d.strength = .13; o.location = (TX, TY, float(height(np.array(TX), np.array(TY), 'meadow')))
    return o
def canopy(pal, name, tall=False):
    lm = leafmat('leaf-'+name, *pal, trans=.42, far=False); puff = [leaves(f'green-oak{i}', 230, .62, .078, lm, 'leaf', False, .25) for i in range(4)]; r = random.Random(5); n = 0
    def blob(p, s, k, shade=.3):
        nonlocal n
        for j in range(k):
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .62))).normalized()*s*r.random()**.4; o = bpy.data.objects.new('p', puff[j % 4].data); o.location = Vector(p)+d; o.rotation_euler = (r.random()*6, r.random()*6, r.random()*6); o.scale = (r.uniform(.62, .98),)*3; link(o); n += 1; o.visible_shadow = r.random() < shade
    # The roof of leaves, seen from below: how far it hangs into the picture changes from left to right.
    low = lambda u: .222+.035*math.sin(u*11+1)+.03*math.sin(u*27)+.016*math.sin(u*61)-.10*st(.16, .0, u)-.045*st(.84, .98, u)+.03*st(.30, .45, u)*st(.78, .62, u)
    for k in range(165):
        u, y = r.random(), r.uniform(6.4, 13.5); x = (u-.5)*1.24*y; z = 1.12+y*(float(low(u))+.035+.15*r.random()); blob((x, y, z), .5, 5, .2)
    for p, _ in LIMBS:
        for q in p[2:]: blob((TX+q[0], TY+q[1]+.3, q[2]+.95), .85, 8, .12)
    for k in range(26): a, d = r.random()*6.28, r.random()**.5*7.5; blob((TX+math.cos(a)*d, TY+math.sin(a)*d*.9, 5.4+2.6*(1-(d/7.5)**2)*r.random()+.5), .9, 5, 1)  # above the frame, for the dappled shade
    if tall:  # upright screens look further up into the tree
        for k in range(210): u, y = r.uniform(.5, 1.05), r.uniform(5.2, 11); e = r.uniform(.36, .80); blob(((u-.5)*1.125*y, y, 1.12+y*e), .55, 5, .06)
    print('puffs', n)
def bushes(pal, name, spots):
    lm = leafmat('leaf-'+name, *pal, trans=.35); q = [leaves(f'green-bush{i}', 260, .5, .07, lm, 'leaf', False, .5) for i in range(3)]; r = random.Random(8)
    for x, y, s in spots:
        for j in range(9): o = bpy.data.objects.new('p', q[j % 3].data); o.location = (x+r.gauss(0, .45)*s, y+r.gauss(0, .3)*s, GZ(x, y, 'meadow')+r.uniform(.1, .55)*s); o.rotation_euler = (r.random()*6,)*3; o.scale = (s*r.uniform(.6, 1),)*3; link(o)
DAY = dict(sky=('#3c8ccc', '#7cc0e8', '#d9edf0'), sun=('#ffe9c4', 6.4, 38, -52), haze=('#9fd0de', 24, 190, .8), leaf=('#437a35', '#74a647', '#b0cc70'), grass=('#5c8f43', '#8dba58', '#c4d98c'), ground=('#7ba84c', '#a9c668'), far=['green', 'olive', 'green'], cloud='#fdf7ee', ce=.55)
GOLD = dict(sky=('#5d7fa3', '#e9bd93', '#fbdcae'), sun=('#ffc58e', 5.2, 18, -62), haze=('#ecc29b', 24, 190, .82), leaf=('#9a6c3c', '#c99b56', '#ead09a'), grass=('#6f7d3c', '#a39f50', '#d8c37c'), ground=('#8f9148', '#bfae62'), far=['autumn', 'olive', 'autumn'], cloud='#f9cfae', ce=.4)
def meadow(L, gold=False, tall=False):
    reset(); HAZE.update(c=L['haze'][0], near=L['haze'][1], far=L['haze'][2], max=L['haze'][3]); sky(*L['sky'], 1.0, .2); sun(*L['sun'], 1.6 if not gold else 3)
    valley('meadow', L['ground']); G = lambda x, y: GZ(x, y, 'meadow')
    for a in (((-150, 300, 36), 2.6, 3), ((-96, 330, 58), 1.9, 5), ((22, 340, 44), 2.2, 8), ((112, 320, 40), 2.7, 11), ((176, 330, 62), 2.0, 14), ((-30, 360, 34), 1.8, 17)): cloud(a[0], a[1], a[2], L['cloud'])
    r = random.Random(21)
    for i in range(120): x = r.uniform(-86, 86); y = r.uniform(62, 128); put(tree(L['far'][i % 3], 1+i % 3), (x, y, G(x, y)-.4), r.random()*6, r.uniform(1.1, 1.9))
    oak(gold); canopy(L['leaf'], 'gold' if gold else 'day', tall); bushes(L['grass'], 'bush'+('g' if gold else ''), [(TX-2.1, TY+.9, .8), (TX+2.3, TY+.6, .9), (-8.6, 13, 1.5), (8.4, 13.5, 1.5), (-7.6, 11, 1.0), (-15, 34, 2.4), (-9, 38, 2.0), (6, 36, 2.2), (17, 33, 2.6), (24, 40, 2.8), (-24, 37, 2.8), (12, 44, 2.0)])
    out = lambda x, y: (x-TX)**2+(y-TY)**2 > 1.5 and clear(x, y)
    scatter([grassclump(i, L['grass']) for i in range(4)], 11500, (-4.7, 4.7), (1.7, 34), keep=out, kind='meadow', seed=2, s=(.5, .85))
    scatter([daisy(i, r=.036, h=.17) for i in range(4)], 1100, (-3.6, 3.6), (1.9, 15), keep=lambda x, y: out(x, y) and vn(np.array(x*.75+4), np.array(y*.7)) > .47, kind='meadow', seed=5, s=(.75, 1.25))
    scatter([daisy(i, '#efc3c4', '#e2b472', 9, .026, .15) for i in range(3)], 420, (-3.4, 3.4), (4.5, 15), keep=lambda x, y: out(x, y) and vn(np.array(x*.6+31), np.array(y*.6)) > .62, kind='meadow', seed=9, s=(.8, 1.3))
    if gold: MATS.setdefault(('leaf-gold', 0, 0), leafmat('leaf-gold', *L['leaf'], trans=.42, far=False)); air('gold', 46, ((-4.5, 4), (4, 10), (.3, 3.4)), .07); fallen('gold', 900, .062, 'meadow', keep=out, pile=.05)
    at(lambda c: sign(c, tall), (1.42, 5.55, GZ(1.42, 5.55, 'meadow')) if not tall else (1.06, 5.5, GZ(1.1, 5.5, 'meadow')), .0, 1 if not tall else 1.28); area((-3.4, 4.2, 3.0), (TX, TY, 1.8), 260 if not gold else 160, 1.6, '#ffe2b4' if not gold else '#ffc08a')
    her(); rig(8); (view(*TALL['s1']) if tall else None)
BERK = os.path.join(HERE, 'fonts/BerkshireSwash.ttf')
def sign(c, tall=False):
    old = wood('signwood', '#8a6240', '#b98d5f', 0, .8); lathe([(.05, -.1), (.048, .6), (.044, 1.3), (.05, 1.52), (.03, 1.58), (0, 1.6)], (0, 0, 0), wood('signpole', '#6d4c34', '#8f6a4b', 2, .85), 16, col=c); ink = mat('signink', '#2f1c0f', .8); z = 1.42
    for s, d, a, L in (('About', -1, .06, .60), ('Projects', 1, -.05, .56), ('Experience', -1, -.04, .74), ('Contact', 1, .05, .53)):
        x0, x1 = (-.09*d, L*d) if not tall else (-(L*.5+.02)*d, (L*.5+.06)*d); pts = [(x0, -.082), (x1-.09*d, -.088), (x1, .004), (x1-.09*d, .08), (x0, .086)]; pts = pts if d > 0 else pts[::-1]
        o = prism(pts, .035, old, c, -.085); o.location = (0, 0, z); o.rotation_euler = (0, a, 0)
        t = text(s, (0, 0, 0), .142, ink, (math.pi/2, 0, 0), .0002, BERK); mid = (x0+x1-.05*d)/2; t.location = (mid*math.cos(a)-.004*math.sin(a), -.0854, z-mid*math.sin(a)+.004); t.rotation_euler = (math.pi/2, a, 0); c.objects.link(t); bpy.context.scene.collection.objects.unlink(t)
        for q in (-.05, .05): ball(.008, (q, -.088, z-q*math.sin(a)+.045), mat('nail', '#3c3a38', .5, metal=.6), col=c)
        z -= .235
def s1(): meadow(DAY)
def s1g(): meadow(GOLD, True)
def s1p(): meadow(DAY, False, True)
def s1gp(): meadow(GOLD, True, True)
def sap(): sa(True)
if __name__ == '__main__':
    for n in sys.argv[2:]:
        globals()[n](); q = sys.argv[1]; p = n.endswith('p'); size = (1920, 1080) if not p else (1080, round(1080*TALL[n[:2]][3]/TALL[n[:2]][2])); ex = {'s1': .1, 's1g': .1, 'sa': .35, 's1p': .1, 's1gp': .1, 'sap': .35}[n]
        if q == 'map': maps(n, p); continue
        if q == 'patch':  # only the signpost again, to drop into the finished picture
            S = bpy.context.scene.render; S.use_border = S.use_crop_to_border = True; S.border_min_x, S.border_max_x, S.border_min_y, S.border_max_y = 1150/1920, 1600/1920, 1-730/1080, 1-400/1080
            render(f'{HERE}/out/{n}-patch.png', *size, 32, exposure=ex); continue
        render(f'{HERE}/out/{n}{"-d" if q == "draft" else ""}.png', *((size[0]//2, size[1]//2, 12) if q == 'draft' else (*size, 32)), exposure=ex)
        if q != 'draft' and not n.startswith('s1g'): maps(n, p)
