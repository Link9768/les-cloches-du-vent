"""Mer de nuages vue du dessus, raccordable, éclairée par 3 soleils (R=est, V=nord, B=zénith) pour rééclairage en jeu."""
from lib import *
from PIL import Image
import importlib.util
N = 1024; T = 20.0; reset(); S = bpy.context.scene; r = np.random.RandomState(8)
m = mat('w'); m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = (.92, .92, .92, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
V = []
for k in range(5):
    o = ico(1, 4, 'p'); v = verts(o); f1, _, _ = worley(v * 1.9 + k * 5, k); v *= (1 + .12 * (.75 - f1) + .09 * fbm(v * 2.0 + k * 9, 4, k))[:, None]; set_verts(o, v); o.data.materials.append(m); V.append(o.data); bpy.data.objects.remove(o)
def noise(x, y): return sum(math.sin((a * x + c * y) * 2 * math.pi / T + p) / w for a, c, p, w in ((1, 0, .3, 1), (0, 1, 1.7, 1), (1, 1, 2.2, 1.2), (2, -1, .9, 1.7), (-1, 2, 4., 1.7), (3, 1, 5., 2.6), (1, -3, 2., 2.6)))
n = 0
for k in range(1500):
    x, y = r.uniform(0, T, 2); h = noise(x, y)
    if k < 620: R = (.85 + .42 * max(h, -.7)) * r.uniform(.75, 1.2); z = .75 * h + r.uniform(-.25, .1) - .25 * R
    elif h > .25: R = r.uniform(.26, .62); z = .75 * h + r.uniform(.35, .75)
    else: continue
    d = V[r.randint(5)]; e = r.uniform(0, 6, 3)
    for dx in (-T, 0, T):
        for dy in (-T, 0, T):
            if -2 < x + dx < T + 2 and -2 < y + dy < T + 2: o = link(bpy.data.objects.new('q', d)); o.location = (x + dx, y + dy, z); o.scale = (R, R, R * .8); o.rotation_euler = e; n += 1
g = mesh('sol', [(-9, -9, -1.1), (T + 9, -9, -1.1), (T + 9, T + 9, -1.1), (-9, T + 9, -1.1)], [(0, 1, 2, 3)]); g.data.materials.append(m)
for c, rot in [((1, 0, 0), (0, math.radians(58), 0)), ((0, 1, 0), (math.radians(-58), 0, 0)), ((0, 0, 1), (0, 0, 0))]: l = bpy.data.lights.new('s', 'SUN'); l.color = c; l.energy = 2.7; l.angle = .5; o = link(bpy.data.objects.new('s', l)); o.rotation_euler = rot
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .10, .10, 1)
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = T; co = link(bpy.data.objects.new('c', c)); co.location = (T / 2, T / 2, 30); S.camera = co
S.render.engine = 'CYCLES'; S.cycles.samples = 10; S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.render.resolution_x = S.render.resolution_y = N; S.view_settings.view_transform = 'Raw'; S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_depth = '32'; S.render.image_settings.color_mode = 'RGBA'; S.render.filepath = '/tmp/sea.exr'; bpy.ops.render.render(write_still=True)
im = bpy.data.images.load('/tmp/sea.exr'); a = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(N, N, 4)[::-1].astype(float); a[..., 3] = 0
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex_clouds.py')).read(); s0 = src.index('def kuwahara'); s1 = src.index('i = int(sys.argv[1])'); exec(src[s0:s1])
p = 24; k = kuwahara(np.pad(a, ((p, p), (p, p), (0, 0)), 'wrap'), 3.2)[p:-p, p:-p]; k = .75 * k + .25 * a
Image.fromarray((np.clip(k[..., :3] * .95, 0, 1) * 255).astype(np.uint8)).save(OUT + '/sea.webp', quality=86, method=4); print('mer', n, os.path.getsize(OUT + '/sea.webp') // 1024, 'Ko')
