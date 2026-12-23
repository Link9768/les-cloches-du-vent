"""Atelier commun à tous les mondes : pose d'objets, collisions, îles, maisons, ponts, portiques, semis, export."""
from lib import *
import kit, time
from kit import cards, bark
from scipy.spatial import Delaunay
T0 = time.time()
FAST = bool(os.environ.get('VITE'))     # VITE=1 : ombres grossières, pour les essais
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

def boulders(I, spots, seed=0, moss=('#4f8038', '#9dbb50'), pal=('#93908c', '#5c5c6a', '#d0c6b4')):
    for i, (x, y, z, sx, sy, sz, rz) in enumerate(spots):
        o = rock(seed * 31 + i, (sx, sy, sz), 15, 340 if sx > 1 else 160); rock_paint(o, *pal, moss, seed + i, .55); place(o, (x, y, z), (0, 0, rz)); put(o, I.n, 'paint'); col(o, 120)
def crag(I, n, seed, big=(1.2, 3.0), rng=(.86, 1.0), pal=('#8f8b89', '#575767', '#c9bfae'), moss=('#4f8038', '#8fae48')):
    """rochers en kitbash sur la falaise"""
    r = np.random.RandomState(seed)
    for k in range(n):
        a = r.uniform(0, 6.283); q = I.rad(np.array(a)) ; t = r.uniform(.05, .6) ** 1.2; k_ = 1.02 - .97 * t ** 1.45; s = r.uniform(*big) * (1 - .3 * t); x, y = I.c[0] + q * k_ * math.cos(a), I.c[1] + q * k_ * math.sin(a); z = I.c[2] + float(I.hf(np.array([q * math.cos(a) * .97]), np.array([q * math.sin(a) * .97]))[0]) - 1.0 - s * .7 - I.depth * t * .95
        o = rock(seed * 77 + k, (s, s * .8, s * r.uniform(1.0, 1.7)), 14, 220); rock_paint(o, *pal, moss, k, .35); place(o, (x, y, z), (0, 0, a)); put(o, I.n, 'paint')

GA = ('#3a8a3e', '#6fb044', '#adca58'); GB = ('#2f8a52', '#69b552', '#b9d964'); GC = ('#4d8544', '#93ad4a', '#d6cf6c'); GD = ('#237a58', '#4fa85c', '#a6d56c')
def plat(n, x, y, z, r, seed, pal, sleep=None):
    I = island(n, (x, y, z), r, lambda a, b: .10 * fbm(p2(a, b, .6), 2, seed), seed, r * 1.9, pal, (), step=.36, main=False); LV['platforms'].append(dict(n=n, p=R3(x, y, z), r=r, **({'rise': sleep} if sleep else {}))); return I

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

def window(w=.8, h=1.0, shut=('#2f6a68', '#4b9a8f', '#8fcab0')):
    P = []; G = cube(w, .06, h, .0); paint(G, srgb('#ffc766')); set_mat(G, 'glow')
    for s in (-1, 1): P += [plank(.1, .16, h + .16, (s * (w / 2 + .04), 0, 0), seed=1), plank(w + .3, .18, .11, (0, 0, s * (h / 2 + .06)), seed=2)]
    P += [plank(.05, .12, h, (0, -.02, 0), seed=3), plank(w, .12, .05, (0, -.02, 0), seed=4)]
    for s in (-1, 1): P.append(plank(.42, .07, h + .05, (s * (w / 2 + .32), -.08, 0), (0, 0, s * .25), 5, shut))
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

def fence(I, pts):
    c = catmull(np.array([(x, y, 0) for x, y in pts]), 5)[:, :2]; prev = None
    for k, (x, y) in enumerate(c[::1]):
        z = I.H(x, y); put(plank(.12, .12, 1.05, (x, y, z + .42), (RS.normal() * .05, RS.normal() * .05, RS.uniform(0, 1)), k), I.n, 'paint')
        if prev is not None:
            for h in (.42, .74): a = np.array([*prev[:2], prev[2] + h]); b = np.array([x, y, z + h]); d = b - a; put(plank(np.linalg.norm(d) * 1.06, .05, .1, (a + b) / 2, (0, -math.asin(d[2] / np.linalg.norm(d)), math.atan2(d[1], d[0])), k + 30), I.n, 'paint')
        prev = (x, y, z)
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
def shrine(I, i, x, y, z, rz, s=1.0, br=True):
    for q in kit.gate(i): q.data.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4)); q.data.update(); put(q, I)
    for sx in (-1, 1): p = Matrix.Rotation(rz, 4, 'Z') @ Vector((sx * 1.42 * s, 0, 0)); colcyl(x + p.x, y + p.y, z - .3, .22 * s, 3.4 * s, 8)
    LV['bells'].append(dict(i=i, p=R3(x, y, z), rz=rz, s=s)); inst('bramble', x, y, z - .1, rz, s * .92) if br else None
def bridge(I, a, b, n):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; s = np.array([-d[1], d[0], 0]); rz = math.atan2(d[1], d[0])
    pente = abs(b[2] - a[2]) >= .6; t1 = 1 - .9 / L
    def pt_(t): u = min(1, t / t1); return np.array([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * u - .25 * math.sin(math.pi * u)])
    for k in range(n): t = k / (n - 1); p = pt_(t) if pente else a + (b - a) * t - np.array([0, 0, .25 * math.sin(math.pi * t) + (.35 * max(0, t - .8) / .2)]); put(plank(L / n * .86, 1.75, .11, p, (RS.normal() * .05, RS.normal() * .04, rz + RS.normal() * .05), k), I, 'paint')
    for q in (-1, 1):
        for k in range(4): t = k / 3; p = a + (b - a) * t + s * q * .95; put(plank(.13, .13, 1.4, p + np.array([0, 0, .4]), (RS.normal() * .06, 0, rz), k), I, 'paint')
        x = np.linspace(0, 1, 19); rp = tube(a + (b - a) * x[:, None] + s * q * .95 + np.stack([0 * x, 0 * x, 1.0 - .2 * np.abs(np.sin(x * 3 * math.pi))], -1), .035, 5); paint(rp, srgb('#d9c08c')); put(rp, I, 'paint')
    if abs(b[2] - a[2]) < .6: colbox((a + b) / 2 - np.array([0, 0, .2]), (L, 1.7, .22), rz)
    else:     # pont en pente : la collision suit la courbe des planches et déborde à plat aux deux bouts
        w = np.array([s[0], s[1], 0]) * .85; e = np.array([d[0], d[1], 0]) * .5; Q = [a - e] + [pt_(t) for t in np.linspace(0, 1, 13)] + [b + e]; V = []; F = []
        for p in Q: V += [p - w + (0, 0, .03), p + w + (0, 0, .03), p + w - (0, 0, .28), p - w - (0, 0, .28)]
        for k in range(len(Q) - 1): o = 4 * k; F += [(o, o + 4, o + 5, o + 1), (o + 1, o + 5, o + 6, o + 2), (o + 2, o + 6, o + 7, o + 3), (o + 3, o + 7, o + 4, o)]
        F += [(0, 1, 2, 3), (4 * len(Q) - 1, 4 * len(Q) - 2, 4 * len(Q) - 3, 4 * len(Q) - 4)]; COL.append(shelve(mesh('tablier', V, F)))

# ───────────── eau
def disc(cx, cy, r, z, seg=40):
    V = [(cx, cy, z)] + [(cx + r * q * math.cos(a), cy + r * q * math.sin(a), z) for q in (.33, .66, 1) for a in np.linspace(0, 2 * math.pi, seg, endpoint=False)]; F = [(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)]
    for j in range(2):
        for k in range(seg): a = 1 + j * seg + k; b = 1 + j * seg + (k + 1) % seg; F.append((a, a + seg, b + seg, b))
    return mesh('water', V, F)
def fall(isl, x, y, z, a, w, h, n=18, jet=2.6):
    V = []; F = []; U = []; d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], 0])
    for layer in range(2):
        b0 = len(V)
        for i in range(n + 1):
            t = i / n; out = -.8 + jet * (1 - math.exp(-t * 4)) + .5 * layer * t + t * .6; zz = z - h * max(0, t - .03) ** 1.25; ww = w * (1 + .5 * t) * (1 - .3 * layer)
            for j in range(7): q = j / 6 * 2 - 1; V.append(np.array([x, y, zz]) + d * (out + .35 * (1 - q * q)) + s * q * ww / 2); U.append((q, t))
        for i in range(n):
            for j in range(6): k = b0 + i * 7 + j; F.append((k, k + 7, k + 8, k + 1))
    o = mesh('fall', V, F); paint(o, (1, 1, 1)); set_uv(o, 'UVMap', np.array(U)); put(o, isl, 'fall'); LV['falls'].append(R3(x, y, z, a, w, h))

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

# ───────────── ruines
CP = ('#77717c', '#b0a596', '#e8dabb')
def column(x, y, z, h, r=.52, seed=0, top=True, flat=False, isl='C', CP=CP, MS=('#4f8038', '#9dbb50')):
    P = []; n = max(2, int(h / 1.05)); rs = np.random.RandomState(seed)
    for k in range(n): o = cyl(r * (1 - .02 * k), r * (.98 - .02 * k), h / n * .97, 14, bevel=.05, rings=2); v = verts(o); v += .035 * np.stack([fbm(v * 2 + seed + q + k, 2, seed) for q in range(3)], -1); set_verts(o, v); rock_paint(o, CP[1], CP[0], CP[2], MS, seed + k, .32); P.append(place(o, (rs.normal() * .03, rs.normal() * .03, k * h / n), (0, 0, rs.uniform(0, 1))))
    if top: P.append(stone(r * 3.1, r * 3.1, .42, (0, 0, h + .2), rs.uniform(-.1, .1), seed + 3, CP, .7))
    g = tube([(r * 1.0 * math.cos(a), r * 1.0 * math.sin(a), h * .5 + .12 * math.sin(a * 3)) for a in np.linspace(0, 6.283, 28)], .035, 5); paint(g, srgb('#7df3e1')); g.data.transform(Matrix.Translation((x, y, z))); put(g, isl, 'rune')
    for o in P: o.data.transform(Matrix.Translation((x, y, z))); o.data.update(); put(o, isl, 'paint')
    colcyl(x, y, z - .3, r, h + .3, 10)
    if top: colbox((x, y, z + h + .2), (r * 3.1, r * 3.1, .42))
def arch(x, y, z, rz, R=2.5, n=13, seed=0, broken=None, isl='C', CP=CP):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z')
    for s in (-1, 1):
        for k in range(3): o = stone(.95, 1.05, .95, (s * R, 0, .45 + k * .93), 0, seed + k + s * 5 + 9, CP, .35); o.data.transform(M); o.data.update(); put(o, isl, 'paint'); col(o)
    for k in range(n):
        if broken and k in broken: continue
        a = math.pi * (k + .5) / n; o = stone(.98, 1.1, R * math.pi / n * .97, (0, 0, 0), 0, seed + 20 + k, CP, .4 if a > .7 and a < 2.4 else 0); o.data.transform(M @ Matrix.Translation((R * math.cos(a), 0, 2.8 + R * math.sin(a))) @ Matrix.Rotation(-a, 4, 'Y')); o.data.update(); put(o, isl, 'paint'); col(o)
def mush(x, y, z, s, pw): inst('mush_big', x, y, z - .05, 0, s); LV['bounces'].append(dict(p=R3(x, y, z + 1.4 * s), r=1.6 * s, v=pw)); colcyl(x, y, z, .4 * s, 1.1 * s, 8)

# ───────────── semis
def scatter(I, n, avoid, seed, kinds, rng=(2, .93), sc=(.8, 1.2), mind=2.2, slope=True, tilt=0, occ=True, colr=None):
    r = np.random.RandomState(seed); got = []; t = 0
    while len(got) < n and t < n * 60:
        t += 1; a = r.uniform(0, 6.283); q = math.sqrt(r.uniform(0, 1)); x, y = q * math.cos(a), q * math.sin(a); m = float(I.rad(np.array(a))) * rng[1]; x, y = x * m, y * m
        if any(avoid_(x, y) for avoid_ in avoid) or any((x - g[0]) ** 2 + (y - g[1]) ** 2 < mind ** 2 for g in got): continue
        X, Y = x + I.c[0], y + I.c[1]; z = I.H(X, Y); got.append((x, y)); s = r.uniform(*sc); kd = kinds[r.randint(len(kinds))]; inst(kd, X, Y, z - .06, r.uniform(0, 6.283), s, occ, (r.normal() * tilt, r.normal() * tilt))
        if colr: colcyl(X, Y, z - .5, colr * s, 3.6 * s, 8)
    return got
near = lambda pts, d: (lambda x, y: float(polydist(np.array([x]), np.array([y]), pts)[0]) < d); cir = lambda cx, cy, r: (lambda x, y: math.hypot(x - cx, y - cy) < r)
def line(a, b, n, arc=0): return [R3(*(np.array(a) + (np.array(b) - np.array(a)) * t + np.array([0, 0, arc * math.sin(math.pi * t)]))) for t in np.linspace(0, 1, n)]

# ───────────── AO, fusion, export
def kit_plus(sfx, **items):
    """ajoute des objets au kit et les écrit dans kit{sfx}.glb"""
    out = []
    for n, objs in items.items():
        by = {}
        for o in objs: by.setdefault(o.data.materials[0].name, []).append(o)
        K[n] = [join(v, f'{n}__{m}') for m, v in by.items()]; out += K[n]
    export(f'kit{sfx}.glb', out)
    for o in out: shelve(o)

def finish(sfx='', extra=(), dist=3.2, samples=32, keep_leaf=('D',)):
    """cuit l'occlusion, fusionne par île et matière, écrit world{sfx}.glb, col{sfx}.glb et level{sfx}.json"""
    print('scène', round(time.time() - T0, 1)); allo = []
    for v in list(STATIC.values()) + [COL, OCC]:
        for o in v:
            if not o.users_collection: link(o)
    for (isl, m), objs in list(STATIC.items()): o = join(objs, f'{isl}__{m}'); STATIC[(isl, m)] = o; allo.append(o)
    if sfx:     # UV inutilisées par ces matières : remises à zéro, elles ne pèsent plus rien une fois compressées
        for (i, m), o in STATIC.items():
            if m in ('paint', 'core', 'rune', 'glow', 'plant', 'cloth'): set_uv(o, 'UVMap', np.zeros((len(o.data.vertices), 2)))
    bk = [o for (i, m), o in STATIC.items() if m in ('terrain', 'paint')]
    for o in bpy.context.scene.objects:
        if o.name.startswith(('water', 'river', 'COL')) or '__water' in o.name or '__fall' in o.name or '__shaft' in o.name or '__cloth' in o.name or '__leaf' in o.name and o.name.split('__')[0] not in keep_leaf: o.hide_render = True
    for o in COL: o.hide_render = True
    for o in OCC: o.hide_render = any(x in (o.data.materials[0].name if o.data.materials else '') for x in ('leaf', 'cloth'))
    route = os.environ.get('ROUTE')     # essais de parcours : collisions et niveau seulement
    if not route: bake_ao(bk, dist, 6 if FAST else samples, power=.9); print('ao', round(time.time() - T0, 1))
    for o in OCC: bpy.data.objects.remove(o)
    if not route: export(f'world{sfx}.glb', allo + list(extra))
    for o in COL: o.data.materials.clear()
    c = join(COL, 'COL')
    for l in list(c.data.uv_layers): c.data.uv_layers.remove(c.data.uv_layers[0])
    for a in list(c.data.color_attributes): c.data.color_attributes.remove(c.data.color_attributes[0])
    export(f'col{sfx}.glb', [c]); LV['inst'] = INST
    json.dump(LV, open(OUT + f'/level{sfx}.json', 'w'), separators=(',', ':')); print('tris', {f'{i}.{m}': tris(o) for (i, m), o in STATIC.items() if tris(o) > 3000}, 'col', tris(c), 'inst', {k: len(v) for k, v in INST.items()}); print('total', round(time.time() - T0, 1), 's')
