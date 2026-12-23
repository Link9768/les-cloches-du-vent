"""Chapitre 2, la Forêt des Murmures : arbres géants dans la brume, souche habitée, tronc creux, village perché, Gardien endormi.
Sorties : world_2.glb, col_2.glb, kit_2.glb, level_2.json"""
from atelier import *
from kit import crown, QUAD
cos, sin, pi = math.cos, math.sin, math.pi
FG = ('#1d6b4a', '#3f9450', '#8cc257'); FG2 = ('#1f6a55', '#48945a', '#a3c765'); MO = ('#2f6b3c', '#7fae4c'); RK = ('#6f7a78', '#3c4852', '#b3b8a2')
BK = ('#4d3d35', '#927660', '#ceb48c'); BK2 = ('#4a4444', '#7f7268', '#b8ad94')
LV['rayons'] = []

# ───────────── kit de la forêt
def glow_mush(h, r, cap, seed, n=1, seg=18):
    """champignon élancé, chapeau en cloche et lamelles lumineuses (aux = lueur)"""
    P = []; rs = np.random.RandomState(seed)
    for k in range(n):
        q = 1 if k == 0 else rs.uniform(.38, .68); a = k * 2.3 + seed; x, y = (0, 0) if k == 0 else (r * 1.0 * cos(a), r * 1.0 * sin(a)); H, Rr = h * q, r * q; bend = rs.uniform(-.12, .12, 2) * H
        st = tube([(x, y, -.2), (x + bend[0] * .4, y + bend[1] * .4, H * .4), (x + bend[0], y + bend[1], H * .93)], [Rr * .26, Rr * .15, Rr * .13], 7); v = verts(st); paint(st, ramp([(0, '#8d8a86'), (.5, '#d9d2bf'), (1, '#f4efdc')], v[:, 2] / H), aux=.10); P.append(st)
        c = lathe([(Rr * .12, H * .90), (Rr * .55, H * .90 - Rr * .06), (Rr * .95, H * .90 - Rr * .16), (Rr * 1.0, H * .90 - Rr * .10), (Rr * .94, H * .90 + Rr * .12), (Rr * .72, H * .90 + Rr * .42), (Rr * .38, H * .90 + Rr * .62), (.0001, H * .90 + Rr * .68)], seg if k == 0 else max(9, seg - 6)); v = verts(c); u = np.arctan2(v[:, 1], v[:, 0]); v[:, 2] += .05 * Rr * np.sin(u * 5 + seed); v[:, 0] += x + bend[0]; v[:, 1] += y + bend[1]; set_verts(c, v); n_ = normals(c); t = (v[:, 2] - H * .75) / (Rr * .85)
        cc = ramp([(0, cap[0]), (.5, cap[1]), (1, cap[2])], t); un = n_[:, 2] < -.15; cc = np.where(un[:, None], srgb('#b8fff0'), cc); paint(c, cc, aux=np.where(un, 1., .06)); P.append(c)
        for j in range(7 if k == 0 else 4): b = ico(1, 1); aa = j * 2.399; qq = Rr * .82 * math.sqrt((j + .6) / 7.5); zz = H * .90 + Rr * .66 * (1 - (qq / Rr) ** 2.3); place(b, (x + bend[0] + qq * cos(aa), y + bend[1] + qq * sin(aa), zz), (0, 0, 0), (Rr * .09, Rr * .09, Rr * .05)); paint(b, srgb('#e9fff6'), aux=.55); P.append(b)
    return [set_mat(join(P, 'champi'), 'paint')]
def fiddle(seed, h=1.8):
    """crosse de fougère enroulée"""
    P = []; rs = np.random.RandomState(seed)
    for k in range(3):
        q = (1, .72, .5)[k]; H = h * q; a0 = k * 2.1 + seed; d = np.array([cos(a0), sin(a0), 0]); o0 = d * .12 * k; pts = [o0 + np.array([0, 0, -.1]), o0 + d * .05 * H + np.array([0, 0, H * .45]), o0 + d * .16 * H + np.array([0, 0, H * .8])]; c = o0 + d * .32 * H + np.array([0, 0, H * .86])
        for i in range(11): t = i / 10; a = pi * .95 - t * 4.3 * pi / 1.5; R = .17 * H * (1 - t) ** .8 + .012; pts.append(c + d * R * cos(a) + np.array([0, 0, R * sin(a)]))
        c_ = catmull(pts, 2); o = tube(c_, np.interp(np.linspace(0, 1, len(c_)), [0, .3, 1], [.055 * q, .045 * q, .018]) * h / 1.8 * 1.5, 5); t = np.repeat(np.linspace(0, 1, len(c_)), 5); paint(o, ramp([(0, '#5d7a3a'), (.5, '#7db04c'), (1, '#d3e88a')], t), aux=.3 * t); P.append(o)
    return [set_mat(join(P, 'crosse'), 'plant')]
def bigfern(seed):
    r = np.random.RandomState(seed); P = []; N = []; S = []
    for k in range(7): a = k * .9 + r.uniform(-.2, .2); P.append((cos(a) * .55, sin(a) * .55, .62)); N.append((cos(a) * .9, sin(a) * .9, .75)); S.append(r.uniform(1.5, 2.0))
    o = cards(P, N, np.array(S), 'frond', [mix(srgb('#2c7148'), srgb('#6cab4c'), r.rand()) for _ in P], [.85] * 7, [.7] * 7, [(n[0] * .4, n[1] * .4, 1) for n in N], roll=0, seed=seed, name='fougere', face=1); return [o]
def stele(seed):
    """pierre levée gravée d'une spirale qui s'éveille avec le vent"""
    o = rock(seed, (.5, .34, .95), 10, 260, .03, None); place(o, (0, 0, .55)); rock_paint(o, *RK, MO, seed, .62); set_mat(o, 'paint'); v = verts(o); fr = v[:, 1].min(); bvh = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); pts = []
    for i in range(46): t = i / 45; a = t * 4.6 * pi; R = .03 + .23 * t; h = bvh.ray_cast(Vector((R * cos(a), -3, .78 + R * sin(a))), Vector((0, 1, 0))); pts.append((R * cos(a), (h[0].y if h[0] else fr) - .012, .78 + R * sin(a)))
    g = tube(pts, .022, 5); paint(g, srgb('#7df3e1')); return [o, set_mat(g, 'rune')]
def lampion():
    """lampe-fleur suspendue"""
    o = lathe([(.0001, -.42), (.10, -.40), (.19, -.26), (.20, -.12), (.11, .0), (.0001, .03)], 12); paint(o, srgb('#ffd27a')); set_mat(o, 'glow'); c = lathe([(.24, -.10), (.20, .0), (.09, .09), (.0001, .12)], 12); paint(c, srgb('#4f8a4a')); r = tube([(0, 0, .1), (0, 0, .42)], .012, 4); paint(r, srgb('#cbb58a')); return [o, set_mat(join([c, r], 'l'), 'paint')]
kit_plus('_2', champi1=glow_mush(2.6, 1.15, ('#1c5a78', '#2f8fa0', '#9be0cf'), 1, 3), champi2=glow_mush(4.4, 1.7, ('#5b2f6e', '#a0559a', '#f0a8c0'), 2, 2), champi3=glow_mush(1.0, .5, ('#8a4a22', '#e08a3c', '#ffd98a'), 3, 3, 12), crosse=fiddle(1), fougere=bigfern(2), stele=stele(5), lampion=lampion())

# ───────────── arbres géants
def giant(I, x, y, z0, r, H, seed, cr=8., n=900, lean=(0, 0), pal=BK, solid=True, roots=7, leaf=True, cz=0, moss=.5):
    """tronc cannelé à contreforts, branches maîtresses, houppier en nuages de feuilles"""
    rs = np.random.RandomState(seed); S, M = (44, 30) if solid else (18, 12); V = []; zz = np.linspace(-1, 1, M + 1); zs = -7 + (H + 7) * np.linspace(0, 1, M + 1) ** 1.25; ax = lambda z: np.array([lean[0] * (max(z, 0) / H) ** 1.6 + .5 * sin(z * .13 + seed), lean[1] * (max(z, 0) / H) ** 1.6 + .5 * cos(z * .11 + seed) - .5 * cos(seed)])
    for z in zs:
        a = np.arange(S) / S * 2 * pi; fl = np.maximum(0, np.cos(a * roots / 2 + seed + .25 * np.sin(z * .3 + a))) ** 1.6; k = r * (1 - .45 * max(z, 0) / H) * (1 + .10 * np.cos(a * 11 + z * .25 + seed)) + r * 1.15 * fl * np.exp(-np.maximum(z + .6, 0) / (r * .95)); c = ax(z); V.append(np.column_stack([c[0] + k * np.cos(a), c[1] + k * np.sin(a), np.full(S, z)]))
    V = np.vstack(V); F = [(i * S + s, i * S + (s + 1) % S, (i + 1) * S + (s + 1) % S, (i + 1) * S + s) for i in range(M) for s in range(S)]; t = mesh('geant', V, F); v = verts(t); nn = normals(t); ang = np.arctan2(v[:, 1], v[:, 0]); set_verts(t, v + nn * (.16 * fbm(np.stack([ang * 4, v[:, 2] * .30, np.full(len(v), seed)], -1), 3, seed))[:, None]); bark(t, pal, None, seed, .6)
    v = verts(t); nn = normals(t); c = get_col(t); m = ss(.30, .75, fbm(np.stack([ang * 1.4, v[:, 2] * .16, np.full(len(v), seed + 3.)], -1), 3, seed + 2) + .75 * np.exp(-np.maximum(v[:, 2], 0) / 4) + .3 * nn[:, 1] + moss - .5); paint(t, mix(c, ramp([(0, MO[0]), (1, MO[1])], .5 + .5 * fbm(v * .7, 2, seed)), m * .85)); P = [t]; tips = []
    for k in range(6 if solid else 5):
        a = k * 1.05 + rs.uniform(0, .5) + seed; h = H * rs.uniform(.62, .95); b = np.array([*ax(h), h]); L = cr * rs.uniform(.7, 1.1); e = b + np.array([cos(a) * L, sin(a) * L, L * rs.uniform(.25, .7)]); br = tube(catmull([b, (b + e) / 2 + np.array([0, 0, -.6]), e], 5), np.linspace(r * .34, .12, 11), 7); bark(br, pal, MO[1], seed + k); P.append(br); tips.append(e)
    tr = join(P, 'geant'); place(tr, (x, y, z0)); put(tr, I, 'paint')
    if solid: d = dup(t if False else tr, 'COL'); vv = verts(d); d.data.materials.clear(); decimate(d, 900); COL.append(shelve(d))
    top = np.array([*ax(H), H]); bl = [((x + e[0], y + e[1], z0 + e[2] + .6 + cz), (cr * rs.uniform(.42, .60), cr * rs.uniform(.42, .60), cr * rs.uniform(.26, .36))) for e in tips] + [((x + top[0], y + top[1], z0 + top[2] + cr * .28 + cz), (cr * .72, cr * .72, cr * .42))]
    for o in crown(bl, n, cr * .40, 'broad', ('#123f3c', '#2f7d4a', '#9fd05c') if seed % 3 else ('#164038', '#3f8a44', '#c0d862'), seed, True, 'houppe', 1.0): put(o, I) if leaf or o.data.materials[0].name == 'core' else bpy.data.objects.remove(o)
    return tr

# ───────────── îles-buttes
pathA = [(0, -19), (.5, -12), (2, -5), (3.5, 2), (3.5, 9), (3.6, 17)]
A = island('A', (0, 0, 0), 20, lambda x, y: .8 * fbm(p2(x, y, .10), 3, 5) + 1.6 * gauss(x, y, -13, 8, 7) + 1.0 * gauss(x, y, 14, 8, 6) + .9 * gauss(x, y, -13, -9, 6), 31, 18, FG, pathA, 1.25, lambda x, y: 1 - ss(4.4, 3.6, np.hypot(x - 10.4, y + 5.6)))
hB = lambda x, y: .7 * fbm(p2(x, y, .09), 3, 9) + 1.2 * gauss(x, y, -6, 12, 7) - 1.5 * ss(6.4, 4.4, np.hypot(x - 9, (y + 7) * 1.1) + .6 * fbm(p2(x, y, .35), 2, 3))
B = island('B', (14, 53, 3), 20.5, hB, 37, 18, FG2, [(-3.4, -17), (-3, -10), (-4, -3), (-7, 2), (-2, 6), (4, 8)], 1.2, lambda x, y: ss(6.2, 7.4, np.hypot(x - 9, (y + 7) * 1.1)))
Cc = island('C', (0, 110, 8), 25, lambda x, y: .5 * fbm(p2(x, y, .09), 3, 12) + 1.8 * ss(15, 23, np.hypot(x, y - 1)), 43, 22, FG, [(3, -24), (2, -17), (4, -12)], 1.5, lambda x, y: 1 - .9 * ss(9, 7, np.hypot(x * .85, y - 3)))
for I, d, n in ((A, 18, 26), (B, 18, 26), (Cc, 22, 30)): I.depth = d; crag(I, n, int(d + n), pal=(RK[0], RK[1], RK[2]), moss=MO)
R_ = lambda I, x, y: I.H(I.c[0] + x, I.c[1] + y)

# ───────────── île A : la souche habitée, la racine de la cloche
def souche(I, x, y, rz):
    z = I.H(x, y) - .1; P = []; G = []; Hh = 3.0; S = 52; V = []; zs = np.linspace(-.6, Hh, 15)
    for q in zs: a = np.arange(S) / S * 2 * pi; k = 2.55 + .12 * np.cos(a * 13) + 1.25 * np.maximum(0, np.cos(a * 3.5 + .8)) ** 1.8 * math.exp(-max(q, 0) / .85) + .12 * q; V.append(np.column_stack([k * np.cos(a), k * np.sin(a), np.full(S, q)]))
    V = np.vstack(V); t = mesh('souche', V, [(i * S + s, i * S + (s + 1) % S, (i + 1) * S + (s + 1) % S, (i + 1) * S + s) for i in range(14) for s in range(S)]); v = verts(t); a = np.arctan2(v[:, 1], v[:, 0]); set_verts(t, v + normals(t) * (.10 * fbm(np.stack([a * 5, v[:, 2] * .5, 0 * a], -1), 3, 4))[:, None]); bark(t, ('#5a4436', '#9a7a5c', '#d0b088'), MO[1], 3, 1.2); P.append(t)
    cap = lathe([(1.2, Hh - .10), (2.8, Hh - .22), (3.9, Hh - .30), (4.15, Hh - .12), (4.0, Hh + .40), (3.35, Hh + 1.25), (2.3, Hh + 2.0), (1.1, Hh + 2.4), (.0001, Hh + 2.5)], 44); v = verts(cap); a = np.arctan2(v[:, 1], v[:, 0]); v[:, 2] += .10 * np.sin(a * 5) + .09 * fbm(v * .8, 2, 3); set_verts(cap, v); nn = normals(cap); c = ramp([(0, '#8e2f2b'), (.45, '#d2503c'), (1, '#f58a5c')], np.clip((v[:, 2] - Hh) / 2.5 + .25 * fbm(v * .9, 3, 6), 0, 1)); c = np.where((nn[:, 2] < -.1)[:, None], ramp([(0, '#c9a98a'), (1, '#ffeccb')], .5 + .5 * np.sin(a * 60)), c); paint(cap, c); P.append(cap); bvh = BVHTree.FromObject(cap, bpy.context.evaluated_depsgraph_get()); rs = np.random.RandomState(8)
    for k in range(23):
        a = k * 2.399; q = 3.9 * math.sqrt((k + .5) / 23.5); h = bvh.ray_cast(Vector((q * cos(a), q * sin(a), 12)), Vector((0, 0, -1)))
        if h[0]: d = ico(1, 2); s = rs.uniform(.18, .40); d.data.transform(Matrix.Translation(h[0]) @ h[1].to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((s, s, s * .28, 1))); paint(d, srgb('#fff3dc')); P.append(d)
    yb = -2.62; d = lathe([(.0001, 0), (.80, 0), (.80, .14), (.0001, .14)], 26); place(d, (0, yb - .02, 1.05), (pi / 2, 0, 0)); v = verts(d); paint(d, mix(srgb('#3a6a4a'), srgb('#74b070'), .5 + .5 * np.sin(v[:, 0] * 20))); P.append(d); ring = tube([(.90 * cos(a), yb - .05, 1.05 + .90 * sin(a)) for a in np.linspace(0, 2 * pi, 26)], .13, 7); paint(ring, srgb('#c39a68')); P.append(ring); kn = ico(.07, 2); place(kn, (.5, yb - .22, 1.05)); paint(kn, srgb('#f0c257')); P.append(kn)
    for k in range(3): P.append(stone(1.7 - .2 * k, .5, .2, (0, yb - 1.15 + .38 * k, .02 + .1 * k), 0, 20 + k, (RK[1], RK[0], RK[2]), .5))
    for a, h in ((-pi / 2 + .95, 1.55), (-pi / 2 - .95, 1.55), (.6, 1.6), (pi / 2, 1.6)):
        wp, wg = window(.55, .72, ('#7a3a34', '#c0604c', '#f0a070')); q = 2.74
        for o in wp + wg: o.data.transform(Matrix.Translation((q * cos(a), q * sin(a), h)) @ Matrix.Rotation(a + pi / 2, 4, 'Z'))
        P += wp; G += wg
    for k in range(14): o = rock(300 + k, (.27, .25, .2), 9, 70); rock_paint(o, '#8f8a86', '#55565e', '#c9c4b2', None, k); P.append(place(o, (1.9 + .2 * cos(k * 1.6), 1.0 + .2 * sin(k * 1.6), Hh + 1.1 + k * .115), (0, 0, k)))
    ct = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z')
    for o in P: o.data.transform(ct); o.data.update(); put(o, I.n, 'paint')
    for o in G: o.data.transform(ct); o.data.update(); put(o, I.n, 'glow')
    col(cap, 500); col(t, 700); LV['smoke'] = R3(*(ct @ Vector((1.9, 1.0, Hh + 2.9)))); p = ct @ Vector((0, yb - 1.2, 1.4)); LV['lanterns'].append(R3(*p))
souche(A, 10.4, -5.6, math.radians(-62))
giant('A', -14.2, 7.6, A.H(-14, 7.6), 3.0, 34, 4, 10.5, 1000, (-3, 2)); giant('A', 15.5, 11.5, A.H(15.5, 11.5) - .4, 2.4, 31, 5, 9, 800, (3, 1)); giant('A', -14.5, -11, A.H(-14.5, -11) - .4, 2.2, 29, 8, 8.5, 700, (-4, -2)); giant('A', 17.5, -13.5, -1.6, 2.0, 27, 11, 8, 650, (3, -3))
z1 = 6.4; rp = [(-13.2, 8.2, 8.2), (-10.6, 10.6, z1 + .1), (-7.4, 12.2, z1 - .7), (-2.6, 12.6, 4.5), (1.8, 10.4, 2.5), (4.6, 6.4, .7), (5.4, 2.6, -.7)]; rc = catmull(rp, 6); ro = tube(rc, np.interp(np.linspace(0, 1, len(rc)), [0, .25, .7, 1], [1.7, 1.35, 1.1, .8]), 16, flat=.72, up=(0, 0, 1)); v = verts(ro); set_verts(ro, v + normals(ro) * (.12 * fbm(v * .8, 3, 6))[:, None]); bark(ro, BK, MO[1], 6, .7); v = verts(ro); nn = normals(ro); paint(ro, mix(get_col(ro), ramp([(0, MO[0]), (1, MO[1])], .5 + .5 * fbm(v * .7, 2, 9)), ss(.35, .8, nn[:, 2] + .3 * fbm(v, 2, 3)) * .9)); put(ro, 'A', 'paint'); col(ro, 1400)
for k, (a, b) in enumerate((((-13, 6, 5), (-8.5, 2.5, -.6)), ((-15.5, 10.5, 4), (-13, 16.5, -.8)), ((-16.5, 5, 4.5), (-19, -.5, -1)))): o = tube(catmull([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2] * .78), b], 7), np.linspace(1.0, .45, 15), 11, flat=.8); bark(o, BK, MO[1], k + 20, .7); put(o, 'A', 'paint'); col(o, 260)
def ledge(I, x, y, z, r, rz, seed=0, moss=True):
    """console de bois vivant : grande plaque arrondie, dessus moussu"""
    o = lathe([(.0001, -1.0 * r * .5), (r * .45, -r * .40), (r * .86, -r * .16), (r * 1.0, -.10), (r * .98, .02), (r * .8, .07), (.0001, .08)], 30); v = verts(o); a = np.arctan2(v[:, 1], v[:, 0]); v[:, :2] *= (1 + .06 * np.sin(a * 4 + seed) + .04 * np.sin(a * 9 + seed))[:, None]; set_verts(o, v); nn = normals(o); c = ramp([(0, '#6b4a34'), (.5, '#c08a5c'), (.85, '#f2d9a6'), (1, '#fff0cf')], np.hypot(v[:, 0], v[:, 1]) / r + .06 * np.sin(np.hypot(v[:, 0], v[:, 1]) * 9)); c = mix(c, srgb(MO[1]) * .9, ss(.4, .9, nn[:, 2]) * (.75 if moss else .25) * ss(.98, .7, np.hypot(v[:, 0], v[:, 1]) / r + .25 * fbm(v * .9, 2, seed))); paint(o, c); place(o, (x, y, z), (0, 0, rz)); put(o, I, 'paint'); col(o, 420)
ledge('A', -10.0, 10.8, z1 + .15, 2.7, 0, 3); shrine('A', 0, -10.1, 11.0, z1 + .2, math.radians(28), .88)

# le tronc creux
def hollow(a, b, r, seed=0, seg=40, n=30, holes=()):
    """tronc couché et évidé : écorce dehors, bois clair dedans, sol aplani, trouées de lumière"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; s = np.array([-d[1], d[0], 0]); s /= np.linalg.norm(s); u = np.cross(d, s); V = []; F = []; ring = lambda k, i, j: k * (n + 1) * seg + i * seg + j % seg
    for k in (0, 1):
        for i in range(n + 1):
            t = i / n; c = a + (b - a) * t + np.array([0, 0, .5 * sin(pi * t)]); 
            for j in range(seg):
                q = j / seg * 2 * pi; R = r * (1 + .05 * cos(q * 6 + t * 5 + seed) + .10 * (abs(2 * t - 1) ** 6)) + .16 * float(fbm(np.array([cos(q) * 2, sin(q) * 2, t * 5]), 2, seed)); R -= (.0 if k == 0 else .34); y, zz = R * cos(q), R * sin(q)
                if k == 1: zz = max(zz, -r * .60 + .05 * sin(t * 30 + q * 3))
                e = (.7 * float(fbm(np.array([cos(q) * 1.6, sin(q) * 1.6, 3. + k * .2]), 2, seed)) if i in (0, n) else 0); V.append(c + s * y + u * zz + d * e)
    cut = lambda i, j: any(((i + .5) / n - h[0]) ** 2 / h[2] ** 2 + (((j + .5) / seg * 360 - h[1] + 180) % 360 - 180) ** 2 / h[3] ** 2 < 1 for h in holes); E = {}
    for i in range(n):
        for j in range(seg):
            if cut(i, j): continue
            F.append((ring(0, i, j), ring(0, i, j + 1), ring(0, i + 1, j + 1), ring(0, i + 1, j))[::-1]); F.append((ring(1, i, j), ring(1, i + 1, j), ring(1, i + 1, j + 1), ring(1, i, j + 1))[::-1])
            for (i2, j2, p, q) in ((i, j - 1, (i, j), (i + 1, j)), (i, j + 1, (i + 1, j + 1), (i, j + 1)), (i - 1, j, (i, j + 1), (i, j)), (i + 1, j, (i + 1, j), (i + 1, j + 1))):
                if not 0 <= i2 < n or cut(i2, j2 % seg): F.append((ring(0, *p), ring(0, *q), ring(1, *q), ring(1, *p)))
    o = mesh('creux', V, F); bpy.ops.object.select_all(action='DESELECT'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth(); v = verts(o); m = len(v) // 2; inn = np.arange(len(v)) >= m; nn = normals(o); w = np.stack([v[:, 0], v[:, 1], v[:, 2]], -1)
    c = ramp([(0, BK[0]), (.5, BK[1]), (1, BK[2])], .5 + .5 * fbm(w * np.array([.9, .9, 2.2]), 3, seed)); c = mix(c, ramp([(0, MO[0]), (1, MO[1])], .5 + .5 * fbm(w * .7, 2, seed + 2)), ss(.1, .75, nn[:, 2] + .5 * fbm(w * .5, 3, seed + 4))); ci = ramp([(0, '#6b4630'), (.5, '#b07c4e'), (1, '#e8bd84')], .5 + .5 * fbm(w * np.array([.8, .8, 3]), 3, seed + 7)); lo = ss(-r * .35, -r * .58, (w - (a + (b - a) * np.clip(((w - a) @ d) / L, 0, 1)[:, None])) @ u); ci = mix(ci, srgb('#5f7f3c'), lo * .75); paint(o, np.where(inn[:, None], ci, c)); put(o, 'A', 'paint'); col(o, 5200); return lambda t, y=0, z=0: a + (b - a) * t + np.array([0, 0, .5 * sin(pi * t)]) + s * y + u * z
za, zb = R_(A, 3.6, 17.4), R_(B, -3.4, -17.6); lr = 2.75; lg = hollow((3.6, 15.6, za + lr * .58), (10.4, 38.4, zb + lr * .58), lr, 5, holes=((.24, 78, .055, 24), (.47, 108, .075, 30), (.72, 70, .06, 26)))
LV['brambles'].append(dict(p=R3(3.7, 14.6, za), r=1.7, until=0)); inst('bramble', 3.7, 14.9, za - .5, .25, 1.0)
for t, y, k, s in ((.10, -1.55, 'champi3', 1.0), (.33, 1.6, 'champi1', .42), (.36, 1.2, 'champi3', .8), (.55, -1.6, 'champi1', .5), (.60, -1.3, 'champi3', 1.1), (.82, 1.55, 'champi3', 1.2), (.90, -1.6, 'champi1', .4)): p = lg(t, y, -lr * .58); inst(k, p[0], p[1], p[2] - .05, t * 9, s); LV['lanterns'].append(R3(p[0], p[1], p[2] + .7))
LV['rayons'] += [R3(*lg(t, 0, -1.4), .9, 9) for t in (.24, .47, .72)]; LV['motes'] += [R3(*lg(t, 0, -.5)) for t in (.2, .35, .5, .65, .8)]

# ───────────── île B : le village perché
def deck(I, x, y, z, r0, r1, seed, gaps=(), n=None):
    """plancher circulaire autour d'un tronc, étais, garde-corps en corde"""
    P = []; n = n or int(r1 * 7.4); rs = np.random.RandomState(seed); far = lambda a: all(abs((a - g[0] + pi) % (2 * pi) - pi) > g[1] for g in gaps)
    for k in range(n): a = (k + .5) / n * 2 * pi; R1 = r1 + .16 * sin(k * 2.7 + seed); P.append(plank(R1 - r0, R1 * 2 * pi / n * .95, .14, ((r0 + R1) / 2 * cos(a), (r0 + R1) / 2 * sin(a), -.07), (0, 0, a), k + seed))
    for k in range(9): a = k / 9 * 2 * pi + seed; o = tube([(r0 * .95 * cos(a), r0 * .95 * sin(a), -3.0), ((r0 + r1) * .5 * cos(a), (r0 + r1) * .5 * sin(a), -1.0), (r1 * .92 * cos(a), r1 * .92 * sin(a), -.14)], [.24, .17, .11], 7); bark(o, BK, MO[1], k); P.append(o)
    m = int(r1 * 3.6); post = []
    for k in range(m):
        a = k / m * 2 * pi; ok = far(a); p = np.array([(r1 - .15) * cos(a), (r1 - .15) * sin(a), 0]); post.append(p if ok else None)
        if ok: P.append(plank(.11, .11, 1.05, p + np.array([0, 0, .48]), (0, 0, a), k))
    for k in range(m):
        a, b = post[k], post[(k + 1) % m]
        if a is not None and b is not None:
            for h in (.55, .95): o = tube([a + (0, 0, h), (a + b) / 2 + (0, 0, h - .09), b + (0, 0, h)], .035, 5); paint(o, srgb('#d9c08c')); P.append(o)
            q = (a + b) / 2; colbox((x + q[0], y + q[1], z + .45), (.12, np.linalg.norm(b - a) * 1.02, .95), math.atan2(q[1], q[0]))
    for o in P: place(o, (x, y, z)); put(o, I, 'paint')
    c = lathe([(max(.3, r0 - .8), -.18), (r1, -.18), (r1, 0), (max(.3, r0 - .8), 0)], 32); COL.append(shelve(place(c, (x, y, z))))
def hut(I, x, y, z, rz, s=1.0, seed=0, pal=('#8a5a2f', '#c89a4c', '#f0d484')):
    """cabane ronde au toit de chaume"""
    P = []; G = []; r = 1.75; h = 2.05
    for k in range(26): a = k / 26 * 2 * pi; P.append(plank(.13, 2 * pi * r / 26 * .97, h, (r * cos(a), r * sin(a), h / 2), (0, 0, a), k + seed, ('#6a4c38', '#ab8258', '#dcbc8a')))
    for i, (r1, r2, z1_, z2) in enumerate(((2.75, 1.95, 1.72, 2.55), (2.2, 1.35, 2.28, 3.15), (1.6, .72, 2.85, 3.85), (.95, .10, 3.5, 4.65))):
        o = lathe([(r1 * .72, z1_ + .05), (r1, z1_), (r1 * 1.02, z1_ + .16), (r2, z2), (.0001, z2 + .05)], 34); v = verts(o); a = np.arctan2(v[:, 1], v[:, 0]); q = np.hypot(v[:, 0], v[:, 1]); v[:, 2] += (.10 * np.sin(a * 17 + i * 2 + seed) + .07 * np.sin(a * 7 + seed)) * (q > r1 * .9); set_verts(o, v); paint(o, ramp([(0, pal[0]), (.5, pal[1]), (1, pal[2])], np.clip(.42 + .30 * np.sin(a * 41 + i) * .6 + .35 * fbm(np.stack([a * 5, v[:, 2], 0 * a], -1), 2, seed + i) + .3 * (v[:, 2] - z1_) / (z2 - z1_) - .1, 0, 1))); P.append(o)
    kn = lathe([(.14, 4.55), (.20, 4.7), (.12, 4.9), (.05, 5.15), (.0001, 5.3)], 10); paint(kn, srgb('#c0604c')); P.append(kn); d = lathe([(.0001, 0), (.68, 0), (.68, .12), (.0001, .12)], 24); place(d, (0, -r - .03, .86), (pi / 2, 0, 0)); v = verts(d); paint(d, mix(srgb('#7a3a34'), srgb('#c86a4e'), .5 + .5 * np.sin(v[:, 0] * 22))); P.append(d); g = tube([(.76 * cos(a), -r - .06, .86 + .76 * sin(a)) for a in np.linspace(0, 2 * pi, 24)], .10, 6); paint(g, srgb('#e0c08c')); P.append(g)
    for a in (-pi / 2 + 1.15, -pi / 2 - 1.15):
        wp, wg = window(.45, .55, ('#3a6a4a', '#5f9a68', '#a8cf8a'))
        for o in wp + wg: o.data.transform(Matrix.Translation(((r + .07) * cos(a), (r + .07) * sin(a), 1.15)) @ Matrix.Rotation(a + pi / 2, 4, 'Z'))
        P += wp; G += wg
    ct = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4)
    for o in P: o.data.transform(ct); o.data.update(); put(o, I, 'paint')
    for o in G: o.data.transform(ct); o.data.update(); put(o, I, 'glow')
    colcyl(x, y, z, 1.85 * s, 2 * s, 14); c = lathe([(2.7 * s, 1.75 * s), (1.6 * s, 3.0 * s), (.0001, 4.7 * s)], 16); COL.append(shelve(place(c, (x, y, z)))); p = ct @ Vector((0, -2.6, 1.7)); LV['lanterns'].append(R3(*p))
def garland(I, a, b, n, sag=1.6):
    a, b = np.array(a, float), np.array(b, float); f = lambda t: a + (b - a) * t - np.array([0, 0, sag * 4 * t * (1 - t)]); o = tube([f(t) for t in np.linspace(0, 1, 22)], .022, 4); paint(o, srgb('#8a7350')); put(o, I, 'paint')
    for k in range(n): p = f((k + .7) / (n + .4)); inst('lampion', p[0], p[1], p[2] - .40, k * 1.7, .9 + .25 * (k % 3) / 2); LV['lanterns'].append(R3(p[0], p[1], p[2] - .7)) if k % 2 else None
bx, by, bz = B.c; V1, V2, V3 = (bx - 5.5, by + 1.5), (bx + 7.5, by + 6.5), (bx - 3.0, by + 15.0); d1, d2, d3 = bz + 6.4, bz + 8.6, bz + 11.0
giant('B', *V1, B.H(*V1) - .3, 2.1, 36, 21, 9.5, 850, (-2, -1), roots=8); giant('B', *V2, B.H(*V2) - .3, 1.9, 34, 22, 9, 800, (3, 1)); giant('B', *V3, B.H(*V3) - .3, 1.8, 35, 23, 9, 800, (-1, 3)); giant('B', bx + 17.5, by - 6.5, bz - 1.2, 2.1, 30, 25, 8.5, 700, (3, -2)); giant('B', bx - 17.5, by - 9, bz - 1.6, 1.9, 28, 26, 8, 600, (-3, 0))
an = lambda p, q: math.atan2(q[1] - p[1], q[0] - p[0]); r1, r2, r3 = 5.0, 4.7, 4.9; a12, a21, a23, a32 = an(V1, V2), an(V2, V1), an(V2, V3), an(V3, V2)
am = -2.05; deck('B', *V1, d1, 1.6, r1, 3, ((a12, .30), (am, .55))); deck('B', *V2, d2, 1.45, r2, 5, ((a21, .32), (a23, .32))); ab3 = math.radians(100); deck('B', *V3, d3, 1.4, r3, 7, ((a32, .32), (ab3, .55)))
pt = lambda p, a, r, z: (p[0] + r * cos(a), p[1] + r * sin(a), z)
bridge('B', pt(V1, a12, r1 - .1, d1 - .02), pt(V2, a21, r2 - .1, d2 - .02), 13); bridge('B', pt(V2, a23, r2 - .1, d2 - .02), pt(V3, a32, r3 - .1, d3 - .02), 15)
def hut_on(p, a, r, z, s, seed): x, y, _ = pt(p, a, r, z); hut('B', x, y, z, a + pi / 2 + pi, s, seed)
hut_on(V1, 1.9, 3.35, d1, .82, 1); hut_on(V2, .55, 3.15, d2, .80, 2); hut_on(V3, -2.35, 3.2, d3, .78, 3)
shrine('B', 1, *pt(V3, ab3 + .58, 3.25, d3), ab3 + .58 + pi / 2, .80)
mush(*pt(V1, am, r1 + 3.4, 0)[:2], B.H(*pt(V1, am, r1 + 3.4, 0)[:2]), 1.0, 20)
garland('B', pt(V1, .1, 2.0, d1 + 4.2), pt(V2, 3.3, 1.8, d2 + 4.4), 7); garland('B', pt(V2, 2.3, 1.8, d2 + 4.4), pt(V3, -.9, 1.7, d3 + 3.6), 7); garland('B', pt(V1, 1.7, 2.0, d1 + 4.6), pt(V3, -1.6, 1.7, d3 + 3.0), 6); garland('B', pt(V1, -1.0, 2.1, d1 - 2.2), (bx + 4.2, by - 3.4, bz + 3.2), 4, .8); garland('B', (bx + 4.2, by - 3.4, bz + 3.2), pt(V2, -1.8, 1.9, d2 - 4.4), 5, 1.0)
put(plank(.16, .16, 4.2, (bx + 4.2, by - 3.4, bz + 1.3), (.04, .03, .3), 5), 'B', 'paint')
hut('B', bx + 10.8, by - 13.0 + 1.2, B.H(bx + 10.8, by - 11.8) - .1, math.radians(140), 1.0, 9, ('#6a4a34', '#b07c4a', '#e8c07c')); hut('B', bx + 1.8, by + 5.2, B.H(bx + 1.8, by + 5.2) - .1, math.radians(-20), .95, 12)
wl = bz - .62; w = disc(bx + 9, by - 6.4, 7.6, wl); v = verts(w); dep = np.array([wl - B.H(x, y) for x, y, _ in v]); paint(w, (1, 1, 1)); set_uv(w, 'UVMap', np.stack([np.clip(dep / 1.2 + .02, 0, 1), np.zeros(len(v))], -1)); put(w, 'B', 'water')
for k in range(15): a = k * 2.399; q = 4.6 * math.sqrt((k + .5) / 15); inst('lotus' if k % 4 == 1 else 'lily', bx + 9 + q * cos(a), by - 6.4 + q * sin(a) * .9, wl + .015, a, .45 + .3 * (k * 7 % 5) / 5)

# ───────────── île C : le Gardien endormi
gx, gy = 0, 113.5; gz = Cc.H(gx, gy) - .35
def ell(c, r, rot=(0, 0, 0), sub=4): o = ico(1, sub); return place(o, c, rot, r)
def gardien():
    M = Matrix.Translation((gx, gy, gz))
    def fin(o, m, isl='resp_G'): o.data.transform(M); o.data.update(); put(o, isl, m); return o
    # corps lové, tête posée sur les pattes de devant, tournée vers le sud
    G = [ell((1.5, 1.0, 3.6), (8.6, 6.6, 5.0), (0, 0, .15)), ell((6.6, -1.0, 3.3), (4.6, 5.0, 4.4)), ell((-4.8, .4, 3.4), (4.6, 4.8, 4.2)), ell((-7.4, -3.0, 2.8), (3.3, 3.6, 3.0)), ell((8.0, -4.6, 1.2), (3.2, 2.4, 1.5), (0, 0, .5)), ell((-4.0, -6.9, .75), (1.5, 2.6, 1.0), (0, 0, .25)), ell((-10.0, -6.4, .75), (1.5, 2.6, 1.0), (0, 0, -.25))]
    tail = catmull([(9.8, 1.8, 2.4), (12.6, -2.0, 1.9), (11.8, -7.2, 1.35), (7.4, -10.4, 1.0), (2.6, -11.2, .7), (-.8, -10.2, .35)], 8); G.append(tube(tail, np.interp(np.linspace(0, 1, len(tail)), [0, .35, .75, 1], [1.7, 2.2, 1.7, .5]), 16, flat=.72))
    b = remesh(join(G, 'corps'), .30, None, 6); v = verts(b); set_verts(b, v + normals(b) * (.16 * fbm(v * .55, 3, 4))[:, None]); decimate(b, 9000); v = verts(b); nn = normals(b); up = ss(-.15, .55, nn[:, 2] + .25 * fbm(v * .5, 3, 8)); c = mix(ramp([(0, '#c9b48e'), (1, '#efe3c4')], .5 + .5 * fbm(v * .8, 2, 3)), ramp([(0, FG[0]), (.5, FG[1]), (1, FG[2])], .5 + .5 * fbm(v * .35, 3, 5)), up); paint(b, c); set_uv(b, 'UVMap', np.stack([np.zeros(len(v)), np.clip(ss(.45, .85, nn[:, 2]) * .85, 0, 1)], -1)); b.data.transform(M); b.data.update(); set_mat(b, 'terrain'); put(b, 'G', 'terrain'); col(b, 3600)
    # tête
    hx, hy, hz = -7.0, -8.0, 2.75; H = [ell((hx, hy, hz), (3.1, 2.9, 2.45)), ell((hx, hy - 2.0, hz - .75), (1.95, 1.7, 1.25)), ell((hx - 1.7, hy - 1.0, hz - .9), (1.35, 1.5, 1.2)), ell((hx + 1.7, hy - 1.0, hz - .9), (1.35, 1.5, 1.2))]
    h = remesh(join(H, 'tete'), .2, None, 6); decimate(h, 5200); v = verts(h); nn = normals(h); q = v - np.array([hx, hy, hz]); face = ss(1.5, .2, q[:, 1] + 1.1 + .35 * np.abs(q[:, 0]) + .8 * np.maximum(q[:, 2] - .3, 0)); c = mix(ramp([(0, FG[0]), (.6, FG[1]), (1, FG[2])], .5 + .4 * nn[:, 2] + .2 * fbm(v * .6, 2, 3)), ramp([(0, '#d8c49c'), (1, '#fff3d6')], .5 + .5 * nn[:, 2]), face); st = ss(.42, .22, np.abs(q[:, 0])) * ss(.2, 1.4, q[:, 2]) * ss(.4, -.6, q[:, 1]); c = mix(c, srgb('#e0a95c'), st * .8); paint(h, c); fin(h, 'paint', 'G'); col(h, 900)
    bvh = BVHTree.FromPolygons([Vector(p) for p in verts(h)], [tuple(p.vertices) for p in h.data.polygons]); hit = lambda x, z: (lambda r: np.array(r[0]) - np.array([gx, gy, gz]))(bvh.ray_cast(Vector((gx + x, gy + hy - 9, gz + z)), Vector((0, 1, 0))))
    ns = ell((hx, hy - 3.62, hz - .22), (.52, .30, .34)); paint(ns, srgb('#4a3038')); fin(ns, 'paint', 'G')
    for s in (-1, 1):
        L = np.array([hit(hx + s * (1.45 + .62 * cos(a)), hz + .18 - .34 * sin(a) + .10 * cos(a)) for a in np.linspace(0, pi, 13)]) + np.array([0, -.03, 0]); o = tube(L, np.interp(np.linspace(0, 1, 13), [0, .5, 1], [.05, .11, .05]), 7); paint(o, srgb('#33222c')); fin(o, 'paint', 'avant_yeux')      # paupières closes
        p = hit(hx + s * 1.45, hz + .12); dirn = np.array([s * .42, -1, .12]); dirn /= np.linalg.norm(dirn); rot = Vector(dirn).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        for (rr, dd, cc, mt, ox, oz) in ((.80, -.22, '#2a1a24', 'paint', 0, 0), (.68, -.09, '#a85a18', 'glow', 0, -.03), (.50, .02, '#160c16', 'paint', 0, -.02), (.17, .20, '#ffffff', 'glow', -.17, .20), (.08, .23, '#ffe9c0', 'glow', .16, -.20)):
            e = ico(1, 3); off = np.array([ox, 0, oz]); e.data.transform(Matrix.Translation(Vector(p + dirn * dd + off)) @ rot @ Matrix.Diagonal((rr, rr, rr * .42, 1))); paint(e, srgb(cc)); fin(e, mt, 'fin_yeux')
        lid = ico(1, 4); lv = verts(lid); lv[:, 1] = np.maximum(lv[:, 1], .40 - .16 * lv[:, 0] * s); lid.data.transform(Matrix.Identity(4)); set_verts(lid, lv); lid.data.transform(Matrix.Translation(Vector(p + dirn * -.16)) @ rot @ Matrix.Diagonal((.90, .90, .52, 1))); paint(lid, srgb('#b9b27c')); fin(lid, 'paint', 'fin_yeux')
        ear = kit.bigleaf(2.5, 1.35, 16, cup=.34, pal=('#3f8f5a', '#8cc257', '#f0e8b0'), thick=.12); ear.data.transform(Matrix.Translation((hx + s * 2.5, hy + .7, hz + 1.7)) @ Matrix.Rotation(s * 1.05, 4, 'Y') @ Matrix.Rotation(.30, 4, 'X') @ Matrix.Rotation(pi / 2, 4, 'X') @ Matrix.Translation((0, 2.2, 0))); fin(ear, 'plant')
        A0 = [np.array([hx + s * 1.0, hy + .5, hz + 2.0]), np.array([hx + s * 1.7, hy + 1.1, hz + 4.2]), np.array([hx + s * 3.1, hy + 1.5, hz + 6.0]), np.array([hx + s * 3.4, hy + 1.2, hz + 8.0])]; ac = catmull(A0, 6); o = tube(ac, np.linspace(.36, .09, len(ac)), 9); bark(o, ('#8a6f55', '#c9ad84', '#f0dfb8'), MO[1], 3); fin(o, 'paint', 'G'); tp = [A0[-1]]
        for (t, e) in ((.35, (s * -.6, -.6, 1.7)), (.55, (s * 1.9, .2, 1.1)), (.75, (s * -1.0, .4, 1.7)), (.85, (s * 1.4, -.5, 1.2))): p = ac[int(t * (len(ac) - 1))]; o = tube(catmull([p, p + np.array(e) * .55 + np.array([0, 0, -.12]), p + np.array(e)], 5), np.linspace(.17, .05, 11), 7); bark(o, ('#8a6f55', '#c9ad84', '#f0dfb8'), None, 3); fin(o, 'paint', 'G'); tp.append(p + np.array(e))
        for o in crown([((gx + p[0], gy + p[1], gz + p[2]), (.85, .85, .62)) for p in tp], 150, .85, 'blossom', ('#c77a5a', '#ffd9a0', '#fffbe6'), 5 + s, False, 'fleurs', .8): put(o, 'fin_fleurs')
        for k in range(3): o = tube([hit(hx + s * (2.05 + .1 * k), hz - .55 - .28 * k), hit(hx + s * (2.45 + .05 * k), hz - .50 - .30 * k)] + np.array([0, -.03, 0]), .05, 6); paint(o, srgb('#e0a95c')); fin(o, 'paint', 'G')
    # panache de la queue et doigts des pattes
    tb = [((gx + p[0] + 1.0 * d[0], gy + p[1] + 1.0 * d[1], gz + .75), (1.15, 1.15, .8)) for p, d in ((tail[i], (lambda t: np.array([t[1], -t[0]]) / (np.hypot(*t[:2]) + 1e-6))(tail[min(i + 1, len(tail) - 1)] - tail[max(i - 1, 0)])) for i in range(6, len(tail), 4))]; tb = [((c[0], c[1], c[2]), R) for c, R in tb]
    for o in crown(tb, 420, 1.15, 'broad', ('#1c5a40', '#4a9a4a', '#c0dc62'), 8, True, 'panache', .8): put(o, 'G')
    for px, py in ((-4.0, -9.0), (-10.0, -8.4)):
        for k in (-1, 0, 1): o = ell((px + k * .85, py - .1 * abs(k), .62), (.52, .75, .55)); paint(o, srgb('#f3e2ba')); fin(o, 'paint', 'G')
    mo = np.array([hit(hx + q, hz - .92 - .16 * math.cos(q * 2.1) * (1 if abs(q) < .8 else .2)) for q in np.linspace(-1.15, 1.15, 15)]) + np.array([0, -.03, 0]); o = tube(mo, .05, 6); paint(o, srgb('#5a3a3c')); fin(o, 'paint', 'G')
    # crinière de feuilles
    rs = np.random.RandomState(6); bl = [((gx + hx + 3.4 * cos(a), gy + hy + 2.4 + .4 * sin(a * 3), gz + hz + 2.5 * sin(a)), (1.25, 1.15, 1.0)) for a in np.linspace(-.15, pi + .15, 9)]
    for o in crown(bl, 620, 1.25, 'broad', ('#1c5a40', '#4a9a4a', '#c0dc62'), 3, True, 'criniere', .8): put(o, 'G')
    # spirales gravées dans la mousse
    B2 = BVHTree.FromPolygons([Vector(p) for p in verts(b)], [tuple(p.vertices) for p in b.data.polygons])
    for (cx_, cz_, R, w) in ((7.4, 4.1, 1.9, 1), (-2.2, 4.6, 1.35, -1), (3.0, 5.6, 1.1, 1)):
        P = []
        for i in range(70): t = i / 69; a = w * t * 5 * pi; r = .08 + R * t; h_ = B2.ray_cast(Vector((gx + cx_ + r * cos(a), gy - 30, gz + cz_ + r * sin(a) * .85)), Vector((0, 1, 0))); P.append(np.array(h_[0]) + np.array(h_[1]) * .03) if h_[0] else None
        o = tube(np.array(P), .085, 6); paint(o, srgb('#7df3e1')); put(o, 'G', 'rune')
    return b
bod = gardien(); LV['coeur'] = R3(gx, gy, gz)
bv = BVHTree.FromPolygons([Vector(p) for p in verts(bod)], [tuple(p.vertices) for p in bod.data.polygons]); top = lambda x, y: bv.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1)))[0].z
sx, sy = gx + 2.4, gy + 1.6; st = top(sx, sy); o = rock(77, (3.0, 2.6, 1.1), 18, 700, .03, .42, soft=1); rock_paint(o, *RK, MO, 4, .6); place(o, (sx, sy, st - .15)); put(o, 'C', 'paint'); col(o, 260); shrine('C', 2, sx, sy + .3, st + .32, 0, .98); LV['cime'] = R3(sx, sy, st)
for k, (x, y, s) in enumerate([(-15, -9, 1.3), (-18, 1, 1.6), (-15.5, 12, 1.4), (-6, 18.6, 1.7), (6, 18.8, 1.5), (16, 12, 1.6), (18.6, 1.5, 1.4), (16.5, -9.6, 1.5)]): inst('stele', x, 110 + y, Cc.H(x, 110 + y) - .15, math.atan2(y - 3, x) - pi / 2 + pi, s * 1.25, True); colcyl(x, 110 + y, Cc.H(x, 110 + y), .55 * s, 2.0 * s, 8)
for k, (x, y, r, H, s, cr) in enumerate([(-22, -10, 2.5, 33, 32, 10), (-23.5, 9, 2.7, 36, 34, 11), (-9, 23.5, 2.6, 37, 35, 11), (10, 24, 2.4, 35, 37, 10), (23.5, 10, 2.6, 36, 38, 11), (23, -10, 2.4, 32, 40, 10)]): giant('C', x, 110 + y, 8 - 2.2, r, H, s, cr, 760, (x * .12, y * .12))

# ───────────── chemin de la nuit : champignons-lumière au-dessus de la brume
def nplat(n, x, y, z, r, seed, rise):
    I = plat(n, x, y, z, r, seed, FG2, rise); a = 2.2 * seed; q = r * .62; X, Y = x + q * cos(a), y + q * sin(a); INST.setdefault('champi3@' + n, []).append(R3(X, Y, I.H(X, Y) - .05, a, .9, 0, 0)); LV['lanterns'].append(R3(X, Y, z + .8)); return I
P = [plat('p1', bx - 5.0, by - 24.5 + 1.5, bz + .2, .01 + 1.6, 51, FG2)] if False else []
P += [nplat('p6', 7.0, 76.6, 12.4, 1.9, 61, 2), nplat('p7', 3.2, 81.4, 11.4, 1.8, 62, 2)]
LV['updrafts'] = [dict(p=R3(-1.5, 77.6, -4), r=2.3, top=17.5, until=1)]

# ───────────── forêt lointaine et rochers noyés dans la brume
rs = np.random.RandomState(4); far = []; path_ = [(0, 0), (14, 53), (0, 110)]
while len(far) < 46:
    a = rs.uniform(0, 2 * pi); q = rs.uniform(30, 128); x, y = 5 + q * cos(a), 55 + q * sin(a) * 1.25; dmin = min(math.hypot(x - c[0], y - c[1]) for c in path_)
    if dmin < 31 or any(math.hypot(x - f[0], y - f[1]) < 12 for f in far) or (abs(x - 7) < 16 and 0 < y < 110): continue
    far.append((x, y, dmin))
for k, (x, y, dm) in enumerate(sorted(far, key=lambda f: f[2])): near_ = k < 13; giant(f'd{k % 4}', x, y, rs.uniform(-6, 2), rs.uniform(2.2, 3.9), rs.uniform(32, 46), 60 + k, rs.uniform(10, 14), 420 if near_ else 10, (rs.normal() * 3, rs.normal() * 3), BK2, False, leaf=near_)
for k, (x, y, z, r) in enumerate([(-27, 24, -7, 5), (30, 26, -6, 6), (-20, 62, -3, 6.5), (38, 74, 0, 5), (30, 92, 3, 4.5), (-30, 88, 1, 5.5)]):
    I = island(f'd{k}x', (x, y, z), r, lambda a, b: .5 * fbm(p2(a, b, .25), 2, k), 90 + k, r * 2.6, FG if k % 2 else FG2, step=.8, main=False); COL.pop()
    for j in range(3): a = j * 2.3 + k; q = r * .5; X, Y = x + q * cos(a), y + q * sin(a); inst(('champi2', 'tree2', 'champi1')[(j + k) % 3], X, Y, I.H(X, Y) - .1, a, 1.0 + .5 * (j % 2))

# ───────────── végétation
avA = [near(pathA, 2.2), cir(10.4, -5.6, 5.6), cir(-14.2, 7.6, 5.2), near([(a[0], a[1]) for a in rp], 2.0), cir(15.5, 11.5, 4), cir(-14.5, -11, 4), cir(3.6, 15.5, 4)]
avB = [near([(-3.4, -17), (-3, -10), (-4, -3), (-7, 2), (-2, 6), (4, 8)], 2.2), cir(9, -6.4, 7.2), cir(-5.5, 1.5, 4.4), cir(7.5, 6.5, 4.2), cir(-3, 15, 4), cir(10.8, -11.8, 3.6), cir(1.8, 5.2, 3.2), cir(-9.4, -6.0, 2.8)]
avC = [near([(3, -24), (2, -17), (4, -12)], 3.0), cir(0, 2, 13.4), cir(-7, -5, 6.5), cir(8, -6, 7)] + [cir(x, y, 1.6) for x, y in ((-15, -9), (-18, 1), (-15.5, 12), (-6, 18.6), (6, 18.8), (16, 12), (18.6, 1.5), (16.5, -9.6))]
FLO = {'A': ['fl_bell', 'fl_daisy', 'fl_bell'], 'B': ['fl_gold', 'fl_bell', 'fl_daisy'], 'C': ['fl_bell', 'fl_daisy', 'fl_bell']}
for I, av, sd in ((A, avA, 1), (B, avB, 2), (Cc, avC, 3)):
    scatter(I, 5, av, sd + 3, ['tree2', 'tree1'], sc=(.7, 1.0), mind=5, colr=.42); scatter(I, 9 if sd < 3 else 14, av, sd + 11, ['champi2', 'champi1', 'champi1'], sc=(.55, 1.25), mind=3.4, colr=.22); scatter(I, 16, av[:4], sd + 13, ['champi3'], sc=(.6, 1.3), mind=1.6, occ=False); scatter(I, 34, av, sd + 20, ['fougere'], sc=(.75, 1.35), mind=1.5, occ=False)
    scatter(I, 15, av, sd + 25, ['bush1', 'bush3'], sc=(.7, 1.25), mind=2); scatter(I, 40, av[:4], sd + 40, ['fern'], sc=(.8, 1.7), mind=.9, occ=False); scatter(I, 20, av[:4], sd + 50, ['crosse'], sc=(.55, 1.35), mind=1.3, occ=False); scatter(I, 20, av[:4], sd + 60, [f'rock{k}' for k in range(5)], sc=(.25, .8), mind=1.4); scatter(I, 16, av[:2], sd + 80, ['mush_s'], sc=(.7, 1.6), mind=1, occ=False)
    r = np.random.RandomState(sd + 7); FL = FLO[I.n]
    for c in range(22):
        a = r.uniform(0, 6.283); q = float(I.rad(np.array(a))) * math.sqrt(r.uniform(.02, .86)); x0, y0 = q * cos(a), q * sin(a); kd = FL[r.randint(3)]
        for j in range(r.randint(8, 18)):
            x, y = x0 + r.normal() * 1.1, y0 + r.normal() * 1.1
            if math.hypot(x, y) > float(I.rad(np.array(math.atan2(y, x)))) * .94 or any(f(x, y) for f in av[:4]): continue
            inst(kd, x + I.c[0], y + I.c[1], I.H(x + I.c[0], y + I.c[1]) - .03, r.uniform(0, 6.28), r.uniform(.75, 1.35), False, (r.normal() * .12, r.normal() * .12))
r = np.random.RandomState(12)
for k in range(46):   # fleurs et champignons sur le dos du Gardien
    a, q = r.uniform(0, 6.283), math.sqrt(r.uniform(.05, 1)); x, y = gx + 1.5 + 8 * q * cos(a), gy + .5 + 5.4 * q * sin(a); z = top(x, y)
    if math.hypot(x - sx, y - sy) < 2.8 or z < gz + 4.6: continue
    inst(('fl_bell', 'fl_daisy', 'mush_s', 'fern')[k % 4], x, y, z - .04, a, r.uniform(.8, 1.5), False)
boulders(A, [(-4.6, 4.6, A.H(-4.6, 4.6), 1.4, 1.1, .9, .3), (8.6, 13.4, A.H(8.6, 13.4), 1.5, 1.2, 1.2, .9), (-6.4, -13.4, A.H(-6.4, -13.4), 1.6, 1.3, 1.2, 0)], 1, MO, RK); boulders(B, [(bx - 12, by + 6, B.H(bx - 12, by + 6), 1.6, 1.2, 1.2, .4), (bx + 14.5, by + 1.5, B.H(bx + 14.5, by + 1.5), 1.5, 1.4, 1.1, 2)], 2, MO, RK); boulders(Cc, [(-10.5, 92.4, Cc.H(-10.5, 92.4), 2.0, 1.5, 1.4, .3), (13.6, 95.6, Cc.H(13.6, 95.6), 1.8, 1.5, 1.3, 1)], 3, MO, RK)
for x, y, I in ((-1.7, -15.5, A), (4.2, -7.2, A), (1.6, 1.8, A), (6.2, 13.6, A), (bx - 5.6, by - 14.6, B), (bx - .9, by - 5.6, B), (bx - 9.6, by - 1.5, B), (4.6, 88.4, Cc), (-.2, 93.2, Cc), (13.8, 104.2, Cc)): z = I.H(x, y); inst('lantern', x, y, z - .04, x, 1.0, True); LV['lanterns'].append(R3(x, y, z + 1.1)); colcyl(x, y, z, .3, 1.5, 8)

# ───────────── gameplay
g = lambda I, x, y, h=0: R3(x, y, I.H(x, y) + h)
LV['spawn'] = g(A, .3, -15, .1)
LV['buds'] = [g(A, 13.8, -9.4), R3(-1.2, 12.55, 5.35), g(A, -9.5, -4.5), g(B, bx + 13.2, by - 1.0), R3(*pt(V1, 2.6, 4.1, d1 + .02)), R3(*pt(V2, -.75, 3.6, d2 + .02)), g(Cc, -17.4, 118.6), g(Cc, 17.6, 106.0)]
rcp = lambda t: rc[int(t * (len(rc) - 1))]; LV['motes'] += [g(A, .4, -10.5, .9), g(A, 1.6, -5.5, .9), g(A, 3.0, 0, .9)] + [R3(*(rcp(t) + np.array([0, 0, 1.75]))) for t in (.80, .68, .56, .44, .32)]
q = pt(V1, am, r1 + 3.4, 0); LV['motes'] += [R3(q[0], q[1], bz + z) for z in (3.6, 5.4, 7.2)] + line(pt(V1, a12, r1, d1 + .9), pt(V2, a21, r2, d2 + .9), 5, -.3) + line(pt(V2, a23, r2, d2 + .9), pt(V3, a32, r3, d3 + .9), 5, -.3) + [g(B, bx - 3.3, by - 11, .9), g(B, bx - 4.6, by - 7.5, .9)]
LV['motes'] += [R3(7.0, 76.6, 13.6), R3(3.2, 81.4, 12.6)] + [R3(-1.5, 77.6, z) for z in (9, 11.5, 14)] + [g(Cc, 2.6, 90, .9), g(Cc, 3.2, 95, .9)]
tl = [(9.0, -9.2), (11.9, -6.0), (12.3, -2.0), (9.4, 1.0), (6.4, 1.8)]; LV['motes'] += [R3(gx + x, gy + y, top(gx + x, gy + y) + 1.0) for x, y in tl]
LV['rayons'] += [R3(x, y, z, r, h) for x, y, z, r, h in ((-2, 6, 0, 2.6, 26), (6, -11, 0, 2.2, 24), (-8, -7, 0, 2.4, 24), (9, 4, 0, 1.8, 24), (bx + 1, by - 9, bz, 2.6, 26), (bx + 9, by - 6, bz, 2.8, 26), (bx - 10, by + 7, bz, 2.4, 26), (bx + 2, by + 11, bz, 2.2, 28), (0, 98, 8, 3.0, 28), (-9, 107, 9, 3.2, 28), (8, 112, 10, 3.0, 28), (2, 120, 9, 3.0, 28), (-14, 38, -8, 4, 40), (24, 80, -8, 4, 40), (-16, 78, -8, 5, 42))]
finish('_2', keep_leaf=('G',))
