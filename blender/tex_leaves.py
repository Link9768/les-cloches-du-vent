"""Atlas de feuillages rendu dans Blender : R=valeur, V=nervure/bord, B=profondeur, A=découpe. 2x2."""
from lib import *
from PIL import Image
from scipy.ndimage import gaussian_filter
S = 512

def leaf(L, W, tip=1.0, cup=.12, n=7):
    v = []; f = []
    for i in range(n):
        t = i / (n - 1); w = W * math.sin(math.pi * min(t ** .75, 1)) ** .8 * (1 - .15 * t) if tip else W * math.sin(math.pi * t) ** .5
        for s in (-1, 0, 1): v.append((s * w, t * L, cup * abs(s) * w - .25 * L * t * t * cup * 4))
    for i in range(n - 1):
        for s in (0, 1): a = i * 3 + s; f.append((a, a + 1, a + 4, a + 3))
    o = mesh('leaf', v, f); set_uv(o, 'UVMap', np.array([[(k % 3) / 2, (k // 3) / (n - 1)] for k in range(3 * n)])); return o

def material():
    m = mat('leaf'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new
    out = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission'); nt.links.new(em.outputs[0], out.inputs[0])
    info = N('ShaderNodeObjectInfo'); uv = N('ShaderNodeUVMap'); sep = N('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs[0], sep.inputs[0])
    ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .5; ao.samples = 8
    rib = N('ShaderNodeMath'); rib.operation = 'SUBTRACT'; rib.inputs[1].default_value = .5; nt.links.new(sep.outputs[0], rib.inputs[0])
    ab = N('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; nt.links.new(rib.outputs[0], ab.inputs[0])
    mr = N('ShaderNodeMapRange'); mr.inputs['From Max'].default_value = .1; nt.links.new(ab.outputs[0], mr.inputs['Value'])
    # valeur = aléatoire*.45 + longueur*.3 + .25, x AO
    a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .5; a.inputs[2].default_value = .22; nt.links.new(info.outputs['Random'], a.inputs[0])
    b = N('ShaderNodeMath'); b.operation = 'MULTIPLY_ADD'; b.inputs[1].default_value = .3; nt.links.new(sep.outputs[1], b.inputs[0]); nt.links.new(a.outputs[0], b.inputs[2])
    c = N('ShaderNodeMath'); c.operation = 'MULTIPLY'; nt.links.new(b.outputs[0], c.inputs[0]); nt.links.new(ao.outputs['AO'], c.inputs[1])
    cmb = N('ShaderNodeCombineColor'); nt.links.new(c.outputs[0], cmb.inputs[0]); nt.links.new(mr.outputs[0], cmb.inputs[1]); nt.links.new(ao.outputs['AO'], cmb.inputs[2]); nt.links.new(cmb.outputs[0], em.inputs[0]); return m

def shot(kind, seed):
    reset(); r = np.random.RandomState(seed); M = material(); C = bpy.context.scene
    def put(o, x, y, z, rz, s, tilt=.5):
        n = link(bpy.data.objects.new('l', o.data)); n.location = (x, y, z); n.scale = (s,) * 3; n.rotation_euler = Euler((r.normal() * tilt, r.normal() * tilt, rz))
    if kind in ('broad', 'small'):
        L = leaf(*((.42, .125) if kind == 'broad' else (.26, .088))); L.data.materials.append(M); cnt = 175 if kind == 'broad' else 420
        for k in range(cnt):
            a = r.uniform(0, 6.283); q = math.sqrt(r.uniform(0, 1)) * (.80 if kind == 'broad' else .86) * (1 + .1 * math.sin(a * 5 + seed)); d = a - math.pi / 2 + r.normal() * .7
            put(L, q * math.cos(a) * .85, q * math.sin(a) * .85, r.uniform(-.3, .3) + (1 - q) * .5, d, r.uniform(.7, 1.15), .45)
        bpy.data.objects.remove(L)
    elif kind == 'frond':
        L = leaf(.3, .055, cup=.2); L.data.materials.append(M)
        for k in range(11):
            t0 = (k - 5) / 5 * .95; ln = r.uniform(1.35, 1.85) * (1 - .22 * abs(t0))
            for i in range(20):
                t = i / 19; px = math.sin(t0) * ln * t + .35 * t0 * t * t; py = -0.97 + math.cos(t0) * ln * t - .45 * abs(t0) * t * t
                for s in (-1, 1): put(L, px, py, .1 * k % .37 + t * .2, -t0 * (1 + .5 * t) + s * 1.05, (1.05 - .8 * t) * .95, .12)
        bpy.data.objects.remove(L)
    else:
        P = leaf(.12, .062, tip=0, cup=.3); P.data.materials.append(M)
        for k in range(120):
            a = r.uniform(0, 6.283); q = math.sqrt(r.uniform(0, 1)) * .84; x, y, z = q * math.cos(a), q * math.sin(a), r.uniform(0, .5) + (1 - q) * .4; s = r.uniform(.8, 1.25); a0 = r.uniform(0, 6)
            for j in range(5): put(P, x, y, z, a0 + j * 1.2566, s, .16)
        bpy.data.objects.remove(P)
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 2.06; co = link(bpy.data.objects.new('c', c)); co.location = (0, 0, 10); C.camera = co
    C.render.engine = 'CYCLES'; C.cycles.samples = 24; C.render.film_transparent = True; C.render.resolution_x = C.render.resolution_y = S; C.view_settings.view_transform = 'Raw'
    C.render.image_settings.file_format = 'OPEN_EXR'; C.render.image_settings.color_mode = 'RGBA'; C.render.image_settings.color_depth = '32'; C.render.filepath = f'/tmp/lf_{kind}.exr'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(C.render.filepath); a = np.empty(S * S * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(S, S, 4)[::-1].astype(float); al = a[..., 3]
    rgb = a[..., :3] / np.maximum(al, 1e-3)[..., None] * (al > .02)[..., None]
    for sg in (2, 6, 20):
        w = gaussian_filter((al > .5).astype(float), sg); d = np.stack([gaussian_filter(rgb[..., c] * (al > .5), sg) / (w + 1e-4) for c in range(3)], -1)
        if sg == 2: full = np.where((al > .5)[..., None], rgb, d); ok = (al > .5) | (w > .05)
        else: full = np.where(ok[..., None], full, d); ok = ok | (w > .02)
    return np.concatenate([full, al[..., None]], -1)

A = {k: shot(k, s) for k, s in [('broad', 1), ('small', 2), ('frond', 3), ('blossom', 4)]}
atlas = np.vstack([np.hstack([A['broad'], A['small']]), np.hstack([A['frond'], A['blossom']])])
Image.fromarray((np.clip(atlas, 0, 1) * 255).astype(np.uint8), 'RGBA').save(OUT + '/leaves.png'); print('leaves', atlas.shape)
