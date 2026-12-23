"""Kit d'éléments : arbres, buissons, fleurs, champignons, lanternes, cloches, ronces, feuille-raie…"""
from lib import *

QUAD = {'broad': (0, .5), 'small': (.5, .5), 'frond': (0, 0), 'blossom': (.5, 0)}

def cards(pts, nrm, size, quad, cols, ao, wind, shade_n, roll=None, seed=0, name='cards', face=.55, pivot=0.0):
    """nappe de cartes de feuillage orientées, normales d'ombrage « gonflées »"""
    r = np.random.RandomState(seed); q = QUAD[quad]; V = []; F = []; UV = []; C = []; A = []; NN = []
    for i, (p, n) in enumerate(zip(pts, nrm)):
        n = np.array(n) * face + r.normal(size=3) * (1 - face) * .9; n /= np.linalg.norm(n) + 1e-9
        a = r.uniform(0, 6.283) if roll is None else roll; h = np.array([0, 0, 1.]) if abs(n[2]) < .95 else np.array([1., 0, 0])
        t = np.cross(h, n); t /= np.linalg.norm(t); b = np.cross(n, t); t, b = t * math.cos(a) + b * math.sin(a), b * math.cos(a) - t * math.sin(a)
        s = (size if np.isscalar(size) else size[i]) * r.uniform(.8, 1.2) / 2; k = len(V); m = r.rand() < .5
        for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
            V.append(np.array(p) + t * (u * 2 - 1) * s + b * ((v * 2 - 1) + pivot) * s); UV.append((q[0] + (1 - u if m else u) * .5, q[1] + v * .5)); C.append(cols[i]); A.append((ao[i], wind[i])); NN.append(shade_n[i])
        F.append((k, k + 1, k + 2, k + 3))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], F); me.update(); o = link(bpy.data.objects.new(name, me))
    paint(o, np.array(C)); set_uv(o, 'UVMap', np.array(UV)); set_uv(o, 'Aux', np.array(A)); me.shade_smooth()
    N = np.array(NN, float); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; me.normals_split_custom_set_from_vertices([tuple(x) for x in N]); return set_mat(o, 'leaf')

def crown(blobs, count, size, quad='broad', pal=('#24523a', '#4f8f3c', '#a9cf5c'), seed=0, core=True, name='crown', windk=1.0):
    r = np.random.RandomState(seed); P = []; N = []; S = []; blobs = [(np.array(c, float), np.array(R if not np.isscalar(R) else (R, R, R * .8), float)) for c, R in blobs]
    vol = np.array([np.prod(R) ** (2 / 3) for _, R in blobs]); cen = np.average([c for c, _ in blobs], axis=0, weights=vol); hs = max(c[2] + R[2] for c, R in blobs); lo = min(c[2] - R[2] for c, R in blobs)
    for (c, R), w in zip(blobs, vol / vol.sum()):
        for k in range(int(count * w)):
            d = r.normal(size=3); d /= np.linalg.norm(d); d[2] = d[2] if d[2] > -.86 else -d[2]; q = r.uniform(.72, 1.0); P.append(c + d * R * q); g = d / R; N.append(g / np.linalg.norm(g))
            S.append(N[-1] * .75 + (P[-1] - cen) / (np.linalg.norm(P[-1] - cen) + 1e-6) * .35 + np.array([0, 0, .25]))
    P = np.array(P); N = np.array(N); t = (P[:, 2] - lo) / (hs - lo); occ = np.ones(len(P))
    for c, R in blobs: occ = np.minimum(occ, ss(.35, 1.0, np.linalg.norm((P - c) / R, axis=1)))
    keep = occ > .3; P, N, t, occ, S = P[keep], N[keep], t[keep], occ[keep], np.array(S)[keep]
    k = np.clip(.12 + .5 * t + .28 * N[:, 2] + .22 * fbm(P * .35 + seed, 2, seed), 0, 1); c = ramp([(0, pal[0]), (.5, pal[1]), (1, pal[2])], k)
    o = [cards(P, N, size, quad, c, .35 + .65 * occ * (.45 + .55 * ss(0, .6, t)), np.full(len(P), windk), S, seed=seed, name=name)]
    if core:
        for c0, R in blobs:
            b = ico(1, 2, 'core'); v = verts(b); v *= (1 + .12 * fbm(v * 2 + c0, 2, seed))[:, None]; set_verts(b, v * R * .70 + c0); v = verts(b); tt = np.clip((v[:, 2] - lo) / (hs - lo), 0, 1)
            paint(b, ramp([(0, pal[0]), (1, pal[1])], .25 + tt * .6) * .9, ao=.5 + .4 * tt, aux=windk * .6); set_mat(b, 'core'); o.append(b)
    return o

BARK = ('#5c463e', '#94765d', '#c4a682')
def bark(o, pal=BARK, moss=None, seed=0, s=1.0):
    v = verts(o); n = normals(o); a = np.arctan2(v[:, 1], v[:, 0]); k = .45 + .35 * fbm(np.stack([a * 3, v[:, 2] * .5 * s, np.hypot(v[:, 0], v[:, 1]) * s], -1), 3, seed) + .15 * n[:, 2]
    c = ramp([(0, pal[0]), (.5, pal[1]), (1, pal[2])], k)
    if moss: c = mix(c, srgb(moss), ss(.25, .75, n[:, 2] + .5 * fbm(v * .8 * s, 3, seed + 3)) * .85)
    return paint(o, c)

def tree(seed, H=6, lean=.4, pal=('#24523a', '#4f8f3c', '#a9cf5c'), count=330, size=1.55, spread=2.0, quad='broad', trunk=.34):
    r = np.random.RandomState(seed); top = np.array([lean * r.normal(), lean * r.normal(), H * .62]); mid = np.array([r.normal() * .35, r.normal() * .35, H * .3])
    parts = [tube(catmull([(0, 0, -.5), (0, 0, .15), mid, top], 6), np.interp(np.linspace(0, 1, 19), [0, .15, .3, 1], [trunk * 2.1, trunk * 1.35, trunk, trunk * .5]), 9)]; blobs = []
    for k in range(5):
        a = k * 2.4 + r.uniform(0, 1); st = mid + (top - mid) * r.uniform(.35, 1); e = st + np.array([math.cos(a) * spread * r.uniform(.6, 1), math.sin(a) * spread * r.uniform(.6, 1), H * r.uniform(.08, .28)])
        parts.append(tube(catmull([st, (st + e) / 2 + np.array([0, 0, -.12]), e], 4), np.linspace(trunk * .5, .05, 9), 6)); blobs.append((e + np.array([0, 0, .3]), spread * r.uniform(.58, .85)))
    blobs.append((top + np.array([0, 0, H * .2]), spread * .95)); t = join(parts, 'trunk'); bark(t, moss='#6c8f3f', seed=seed); set_mat(t, 'paint')
    v = verts(t); uv = get_uv(t, 'Aux'); uv[:, 0] = .55 + .45 * ss(0, 1.2, v[:, 2]); set_uv(t, 'Aux', uv)
    return [t] + crown(blobs, count, size, quad, pal, seed)

def bush(seed, pal, quad='small', count=70, size=.8):
    r = np.random.RandomState(seed); b = [((r.normal() * .5, r.normal() * .5, .35 + r.uniform(0, .25)), r.uniform(.5, .8)) for _ in range(4)]; return crown(b, count, size, quad, pal, seed, windk=.5)

def fern(seed):
    r = np.random.RandomState(seed); o = []; pal = ('#2f6b45', '#5fa04a')
    P = [(0, 0, .36)] * 3; N = [(math.cos(a), math.sin(a), .25) for a in (0, 2.1, 4.2)]
    return [cards(P, N, .95, 'frond', [srgb(pal[1])] * 3, [.85] * 3, [.6] * 3, [(0, 0, 1)] * 3, roll=0, seed=seed, name='fern', face=1)]

def flower(kind):
    parts = []; st = tube([(0, 0, 0), (.02, .01, .2), (.0, .03, .42)], [.012, .01, .008], 4); parts.append(paint(st, srgb('#5c9440'), ao=np.linspace(.5, 1, 12), aux=.6))
    c, core, n, L, W, up = {'daisy': ('#fffaf0', '#f7b733', 9, .12, .035, .12), 'poppy': ('#f2553d', '#3a2430', 5, .13, .085, .55), 'bell': ('#7d8cf0', '#f6e6a0', 6, .11, .05, .8), 'gold': ('#ffcf3f', '#e08a1e', 7, .09, .04, .35)}[kind]
    for k in range(n):
        a = k * 2 * math.pi / n; d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], 0]); b = np.array([0, .03, .42]); z = np.array([0, 0, 1.])
        P = [b, b + d * L * .55 + s * W + z * up * L * .5, b + d * L + z * up * L, b + d * L * .55 - s * W + z * up * L * .5]; o = mesh('pt', P, [(0, 1, 2, 3)]); paint(o, np.array([srgb(c) * .8, srgb(c), srgb(c), srgb(c)]), aux=.6); parts.append(o)
    h = ico(.035, 1); place(h, (0, .03, .435)); paint(h, srgb(core), aux=.6); parts.append(h); o = join(parts, 'flower_' + kind); return [set_mat(o, 'plant')]

def mushroom(cap='#e2573f', rad=1.6, h=1.5, seed=0, dots=True):
    st = lathe([(rad * .34, 0), (rad * .26, h * .25), (rad * .2, h * .6), (rad * .24, h * .95)], 14); v = verts(st); v[:, :2] += .06 * rad * np.sin(v[:, 2:3] * 2 + seed); set_verts(st, v); paint(st, ramp([(0, '#cdb594'), (1, '#fff3da')], v[:, 2] / h), ao=.4 + .6 * (1 - ss(h * .5, h, v[:, 2])))
    pr = [(rad * .2, h * .86), (rad * .7, h * .80), (rad * .97, h * .82), (rad * 1.0, h * .93), (rad * .9, h * 1.13), (rad * .62, h * 1.32), (rad * .3, h * 1.41), (0.0001, h * 1.43)]
    c = lathe(pr, 22); smooth(c, 1, .3); v = verts(c); n = normals(c); col = mix(srgb(cap) * .8, srgb(cap) * 1.12, ss(.9 * h, 1.4 * h, v[:, 2])); col = np.where((n[:, 2] < -.2)[:, None], srgb('#ffe9c4'), col); paint(c, col, ao=np.where(n[:, 2] < -.2, .5, 1), aux=np.where(n[:, 2] < -.2, 1., 0)); P = [st, c]
    if dots:
        r = np.random.RandomState(seed + 1); bvh = BVHTree.FromObject(c, bpy.context.evaluated_depsgraph_get())
        for k in range(11):
            a = k * 2.399; q = rad * math.sqrt((k + .6) / 12) * .9; hit = bvh.ray_cast(Vector((q * math.cos(a), q * math.sin(a), 9)), Vector((0, 0, -1)))
            if hit[0]: d = ico(1, 1); s = rad * r.uniform(.07, .14); d.data.transform(Matrix.Translation(hit[0]) @ hit[1].to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((s, s, s * .35, 1))); paint(d, srgb('#fff2d8')); P.append(d)
    return [set_mat(join(P, 'mushroom'), 'paint')]

def shelf(seed=0):
    """champignon-console de l'arbre géant (plateforme)"""
    pr = [(0.0001, -.34), (.8, -.3), (1.5, -.12), (1.95, .06), (2.0, .14), (1.8, .2), (1.0, .23), (0.0001, .24)]
    o = lathe(pr, 26, 'shelf'); v = verts(o); a = np.arctan2(v[:, 1], v[:, 0]); q = np.hypot(v[:, 0], v[:, 1]); v[:, :2] *= (1 + .07 * np.sin(a * 5 + seed) * (q / 2))[:, None]; v[:, 2] += .05 * np.sin(a * 4 + seed) * (q / 2) ** 2; set_verts(o, v); n = normals(o)
    c = ramp([(0, '#e59a55'), (.55, '#f0b873'), (.85, '#ffe6b8'), (1, '#fff6df')], q / 2 + .08 * np.sin(q * 14)); c = np.where((n[:, 2] < -.1)[:, None], srgb('#bff5ea'), c); paint(o, c, ao=np.where(n[:, 2] < -.1, .75, 1), aux=np.where(n[:, 2] < -.1, 1., 0)); return [set_mat(o, 'paint')]

def lantern():
    """lanterne de pierre moussue, foyer lumineux"""
    P = []
    b = cyl(.34, .28, .22, 8, bevel=.03); P.append(b); p = cyl(.13, .11, .62, 8); place(p, (0, 0, .2)); P.append(p); d = cyl(.16, .3, .14, 8, bevel=.02); place(d, (0, 0, .8)); P.append(d)
    for k in range(4): a = math.pi / 4 + k * math.pi / 2; q = cube(.07, .07, .34, .01); place(q, (.19 * math.cos(a), .19 * math.sin(a), 1.1), (0, 0, a)); P.append(q)
    rf = lathe([(.42, 1.24), (.47, 1.29), (.3, 1.42), (.12, 1.54), (.09, 1.62), (.05, 1.7), (.0001, 1.74)], 8); P.append(rf); o = join(P, 'lantern'); rock_paint(o, '#918c86', '#5f5e68', '#cfc6b2', ('#5f8b3c', '#98b850'), 3, .5); set_mat(o, 'paint')
    g = cube(.24, .24, .3, .05, 2, 'lampe'); place(g, (0, 0, 1.1)); paint(g, srgb('#ffd27a')); set_mat(g, 'glow'); return [o, g]

def bell():
    """cloche de bronze patiné ; origine = point d'accroche"""
    pr = [(.0001, -.06), (.16, -.08), (.27, -.17), (.33, -.36), (.36, -.62), (.41, -.86), (.52, -1.04), (.54, -1.1), (.49, -1.11), (.42, -1.0), (.3, -.6), (.0001, -.25)][::-1]
    o = lathe(pr, 28, 'bell'); v = verts(o); n = normals(o); k = .5 + .5 * fbm(v * 3, 3, 2); c = ramp([(0, '#8a5a2b'), (.5, '#d19a45'), (1, '#ffdf8f')], .55 + .3 * n[:, 2] + .2 * k); c = mix(c, srgb('#4fa595'), ss(.55, .9, k + .25 * (v[:, 2] > -.35)) * .7)
    for z in (-.34, -.9): c = np.where((np.abs(v[:, 2] - z) < .05)[:, None], srgb('#ffe7a6'), c)
    paint(o, c); r = tube([(.0, 0, -.1), (0, 0, .02), (0, 0, .14)], [.05, .06, .05], 8); paint(r, srgb('#8a5a2b')); cl = ico(.09, 2); place(cl, (0, 0, -1.08)); paint(cl, srgb('#7a4d28')); rope = tube([(0, 0, -1.1), (.01, 0, -1.4), (0, .01, -1.75)], [.022, .025, .02], 6); paint(rope, srgb('#e6d3a8')); ts = lathe([(.0001, -2.05), (.09, -2.02), (.075, -1.85), (.035, -1.74), (.0001, -1.72)], 10); paint(ts, srgb('#e2453b')); o = join([o, r, cl, rope, ts], 'bell'); return [set_mat(o, 'metal')]

def gate(seed=0):
    """portique de cloche : poteaux moussus, poutre galbée, corde tressée, rubans"""
    P = []; red = ('#8c3b34', '#c9594a', '#ef8a66')
    for s in (-1, 1):
        p = tube(catmull([(s * 1.55, 0, -.5), (s * 1.42, 0, 1.2), (s * 1.28, 0, 3.05)], 5), np.linspace(.21, .16, 11), 10); bark(p, red, '#7c9b48', seed + s); P.append(p); f = rock(seed + 5 + s, (.42, .42, .3), 10, 120); place(f, (s * 1.55, 0, .02)); rock_paint(f, moss=('#5f8b3c', '#98b850')); P.append(f)
    for z, w, r, up in ((3.1, 2.35, .2, .42), (2.45, 1.6, .11, .0)):
        x = np.linspace(-w, w, 15); b = tube(np.stack([x, 0 * x, z + up * (np.abs(x) / w) ** 2.4], -1), r, 8, flat=.8); bark(b, red, '#7c9b48', seed + 9); P.append(b)
    x = np.linspace(-2.6, 2.6, 17); t = tube(np.stack([x, 0 * x, 3.36 + .52 * (np.abs(x) / 2.6) ** 2.4], -1), np.full(17, .3), 8, flat=.36); paint(t, ramp([(0, '#3f5560'), (1, '#7596a0')], .5 + .5 * normals(t)[:, 2])); P.append(t)
    for k in range(2):
        a = np.linspace(0, 1, 40); x = -1.36 + 2.72 * a; z = 2.3 - .42 * np.sin(math.pi * a); ph = a * 34 + k * math.pi; rp = tube(np.stack([x, .05 * np.cos(ph), z + .05 * np.sin(ph)], -1), .055, 6); paint(rp, srgb('#ecd9a6') * (0.85 + .15 * k)); P.append(rp)
    o = set_mat(join(P, 'gate'), 'paint'); C = []
    for k in range(5):
        a = (k + .7) / 5.4; x = -1.36 + 2.72 * a; z = 2.24 - .42 * math.sin(math.pi * a); V = []; F = []
        for i in range(5): V += [(x - .09, .03, z - .15 * i), (x + .09, .03, z - .15 * i)]
        for i in range(4): F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        c = mesh('ruban', V, F); paint(c, srgb('#fffaf0'), aux=np.repeat(np.linspace(0, 1, 5), 2)); C.append(c)
    return [o, set_mat(join(C, 'rubans'), 'cloth')]

def lily(seed=0, flower_=False):
    v = [(0, 0, .02)]; f = []; n = 26
    for q in (.55, 1.0):
        for k in range(n + 1): a = .18 + k / n * (2 * math.pi - .36); v.append((q * math.cos(a), q * math.sin(a), .02 + .1 * q ** 6 + .02 * math.sin(a * 6 + seed)))
    for k in range(n): f.append((0, 1 + k, 2 + k)); f.append((1 + k, n + 2 + k, n + 3 + k, 2 + k))
    o = mesh('lily', v, f); modify(o, 'SOLIDIFY', thickness=.07, offset=-1); v = verts(o); q = np.hypot(v[:, 0], v[:, 1]); a = np.arctan2(v[:, 1], v[:, 0]); paint(o, mix(ramp([(0, '#7fb05a'), (.7, '#2f7a4c'), (1, '#6a9e48')], q), srgb('#a5c878'), ss(.93, 1, np.abs(np.cos(a * 6.5))) * .5)); P = [o]
    if flower_:
        for ring, (cnt, L, up) in enumerate(((9, .42, .35), (8, .36, .8), (6, .26, 1.4))):
            for k in range(cnt):
                a = k * 6.283 / cnt + ring * .3; d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], 0]); b = np.array([.25, .2, .1]); z = np.array([0, 0, 1.]); e = d + z * up; e /= np.linalg.norm(e)
                p = mesh('pt', [b, b + e * L * .5 + s * .1, b + e * L + z * .03, b + e * L * .5 - s * .1], [(0, 1, 2, 3)]); paint(p, np.array([srgb('#ff9bb8'), srgb('#ffc9d8'), srgb('#fff0f2'), srgb('#ffc9d8')])); P.append(p)
    return [set_mat(join(P, 'lily'), 'plant')]

def bigleaf(L=1.0, W=.62, seg=14, name='bigleaf', cup=.16, pal=('#3f8f45', '#8fd058', '#d9f08a'), thick=.03):
    """grande feuille nervurée : planeur, plateformes, raies-feuilles"""
    V = []; UV = []; F = []; m = 9
    for i in range(seg + 1):
        t = i / seg; w = W * (math.sin(math.pi * min(1, t ** .62)) ** .75) + .004
        for j in range(m): s = j / (m - 1) * 2 - 1; V.append((s * w, (t - .5) * 2 * L, -cup * (s * s) * w * 1.6 - .16 * L * (t - .45) ** 2 * 2 + .018 * L * math.cos(s * 3 + t * 26) * abs(s))); UV.append((s, t))
    for i in range(seg):
        for j in range(m - 1): a = i * m + j; F.append((a, a + 1, a + m + 1, a + m))
    o = mesh(name, V, F); UV = np.array(UV); s = np.abs(UV[:, 0]); t = UV[:, 1]; vein = np.maximum(1 - s * 7, 0) + .5 * ss(.82, 1, np.cos((t * 9 - s * 2.2) * 2 * math.pi)); c = ramp([(0, pal[0]), (1, pal[1])], .35 + .5 * t + .2 * s); c = mix(c, srgb(pal[2]), np.clip(vein, 0, 1) * .8); paint(o, c, aux=s)
    if thick: modify(o, 'SOLIDIFY', thickness=thick, offset=-1)
    o.data.shade_smooth(); return set_mat(o, 'plant')

def bramble(seed=0):
    """ronces de corruption : lianes torsadées noires, épines, sève incandescente"""
    r = np.random.RandomState(seed); P = []
    for k in range(9):
        a = k * .7 + r.uniform(0, .4); R0 = r.uniform(1.4, 2.3); pts = []
        for i in range(9): t = i / 8; q = R0 * (1 - .35 * math.sin(math.pi * t)); th = a + t * r.uniform(1.6, 2.8) * (1 if k % 2 else -1); pts.append((q * math.cos(th), q * math.sin(th) * .8, -.3 + 3.5 * math.sin(math.pi * t * .93) * r.uniform(.8, 1) + r.normal() * .08))
        c = catmull(pts, 5); rad = .15 * np.sin(np.linspace(.35, 2.95, len(c))) + .03; b = tube(c, rad, 7); v = verts(b); n = fbm(v * 2.2, 3, seed + k); crack = ss(.035, 0.0, np.abs(n)); paint(b, mix(ramp([(0, '#1d1626'), (1, '#4b3450')], .5 + .5 * n), srgb('#ff5a3c'), crack), aux=crack); P.append(b)
        for i in range(3, len(c) - 3, 3):
            d = r.normal(size=3); d /= np.linalg.norm(d); e = c[i] + d * (.32 + r.uniform(0, .14)); s = tube([c[i], (c[i] + e) / 2, e], [.05, .03, .004], 4); paint(s, srgb('#6d3f5c')); P.append(s)
    return [set_mat(join(P, 'bramble'), 'corrupt')]

def bird():
    V = [(0, .3, 0), (.05, .05, .03), (-.05, .05, .03), (0, -.28, 0), (.42, .12, .05), (-.42, .12, .05), (.9, -.12, 0), (-.9, -.12, 0), (.1, -.42, 0), (-.1, -.42, 0)]; F = [(0, 1, 2), (1, 3, 2), (1, 4, 3), (2, 3, 5), (4, 6, 3), (5, 3, 7), (3, 8, 9)]
    o = mesh('bird', V, F); paint(o, srgb('#ffffff'), aux=np.abs(np.array(V)[:, 0])); return [set_mat(o, 'bird')]

def tuft():
    """touffe d'herbe : brins courbes effilés"""
    V = []; F = []; T = []; r = np.random.RandomState(5)
    for k in range(5):
        a = k * 1.2566 + r.uniform(-.4, .4); d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], 0]); h = r.uniform(.72, 1.05); w = .034; b = d * .07; ln = r.uniform(.16, .42); i0 = len(V)
        for t, ww in ((0, 1.), (.5, .85), (1, 0)):
            p = b + d * ln * t * t + np.array([0, 0, h * t * (1 - .12 * t)])
            if ww: V += [p - s * w * ww, p + s * w * ww]; T += [t, t]
            else: V.append(p); T.append(t)
        F += [(i0, i0 + 1, i0 + 3, i0 + 2), (i0 + 2, i0 + 3, i0 + 4)]
    o = mesh('tuft', V, F); paint(o, (1, 1, 1), aux=np.array(T)); return [set_mat(o, 'grass')]

G1 = ('#1f5138', '#4c913d', '#b4d65c'); G2 = ('#1c4f4a', '#3f8a58', '#a4d06a'); G3 = ('#5a5a2a', '#a3a03c', '#e6d766'); PK = ('#a8486a', '#f08aa0', '#ffdfe0')
def build():
    K = {}
    def add(n, objs):
        by = {}
        for o in objs: by.setdefault(o.data.materials[0].name, []).append(o)
        K[n] = [join(v, f'{n}__{m}') for m, v in by.items()]
    add('tree1', tree(3, 6.4, .5, G1)); add('tree2', tree(8, 7.6, .6, G2, 380, 1.6, 2.3)); add('tree3', tree(14, 5.2, .5, G3, 280, 1.4, 1.8)); add('tree4', tree(21, 5.4, .7, PK, 320, 1.35, 2.0, 'blossom'))
    add('bush1', bush(1, G1)); add('bush2', bush(2, PK, 'blossom', 70, .7)); add('bush3', bush(5, G2, 'broad', 60, .8)); add('fern', fern(1))
    for k in ('daisy', 'poppy', 'bell', 'gold'): add('fl_' + k, flower(k))
    add('mush_big', mushroom()); add('mush_s', mushroom('#f0a24a', .22, .3, 3, False)); add('shelf', shelf()); add('lantern', lantern()); add('bell', bell()); add('gate', gate()); add('lily', lily()); add('lotus', lily(2, True))
    add('leafglider', [bigleaf()]); add('leafpad', [place(bigleaf(2.5, 1.9, 16, cup=.05, thick=.12), (0, 0, 0))]); add('manta', [bigleaf(1.0, 1.05, 14, cup=.1, pal=('#2e8c86', '#7fe0b4', '#f2ffd0'))]); add('bramble', bramble(2)); add('bird', bird()); add('tuft', tuft())
    for k in range(5): o = rock(60 + k, (1, 1, .85), 15, 260); rock_paint(o, moss=('#46703a', '#83a24a'), seed=k); add(f'rock{k}', [set_mat(o, 'paint')])
    return K

if __name__ == '__main__':
    import time; t = time.time(); reset(); K = build(); print('kit', round(time.time() - t, 1), 's', {k: sum(tris(o) for o in v) for k, v in K.items()}); export('kit.glb')
