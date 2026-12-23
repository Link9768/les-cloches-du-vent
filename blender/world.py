"""Le monde : quatre îles flottantes, chaumière, moulin, ruines, Grand Arbre. Sortie : world.glb, col.glb, level.json"""
from lib import *
import kit, time
from kit import cards, bark
from scipy.spatial import Delaunay
T0 = time.time()
reset(); K = kit.build()
for v in K.values():
    for o in v: shelve(o)
STATIC = {}      # (île, matériau) -> objets
COL = []         # collisions
INST = {}        # instances du kit
OCC = []         # occulteurs temporaires pour l'AO
LV = dict(bells=[], buds=[], motes=[], updrafts=[], movers=[], bounces=[], lanterns=[], brambles=[], water=[], falls=[], platforms=[], islands=[])
RS = np.random.RandomState(11)
R3 = lambda *a: [round(float(x), 3) for x in a]

def put(o, isl, m=None):
    if m: set_mat(o, m)
    STATIC.setdefault((isl, o.data.materials[0].name), []).append(o); return shelve(o)
def col(o, tr=None):
    d = dup(o, 'COL')
    if tr: decimate(d, tr)
    d.data.materials.clear(); COL.append(shelve(d)); return d
def colcyl(x, y, z, r, h, seg=10): COL.append(shelve(place(cyl(r, r, h, seg), (x, y, z))))
def colbox(c, s, rz=0): COL.append(shelve(place(cube(*s), c, (0, 0, rz))))
def inst(k, x, y, z, rz=0., s=1., occ=False, tilt=(0, 0)):
    INST.setdefault(k, []).append(R3(x, y, z, rz, s, *tilt))
    if occ:
        for o in K[k]: n = link(bpy.data.objects.new('occ', o.data)); n.location = (x, y, z); n.rotation_euler = (tilt[0], tilt[1], rz); n.scale = (s,) * 3; OCC.append(shelve(n))

def gauss(x, y, cx, cy, r): return np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (r * r))
def polydist(x, y, pts):
    d = np.full(np.shape(x), 1e9); p = catmull(np.array([(a, b, 0) for a, b in pts]), 8)[:, :2]
    for a, b in zip(p[:-1], p[1:]):
        ab = b - a; t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / (ab @ ab), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * ab[0], y - a[1] - t * ab[1]))
    return d

# ───────────── îles
class Isl: pass
def island(n, c, R, hf, seed, depth, pal, path=(), pw=1.1, dens=None, step=.62, main=True, rockf=None, squash=1.0):
    I = Isl(); I.n = n; I.c = c; I.R = R; I.hf = hf; r = np.random.RandomState(seed)
    def rad(a): p = np.stack([np.cos(a) * 1.3, np.sin(a) * 1.3, np.full(np.shape(a), seed * 1.7)], -1); return R * (1 + (.13 if main else .10) * fbm(p, 3, seed) * 1.5) * (1 if squash == 1 else np.hypot(np.cos(a), np.sin(a) * squash))
    I.rad = rad
    def H(x, y):
        q = np.hypot(x, y) / rad(np.arctan2(y, x)); lip = (.55 if main else .22) * ss(.9, 1.0, q); return hf(x, y) - lip
    I.H = lambda x, y: float(H(np.array([x - c[0]]), np.array([y - c[1]]))[0] + c[2])
    N = max(20, int(2 * math.pi * R / (step * 1.15))); A = np.arange(N) / N * 2 * math.pi; Rb = rad(A); pts = []
    g = np.arange(-R * 1.4, R * 1.4, step); X, Y = np.meshgrid(g, g); X[1::2] += step / 2; X = X + r.uniform(-.2, .2, X.shape) * step; Y = Y + r.uniform(-.2, .2, Y.shape) * step; q = np.hypot(X, Y); m = q < rad(np.arctan2(Y, X)) - step * .62
    P = np.stack([X[m], Y[m]], -1); B = np.stack([Rb * np.cos(A), Rb * np.sin(A)], -1); Q = np.vstack([P, B]); tri = Delaunay(Q).simplices; cen = Q[tri].mean(1); ok = np.hypot(cen[:, 0], cen[:, 1]) < rad(np.arctan2(cen[:, 1], cen[:, 0])) * 1.0; tri = tri[ok]
    e1 = Q[tri[:, 1]] - Q[tri[:, 0]]; e2 = Q[tri[:, 2]] - Q[tri[:, 0]]; fl = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0] < 0; tri[fl] = tri[fl][:, ::-1]
    V = [np.column_stack([Q, H(Q[:, 0], Q[:, 1])])]; nt = len(Q); F = [tuple(t) for t in tri]; M = max(7, int(depth / (1.15 if main else .55)))
    zb = V[0][len(P):, 2]; dn = depth * (.72 + .55 * fbm(np.stack([np.cos(A) * 2.1, np.sin(A) * 2.1, np.full(N, seed + 4.)], -1), 3, seed + 2)); rock_t = [np.zeros(nt)]
    for j in range(1, M + 1):
        t = j / M; k = 1 + .035 * math.sin(min(t * 6, math.pi)) - .97 * t ** 1.45; rr = Rb * k; z = zb - dn * t ** .92 * (1 + .25 * t); p = np.column_stack([rr * np.cos(A), rr * np.sin(A), z]); s = (3.4 if main else 1.25)
        f1, f2, cid = worley(p / np.array([s, s, s * 1.7]) + seed, seed); am = (1.5 if main else .42) * ss(0, .16, t) * (1 - t * .5)
        off = am * ((cid - .5) * 1.5 + ss(0, .16, f2 - f1) * .55 - .3) + am * .3 * fbm(p / s * 2.3, 2, seed); p[:, 0] += off * np.cos(A); p[:, 1] += off * np.sin(A); p[:, 2] += am * .35 * (cid - .5); V.append(p); rock_t.append(np.full(N, t))
        a0 = nt - N if j == 1 else nt + (j - 2) * N; b0 = nt + (j - 1) * N
        for i in range(N): i2 = (i + 1) % N; F.append((a0 + i, b0 + i, b0 + i2, a0 + i2))
    F.append(tuple(nt + (M - 1) * N + i for i in range(N))[::-1]); V = np.vstack(V); rt = np.concatenate(rock_t); o = mesh('ter_' + n, V, F); nn = normals(o)
    x, y, z = V.T; pd = polydist(x, y, path) if len(path) else np.full(len(V), 99.); pm = ss(pw, pw * .45, pd + .35 * fbm(p2(x, y, .8), 2, seed)) * (rt == 0)
    rk = np.maximum(ss(.0, .07 if main else .16, rt), ss(.80, .62, nn[:, 2]) * (rt == 0))
    if rockf is not None: rk = np.maximum(rk, rockf(x, y) * (rt == 0))
    gt = np.clip(.5 + .55 * fbm(p2(x, y, .11, seed), 3, seed + 3) + .18 * fbm(p2(x, y, .5, seed), 2, seed + 6), 0, 1); colr = ramp([(0, pal[0]), (.5, pal[1]), (1, pal[2])], gt)
    d = (1 - ss(.05, .5, pm)) * (1 - ss(.2, .6, rk)) * (1 - ss(.955, .995, np.hypot(x, y) / rad(np.arctan2(y, x))))
    if dens is not None: d = d * dens(x, y)
    paint(o, colr, aux=rk); set_uv(o, 'UVMap', np.stack([pm, d], -1)); o.data.transform(Matrix.Translation(c)); o.data.update(); set_mat(o, 'terrain'); STATIC[(n, 'terrain')] = [o]; I.o = o; col(o, None if not main else 9000); shelve(o)
    if main: LV['islands'].append(dict(n=n, c=R3(*c), R=R)); 
    return I

def boulders(I, spots, seed=0, moss=('#4f8038', '#9dbb50')):
    for i, (x, y, z, sx, sy, sz, rz) in enumerate(spots):
        o = rock(seed * 31 + i, (sx, sy, sz), 15, 340 if sx > 1 else 160); rock_paint(o, '#93908c', '#5c5c6a', '#d0c6b4', moss, seed + i, .55); place(o, (x, y, z), (0, 0, rz)); put(o, I.n, 'paint'); col(o, 120)
def crag(I, n, seed, big=(1.2, 3.0), rng=(.86, 1.0)):
    """rochers en kitbash sur la falaise"""
    r = np.random.RandomState(seed)
    for k in range(n):
        a = r.uniform(0, 6.283); q = I.rad(np.array(a)) ; t = r.uniform(.05, .6) ** 1.2; k_ = 1.02 - .97 * t ** 1.45; s = r.uniform(*big) * (1 - .3 * t); x, y = I.c[0] + q * k_ * math.cos(a), I.c[1] + q * k_ * math.sin(a); z = I.c[2] + float(I.hf(np.array([q * math.cos(a) * .97]), np.array([q * math.sin(a) * .97]))[0]) - 1.0 - s * .7 - I.depth * t * .95
        o = rock(seed * 77 + k, (s, s * .8, s * r.uniform(1.0, 1.7)), 14, 220); rock_paint(o, '#8f8b89', '#575767', '#c9bfae', ('#4f8038', '#8fae48'), k, .35); place(o, (x, y, z), (0, 0, a)); put(o, I.n, 'paint')

GA = ('#3a8a3e', '#6fb044', '#adca58'); GB = ('#2f8a52', '#69b552', '#b9d964'); GC = ('#4d8544', '#93ad4a', '#d6cf6c'); GD = ('#237a58', '#4fa85c', '#a6d56c')
pathA = [(2, -21), (2, -14), (0, -7), (2, 0), (3, 6), (9, 10), (16, 16), (19, 19)]
A = island('A', (0, 0, 0), 24, lambda x, y: .75 * fbm(p2(x, y, .09), 3, 5) + 3.4 * gauss(x, y, -18, 9, 9) + .5 * gauss(x, y, -10, -4, 6) + 1.1 * gauss(x, y, 15, -11, 7) + .7 * gauss(x, y, 4, 17, 6), 3, 17, GA, pathA, 1.35, lambda x, y: 1 - ss(4.6, 3.6, np.maximum(np.abs(x + 11), np.abs(y + 4.5) * 1.1)))
pathB = [(-15.5, -16), (-13, -9), (-11, 0), (-4, 5), (3, 5), (6, 3)]; pathB2 = [(-4, 5), (-9, 11), (-13, 17), (-14, 20)]
def hB(x, y):
    h = .6 * fbm(p2(x, y, .09), 3, 8) + 2.6 * ss(11, 5.5, np.hypot(x - 7, y - 9)) + 1.2 * gauss(x, y, -16, 8, 7); pd = np.hypot((x + 1.5), (y + 7.5) * 1.12) + .7 * fbm(p2(x, y, .3), 2, 3); w = ss(9.2, 6.6, pd); ch = ss(2.9, 1.3, polydist(x, y, [(3, -9), (10, -12), (16, -15), (24, -19)])) ; m = np.maximum(w, ch); return h * (1 - m) - 1.7 * w - 1.05 * ch * (1 - w)
B = island('B', (50, 52, 6), 22, hB, 7, 16, GB, pathB, 1.2, lambda x, y: ss(-.62, -.25, hB(x, y)) * (1 - ss(5.2, 4.2, np.hypot(x - 7, y - 9))))
C = island('C', (10, 100, 16), 18, lambda x, y: .5 * fbm(p2(x, y, .1), 3, 12) + .9 * ss(10, 7, np.hypot(x, y - 4)), 13, 15, GC, [(11, -14), (7, -8), (2, -3), (0, 0)], 1.2, lambda x, y: (1 - ss(7.2, 6.2, np.hypot(x, y - 4)) * .8))
Dn = island('D', (30, 162, 26), 27, lambda x, y: .7 * fbm(p2(x, y, .09), 3, 17) + 3.0 * ss(17, 5, np.hypot(x, y - 3)), 19, 24, GD, [(-9, -25), (-6, -17), (-2, -11), (0, -8)], 1.3, lambda x, y: 1 - ss(6.5, 5, np.hypot(x, y - 3)))
for I, d, n in ((A, 17, 34), (B, 16, 30), (C, 15, 28), (Dn, 24, 38)): I.depth = d; crag(I, n, d + n)

# ───────────── plateformes flottantes
def plat(n, x, y, z, r, seed, pal, sleep=None):
    I = island(n, (x, y, z), r, lambda a, b: .10 * fbm(p2(a, b, .6), 2, seed), seed, r * 1.9, pal, (), step=.36, main=False); LV['platforms'].append(dict(n=n, p=R3(x, y, z), r=r, **({'rise': sleep} if sleep else {}))); return I
P = [plat('p1', 21.8, 20.8, .7, 2.3, 21, GA), plat('p2', 27.4, 22.6, 1.9, 1.9, 22, GA), plat('p3', 28.8, 29.0, 3.1, 2.5, 23, GB),
     plat('p4', 36.6, 75.2, 7.8, 2.1, 24, GB), plat('p5', 26.6, 81.2, 12.4, 2.2, 25, GC),
     plat('p6', 17.8, 121.2, 17.8, 1.9, 26, GD, 3), plat('p7', 14.6, 126.0, 19.8, 1.8, 27, GD, 3), plat('p8', 19.8, 129.4, 21.8, 1.9, 28, GD, 3), plat('p9', 16.4, 133.8, 23.8, 1.8, 29, GD, 3)]
for i in (5, 6, 7, 8): I = P[i]; a = 2.2 * i; q = I.R * .62; x, y = I.c[0] + q * math.cos(a), I.c[1] + q * math.sin(a); LV['lanterns'].append(R3(x, y, I.c[2] + 1.1)); INST.setdefault('lantern@' + I.n, []).append(R3(x, y, I.H(x, y) - .05, a, .8, 0, 0))
# îlots de décor lointains
for k, (x, y, z, r) in enumerate([(-46, 34, 9, 6), (-38, 66, 18, 4), (88, 20, 1, 7), (92, 84, 20, 5.5), (-30, 128, 30, 6.5), (74, 120, 30, 5), (-60, -8, -4, 5), (60, -14, -7, 5), (78, 150, 40, 4)]):
    I = island(f'd{k}', (x, y, z), r, lambda a, b: .5 * fbm(p2(a, b, .25), 2, k), 40 + k, r * 1.9, (GA, GB, GC, GD)[k % 4], step=.8, main=False); COL.pop()
    for j in range(2 + k % 3): a = j * 2.3 + k; q = r * .45; inst(('tree1', 'tree2', 'tree3', 'tree4')[(j + k) % 4], x + q * math.cos(a), y + q * math.sin(a), I.H(x + q * math.cos(a), y + q * math.sin(a)) - .1, a, .75 + .2 * (j % 2))

# ───────────── petites briques d'architecture
WOOD = ('#4d3529', '#8a6342', '#c39a68')
def plank(sx, sy, sz, c, rot=(0, 0, 0), seed=0, pal=WOOD):
    o = cube(sx, sy, sz, .025, 1, 'plank', sub=0); v = verts(o); L = int(np.argmax([sx, sy, sz])); k = .5 + .4 * fbm(np.roll(v * np.array([6, 6, 6]) * np.where(np.arange(3) == L, .15, 1), 0) + seed * 3.7, 2, seed) + .12 * math.sin(seed * 2.4); paint(o, ramp([(0, pal[0]), (.5, pal[1]), (1, pal[2])], k)); return place(o, c, rot)
def stone(sx, sy, sz, c, rz=0, seed=0, pal=('#666470', '#9b948b', '#d8cbb3'), moss=.45, cuts=0):
    o = cube(sx, sy, sz, min(sx, sy, sz) * .13, 2, 'stone', sub=2, jitter=min(sx, sy, sz) * .16, seed=seed); place(o, c, (0, 0, rz)); return rock_paint(o, pal[1], pal[0], pal[2], ('#4f8038', '#9dbb50') if moss else None, seed, moss)
def roof(L, W, Hh, rows, cols_, sw=.35, pal=('#8e3c33', '#cf6347', '#f29a6b'), seed=0):
    """toit de tuiles à pente galbée, faîtage selon X"""
    r = np.random.RandomState(seed); P = []; tile = cube(1, 1, .09, .02, 1)
    for side in (-1, 1):
        for i in range(rows):
            t = i / rows; t2 = (i + 1.35) / rows; yz = lambda t: (W * t, Hh * max(0, 1 - t) ** 1.35 + sw * t ** 4 * .8)
            (y0, z0), (y1, z1) = yz(t), yz(min(t2, 1.12)); ang = math.atan2(z1 - z0, y1 - y0); ln = math.hypot(y1 - y0, z1 - z0)
            for j in range(cols_):
                w = L / cols_; x = (j + .5 + (.5 if i % 2 else 0)) * w - L / 2
                if x > L / 2: continue
                o = link(bpy.data.objects.new('t', tile.data.copy())); sag = .10 * math.cos(x / L * math.pi) ; o.data.transform(Matrix.Diagonal((w * .97, ln * 1.02, 1, 1))); place(o, (x, side * (y0 + y1) / 2, (z0 + z1) / 2 + .05 + r.uniform(0, .025) - sag + .25 * (abs(x) / (L / 2)) ** 3), (side * ang + r.normal() * .02, r.normal() * .02, r.normal() * .02))
                c = ramp([(0, pal[0]), (.5, pal[1]), (1, pal[2])], np.clip(.5 + r.normal() * .22 - .25 * t, 0, 1)); c = mix(c, srgb('#7c9b48'), .75 if r.rand() < .07 + .10 * t else 0); paint(o, c); P.append(o)
    bpy.data.objects.remove(tile); return join(P, 'roof')

def window(w=.8, h=1.0):
    P = []; G = cube(w, .06, h, .0); paint(G, srgb('#ffc766')); set_mat(G, 'glow')
    for s in (-1, 1): P += [plank(.1, .16, h + .16, (s * (w / 2 + .04), 0, 0), seed=1), plank(w + .3, .18, .11, (0, 0, s * (h / 2 + .06)), seed=2)]
    P += [plank(.05, .12, h, (0, -.02, 0), seed=3), plank(w, .12, .05, (0, -.02, 0), seed=4)]
    for s in (-1, 1): P.append(plank(.42, .07, h + .05, (s * (w / 2 + .32), -.08, 0), (0, 0, s * .25), 5, ('#2f6a68', '#4b9a8f', '#8fcab0')))
    P.append(plank(w + .3, .32, .2, (0, -.2, -h / 2 - .18), seed=6)); return P, [G]

def cottage(I, x, y, rz):
    z = I.H(x, y) - .05; P = []; G = []; r = np.random.RandomState(2); L, W, HH = 5.6, 4.2, 2.5
    for k in range(34):
        t = k / 34 * 2 * (L + W); px, py = (t - L / 2, -W / 2) if t < L else (L / 2, t - L - W / 2) if t < L + W else (L / 2 - (t - L - W), W / 2) if t < 2 * L + W else (-L / 2, W / 2 - (t - 2 * L - W)); o = rock(200 + k, (.42, .36, .34), 9, 90); rock_paint(o, moss=('#4f8038', '#9dbb50'), seed=k, moss_amt=.4); P.append(place(o, (px, py, .12 + r.uniform(-.05, .1)), (0, 0, r.uniform(0, 6))))
    w = cube(L, W, HH, .12, 2, 'mur', sub=5, jitter=.09, seed=3); v = verts(w); v[:, 2] += HH / 2; paint(w, ramp([(0, '#d9b98c'), (.35, '#f4e2bd'), (1, '#fff4da')], v[:, 2] / HH + .18 * fbm(v * .9, 3, 3))); set_verts(w, v); P.append(w)
    g = mesh('pignon', [(-L / 2 + .02, -W / 2, HH - .05), (-L / 2 + .02, W / 2, HH - .05), (-L / 2 + .02, 0, HH + 2.5), (L / 2 - .02, -W / 2, HH - .05), (L / 2 - .02, W / 2, HH - .05), (L / 2 - .02, 0, HH + 2.5)], [(1, 0, 2), (3, 4, 5)], False); paint(g, srgb('#f6e6c4')); P.append(g)
    for sx in (-1, 1):
        for sy in (-1, 1): P.append(plank(.26, .26, HH + .15, (sx * L / 2, sy * W / 2, HH / 2), (0, 0, .05), 7))
        P += [plank(.2, W + .3, .2, (sx * (L / 2 + .02), 0, HH - .02), seed=8), plank(.16, .16, 2.2, (sx * (L / 2 + .02), 0, HH + 1.05), seed=9), plank(.14, .14, 1.9, (sx * (L / 2 + .02), .75, HH + .62), (.72, 0, 0), 10), plank(.14, .14, 1.9, (sx * (L / 2 + .02), -.75, HH + .62), (-.72, 0, 0), 11)]
    for s in (-1, 1): P += [plank(L + .3, .2, .2, (0, s * (W / 2 + .02), HH - .02), seed=12), plank(.15, .15, 1.6, (-1.95, s * (W / 2 + .03), 1.6), (0, .55, 0), 13), plank(.15, .15, 1.6, (1.95, s * (W / 2 + .03), 1.6), (0, -.55, 0), 14)]
    P.append(place(roof(L + 1.5, W / 2 + .95, 2.75, 11, 15, .5, seed=5), (0, 0, HH - .28)))
    P.append(tube(catmull([(-L / 2 - .8, 0, HH + 2.75), (0, 0, HH + 2.45), (L / 2 + .8, 0, HH + 2.75)], 6), .15, 7)); bark(P[-1], ('#7c3a30', '#b9543f', '#e08a62')) if False else paint(P[-1], srgb('#a84c3c'))
    # porte ronde
    d = lathe([(.0001, 0), (.86, 0), (.86, .12), (.0001, .12)], 28); place(d, (0, -W / 2 - .1, 1.12), (math.pi / 2, 0, 0)); v = verts(d); paint(d, mix(srgb('#2f6a68'), srgb('#5bb0a0'), .5 + .5 * np.sin(v[:, 0] * 22))); P.append(d)
    ring = tube([(.95 * math.cos(a), -W / 2 - .1, 1.12 + .95 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 26)], .12, 7); paint(ring, srgb('#8a6342')); P.append(ring); kn = ico(.08, 2); place(kn, (.55, -W / 2 - .26, 1.1)); paint(kn, srgb('#f0c257')); P.append(kn)
    for k in range(3): o = stone(1.9 - .25 * k, .5, .22, (0, -W / 2 - 1.15 + .38 * k, .0 + .1 * k), 0, 20 + k, moss=.25); P.append(o)
    for wx, wy, a in ((-1.9, -W / 2 - .03, 0), (1.9, -W / 2 - .03, 0), (L / 2 + .03, .0, math.pi / 2), (0, W / 2 + .03, math.pi), (-L / 2 - .03, 0, -math.pi / 2)):
        wp, wg = window(); 
        for o in wp + wg: o.data.transform(Matrix.Translation((wx, wy, 1.45)) @ Matrix.Rotation(a, 4, 'Z'))
        P += wp; G += wg
    for k in range(20): o = rock(300 + k, (.36, .32, .27), 9, 80); rock_paint(o, '#a0958c', '#6a6068', '#d8c9b4', None, k); P.append(place(o, (-1.7 + .3 * math.cos(k * 1.6), .75 + .3 * math.sin(k * 1.6), HH + .9 + k * .135), (0, 0, k)))
    ct = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z')
    for o in P: o.data.transform(ct); o.data.update(); put(o, I.n, 'paint')
    for o in G: o.data.transform(ct); o.data.update(); put(o, I.n, 'glow')
    LV['smoke'] = R3(*(ct @ Vector((-1.7, .75, HH + 3.8)))); c = cube(L + .1, W + .1, HH + .1); c.data.transform(ct @ Matrix.Translation((0, 0, HH / 2))); COL.append(c)
    pr = mesh('cr', [(-3.5, -3, HH - .1), (3.5, -3, HH - .1), (3.5, 3, HH - .1), (-3.5, 3, HH - .1), (-3.5, 0, HH + 2.6), (3.5, 0, HH + 2.6)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]); pr.data.transform(ct); COL.append(pr)
    # vigne et fleurs
    r = np.random.RandomState(4); pts = []; ns = []
    for k in range(110): u = r.uniform(0, 1); s = r.normal() * .5 * (1 - u * .3); pts.append(ct @ Vector((L / 2 - .5 + s * .9, -W / 2 - .12, .2 + u * 2.6))); ns.append(ct.to_3x3() @ Vector((0, -1, .15)))
    for wx in (-1.9, 1.9):
        for k in range(12): pts.append(ct @ Vector((wx + r.uniform(-.55, .55), -W / 2 - .28, .92 + r.uniform(0, .16)))); ns.append(ct.to_3x3() @ Vector((0, -.7, .6)))
    n = len(pts); q = r.uniform(0, 1, n); put(cards([tuple(p) for p in pts], [tuple(a) for a in ns], .52, 'small', ramp([(0, '#2f6a3c'), (1, '#8dc04c')], q), .7 + .3 * q, np.full(n, .25), [tuple(a) for a in ns], seed=3), I.n)
    put(cards([tuple(p) for p in pts[110:]], [tuple(a) for a in ns[110:]], .42, 'blossom', np.tile(srgb('#ff8fa6'), (24, 1)), np.ones(24), np.full(24, .2), [tuple(a) for a in ns[110:]], seed=7), I.n)

cottage(A, -11.5, -4.5, math.radians(72))
# clôture, étendage, puits
def fence(I, pts):
    c = catmull(np.array([(x, y, 0) for x, y in pts]), 5)[:, :2]; prev = None
    for k, (x, y) in enumerate(c[::1]):
        z = I.H(x, y); put(plank(.12, .12, 1.05, (x, y, z + .42), (RS.normal() * .05, RS.normal() * .05, RS.uniform(0, 1)), k), I.n, 'paint')
        if prev is not None:
            for h in (.42, .74): a = np.array([*prev[:2], prev[2] + h]); b = np.array([x, y, z + h]); d = b - a; put(plank(np.linalg.norm(d) * 1.06, .05, .1, (a + b) / 2, (0, -math.asin(d[2] / np.linalg.norm(d)), math.atan2(d[1], d[0])), k + 30), I.n, 'paint')
        prev = (x, y, z)
fence(A, [(5, -20), (5.4, -15), (3.8, -10), (4.8, -5)]); fence(A, [(-3, -20), (-1.6, -15), (-3.2, -11)]); fence(B, [(-10, -18), (-9.4, -13), (-8.6, -9)] and [(50 - 18, 52 - 8), (50 - 15.5, 52 - 2), (50 - 14.5, 52 + 4)])
def laundry(I, x0, y0, x1, y1):
    za, zb = I.H(x0, y0), I.H(x1, y1); 
    for x, y, z in ((x0, y0, za), (x1, y1, zb)): put(plank(.13, .13, 2.4, (x, y, z + 1.0), seed=3), I.n, 'paint')
    t = np.linspace(0, 1, 14); L = np.stack([x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, za + (zb - za) * t + 2.12 - .3 * np.sin(math.pi * t)], -1); rp = tube(L, .018, 4); paint(rp, srgb('#efe2c0')); put(rp, I.n, 'paint'); d = np.array([x1 - x0, y1 - y0]); ln = np.hypot(*d); d /= ln
    for k, (t0, w, h, c) in enumerate([(.16, .9, 1.15, '#fffdf4'), (.37, .75, .95, '#f2c14e'), (.56, .95, 1.2, '#fff6e6'), (.77, .8, .9, '#ec6a56')]):
        V = []; F = []; n = 6
        for i in range(n + 1):
            for j in range(5): s = (j / 4 - .5) * w; p = np.array([x0, y0]) + d * (t0 * ln + s); V.append((*p, za + (zb - za) * t0 + 2.12 - .3 * math.sin(math.pi * t0) - h * i / n))
        for i in range(n):
            for j in range(4): a = i * 5 + j; F.append((a, a + 1, a + 6, a + 5))
        o = mesh('linge', V, F); paint(o, srgb(c), aux=np.repeat(np.linspace(0, 1, n + 1), 5)); put(o, I.n, 'cloth')
laundry(A, -13.5, -14.5, -7.5, -16.2)

# butte de la cloche 1
for x, y, h, r, s in ((1.6, 10.2, 1.25, 1.9, 1), (5.2, 12.4, 2.6, 1.9, 2), (3.2, 16.6, 4.1, 3.1, 3)):
    z = A.H(x, y); o = rock(500 + s, (r * 1.32, r * 1.26, h * 2.3), 26, 1500, .03, None, sub=5, soft=1); v = verts(o); v[:, 2] = np.minimum(v[:, 2], h + .05 * fbm(v * 1.2, 2, s)); set_verts(o, v); rock_paint(o, '#a09a92', '#62606e', '#dccfb8', ('#4a7a3a', '#86a84a'), s, .52); place(o, (x, y, z)); put(o, 'A', 'paint'); col(o, 260); LV.setdefault('tops', []).append(R3(x, y, z + h))
def shrine(I, i, x, y, z, rz, s=1.0):
    for q in kit.gate(i): q.data.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4)); q.data.update(); put(q, I)
    for sx in (-1, 1): p = Matrix.Rotation(rz, 4, 'Z') @ Vector((sx * 1.42 * s, 0, 0)); colcyl(x + p.x, y + p.y, z - .3, .22 * s, 3.4 * s, 8)
    LV['bells'].append(dict(i=i, p=R3(x, y, z), rz=rz, s=s)); inst('bramble', x, y, z - .1, rz, s * .92)
shrine('A', 0, 3.2, 17.0, A.H(3.2, 16.6) + 4.05, 0)
# passerelle rompue + ronces
def bridge(I, a, b, n):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; s = np.array([-d[1], d[0], 0]); rz = math.atan2(d[1], d[0])
    for k in range(n): t = k / (n - 1); p = a + (b - a) * t - np.array([0, 0, .25 * math.sin(math.pi * t) + (.35 * max(0, t - .8) / .2)]); put(plank(L / n * .86, 1.75, .11, p, (RS.normal() * .05, RS.normal() * .04, rz + RS.normal() * .05), k), I, 'paint')
    for q in (-1, 1):
        for k in range(4): t = k / 3; p = a + (b - a) * t + s * q * .95; put(plank(.13, .13, 1.4, p + np.array([0, 0, .4]), (RS.normal() * .06, 0, rz), k), I, 'paint')
        x = np.linspace(0, 1, 19); rp = tube(a + (b - a) * x[:, None] + s * q * .95 + np.stack([0 * x, 0 * x, 1.0 - .2 * np.abs(np.sin(x * 3 * math.pi))], -1), .035, 5); paint(rp, srgb('#d9c08c')); put(rp, I, 'paint')
    colbox((a + b) / 2 - np.array([0, 0, .2]), (L, 1.7, .22), rz)
za = A.H(15.2, 14.6); bridge('A', (15.2, 14.6, za + .1), (18.8, 18.0, za + .35), 9)
LV['brambles'].append(dict(p=R3(14.8, 14.2, za), r=1.7, until=0)); inst('bramble', 14.8, 14.2, za - .4, .78, .9)

# ───────────── île B : étang, moulin
wl = 6 - .62
def disc(cx, cy, r, z, seg=40):
    V = [(cx, cy, z)] + [(cx + r * q * math.cos(a), cy + r * q * math.sin(a), z) for q in (.33, .66, 1) for a in np.linspace(0, 2 * math.pi, seg, endpoint=False)]; F = [(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)]
    for j in range(2):
        for k in range(seg): a = 1 + j * seg + k; b = 1 + j * seg + (k + 1) % seg; F.append((a, a + seg, b + seg, b))
    return mesh('water', V, F)
w = disc(48.5, 44.5, 10.5, wl); river = catmull([(53, 43, 0), (60, 40, 0), (66, 37, 0), (70.5, 34.5, 0)], 6); V = []; F = []
for i, p in enumerate(river):
    d = river[min(i + 1, len(river) - 1)] - river[max(i - 1, 0)]; d /= np.linalg.norm(d); s = np.array([-d[1], d[0], 0])
    for j in range(5): V.append(p + s * (j / 4 - .5) * 6 + np.array([0, 0, wl + .004]))
for i in range(len(river) - 1):
    for j in range(4): a = i * 5 + j; F.append((a, a + 5, a + 6, a + 1))
rv = mesh('river', V, F)
for o in (w, rv):
    v = verts(o); dep = np.array([wl - B.H(x, y) if np.hypot(x - 50, y - 52) < 24 else .8 for x, y, _ in v]); paint(o, (1, 1, 1)); set_uv(o, 'UVMap', np.stack([np.clip(dep / 1.6 + .02, 0, 1), np.zeros(len(v))], -1)); put(o, 'B', 'water')
# cascade : bord réel de l'île le long du bras
a0 = math.atan2(34.5 - 52, 70.5 - 50); rb = float(B.rad(np.array(a0))); ex, ey = 50 + rb * math.cos(a0) * .985, 52 + rb * math.sin(a0) * .985
def fall(isl, x, y, z, a, w, h, n=18):
    V = []; F = []; U = []; d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], 0])
    for layer in range(2):
        b0 = len(V)
        for i in range(n + 1):
            t = i / n; out = -.8 + 2.6 * (1 - math.exp(-t * 4)) + .5 * layer * t + t * .6; zz = z - h * max(0, t - .03) ** 1.25; ww = w * (1 + .5 * t) * (1 - .3 * layer)
            for j in range(7): q = j / 6 * 2 - 1; V.append(np.array([x, y, zz]) + d * (out + .35 * (1 - q * q)) + s * q * ww / 2); U.append((q, t))
        for i in range(n):
            for j in range(6): k = b0 + i * 7 + j; F.append((k, k + 7, k + 8, k + 1))
    o = mesh('fall', V, F); paint(o, (1, 1, 1)); set_uv(o, 'UVMap', np.array(U)); put(o, isl, 'fall'); LV['falls'].append(R3(x, y, z, a, w, h))
fall('B', ex, ey, wl + .02, a0, 4.0, 34)
lp = [(-8.6, -8.2, 1.05), (-6.3, -5.6, 1.1), (-3.2, -7.4, 1.25), (-.2, -5.0, 1.15), (2.2, -7.6, 1.2), (4.8, -5.4, 1.1), (-2.6, -10.6, 1.0), (1.6, -11.2, .9)]
for k, (x, y, s) in enumerate(lp): inst('lotus' if k in (3, 6) else 'lily', 50 + x, 52 + y, wl + .02, k * 1.3, s); colcyl(50 + x, 52 + y, wl - .5, s * .95, .56, 14)
for k in range(16): a = RS.uniform(0, 6.28); q = RS.uniform(2, 7.4); inst('lily' if k % 4 else 'lotus', 48.5 + q * math.cos(a), 44.5 + q * math.sin(a), wl + .01, a, RS.uniform(.28, .5))
def windmill(I, x, y):
    z = I.H(x, y) - .1; P = []; G = []; TW = lambda t: 3.35 - 1.25 * t + .35 * math.exp(-t * 9); Ht = 11.5
    t = lathe([(TW(k / 22), Ht * k / 22) for k in range(23)], 40); v = verts(t); set_verts(t, v * (1 + .012 * fbm(v * .9, 2, 5))[:, None]); v = verts(t); paint(t, ramp([(0, '#cfae83'), (.18, '#f1dfba'), (1, '#fff7e2')], np.clip(v[:, 2] / Ht + .22 * fbm(v * .6, 3, 6), 0, 1))); P.append(t); r = np.random.RandomState(9)
    for row in range(5):
        for k in range(22):
            if r.rand() < row * .2: continue
            a = (k + .5 * (row % 2)) / 22 * 6.283; q = TW(row * .5 / Ht) - .08; o = rock(600 + row * 30 + k, (.5, .3, .29), 8, 70); rock_paint(o, '#a59a8f', '#6d6670', '#ddcfb8', ('#4f8038', '#9dbb50') if row == 0 else None, k, .4); P.append(place(o, (q * math.cos(a), q * math.sin(a), .1 + row * .48), (0, 0, a + math.pi / 2)))
    cap = lathe([(2.55, 0), (2.75, .06), (2.62, .5), (2.2, 1.35), (1.45, 2.2), (.6, 2.8), (.14, 3.05), (.16, 3.35), (.0001, 3.6)], 30); v = verts(cap); a = np.arctan2(v[:, 1], v[:, 0]); paint(cap, mix(ramp([(0, '#2b6a72'), (.5, '#4a9b9b'), (1, '#9ad6bd')], np.clip(.5 + .35 * np.sin(a * 15) * .6 + .3 * fbm(v * 1.2, 2, 3), 0, 1)), srgb('#7c9b48'), ss(.3, .7, fbm(v * .8, 3, 9)) * .6)); place(cap, (0, 0, Ht - .1)); P.append(cap)
    for k in range(15):   # bardeaux de la coiffe
        for j in range(5): a = (k + .5 * (j % 2)) / 15 * 6.283; q = [2.62, 2.38, 2.0, 1.5, .95][j]; zz = [.4, .95, 1.5, 2.05, 2.5][j]; tl = plank(.92 * q / 2.4, .1, .72, (0, 0, 0), (.32 + j * .2, 0, 0), k + j * 9, ('#2b6a72', '#4a9b9b', '#8fd0bb')); P.append(place(tl, (q * math.cos(a), q * math.sin(a), Ht + zz), (0, 0, a - math.pi / 2)) if False else tl); tl.data.transform(Matrix.Translation((q * math.cos(a) * 1.03, q * math.sin(a) * 1.03, Ht + zz)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z'))
    d = lathe([(.0001, 0), (.9, 0), (.9, .12), (.0001, .12)], 26); a = math.radians(205); q = TW(.1) + .0; d.data.transform(Matrix.Translation((q * math.cos(a), q * math.sin(a), 1.2)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')); paint(d, srgb('#a8483d')); P.append(d); ring = tube([(math.cos(b), 0, math.sin(b)) for b in np.linspace(0, 6.283, 24)], .13, 7); ring.data.transform(Matrix.Translation((q * math.cos(a) * 1.03, q * math.sin(a) * 1.03, 1.2)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z')); paint(ring, srgb('#8a6342')); P.append(ring)
    for a, h in ((4.9, 3.2), (2.2, 3.6), (.9, 3.4), (3.6, 9.2), (5.6, 9.4), (1.9, 9.2)):
        wp, wg = window(.62, .85); q = TW(h / Ht)
        for o in wp + wg: o.data.transform(Matrix.Translation((q * math.cos(a), q * math.sin(a), h)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z')); 
        P += wp; G += wg
    dk = 6.2; r0, r1 = TW(dk / Ht) - .1, 5.3; nP = 44     # galerie
    for k in range(nP): a = (k + .5) / nP * 6.283; P.append(plank(r1 - r0, r1 * 6.283 / nP * .93, .12, ((r0 + r1) / 2 * math.cos(a), (r0 + r1) / 2 * math.sin(a), dk - .06), (0, 0, a), k))
    for k in range(11): a = k / 11 * 6.283; P.append(plank(.16, .16, 2.9, ((r1 + r0) / 2 * math.cos(a), (r1 + r0) / 2 * math.sin(a), dk - 1.15), (0, .95, a), k)) 
    gap = math.radians(-32); posts = []
    for k in range(22):
        a = k / 22 * 6.283; dlt = (a - gap + math.pi) % 6.283 - math.pi
        if abs(dlt) < .27: posts.append(None); continue
        p = np.array([(r1 - .12) * math.cos(a), (r1 - .12) * math.sin(a), dk]); P.append(plank(.11, .11, .95, p + np.array([0, 0, .45]), (0, 0, a), k)); posts.append(p + np.array([0, 0, .9]))
    for k in range(22):
        a, b = posts[k], posts[(k + 1) % 22]
        if a is not None and b is not None: o = tube([a, (a + b) / 2 - np.array([0, 0, .1]), b], .045, 5); paint(o, srgb('#c39a68')); P.append(o)
    ct = Matrix.Translation((x, y, z))
    for k in range(7):   # marches en spirale
        a = gap - math.radians(40) * (6 - k) - math.radians(8); hh = .95 + k * .83; q = 6.5; P += [plank(2.6, .68, .16, (q * math.cos(a) - j * .71 * math.sin(a), q * math.sin(a) + j * .71 * math.cos(a), hh - .08), (0, 0, a), k * 3 + 50 + j) for j in (-1, 0, 1)]; P += [plank(.17, .17, 4.3, (4.35 * math.cos(a) - j * .7 * math.sin(a), 4.35 * math.sin(a) + j * .7 * math.cos(a), hh - 1.1), (0, 1.18, a), k + 3) for j in (-1, 1)]; colbox((x + q * math.cos(a), y + q * math.sin(a), z + hh - .1), (2.6, 2.1, .2), a); LV['motes'].append(R3(x + q * math.cos(a), y + q * math.sin(a), z + hh + .9))
    for o in P: o.data.transform(ct); o.data.update(); put(o, I.n, 'paint')
    for o in G: o.data.transform(ct); o.data.update(); put(o, I.n, 'glow')
    c = lathe([(TW(k / 6), Ht * k / 6) for k in range(7)], 18); COL.append(place(c, (x, y, z))); c = lathe([(2.7, 0), (2.2, 1.35), (.6, 2.8), (.0001, 3.4)], 14); COL.append(place(c, (x, y, z + Ht))); c = lathe([(r0 - .3, dk - .2), (r1, dk - .2), (r1, dk), (r0 - .3, dk)], 30); COL.append(place(c, (x, y, z)))
    for k in range(22):
        if posts[k] is not None and posts[(k + 1) % 22] is not None: m = (posts[k] + posts[(k + 1) % 22]) / 2; colbox((x + m[0], y + m[1], z + dk + .4), (.12, 1.5, .85), math.atan2(m[1], m[0]))
    # ailes
    S = []; CL = []; hub = tube([(0, 0, 0), (0, -1.0, 0), (0, -1.25, 0)], [.24, .3, .12], 10); bark(hub); S.append(hub)
    for k in range(4):
        M = Matrix.Rotation(k * math.pi / 2 + .3, 4, 'Y'); Q = [plank(.17, .15, 7.0, (0, -.92, 3.6), seed=k)]
        for i in range(8): Q.append(plank(1.6, .06, .07, (.62, -.92, 1.35 + i * .78), seed=i))
        for xx in (1.4,): Q.append(plank(.07, .06, 5.7, (xx, -.92, 4.0), seed=i))
        V = []; F = []
        for i in range(9):
            for j in range(4): u = j / 3; V.append((.1 + 1.28 * u, -.98 - .18 * math.sin(math.pi * u), 1.3 + 5.4 * i / 8))
        for i in range(8):
            for j in range(3): a = i * 4 + j; F.append((a, a + 1, a + 5, a + 4))
        c = mesh('toile', V, F); vv = np.array(V); paint(c, np.where((np.floor((vv[:, 2] - 1.3) / 1.36) % 2 == 0)[:, None], srgb('#fff7e4'), srgb('#ef8a62')), aux=0.15); 
        M = M @ Matrix.Diagonal((1.12, 1, .77, 1))
        for o in Q + [c]: o.data.transform(M); o.data.update()
        S += Q; CL.append(c)
    s = set_mat(join(S, 'sails'), 'paint'); c = set_mat(join(CL, 'sails_cloth'), 'cloth'); LV['sails'] = dict(p=R3(x + 2.3 * math.cos(-2.2), y + 2.3 * math.sin(-2.2), z + Ht + 1.3), rz=-2.2 + math.pi / 2); return z + dk
mx, my = 57., 61.; zd = windmill(B, mx, my); ab = math.radians(118); shrine('B', 1, mx + 4.05 * math.cos(ab), my + 4.05 * math.sin(ab), zd, ab + math.pi / 2, .82)

# ───────────── île C : ruines
CP = ('#77717c', '#b0a596', '#e8dabb'); cx, cy = 10, 100
for k in range(3): o = stone(13 - k * 1.7, 9.4 - k * 1.5, 1.2, (cx, cy + 7.2 + k * .35, C.H(cx, cy + 4) + .15 + k * .82), 0, 700 + k, CP, .5); put(o, 'C', 'paint'); col(o)
zt = C.H(cx, cy + 4) + .15 + 2 * .82 + .6
def column(x, y, z, h, r=.52, seed=0, top=True, flat=False):
    P = []; n = max(2, int(h / 1.05)); rs = np.random.RandomState(seed)
    for k in range(n): o = cyl(r * (1 - .02 * k), r * (.98 - .02 * k), h / n * .97, 14, bevel=.05, rings=2); v = verts(o); v += .035 * np.stack([fbm(v * 2 + seed + q + k, 2, seed) for q in range(3)], -1); set_verts(o, v); rock_paint(o, CP[1], CP[0], CP[2], ('#4f8038', '#9dbb50'), seed + k, .32); P.append(place(o, (rs.normal() * .03, rs.normal() * .03, k * h / n), (0, 0, rs.uniform(0, 1))))
    if top: P.append(stone(r * 3.1, r * 3.1, .42, (0, 0, h + .2), rs.uniform(-.1, .1), seed + 3, CP, .7))
    g = tube([(r * 1.0 * math.cos(a), r * 1.0 * math.sin(a), h * .5 + .12 * math.sin(a * 3)) for a in np.linspace(0, 6.283, 28)], .035, 5); paint(g, srgb('#7df3e1')); g.data.transform(Matrix.Translation((x, y, z))); put(g, 'C', 'rune')
    for o in P: o.data.transform(Matrix.Translation((x, y, z))); o.data.update(); put(o, 'C', 'paint')
    colcyl(x, y, z - .3, r, h + .3, 10)
    if top: colbox((x, y, z + h + .2), (r * 3.1, r * 3.1, .42))
cols4 = [(-4.6, 4.6), (4.6, 4.6), (-4.6, 10.2), (4.6, 10.2)]
for k, (x, y) in enumerate(cols4): column(cx + x, cy + y, zt - .1, 4.4, .55, 30 + k, True)
o = stone(11.6, 8.0, .75, (cx, cy + 7.4, zt + 5.05), 0, 750, CP, .8); v = verts(o); m = (v[:, 0] - cx > 2.6) & (v[:, 1] - cy < 6.0); v[m, 1] = np.maximum(v[m, 1], cy + 5.6); set_verts(o, v); put(o, 'C', 'paint'); col(o); zr = zt + 5.45
def arch(x, y, z, rz, R=2.5, n=13, seed=0, broken=None):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z')
    for s in (-1, 1):
        for k in range(3): o = stone(.95, 1.05, .95, (s * R, 0, .45 + k * .93), 0, seed + k + s * 5 + 9, CP, .35); o.data.transform(M); o.data.update(); put(o, 'C', 'paint'); col(o)
    for k in range(n):
        if broken and k in broken: continue
        a = math.pi * (k + .5) / n; o = stone(.98, 1.1, R * math.pi / n * .97, (0, 0, 0), 0, seed + 20 + k, CP, .4 if a > .7 and a < 2.4 else 0); o.data.transform(M @ Matrix.Translation((R * math.cos(a), 0, 2.8 + R * math.sin(a))) @ Matrix.Rotation(-a, 4, 'Y')); o.data.update(); put(o, 'C', 'paint'); col(o)
arch(cx + 9.3, cy - 9.8, C.H(cx + 9.3, cy - 9.8) - .3, math.radians(38), 2.5, 13, 800); arch(cx - 9.2, cy - 1.0, C.H(cx - 9.2, cy - 1) - .3, math.radians(80), 2.2, 12, 840, (3, 4, 5)); 
column(cx - 5.4, cy - 7.4, C.H(cx - 5.4, cy - 7.4) - .2, 2.3, .5, 51, False); column(cx + 1.5, cy - 9.8, C.H(cx + 1.5, cy - 9.8) - .2, 1.3, .5, 52, False)
column(cx + 9.4, cy + 1.4, C.H(cx + 9.4, cy + 1.4) - .2, 5.0, .72, 53, True); column(cx + 8.0, cy + 5.6, C.H(cx + 8, cy + 5.6) - .2, 6.7, .7, 54, True)
def mush(x, y, z, s, pw): inst('mush_big', x, y, z - .05, 0, s); LV['bounces'].append(dict(p=R3(x, y, z + 1.4 * s), r=1.6 * s, v=pw)); colcyl(x, y, z, .4 * s, 1.1 * s, 8)
mush(cx + 7.6, cy - 2.4, C.H(cx + 7.6, cy - 2.4), 1.0, 17.0); mush(cx - 7.6, cy + 1.0, C.H(cx - 7.6, cy + 1.0), .85, 18.5); mush(-14 + 0, 6, A.H(-14, 6), .8, 15); mush(50 - 15, 52 + 11, B.H(35, 63), .9, 16)
shrine('C', 2, cx - 1.0, cy + 8.6, zr, 0, .95)

# ───────────── île D : le Grand Arbre
tx, ty = 30, 165; tz = Dn.H(tx, ty - 3) - .6; r = np.random.RandomState(5); G = []
TR = lambda z: 3.9 * math.exp(-z / 9) + 2.6 - .035 * z
spine = lambda z: np.array([1.1 * math.sin(z * .16), .9 * math.sin(z * .12 + 1) - .75, z]); zs = np.linspace(-1.5, 21, 26); G.append(tube([spine(z) for z in zs], [TR(max(z, 0)) for z in zs], 26))
for k in range(11):
    a = k / 11 * 6.283 + r.normal() * .15; L = r.uniform(8.5, 13.5); pts = []
    for i in range(8): t = i / 7; q = 2.6 + L * t; aa = a + .35 * math.sin(t * 4 + k) * t; gx, gy = q * math.cos(aa), q * math.sin(aa); gr = Dn.H(tx + gx, ty + gy) - tz; pts.append((gx, gy, max(gr, -2) + 4.6 * (1 - t) ** 3.2 + .25 + .5 * math.sin(t * 9 + k) * (1 - t) * t - 1.1 * ss(.85, 1, t)))
    G.append(tube(catmull(pts, 4), np.interp(np.linspace(0, 1, 29), [0, .3, 1], [1.5, .85, .22]), 10))
tips = []; NB = 8
for k in range(NB):
    a = k / NB * 6.283 + .55 + r.normal() * .1; z0 = r.uniform(17.0, 20.5); L = r.uniform(11, 15.5); s = spine(z0); e = s + np.array([math.cos(a) * L, math.sin(a) * L, r.uniform(7, 12)]); m1 = s + (e - s) * .35 + np.array([0, 0, r.uniform(-1, .8)]); m2 = s + (e - s) * .7 + np.array([r.normal(), r.normal(), .2]); c = catmull([s, m1, m2, e], 7); G.append(tube(c, np.linspace(1.65, .32, len(c)), 10)); tips.append(e)
    for j in range(3): q = c[int(len(c) * (.45 + .17 * j))]; b = a + (1 if j % 2 else -1) * r.uniform(.6, 1.0); e2 = q + np.array([math.cos(b), math.sin(b), r.uniform(.3, .9)]) * r.uniform(4, 6.5); G.append(tube(catmull([q, (q + e2) / 2 + np.array([0, 0, -.4]), e2], 5), np.linspace(.6, .16, 11), 7)); tips.append(e2)
s = spine(20.5); e = s + np.array([.8, .5, 13]); G.append(tube(catmull([s, s + np.array([.6, -.4, 6]), e], 6), np.linspace(2.1, .4, 13), 10)); tips.append(e)
tk = remesh(join(G, 'tronc'), .26, None, 5); v = verts(tk); n = normals(tk); a = np.arctan2(v[:, 1], v[:, 0]); rq = np.hypot(v[:, 0], v[:, 1]); tw = np.stack([np.cos(a + v[:, 2] * .05) * 5, np.sin(a + v[:, 2] * .05) * 5, v[:, 2] * .22], -1); rg = np.abs(fbm(tw * 1.5, 3, 4)); rd = ss(9, 5, rq) * ss(23, 17, v[:, 2]); set_verts(tk, v + n * ((ss(0, .28, rg) - .7) * .5 * rd)[:, None]); decimate(tk, 17000); bark(tk, ('#4c3b3a', '#836a57', '#bfa583'), '#6f9a45', 4, .35); place(tk, (tx, ty, tz)); put(tk, 'D', 'paint'); col(tk, 5200)
blobs = [((tx + p[0], ty + p[1], tz + p[2] + 1.2), (r.uniform(4.6, 6.4) * (1 if i % 4 == 0 else .82), r.uniform(4.6, 6.4) * (1 if i % 4 == 0 else .82), r.uniform(3.2, 4.4))) for i, p in enumerate(tips)] + [((tx + 1, ty, tz + 37), (8.5, 8.5, 5.5)), ((tx - 4, ty + 5, tz + 33), (7, 7, 5)), ((tx + 6, ty - 3, tz + 33.5), (6.5, 6.5, 4.6))]
for o in kit.crown(blobs, 3300, 3.3, 'broad', ('#174a42', '#3f8c4a', '#b0d95e'), 9, True, 'canopee', 1.0): put(o, 'D')
an = -math.pi / 2; LV['tree'] = R3(tx, ty, tz); prev = None; NS = 8; DA = math.radians(36); Z0, DZ = 1.9, 1.95
for k in range(NS):   # spirale de champignons-consoles
    a = an + .55 + k * DA; zz = Z0 + k * DZ; s = spine(zz); q = TR(zz) + 1.15; x, y, z = tx + s[0] + q * math.cos(a), ty + s[1] + q * math.sin(a), tz + zz; inst('shelf', x, y, z, a, .95, occ=False); colcyl(x, y, z - .16, 1.84, .39, 16); LV['motes'].append(R3(x, y, z + 1.0)); LV['lanterns'].append(R3(x, y, z - .5)) if k % 3 == 1 else None
for k in range(26):   # consoles décoratives
    zz = .8 + k * .72; a = an + 2.2 + k * 2.1; s = spine(zz); q = TR(zz) + .12; inst('shelf', tx + s[0] + q * math.cos(a), ty + s[1] + q * math.sin(a), tz + zz, a, .22 + .16 * (k * 7 % 5) / 5)
a = an + .10; s = spine(1); q = TR(1) + 4.0; bx, by = tx + s[0] + q * math.cos(a), ty + s[1] + q * math.sin(a); bz = Dn.H(bx, by); o = rock(560, (1.9, 1.7, 2.6), 22, 700, .03, None, soft=1); v = verts(o); v[:, 2] = np.minimum(v[:, 2], 1.15 + .04 * fbm(v * 1.2, 2, 5)); set_verts(o, v); rock_paint(o, '#a09a92', '#62606e', '#dccfb8', ('#3f7a4a', '#7fae58'), 4, .5); place(o, (bx, by, bz)); put(o, 'D', 'paint'); col(o, 220); LV['step0'] = R3(bx, by, bz + 1.15)
kz = Z0 + NS * DZ + .2; s = spine(kz); da = an + .55 + NS * DA; WA, WB = an + math.radians(228), an + math.radians(300); LV['deck_a'] = da; dkP = []       # plateforme finale
for k in range(40):
    a = k / 40 * 6.283; r0, r1 = TR(kz) - .5, 6.0 + .25 * math.sin(k * 2.1); dkP.append(plank(r1 - r0, r1 * 6.283 / 40 * .93, .16, ((r0 + r1) / 2 * math.cos(a), (r0 + r1) / 2 * math.sin(a), -.08), (0, 0, a), k)) if not WA < (a - an) % 6.2832 + an < WB else None
for k in range(12):
    a = k / 12 * 6.283
    if WA - .1 < (a - an) % 6.2832 + an < WB + .1: continue
    dkP.append(tube([((TR(kz) - .5) * math.cos(a), (TR(kz) - .5) * math.sin(a), -2.6), (4.2 * math.cos(a), 4.2 * math.sin(a), -.9), (5.7 * math.cos(a), 5.7 * math.sin(a), -.15)], [.3, .2, .12], 7)); bark(dkP[-1], seed=k)
for o in dkP: place(o, (tx + s[0], ty + s[1], tz + kz)); put(o, 'D', 'paint')
V = []; F = []; nS = 30; r0, r1 = TR(kz) - .9, 6.0
for i in range(nS + 1):
    a = WB + (WA + 2 * math.pi - WB) * i / nS; V += [(q * math.cos(a), q * math.sin(a), z) for q, z in ((r0, 0), (r1, 0), (r1, -.2), (r0, -.2))]
for i in range(nS):
    for j in range(4): a, b = i * 4 + j, i * 4 + (j + 1) % 4; F.append((a, a + 4, b + 4, b))
F += [(0, 1, 2, 3), tuple(nS * 4 + j for j in (3, 2, 1, 0))]; COL.append(shelve(place(mesh('plancher', V, F), (tx + s[0], ty + s[1], tz + kz))))
fx, fy, fz = tx + s[0], ty + s[1] - 4.55, tz + kz; shrine('D', 3, fx, fy, fz, 0, .95); LV['deck'] = R3(tx + s[0], ty + s[1], fz)

# ───────────── végétation
def scatter(I, n, avoid, seed, kinds, rng=(2, .93), sc=(.8, 1.2), mind=2.2, slope=True, tilt=0, occ=True, colr=None):
    r = np.random.RandomState(seed); got = []; t = 0
    while len(got) < n and t < n * 60:
        t += 1; a = r.uniform(0, 6.283); q = math.sqrt(r.uniform(0, 1)); x, y = q * math.cos(a), q * math.sin(a); m = float(I.rad(np.array(a))) * rng[1]; x, y = x * m, y * m
        if any(avoid_(x, y) for avoid_ in avoid) or any((x - g[0]) ** 2 + (y - g[1]) ** 2 < mind ** 2 for g in got): continue
        X, Y = x + I.c[0], y + I.c[1]; z = I.H(X, Y); got.append((x, y)); s = r.uniform(*sc); kd = kinds[r.randint(len(kinds))]; inst(kd, X, Y, z - .06, r.uniform(0, 6.283), s, occ, (r.normal() * tilt, r.normal() * tilt))
        if colr: colcyl(X, Y, z - .5, colr * s, 3.6 * s, 8)
    return got
near = lambda pts, d: (lambda x, y: float(polydist(np.array([x]), np.array([y]), pts)[0]) < d); cir = lambda cx, cy, r: (lambda x, y: math.hypot(x - cx, y - cy) < r)
hill = lambda x, y: False
avA = [near(pathA, 2.6), cir(-11.5, -4.5, 5.6), cir(3.2, 14, 6.2), cir(-10.5, -15.3, 3.6), cir(0, -14, 5), cir(-14, 6, 2.4), cir(-9, -8, 6)]
for x, y, k, s in ((-18.5, 2.5, 'tree2', 1.45), (-17, -9.5, 'tree1', 1.15), (14.5, -12.5, 'tree1', 1.35), (18.6, -5.0, 'tree4', 1.1), (-13, 14.5, 'tree1', 1.2), (-6.5, 19, 'tree2', 1.0), (10, -17.5, 'tree3', 1.0), (20, 5.5, 'tree2', 1.0), (-20, 9, 'tree3', 1.0)): inst(k, x, y, A.H(x, y) - .1, x, s, True); colcyl(x, y, A.H(x, y) - .5, .42 * s, 4 * s)
bw = lambda x, y: float(hB(np.array([x]), np.array([y]))[0]) < -.2
avB = [near(pathB, 2.4), cir(7, 9, 7.6), bw, cir(-15, 11, 2.6), near(pathB2, 2)]
scatter(B, 9, avB, 5, ['tree1', 'tree2', 'tree4', 'tree3'], sc=(.85, 1.3), mind=4.6, colr=.42)
avC = [near([(11, -14), (7, -8), (2, -3), (0, 0)], 2.4), cir(0, 7.4, 8.6), cir(9.3, -9.8, 3.6), cir(-9.2, -1, 3.4), cir(7.6, -2.4, 3), cir(-7.6, 1, 3), cir(9, 3.5, 3.2), cir(2, 16, 3)]
scatter(C, 6, avC, 9, ['tree3', 'tree1', 'tree3'], sc=(.8, 1.1), mind=4, colr=.42)
avD = [near([(-9, -25), (-6, -17), (-2, -11), (0, -8)], 3.2), cir(0, 3, 13.5)]
scatter(Dn, 13, avD, 4, ['tree2', 'tree4', 'tree2', 'tree1'], sc=(.8, 1.35), mind=4.2, colr=.42)
for I, av, sd in ((A, avA, 1), (B, avB, 2), (C, avC, 3), (Dn, avD, 4)):
    scatter(I, 24, av, sd + 20, ['bush1', 'bush2', 'bush3', 'bush1'], sc=(.7, 1.35), mind=1.8); scatter(I, 26, [av[0], *av[1:3]], sd + 40, ['fern'], sc=(.8, 1.6), mind=.9, occ=False); scatter(I, 20, av[:3], sd + 60, [f'rock{k}' for k in range(5)], sc=(.25, .75), mind=1.4); scatter(I, 14, av[:2], sd + 80, ['mush_s'], sc=(.7, 1.6), mind=1, occ=False)
    r = np.random.RandomState(sd); FL = (['fl_daisy', 'fl_poppy', 'fl_gold'], ['fl_bell', 'fl_daisy', 'fl_gold'], ['fl_poppy', 'fl_gold', 'fl_daisy'], ['fl_bell', 'fl_daisy', 'fl_bell'])[sd - 1]
    for c in range(30):     # massifs de fleurs
        a = r.uniform(0, 6.283); q = float(I.rad(np.array(a))) * math.sqrt(r.uniform(.02, .86)); bx, by = q * math.cos(a), q * math.sin(a); kd = FL[r.randint(3)]
        for j in range(r.randint(8, 20)):
            x, y = bx + r.normal() * 1.15, by + r.normal() * 1.15
            if math.hypot(x, y) > float(I.rad(np.array(math.atan2(y, x)))) * .94 or av[0](x, y) and r.rand() < .8 or (sd == 2 and bw(x, y)) or av[1](x, y): continue
            inst(kd, x + I.c[0], y + I.c[1], I.H(x + I.c[0], y + I.c[1]) - .03, r.uniform(0, 6.28), r.uniform(.75, 1.35), False, (r.normal() * .12, r.normal() * .12))
for I in P[:5] + P[5:]:
    r = np.random.RandomState(int(I.c[0] * 10)); sfx = '@' + I.n if LV['platforms'][P.index(I)].get('rise') else ''
    for j in range(7): a = r.uniform(0, 6.28); q = I.R * r.uniform(.3, .85); x, y = I.c[0] + q * math.cos(a), I.c[1] + q * math.sin(a); INST.setdefault(('fl_daisy', 'fl_bell', 'fl_gold')[j % 3] + sfx, []).append(R3(x, y, I.H(x, y) - .02, a, r.uniform(.7, 1.1), 0, 0))
    x, y = I.c[0] + I.R * .74, I.c[1] + I.R * .3; INST.setdefault('bush1' + sfx, []).append(R3(x, y, I.H(x, y) - .1, 1, .55, 0, 0))
boulders(A, [(11, 7.5, A.H(11, 7.5), 1.3, 1.1, .9, .3), (-4.4, 5.5, A.H(-4.4, 5.5), 1.0, .8, .8, 1.2), (12.4, 17.6, A.H(12.4, 17.6), 1.6, 1.2, 1.3, .8), (17.5, -12, A.H(17.5, -12), 1.7, 1.4, 1.5, 0)], 1)
boulders(B, [(50 - 9, 52 - 13.4, 5.6, 1.5, 1.1, 1.1, .4), (50 + 6.6, 52 - 1.6, 5.8, 1.3, 1.0, 1.0, 1.4), (50 - 4.6, 52 - .3, 5.7, .9, 1.2, .8, 2), (50 + 16, 52 - 9.5, 6.2, 1.8, 1.3, 1.5, 1)], 2); boulders(C, [(-1, 90, 16, 1.6, 1.2, 1.3, .2), (20, 108, 16.2, 1.5, 1.7, 1.4, .8)], 3); boulders(Dn, [(44, 150, 26.3, 2.2, 1.6, 1.8, .3), (16, 152, 26.4, 1.5, 1.6, 1.2, 1), (49, 168, 26.3, 2.0, 2.4, 1.7, 0)], 4)
for x, y, I in ((3.9, -12.5, A), (-1.6, -5.2, A), (13.2, 12.0, A), (37.2, 40.6, B), (40.2, 52.8, B), (46.5, 58.6, B), (38.3, 67.8, B), (18.5, 90.4, C), (6.6, 96.6, C), (23.4, 141.6, Dn), (25.4, 148.0, Dn), (31.6, 153.2, Dn), (12.6, 115.4, C)): z = I.H(x, y); inst('lantern', x, y, z - .04, x, 1.0, True); LV['lanterns'].append(R3(x, y, z + 1.1)); colcyl(x, y, z, .3, 1.5, 8)

# ───────────── gameplay
g = lambda I, x, y, h=0: R3(x, y, I.H(x, y) + h)
LV['spawn'] = g(A, 2, -15.5, .1); LV['sun_dir'] = [0, 0]
LV['updrafts'] = [dict(p=R3(32.6, 33.0, -4), r=2.3, top=13.5, until=0), dict(p=R3(29.6, 76.6, 2), r=2.0, top=19, until=1), dict(p=R3(24.2, 86.0, 6), r=2.2, top=23, until=1), dict(p=R3(18.6, 137.2, 14), r=2.2, top=31.5, until=2)]
LV['movers'] = [dict(a=R3(34.0, 71.0, 7.4), b=R3(39.5, 77.8, 8.0), t=7) for _ in range(0)] + [dict(a=R3(33.6, 78.2, 8.6), b=R3(29.8, 80.4, 11.6), t=6.5, until=1)]
LV['buds'] = [g(A, -14, 6, 4.6), g(A, 17.4, -9.2, 0), g(A, -8.6, 1.0, 0), g(B, 65.5, 48.5, 0), R3(47.4, 41.4, wl + .1), g(B, 35, 63, 5.0), g(C, 2.4, 101, 5.6), R3(cx + 3.8, cy + 9.8, zr + .05), g(Dn, 47, 160, 0), g(Dn, 14, 170, 0)]
def line(a, b, n, arc=0): return [R3(*(np.array(a) + (np.array(b) - np.array(a)) * t + np.array([0, 0, arc * math.sin(math.pi * t)]))) for t in np.linspace(0, 1, n)]
for I, pts in ((A, [(1.2, -9), (.6, -5), (2, 0), (2.6, 4)]), (B, [(37, 43.5), (38.6, 48.5), (41, 54)]), (C, [(19, 89), (14.6, 93.6)]), (Dn, [(22.4, 139), (24, 145), (28, 151)])): LV['motes'] += [g(I, x, y, .9) for x, y in pts]
LV['motes'] += [R3(1.6, 10.2, A.H(1.6, 10.2) + 2.2), R3(5.2, 12.4, A.H(5.2, 12.4) + 3.6)] + line((18.6, 17.6, 2.0), (21.8, 20.8, 1.9), 3, .8) + line((23.6, 21.4, 2.4), (26, 22.2, 3), 3, 1) + line((27.8, 24.6, 3.4), (28.6, 27, 4.2), 3, 1) + [R3(32.6, 33, z) for z in (4, 6.5, 9, 11.5)]
LV['motes'] += [R3(50 + x, 52 + y, wl + 1.0) for x, y, _ in lp[:6]] + [R3(29.6, 76.6, z) for z in (11, 13.5, 16)] + [R3(24.2, 86, z) for z in (14, 17, 20)] + [R3(cx + 7.6, cy - 2.4, zt + z) for z in (3, 5)] + [R3(I.c[0], I.c[1], I.c[2] + 1.1) for I in P[3:]] + [R3(18.6, 137.2, z) for z in (26, 28.5)]

# ───────────── AO, fusion, export
print('scène', round(time.time() - T0, 1)); allo = []
for v in list(STATIC.values()) + [COL, OCC]:
    for o in v:
        if not o.users_collection: link(o)
for (isl, m), objs in list(STATIC.items()): o = join(objs, f'{isl}__{m}'); STATIC[(isl, m)] = o; allo.append(o)
bk = [o for (i, m), o in STATIC.items() if m in ('terrain', 'paint')]
for o in bpy.context.scene.objects:
    if o.name.startswith(('water', 'river', 'COL')) or '__water' in o.name or '__fall' in o.name or '__cloth' in o.name or '__leaf' in o.name and not o.name.startswith('D_'): o.hide_render = True
for o in COL: o.hide_render = True
for o in OCC: o.hide_render = any(x in (o.data.materials[0].name if o.data.materials else '') for x in ('leaf', 'cloth'))
bake_ao(bk, 3.2, 32, power=.9); print('ao', round(time.time() - T0, 1))
for o in OCC: bpy.data.objects.remove(o)
sl = [bpy.data.objects['sails'], bpy.data.objects['sails_cloth']]; export('world.glb', allo + sl)
for o in COL: o.data.materials.clear()
c = join(COL, 'COL'); 
for l in list(c.data.uv_layers): c.data.uv_layers.remove(c.data.uv_layers[0])
for a in list(c.data.color_attributes): c.data.color_attributes.remove(c.data.color_attributes[0])
export('col.glb', [c]); LV['inst'] = INST
json.dump(LV, open(OUT + '/level.json', 'w'), separators=(',', ':')); print('tris', {f'{i}.{m}': tris(o) for (i, m), o in STATIC.items() if tris(o) > 3000}, 'col', tris(c), 'inst', {k: len(v) for k, v in INST.items()}); print('total', round(time.time() - T0, 1), 's')
