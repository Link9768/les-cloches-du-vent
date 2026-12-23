"""Cumulus : amas de volumes sculptés, éclairés par 3 soleils (R=gauche, V=haut, B=droite) → rééclairables en jeu."""
from lib import *
from PIL import Image
from scipy.ndimage import uniform_filter, gaussian_filter
W, H = 1024, 640

def cloud(seed, kind):
    r = np.random.RandomState(seed); reset(); S = bpy.context.scene
    base = ico(1, 4, 'puff'); m = mat('white'); m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (.93, .93, .93, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
    base.data.materials.append(m); vars_ = []
    for k in range(5):
        o = dup(base, f'p{k}'); v = verts(o); f1, f2, _ = worley(v * 1.9 + k * 5, k)
        v *= (1 + 0.16 * (0.75 - f1) * 1.6 + 0.10 * fbm(v * 2.2 + k * 9, 4, k))[:, None]; set_verts(o, v); vars_.append(o.data); bpy.data.objects.remove(o)
    bpy.data.objects.remove(base)
    puffs = []
    if kind == 'tower':
        cols = [[(0, 5.6, 4.2), (-3.0, 3.6, 3.0), (3.0, 4.2, 3.1), (-5.6, 1.8, 2.0), (5.6, 1.9, 2.1), (.6, 6.6, 3.8), (-6.9, .5, 1.1)],
                [(-1.5, 6.8, 3.6), (-4.2, 3.6, 2.8), (1.6, 4.6, 3.2), (4.2, 2.6, 2.7), (6.4, 1.1, 1.8), (-6.6, 1.2, 1.7), (-.6, 8.0, 2.2)],
                [(3.4, 6.2, 3.3), (1.0, 4.4, 3.2), (-2.0, 3.0, 2.8), (-4.6, 3.8, 2.2), (-6.6, 1.3, 1.6), (6.2, 2.4, 2.2), (4.0, 7.8, 2.0)]][seed // 7 % 3]
        for x, h, w in cols:
            x += r.normal() * .5; h *= r.uniform(.8, 1.15)
            for k in range(int(8 + h * 5)):
                t = r.uniform(0, 1); rad = w * (.56 - .20 * t) * r.uniform(.6, 1.0)
                puffs.append((x + r.normal() * w * .34 * (1.1 - .35 * t), r.normal() * .9, t * h, rad))
    else:
        for k in range(46):
            x = r.uniform(-7.5, 7.5); e = 1 - (abs(x) / 8.2) ** 2; puffs.append((x, r.normal() * .7, r.uniform(0, 1.25) * e * (1 + .5 * math.sin(x * .9 + seed)), r.uniform(.5, 1.15) * (.35 + e * .8)))
    small = []
    for x, y, z, R in puffs:
        for k in range(11):
            d = r.normal(size=3); d[2] = abs(d[2]) * .9 - .1; d /= np.linalg.norm(d); q = R * r.uniform(.17, .46)
            small.append((x + d[0] * R * .88, y + d[1] * R * .88, z + d[2] * R * .88, q))
    for x, y, z, R in puffs + small:
        o = link(bpy.data.objects.new('q', vars_[r.randint(5)])); o.location = (x, y, z); o.scale = (R, R, R * .9); o.rotation_euler = r.uniform(0, 6, 3)
    for c, rot in [((1, 0, 0), (0, math.radians(-68), 0)), ((0, 1, 0), (math.radians(28), 0, 0)), ((0, 0, 1), (0, math.radians(68), 0))]:
        l = bpy.data.lights.new('s', 'SUN'); l.color = c; l.energy = 2.6; l.angle = .5; o = link(bpy.data.objects.new('s', l)); o.rotation_euler = Euler((rot[0] + (math.radians(24) if rot[1] else 0), rot[1], 0))
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.16, .16, .16, 1)
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 19; co = link(bpy.data.objects.new('c', c)); co.location = (0, -40, 4.4 if kind == 'tower' else 1.6); co.rotation_euler = (math.pi / 2, 0, 0); S.camera = co
    S.render.engine = 'CYCLES'; S.cycles.samples = 20; S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 3
    S.render.film_transparent = True; S.render.resolution_x = W; S.render.resolution_y = H; S.view_settings.view_transform = 'Raw'
    S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_depth = '32'; S.render.image_settings.color_mode = 'RGBA'
    fp = f'/tmp/cloud_{seed}.exr'; S.render.filepath = fp; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(fp); a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(H, W, 4)[::-1].astype(float)

def kuwahara(img, sigma, q=5.0):
    """Kuwahara généralisé à 8 secteurs doux (FFT) : modelé de gouache sans blocs"""
    from scipy.signal import fftconvolve
    R = int(sigma * 2.2); y, x = np.mgrid[-R:R + 1, -R:R + 1]; d = np.hypot(x, y); th = np.arctan2(y, x); num = 0; den = 0
    lum = img[..., :3].mean(-1) + img[..., 3]
    for k in range(8):
        w = np.maximum(np.cos((th - k * math.pi / 4)), 0) ** 6 * np.exp(-d * d / (2 * sigma * sigma)); w[R, R] = w.max(); w /= w.sum()
        cv = lambda a: fftconvolve(a, w, mode='same')
        m = np.stack([cv(img[..., c]) for c in range(4)], -1); v = np.maximum(cv(lum * lum) - cv(lum) ** 2, 0)
        g = 1 / (1e-4 + v * 60) ** (q / 2); num = num + m * g[..., None]; den = den + g
    return num / den[..., None]

i = int(sys.argv[1]); kind = 'tower' if i < 3 else 'bank'
a = cloud(100 + i * 7, kind); al = a[..., 3:4]
y, x = np.mgrid[0:H, 0:W]; n = fbm(np.stack([x / 90, y / 34, np.full(x.shape, i * 3.)], -1), 5, i)
zb = (0.5 * H + (4.4 if kind == 'tower' else 1.6) / 19 * W)    # ligne de base (z=0)
fade = ss(0, 1, (zb + 26 - y) / 120 + n * .55)[..., None]
edge = ss(-.25, .35, gaussian_filter(al[..., 0], 5) - .5 + n * .22)[..., None]
rgb = np.where(al > 1e-3, a[..., :3] / np.maximum(al, 1e-3), 0)
# dilate la couleur hors silhouette
rgbd = np.stack([gaussian_filter(rgb[..., c] * al[..., 0], 14) / (gaussian_filter(al[..., 0], 14) + 1e-3) for c in range(3)], -1); rgb = rgb * al + rgbd * (1 - al)
im = np.concatenate([np.clip(rgb * .95, 0, 1), np.clip(al * fade * edge, 0, 1)], -1)
im = kuwahara(im, 4.0) * .75 + im * .25
Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8), 'RGBA').save(f'/tmp/cloud_{i}.png'); print('cloud', i)
