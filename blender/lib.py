"""Boîte à outils Blender : bruit vectorisé, sculpture procédurale, peinture de sommets, AO, export."""
import bpy, bmesh, math, os, json, sys
import numpy as np
np.seterr(over='ignore')
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'game', 'assets')
os.makedirs(OUT, exist_ok=True)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

# ───────────────────────── couleurs
def srgb(h):
    h = h.lstrip('#')
    c = np.array([int(h[i:i+2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def mix(a, b, t):
    t = np.asarray(t)[..., None] if np.ndim(t) else t
    return np.asarray(a) * (1 - t) + np.asarray(b) * t

def ss(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def ramp(stops, t):
    """stops = [(pos, '#hex'), ...]"""
    xs = [s[0] for s in stops]
    cs = np.array([srgb(s[1]) if isinstance(s[1], str) else s[1] for s in stops])
    t = np.asarray(t, float)
    return np.stack([np.interp(t, xs, cs[:, i]) for i in range(3)], -1)

# ───────────────────────── bruit
def _h(ix, iy, iz, seed):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 16)) * 2246822519) & 0xFFFFFFFF
    return ((n ^ (n >> 15)) & 0xFFFFFF) / 0xFFFFFF

def vnoise(p, seed=0):
    """bruit de valeur 3D, sortie [-1,1]"""
    p = np.asarray(p, float)
    i = np.floor(p); f = p - i
    u = f * f * f * (f * (f * 6 - 15) + 10)
    x, y, z = i[..., 0], i[..., 1], i[..., 2]
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[..., 0] if dx else 1 - u[..., 0]) * (u[..., 1] if dy else 1 - u[..., 1]) * (u[..., 2] if dz else 1 - u[..., 2])
                r = r + w * _h(x + dx, y + dy, z + dz, seed)
    return r * 2 - 1

def fbm(p, oct=4, seed=0, gain=0.5, lac=2.03):
    p = np.asarray(p, float); a = 1; s = 0; n = 0
    for o in range(oct):
        s = s + a * vnoise(p, seed + o * 17); n += a; a *= gain; p = p * lac + 11.3
    return s / n

def p2(x, y, s=1.0, z=0.0):
    x = np.asarray(x, float); y = np.asarray(y, float)
    return np.stack([x * s, y * s, np.full(np.broadcast(x, y).shape, z, float)], -1)

def worley(p, seed=0):
    """renvoie F1, F2, id de cellule"""
    p = np.asarray(p, float); i = np.floor(p)
    f1 = np.full(p.shape[:-1], 9.); f2 = f1.copy(); cid = np.zeros(p.shape[:-1])
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i + np.array([dx, dy, dz])
                j = np.stack([_h(c[..., 0], c[..., 1], c[..., 2], seed + k) for k in range(3)], -1)
                d = np.linalg.norm(c + j - p, axis=-1)
                h = _h(c[..., 0], c[..., 1], c[..., 2], seed + 9)
                m = d < f1
                f2 = np.where(m, f1, np.minimum(f2, d)); cid = np.where(m, h, cid); f1 = np.where(m, d, f1)
    return f1, f2, cid

# ───────────────────────── maillages
def link(o, col=None):
    (col or bpy.context.scene.collection).objects.link(o); return o

def mesh(name, v, f, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, a)) for a in v], [], [tuple(map(int, a)) for a in f])
    me.validate(); me.update()
    o = link(bpy.data.objects.new(name, me))
    if smooth: me.shade_smooth()
    return o

def verts(o):
    a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)

def set_verts(o, v):
    o.data.vertices.foreach_set('co', np.asarray(v, float).ravel()); o.data.update()

def normals(o):
    a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('normal', a); return a.reshape(-1, 3)

def active(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o

def modify(o, kind, **kw):
    active(o); m = o.modifiers.new('m', kind)
    for k, v in kw.items(): setattr(m, k, v)
    bpy.ops.object.modifier_apply(modifier=m.name); return o

def apply_tf(o):
    o.data.transform(o.matrix_basis); o.matrix_basis = Matrix(); o.data.update(); return o

def place(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=1):
    s = (scale,) * 3 if np.isscalar(scale) else scale
    o.data.transform(Matrix.LocRotScale(Vector(loc), Euler(rot), Vector(s))); o.data.update(); return o

def join(objs, name=None):
    objs = [o for o in objs if o]
    if len(objs) == 1:
        if name: objs[0].name = name
        return objs[0]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); o = bpy.context.view_layer.objects.active
    if name: o.name = name
    return o

def dup(o, name=None):
    n = o.copy(); n.data = o.data.copy(); link(n)
    if name: n.name = name
    return n

def ico(r=1, sub=3, name='ico'):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r)
    o = bpy.context.object; o.name = name; o.data.shade_smooth(); return o

def cube(sx=1, sy=1, sz=1, bevel=0.0, seg=2, name='cube', sub=0, jitter=0.0, seed=0):
    """pavé biseauté en bmesh pur (pas d'opérateur : rapide même avec une scène chargée)"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if sub: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=sub, use_grid_fill=True)
    if jitter:
        v = np.array([w.co for w in bm.verts]); n = np.stack([fbm(v * 1.3 + 7 * k, 2, seed + k) for k in range(3)], -1)
        for w, d in zip(bm.verts, n * jitter): w.co += Vector(d)
    if bevel:
        bm.normal_update(); e = [x for x in bm.edges if x.is_manifold and x.calc_face_angle(0) > .6]
        bmesh.ops.bevel(bm, geom=e, offset=bevel, segments=seg, affect='EDGES', profile=.5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth(); return link(bpy.data.objects.new(name, me))

def shelve(o):
    """retire l'objet de la scène (évite les réévaluations du graphe) ; link() le remet"""
    for c in list(o.users_collection): c.objects.unlink(o)
    return o

def cyl(r1=1, r2=1, h=1, seg=16, name='cyl', bevel=0.0, rings=1, cap=True):
    """cylindre conique posé sur z=0"""
    v = []; f = []
    for i in range(rings + 1):
        t = i / rings; r = r1 + (r2 - r1) * t
        for s in range(seg):
            a = 2 * math.pi * s / seg; v.append((r * math.cos(a), r * math.sin(a), h * t))
    for i in range(rings):
        for s in range(seg):
            a = i * seg + s; b = i * seg + (s + 1) % seg; f.append((a, b, b + seg, a + seg))
    if cap: f.append(tuple(range(seg))[::-1]); f.append(tuple(rings * seg + s for s in range(seg)))
    o = mesh(name, v, f)
    if bevel: modify(o, 'BEVEL', width=bevel, segments=2, limit_method='ANGLE', angle_limit=0.6)
    o.data.shade_smooth(); return o

def lathe(profile, seg=24, name='lathe'):
    """profil [(r,z)...] du bas vers le haut"""
    v = []; f = []; n = len(profile)
    for r, z in profile:
        for s in range(seg):
            a = 2 * math.pi * s / seg; v.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(n - 1):
        for s in range(seg):
            a = i * seg + s; b = i * seg + (s + 1) % seg; f.append((a, b, b + seg, a + seg))
    if profile[0][0] > 1e-4: f.append(tuple(range(seg))[::-1])
    if profile[-1][0] > 1e-4: f.append(tuple((n - 1) * seg + s for s in range(seg)))
    o = mesh(name, v, f); modify(o, 'WELD', merge_threshold=1e-4); o.data.shade_smooth(); return o

def catmull(pts, n=8):
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = p[i-1:i+3]
            out.append(0.5 * ((2*b) + (-a + c)*t + (2*a - 5*b + 4*c - d)*t*t + (-a + 3*b - 3*c + d)*t**3))
    out.append(p[-2]); return np.array(out)

def tube(pts, radii, seg=8, name='tube', cap=True, flat=1.0, up=None):
    """balayage à repère de transport parallèle ; flat<1 aplatit la section"""
    pts = np.asarray(pts, float); n = len(pts); radii = np.broadcast_to(np.asarray(radii, float), (n,))
    T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    ref = np.array(up if up is not None else ([0, 0, 1] if abs(T[0][2]) < 0.9 else [1, 0, 0]), float)
    N = ref - T[0] * ref.dot(T[0]); N /= np.linalg.norm(N); v = []; f = []
    for i in range(n):
        N = N - T[i] * N.dot(T[i]); N /= np.linalg.norm(N) + 1e-9; B = np.cross(T[i], N)
        for s in range(seg):
            a = 2 * math.pi * s / seg
            v.append(pts[i] + radii[i] * (math.cos(a) * B + math.sin(a) * N * flat))
    for i in range(n - 1):
        for s in range(seg):
            a = i * seg + s; b = i * seg + (s + 1) % seg; f.append((a, b, b + seg, a + seg))
    if cap: f.append(tuple(range(seg))[::-1]); f.append(tuple((n - 1) * seg + s for s in range(seg)))
    return mesh(name, v, f)

def smooth(o, it=1, fac=0.5):
    return modify(o, 'SMOOTH', iterations=it, factor=fac)

def decimate(o, tris):
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > tris: modify(o, 'DECIMATE', ratio=tris / n)
    o.data.shade_smooth(); return o

def remesh(o, vox, tris=None, sm=0):
    active(o); o.data.remesh_voxel_size = vox; bpy.ops.object.voxel_remesh()
    if sm: smooth(o, sm)
    if tris: decimate(o, tris)
    o.data.shade_smooth(); return o

def rock(seed=0, size=(1, 1, 1), cuts=14, tris=320, rough=0.05, flat_top=None, name='rock', sub=4, soft=2):
    """rocher « taillé au ciseau » : sphère bruitée tranchée par des plans, arêtes adoucies"""
    r = np.random.RandomState(seed); o = ico(1, sub, name); v = verts(o)
    v *= (1 + 0.18 * fbm(v * 1.1 + seed * 3.1, 3, seed))[:, None]
    for k in range(cuts):
        n = r.normal(size=3); n[2] *= 0.7; n /= np.linalg.norm(n); d = r.uniform(0.58, 0.86)
        t = np.maximum(v @ n - d, 0); v -= t[:, None] * n
    if flat_top is not None: v[:, 2] = np.minimum(v[:, 2], flat_top + 0.03 * fbm(v * 2, 2, seed))
    v += rough * np.stack([fbm(v * 3 + 5 * k, 3, seed + k) for k in range(3)], -1)
    set_verts(o, v * np.array(size)); smooth(o, soft, 0.4); return decimate(o, tris)

# ───────────────────────── attributs peints
def paint(o, rgb, ao=None, aux=0.0):
    """couleur linéaire par sommet ; UV1 = (AO, aux)"""
    n = len(o.data.vertices); me = o.data
    rgb = np.broadcast_to(np.asarray(rgb, float), (n, 3))
    a = me.color_attributes.get('Col') or me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    a.data.foreach_set('color', np.hstack([np.clip(rgb, 0, 1), np.ones((n, 1))]).ravel())
    me.color_attributes.active_color = a
    if 'UVMap' not in me.uv_layers: me.uv_layers.new(name='UVMap')
    set_uv(o, 'Aux', np.stack([np.broadcast_to(1.0 if ao is None else ao, (n,)), np.broadcast_to(aux, (n,))], -1))
    return o

def set_uv(o, layer, per_vert):
    me = o.data; l = me.uv_layers.get(layer) or me.uv_layers.new(name=layer)
    idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx)
    l.data.foreach_set('uv', np.asarray(per_vert, float)[idx].ravel())

def get_uv(o, layer):
    me = o.data; l = me.uv_layers[layer]; idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx)
    a = np.empty(len(me.loops) * 2); l.data.foreach_get('uv', a); out = np.zeros((len(me.vertices), 2)); out[idx] = a.reshape(-1, 2); return out

def get_col(o):
    a = np.empty(len(o.data.vertices) * 4); o.data.color_attributes['Col'].data.foreach_get('color', a); return a.reshape(-1, 4)[:, :3]

def curvature(o, it=1):
    """convexité par sommet, ~[-1,1] : sert à peindre arêtes claires et creux sombres"""
    me = o.data; v = verts(o); n = normals(o); e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
    s = np.zeros_like(v); c = np.zeros(len(v)); np.add.at(s, e[:, 0], v[e[:, 1]]); np.add.at(s, e[:, 1], v[e[:, 0]]); np.add.at(c, e[:, 0], 1); np.add.at(c, e[:, 1], 1)
    d = v - s / np.maximum(c, 1)[:, None]; L = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1).mean() + 1e-9; return np.clip((d * n).sum(1) / L * 3.2, -1, 1)

def rock_paint(o, base='#8d8a86', dark='#5a5a66', light='#c9bfae', moss=None, seed=0, moss_amt=0.5):
    v = verts(o); n = normals(o); k = curvature(o)
    t = 0.46 + 0.26 * fbm(v * 0.9, 3, seed) + 0.26 * n[:, 2] + .16 * fbm(v * np.array([2.6, 2.6, .9]), 2, seed + 2)
    c = ramp([(0, dark), (0.5, base), (1, light)], t); c = mix(c, srgb(light) * 1.12, ss(.16, .55, k) * .75); c = c * (1 - .42 * ss(.0, -.45, k))[:, None]
    if moss:
        m = ss(0.45, 0.8, n[:, 2] + 0.35 * fbm(v * 1.3, 3, seed + 5) + (moss_amt - 0.5) - .35 * np.maximum(k, 0)); c = mix(c, ramp([(0, moss[0]), (1, moss[1])], 0.5 + 0.5 * fbm(v * 1.1, 2, seed + 8)), m)
    return paint(o, c)

# ───────────────────────── occlusion ambiante par lancer de rayons (Cycles)
def bake_ao(objs, dist=3.0, samples=48, occluders=(), power=1.0):
    """cuit l'AO dans UV Aux.x via le bake « couleur de sommets » de Cycles"""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.device = 'CPU'
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    sc.world.light_settings.distance = dist
    sc.render.bake.target = 'VERTEX_COLORS'; sc.render.bake.use_selected_to_active = False; sc.render.bake.margin = 0
    mat = bpy.data.materials.get('ao') or bpy.data.materials.new('ao')
    keep = {}
    for o in objs:
        keep[o.name] = [m for m in o.data.materials]
        o.data.materials.clear(); o.data.materials.append(mat)
        a = o.data.color_attributes.get('AO') or o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT')
        o.data.color_attributes.active_color = a
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.bake(type='AO')
    for o in objs:
        me = o.data; a = np.empty(len(me.vertices) * 4); me.color_attributes['AO'].data.foreach_get('color', a)
        ao = np.clip(a.reshape(-1, 4)[:, 0], 0, 1) ** power
        # adoucit entre voisins pour gommer le grain
        e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
        for _ in range(2):
            s = ao.copy(); c = np.ones(len(ao)); np.add.at(s, e[:, 0], ao[e[:, 1]]); np.add.at(s, e[:, 1], ao[e[:, 0]])
            np.add.at(c, e[:, 0], 1); np.add.at(c, e[:, 1], 1); ao = s / c
        uv = get_uv(o, 'Aux'); uv[:, 0] = ao; set_uv(o, 'Aux', uv)
        me.color_attributes.remove(me.color_attributes['AO'])
        me.color_attributes.active_color = me.color_attributes['Col']
        me.materials.clear()
        for m in keep[o.name]: me.materials.append(m)

# ───────────────────────── export
def mat(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)

def set_mat(o, name):
    o.data.materials.clear(); o.data.materials.append(mat(name)); return o

def export(path, objs=None, anim=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in (objs or bpy.context.scene.objects): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, path), export_format='GLB', use_selection=True, export_yup=True,
        export_normals=True, export_texcoords=True, export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True,
        export_materials='EXPORT', export_animations=anim, export_skins=anim, export_apply=False,
        **(dict(export_animation_mode='ACTIONS', export_force_sampling=True, export_optimize_animation_size=True) if anim else {}))
    print('EXPORT', path, os.path.getsize(os.path.join(OUT, path)) // 1024, 'Ko')

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
