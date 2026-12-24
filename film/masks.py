# What moves in each picture: plants (red), water (green), things that float (blue, each with its own rhythm).
# Packs those with depth and the grass in front of her into one small grey image per scene for the page.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = sys.argv or ['']
from scenes import *
def passes(n, w=960, h=540):
    m = bpy.data.materials.new('mask'); m.use_nodes = True; nt = N(m); oi = nt.add('ShaderNodeObjectInfo'); c = nt.add('ShaderNodeCombineXYZ')
    def eq(v): g = nt.add('ShaderNodeMath'); g.operation = 'COMPARE'; g.inputs[1].default_value = v; g.inputs[2].default_value = .1; nt.link(oi.outputs['Object Index'], g.inputs[0]); return g.outputs[0]
    dot = nt.add('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = (.37, .21, 0); nt.link(oi.outputs['Location'], dot.inputs[0]); fr = nt.add('ShaderNodeMath'); fr.operation = 'FRACT'; nt.link(dot.outputs['Value'], fr.inputs[0])
    ma = nt.add('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = .7; ma.inputs[2].default_value = .3; nt.link(fr.outputs[0], ma.inputs[0]); fl = nt.add('ShaderNodeMath'); fl.operation = 'MULTIPLY'; nt.link(ma.outputs[0], fl.inputs[0]); nt.link(eq(3), fl.inputs[1])
    nt.link(eq(1), c.inputs[0]); nt.link(eq(2), c.inputs[1]); nt.link(fl.outputs[0], c.inputs[2]); e = nt.add('ShaderNodeEmission'); nt.link(c.outputs[0], e.inputs[0]); nt.link(e.outputs[0], nt.n['Material Output'].inputs[0])
    for o in bpy.data.objects:
        k, dn = o.name.split('.')[0], (o.data.name if o.data else '')
        o.pass_index = 2 if k == 'lake' else 1 if (dn.split('.')[0] in ('g', 'petal', 'sfp', 'flag') or k == 'flag' or dn.startswith(('green', 'olive', 'autumn', 'blossom', 'sfl'))) else 0
    for k, col in COLS.items():
        if k.startswith(('env', 'lant')) or any(o.name.split('.')[0] in ('balloon', 'plane') for o in col.objects) or (n == 's5' and len(col.objects) == 4 and any(o.type == 'CURVE' for o in col.objects) and sum(o.name.startswith('prism') for o in col.objects) == 3):
            for o in col.objects: o.pass_index = 3
    s = bpy.context.scene; bpy.context.view_layer.material_override = m; nw = bpy.data.worlds.new('k'); nw.use_nodes = True; nw.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); s.world = nw
    s.camera.data.dof.use_dof = False; s.render.engine = 'CYCLES'; s.cycles.samples = 1; s.cycles.use_denoising = False; s.cycles.max_bounces = 0; s.render.resolution_x = w; s.render.resolution_y = h; s.view_settings.view_transform = 'Raw'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; s.render.filter_size = .01; s.render.filepath = f'{HERE}/out/{n}-mask.png'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    for n in sys.argv[1:]:
        reset(); globals()[n](); rig(); aux(f'out/{n}-aux.png', 1920, 1080); passes(n); print('MAP', n, flush=True)
