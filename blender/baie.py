"""Chapitre 3, la Baie des Géants : crique, village blanc en terrasses, géant de pierre assis dans la mer.
Sorties : world_3.glb, col_3.glb, kit_3.glb, level_3.json. Niveau de la mer : z = 0."""
from atelier import *
from kit import crown
cos, sin, pi = math.cos, math.sin, math.pi
SG = ('#5c9a4a', '#9cc050', '#e2d674'); LIM = ('#c9bda8', '#8d8590', '#fff6e2'); MO = ('#5f7f3c', '#b4bf58'); BLEU = ('#1f4f86', '#3f86c0', '#9fd0ea'); ROSEB = ('#a0265e', '#f0589a', '#ffc4d8')
TERRA = ('#a04a34', '#dc7a4c', '#ffb27c')

# ───────────── kit de la baie
def pine(seed, H, w):
    r = np.random.RandomState(seed); b = r.uniform(-1, 1, 2) * H * .16; tr = tube(catmull([(0, 0, -.6), (b[0] * .3, b[1] * .3, H * .3), (b[0] * 1.2, b[1] * 1.2, H * .65), (b[0], b[1], H * .9)], 6), np.linspace(.36, .17, 19), 9); bark(tr, ('#6a4436', '#b0785a', '#e0ab80'), None, seed); P = [tr]; bl = []
    for k in range(6): a = k * 1.05 + seed; q = w * (.30 if k % 2 else .58); e = np.array([b[0] + q * cos(a), b[1] + q * sin(a), H * .98 + .25 * (k % 2)]); m = np.array([b[0], b[1], H * r.uniform(.68, .82)]); o = tube(catmull([m, (m + e) / 2 + np.array([0, 0, -.15]), e], 4), np.linspace(.13, .05, 9), 6); bark(o, ('#6a4436', '#b0785a', '#e0ab80'), None, k); P.append(o); bl.append((e + np.array([0, 0, .25]), (w * .50, w * .50, .62)))
    bl.append((np.array([b[0], b[1], H * 1.06]), (w * .62, w * .62, .80))); return [set_mat(join(P, 'pin'), 'paint')] + crown(bl, 460, .95, 'small', ('#1f5a3c', '#4f9440', '#b8d062'), seed, True, 'pin', .5)
def cypress(seed, H=6.5):
    tr = tube([(0, 0, -.4), (0, 0, 1.2)], [.2, .14], 8); bark(tr); bl = [((0, 0, .9 + (H - 1.4) * t), (.82 * math.sin(pi * min(1, .22 + t * .78)) ** .8 + .08, .82 * math.sin(pi * min(1, .22 + t * .78)) ** .8 + .08, H * .15)) for t in np.linspace(0, 1, 7)]; return [set_mat(tr, 'paint')] + crown(bl, 260, .72, 'small', ('#174a38', '#2f7444', '#7fae50'), seed, True, 'cypres', .5)
def lavender(seed):
    r = np.random.RandomState(seed); P = []
    for k in range(7):
        a = k * .9; d = np.array([cos(a), sin(a), 0]) * r.uniform(.05, .22); h = r.uniform(.42, .62); st = tube([d * .3, d * .8 + np.array([0, 0, h * .6]), d * 1.3 + np.array([0, 0, h])], .009, 4); paint(st, srgb('#7f9a58'), aux=.5); P.append(st)
        for j in range(3): b = ico(.037 - .005 * j, 1); place(b, tuple(d * (1.0 + .16 * j) + np.array([0, 0, h * (.72 + .15 * j)])), (0, 0, 0), (1, 1, 1.7)); paint(b, mix(srgb('#6a4fc0'), srgb('#b79cf0'), j / 2), aux=.6); P.append(b)
    return [set_mat(join(P, 'lavande'), 'plant')]
def jelly():
    """méduse flottante : ombrelle nacrée, bras en ruban"""
    c = lathe([(.0001, .30), (.5, .26), (.95, .10), (1.30, -.02), (1.42, .04), (1.38, .24), (1.12, .62), (.62, .86), (.0001, .92)], 28); v = verts(c); a = np.arctan2(v[:, 1], v[:, 0]); q = np.hypot(v[:, 0], v[:, 1]); v[:, 2] += .07 * np.cos(a * 8) * (q / 1.4) ** 3; set_verts(c, v); n = normals(c); st = .5 + .5 * np.cos(a * 8); col_ = mix(ramp([(0, '#f7a8c8'), (.5, '#ffd9e6'), (1, '#fff8f4')], v[:, 2] / .95), srgb('#f07fae'), ss(.85, 1, st) * .55); un = n[:, 2] < -.15; paint(c, np.where(un[:, None], srgb('#ffd0e0'), col_), aux=np.where(un, .85, .22 + .3 * ss(.85, 1, st))); P = [c]
    for k in range(8):
        a = k * pi / 4; pts = [(q * cos(a + .25 * sin(t * 6 + k)), q * sin(a + .25 * sin(t * 6 + k)), .12 - 1.55 * t) for t, q in ((t, .85 - .25 * t) for t in np.linspace(0, 1, 9))]; o = tube(pts, np.linspace(.10, .02, 9), 6, flat=.4); paint(o, ramp([(0, '#ffc4d8'), (1, '#fff2f4')], np.repeat(np.linspace(0, 1, 9), 6)), aux=.4); P.append(o)
    return [set_mat(join(P, 'meduse'), 'paint')]
def turtle():
    """tortue de mer au jardin sur le dos ; origine = sommet plat de la carapace, tête vers -Y (avant en jeu : +Z)"""
    sh = ico(1, 4); v = verts(sh); v *= np.array([1.95, 2.35, 1.0]); v[:, 2] = np.where(v[:, 2] > 0, np.minimum(v[:, 2] * 1.1, .62 + .02 * fbm(v * 2, 2, 3)), v[:, 2] * .32); set_verts(sh, v); f1, f2, cid = worley(v * .95 + 3.3, 4); e = ss(.02, .14, f2 - f1); set_verts(sh, v + normals(sh) * (.07 * e * (v[:, 2] > .02))[:, None]); v = verts(sh); n = normals(sh); c = mix(srgb('#4a3a34'), ramp([(0, '#7a5a3c'), (.5, '#b0884e'), (1, '#e8c884')], cid * .6 + .3 * fbm(v, 2, 2) + .2), e); c = mix(c, ramp([(0, '#4f8a4a'), (1, '#a8c85c')], .5 + .5 * fbm(v * 1.3, 2, 6)), ss(.55, .95, n[:, 2] + .25 * fbm(v * 1.1, 2, 9)) * .85); c = np.where((v[:, 2] < -.05)[:, None], srgb('#f2dfae'), c); paint(sh, c); P = [sh]; sk = lambda o, s=0: paint(o, mix(ramp([(0, '#3f7f7a'), (.5, '#6fb09c'), (1, '#c8e6bc')], .5 + .35 * normals(o)[:, 2] + .2 * fbm(verts(o) * 2, 2, s)), srgb('#2f5f66'), ss(.1, .0, np.abs(worley(verts(o) * 2.6 + s, s)[1] - worley(verts(o) * 2.6 + s, s)[0])) * .4))
    hd = join([ico(1, 3), ico(1, 3)]) if False else ico(1, 3); hd.data.transform(Matrix.Translation((0, -3.05, .22)) @ Matrix.Diagonal((.50, .66, .44, 1))); sk(hd, 1); P.append(hd); nk = tube([(0, -1.9, -.05), (0, -2.5, .08), (0, -2.9, .18)], [.42, .36, .32], 10); sk(nk, 2); P.append(nk)
    for s in (-1, 1):
        e_ = ico(.115, 2); place(e_, (s * .37, -3.30, .34)); paint(e_, srgb('#20161e')); P.append(e_); g = ico(.035, 1); place(g, (s * .45, -3.37, .40)); paint(g, srgb('#ffffff')); P.append(g)
        for (x0, y0, L, W, ang, zz) in ((1.45, -1.25, 1.75, .55, -.45, -.12), (1.25, 1.65, 1.0, .42, .75, -.15)): f = kit.bigleaf(L * .62, W, 10, cup=.05, pal=('#3f7f7a', '#6fb09c', '#c8e6bc'), thick=.13); f.data.transform(Matrix.Translation((s * x0, y0, zz)) @ Matrix.Rotation(s * (-pi / 2 + ang), 4, 'Z') @ Matrix.Rotation(-.18, 4, 'X') @ Matrix.Translation((0, L * .55, 0))); P.append(f)
    for k in range(9): a = k * 2.399; q = .45 + .16 * k; f = ico(.09, 1); place(f, (q * cos(a) * .9, q * sin(a), .70), (0, 0, 0), (1, 1, .55)); paint(f, srgb(('#ff8fb0', '#fff3d6', '#ffd24a')[k % 3])); P.append(f)
    o = join(P, 'tortue'); o.data.transform(Matrix.Translation((0, 0, -.68))); return [set_mat(o, 'paint')]
def boat(sail=True):
    """barque peinte, voile latine rayée"""
    V = []; F = []; n = 15; m = 9; prof = lambda t: (math.sin(pi * min(1, .10 + t * .82)) ** .62)
    for i in range(n):
        t = i / (n - 1); y = (t - .5) * 4.6; w = .92 * prof(t); sh = .62 + .62 * abs(2 * t - 1) ** 2.6
        for j in range(m): a = pi * j / (m - 1); V.append((w * cos(a), y, sh - (sh + .28) * sin(a) ** .55))
    for i in range(n - 1):
        for j in range(m - 1): a = i * m + j; F.append((a, a + 1, a + m + 1, a + m))
    h = mesh('coque', V, F); modify(h, 'SOLIDIFY', thickness=.07, offset=0); v = verts(h); t = v[:, 2]; s_ = .62 + .62 * np.abs(v[:, 1] / 2.3) ** 2.6; c = np.where((s_ - t < .16)[:, None], srgb('#e2553f'), np.where((s_ - t < .30)[:, None], srgb('#fff6e2'), srgb('#3f8fb8'))) * (.85 + .15 * fbm(v * 3, 2, 1))[:, None]; paint(h, c); P = [h] + [plank(1.55, .28, .06, (0, y, .42), seed=k) for k, y in enumerate((-1.0, .2, 1.3))]
    out = []
    if sail:
        P.append(plank(.09, .09, 3.9, (0, -.55, 2.1), (.05, 0, 0), 4)); P.append(plank(.06, .06, 4.4, (0, .1, 2.7), (.80, 0, 0), 5)); V = []; F = []; a, b, c_ = np.array([0, -1.55, 1.25]), np.array([0, 1.62, 4.15]), np.array([0, 1.75, 1.0])
        for i in range(9):
            for j in range(7): u = i / 8; w = j / 6; p = a + (b - a) * u + (c_ - (a + (b - a) * u)) * w * 1.0 * (u ** .6); V.append(p + np.array([.42 * sin(pi * w) * sin(pi * min(1, u * .9)), 0, 0]))
        for i in range(8):
            for j in range(6): q = i * 7 + j; F.append((q, q + 1, q + 8, q + 7))
        s = mesh('voile', V, F); vv = np.array(V); paint(s, np.where((np.floor(vv[:, 2] * 1.5) % 2 == 0)[:, None], srgb('#fff6e2'), srgb('#ef8058')), aux=.16); out.append(set_mat(s, 'cloth'))
    return [set_mat(join(P, 'barque'), 'paint')] + out
def awning():
    """auvent rayé tendu, qui fait trampoline"""
    V = []; F = []; n = 12; m = 6
    for i in range(n + 1):
        for j in range(m + 1): u = i / n * 2 - 1; w = j / m; V.append((u * 1.5, -w * 2.2 + .3, 1.95 - .55 * w - .16 * (1 - u * u) * sin(pi * w)))
    for i in range(n):
        for j in range(m): a = i * (m + 1) + j; F.append((a, a + 1, a + m + 2, a + m + 1))
    for k in range(n): a, b = V[k * (m + 1) + m], V[(k + 1) * (m + 1) + m]; q = len(V); V += [a, b, (b[0], b[1] - .02, b[2] - .26), ((a[0] + b[0]) / 2, a[1] - .02, a[2] - .34), (a[0], a[1] - .02, a[2] - .26)]; F.append((q, q + 1, q + 2, q + 3, q + 4))
    o = mesh('auvent', V, F); vv = np.array(V); paint(o, np.where((np.floor((vv[:, 0] + 1.5) / .5 - 1e-4) % 2 == 0)[:, None], srgb('#fff6e2'), srgb('#f08a4a')), aux=.08); fr = [plank(.07, .07, 2.3, (s * 1.45, -1.85, 1.0 - .55), seed=k) for k, s in enumerate((-1, 1))] + [plank(3.0, .07, .07, (0, -1.85, 1.44), seed=4)]; return [set_mat(o, 'cloth'), set_mat(join(fr, 'pieds'), 'paint')]
def pot(seed, colr):
    p = lathe([(.0001, 0), (.20, 0), (.27, .30), (.31, .36), (.27, .38), (.0001, .34)], 14); paint(p, srgb('#cf7a4c')); return [set_mat(p, 'paint')] + crown([((0, 0, .58), (.32, .32, .26)), ((.12, .05, .74), (.22, .22, .18))], 46, .42, 'blossom', colr, seed, True, 'pot', .4)
kit_plus('_3', pin1=pine(3, 6.4, 3.4), pin2=pine(7, 7.8, 3.9), pin3=pine(12, 5.0, 2.8), cypres=cypress(2), lavande=lavender(1), champi_meduse=jelly(), tortue=turtle(), barque=boat(), auvent=awning(), pot1=pot(1, ROSEB), pot2=pot(2, ('#c04a2a', '#ff8a4a', '#ffd8a0')), bougain=kit.bush(9, ROSEB, 'blossom', 110, .62))

# ───────────── terres
def sandy(I, dry=1.0): return lambda x, y: ss(dry + .55, dry, I(x, y) + .22 * fbm(p2(x, y, .5), 2, 4))
def isle(n, c, R, hf, seed, path, pal=SG, dry=1.0, dens=None, dep=9):
    """île à plages : le terrain plonge sous l'eau, le sable est peint par altitude"""
    s = sandy(hf, dry); d = lambda x, y: (1 - s(x, y)) * (dens(x, y) if dens else 1); I = island(n, c, R, hf, seed, dep, pal, path, 1.15, d, rockf=lambda x, y: 0 * x); o = I.o; link(o); v = verts(o); uv = get_uv(o, 'UVMap'); top = np.arange(len(v)) < len(v); x, y = v[:, 0] - c[0], v[:, 1] - c[1]; flat = normals(o)[:, 2] > .55; uv[:, 0] = np.maximum(uv[:, 0], np.where(flat, s(x, y), 0)); set_uv(o, 'UVMap', uv); shelve(o); return I
qA = lambda x, y: np.hypot(x * .98 + 1, y * 1.04) + 5.5 * gauss(x, y, -13, -17, 8)
hA = lambda x, y: 2.7 * ss(23.5, 13, qA(x, y)) - 2.7 * ss(14, 26, qA(x, y)) + .35 * fbm(p2(x, y, .12), 3, 5) + 2.2 * gauss(x, y, 9, 12, 6) + 1.2 * gauss(x, y, -14, 7, 6)
pathA = [(-3, -14), (-1, -8), (1, -2), (1, 5), (3.6, 10)]
A = isle('A', (0, 0, 0), 28, hA, 3, pathA, dens=lambda x, y: 1 - ss(4.8, 3.8, np.hypot(x - 9.4, y + 3.4)))
TC = (2., 3.); Tz = (1.5, 4.7, 7.9, 11.1); Tr = (19.0, 14.2, 9.8, 5.9)
wob = lambda x, y: .9 * fbm(p2(x, y, .16), 2, 6)
def hV(x, y): q = np.hypot(x - TC[0], y - TC[1]) + wob(x, y); return Tz[0] * ss(23, 19, q) - 2.8 * ss(20.5, 27.5, q) + sum((Tz[k] - Tz[k - 1]) * ss(Tr[k] + .45, Tr[k] - .45, q) for k in (1, 2, 3)) + .10 * fbm(p2(x, y, .3), 2, 8)
B = isle('B', (34, 64, 0), 29, hV, 7, [(-13, -16), (-6, -14), (0, -13.6)], dry=.9, dens=lambda x, y: .55 * (ss(.9, 1.6, np.hypot(x - TC[0], y - TC[1]) - 16.4) + .5 * (fbm(p2(x, y, .3), 2, 3) > .1)))
gx, gy = 0., 122.
hC = lambda x, y: 1.5 * ss(15, 6, np.hypot(x * .8, y * 1.1 + 4)) - 2.4 * ss(9, 19, np.hypot(x * .8, y * 1.1 + 4)) + .3 * fbm(p2(x, y, .15), 2, 9)
Cc = isle('C', (gx, gy - 14, 0), 21, hC, 11, [(0, -10), (-2, -4), (-5, 1)], dry=.75)
for I, d in ((A, 9), (B, 9), (Cc, 9)): I.depth = d
def lrock(I, seed, x, y, z, sx, sy, sz, rz=0, tr=420, flat=None, c=200, moss=.38):
    o = rock(seed, (sx, sy, sz), 20, tr, .035, flat, soft=1); rock_paint(o, *LIM, MO, seed, moss); place(o, (x, y, z), (0, 0, rz)); put(o, I, 'paint'); col(o, c) if c else None; return o

# ───────────── maisons blanches
def wall(w, d, h, seed, tint='#fff8ea'):
    o = cube(w, d, h, .15, 2, 'mur', sub=5, jitter=.07, seed=seed); v = verts(o); v[:, 2] += h / 2; set_verts(o, v); return paint(o, ramp([(0, '#c9b8b0'), (.22, '#f0e4d4'), (1, tint)], v[:, 2] / h + .22 * fbm(v * .8, 3, seed)))
def adoor(w=.95, h=1.85, pal=BLEU):
    P = []; n = 6
    for k in range(n): x = (k + .5) / n * w - w / 2; hh = h - .34 + math.sqrt(max(0, (w / 2) ** 2 - x * x)) * .72; P.append(plank(w / n * .96, .10, hh, (x, 0, hh / 2), (0, 0, 0), k + 3, pal))
    ar = tube([(-w / 2 - .06, 0, 0), (-w / 2 - .06, 0, h - .36)] + [((w / 2 + .06) * cos(a), 0, h - .36 + (w / 2 + .06) * sin(a) * .85) for a in np.linspace(pi, 0, 11)] + [(w / 2 + .06, 0, 0)], .10, 6); paint(ar, srgb('#e6d2b0')); P.append(ar); kn = ico(.05, 1); place(kn, (w * .32, -.10, h * .46)); paint(kn, srgb('#f0c257')); P.append(kn); return P
def maison(I, x, y, z, rz, w, d, h, toit='tuile', seed=0, porte=0., fen=((-1, .55), (1, .55)), pal=TERRA, col_=True):
    """maison de chaux : toit de tuiles, coupole bleue ou terrasse"""
    P = [wall(w, d, h, seed)]; G = []; Q = lambda o, a, b, c, r=0: o.data.transform(Matrix.Translation((a, b, c)) @ Matrix.Rotation(r, 4, 'Z'))
    if porte is not None:
        for o in adoor(): Q(o, porte * w * .5, -d / 2 - .02, .02); P.append(o)
        P.append(stone(1.4, .5, .18, (porte * w * .5, -d / 2 - .3, .06), 0, seed + 5, (LIM[1], LIM[0], LIM[2]), 0))
    for (fx, fz) in fen:
        for sd in (0, 1, 3):
            if sd == 0 and porte is not None and abs(fx * w * .30 - porte * w * .5) < .95: continue
            if sd and fx < 0: continue
            wp, wg = window(.52, .72, BLEU); T = [(fx * w * .30, -d / 2 - .03, 0), (w / 2 + .03, 0, pi / 2), None, (-w / 2 - .03, 0, -pi / 2)][sd]
            for o in wp + wg: Q(o, T[0], T[1], h * fz + .15, T[2])
            P += wp; G += wg
    if toit == 'tuile': P.append(place(roof(w + .7, d / 2 + .42, d * .34, 5, max(5, int(w * 1.7)), .10, pal, seed), (0, 0, h - .06))); g = mesh('pg', [(-w / 2 + .05, -d / 2 + .05, h - .1), (-w / 2 + .05, d / 2 - .05, h - .1), (-w / 2 + .05, 0, h + d * .31), (w / 2 - .05, -d / 2 + .05, h - .1), (w / 2 - .05, d / 2 - .05, h - .1), (w / 2 - .05, 0, h + d * .31)], [(1, 0, 2), (3, 4, 5)], False); paint(g, srgb('#fff4e0')); P.append(g); rg = tube([(-w / 2 - .4, 0, h + d * .34), (0, 0, h + d * .30), (w / 2 + .4, 0, h + d * .34)], .11, 7); paint(rg, srgb('#c8643f')); P.append(rg)
    elif toit == 'dome':
        r = min(w, d) * .46; o = lathe([(r * 1.10, h - .1), (r * 1.10, h + .30), (r * 1.0, h + .34), (r * .985, h + .5), (r * .90, h + .5 + r * .42), (r * .68, h + .5 + r * .74), (r * .36, h + .5 + r * .94), (.0001, h + .5 + r * 1.0)], 32); v = verts(o); paint(o, np.where((v[:, 2] < h + .40)[:, None], srgb('#fff4e4'), ramp([(0, BLEU[0]), (.5, BLEU[1]), (1, BLEU[2])], (v[:, 2] - h - .3) / r * .75 + .15 * fbm(v * 1.6, 3, seed)))); P.append(o); k = lathe([(.05, h + .5 + r * .98), (.13, h + .62 + r), (.05, h + .78 + r), (.03, h + 1.15 + r), (.0001, h + 1.2 + r)], 9); paint(k, srgb('#f0c257')); P.append(k)
    else:
        for a, b, sx, sy in ((0, -d / 2 + .1, w, .22), (0, d / 2 - .1, w, .22), (-w / 2 + .1, 0, .22, d), (w / 2 - .1, 0, .22, d)): o = cube(sx + .04, sy + .04, .42, .06, 2, sub=2, jitter=.03, seed=seed); place(o, (a, b, h + .12)); paint(o, srgb('#fff6e6')); P.append(o)
        fl = cube(w - .3, d - .3, .1); place(fl, (0, 0, h + .02)); paint(fl, srgb('#e2b48c')); P.append(fl)
    ct = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z')
    for o in P: o.data.transform(ct); o.data.update(); put(o, I, 'paint')
    for o in G: o.data.transform(ct); o.data.update(); put(o, I, 'glow')
    if col_:
        c = cube(w + .04, d + .04, h + .1 + (0 if toit != 'dome' else .3)); c.data.transform(ct @ Matrix.Translation((0, 0, (h + .1 + (0 if toit != 'dome' else .3)) / 2 - .05))); COL.append(shelve(c))
        if toit == 'tuile': u, e = d / 2 + .42, w / 2 + .35; pr = mesh('cr', [(-e, -u, h - .08), (e, -u, h - .08), (e, u, h - .08), (-e, u, h - .08), (-e, 0, h + d * .34), (e, 0, h + d * .34)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]); pr.data.transform(ct); COL.append(shelve(pr))
        if toit == 'dome': c = lathe([(r * 1.1, h), (r, h + .5), (r * .68, h + .5 + r * .74), (.0001, h + .5 + r)], 14); c.data.transform(ct); COL.append(shelve(c))
    for sx in (-.42, .42):
        if porte is None or abs(sx * w - porte * w * .5) > .9: p = ct @ Vector((sx * w, -d / 2 - .35, 0)); inst('pot1' if (seed + (sx > 0)) % 2 else 'pot2', p.x, p.y, z - .02, seed, 1.0)
    return ct
def stairs(I, a, b, w, n, seed=0):
    """escalier de pierre avec rampe de collision invisible"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.hypot(d[0], d[1]); u = d[:2] / L; rz = math.atan2(u[1], u[0])
    for k in range(n): t = (k + .5) / n; p = a + d * t; hh = .9 + d[2] / n; o = stone(L / n * 1.12, w, hh, (p[0], p[1], a[2] + d[2] * (k + 1) / n - hh / 2 - .04), rz, seed + k, (LIM[1], LIM[0], LIM[2]), .22); put(o, I, 'paint')
    s = np.array([-u[1], u[0], 0]) * w / 2; u3 = np.array([u[0], u[1], 0]); Q = [a - u3 * .35 - (0, 0, .12), b, b + u3 * 1.5]; V = [v_ for p in Q for v_ in (p - s, p + s, p + s - (0, 0, 1.6), p - s - (0, 0, 1.6))]; F = [(0, 1, 2, 3), (11, 10, 9, 8)]      # palier plat en haut : pas d'arête où buter
    for k in (0, 4): F += [(k, k + 4, k + 5, k + 1), (k + 1, k + 5, k + 6, k + 2), (k + 2, k + 6, k + 7, k + 3), (k + 3, k + 7, k + 4, k)]
    COL.append(shelve(mesh('rampe', V, F)))

# ── crique
z0 = lambda I, x, y: I.H(x, y)
maison('A', 9.4, -3.4, z0(A, 9.4, -3.4) - .1, math.radians(-64), 5.0, 3.8, 2.6, 'tuile', 3); LV['smoke'] = R3(10.6, -2.0, z0(A, 9.4, -3.4) + 4.6); o = cube(.5, .5, 1.6, .06, 2, sub=1, jitter=.03); place(o, (10.6, -2.0, z0(A, 9.4, -3.4) + 3.6)); paint(o, srgb('#fff4e0')); put(o, 'A', 'paint')
laundry(A, 6.4, -9.2, 11.6, -10.6)
def pier(I, a, b, w, z):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); u = d / L; s = np.array([-u[1], u[0]]); rz = math.atan2(u[1], u[0]); n = int(L / .42)
    for k in range(n): p = a + d * (k + .5) / n; put(plank(.38, w + RS.uniform(-.12, .12), .09, (p[0], p[1], z - .045), (0, 0, rz + RS.normal() * .02), k), I, 'paint')
    for k in range(int(L / 2.4) + 1):
        for q in (-1, 1): p = a + u * min(k * 2.4 + .3, L - .2) + s * q * (w / 2 - .08); o = cyl(.11, .10, 3.4, 8); place(o, (p[0], p[1], z - 2.9 + (.5 if k % 2 == 0 else 0)), (RS.normal() * .03, RS.normal() * .03, 0)); bark(o, WOOD, None, k); put(o, I, 'paint')
    colbox(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z - .12), (L, w, .24), rz)
pier('A', (-9.5, 12.5), (-12.5, 24.5), 1.9, .75); inst('barque', -15.0, 21.0, -.18, 2.6, 1.0, True); inst('barque', -11.2, -13.0, z0(A, -11.2, -13.0) + .05, .7, 1.0, True, (.0, .16)); colcyl(-11.2, -13.0, z0(A, -11.2, -13.0) - .3, 1.05, 1.2, 10); inst('barque', 22.0, -17.0, -.18, 4.2, 1.1); inst('barque', -28, 10, -.18, 1.2, 1.15)
# arche de calcaire, marches de roche, cloche 1
zt = 8.2; ac = catmull([(8.4, 12.8, -1.5), (11.2, 14.8, 4.2), (15.2, 17.4, 6.6), (19.6, 20.6, 6.2), (23.0, 23.6, 2.2), (24.2, 25.0, -5)], 7); ar = tube(ac, np.interp(np.linspace(0, 1, len(ac)), [0, .3, .5, .7, 1], [3.6, 2.9, 2.5, 2.3, 3.4]), 20); ar = remesh(ar, .42); v = verts(ar); f1, f2, cid = worley(v / np.array([1.7, 1.7, 2.4]), 5); v += normals(ar) * ((cid - .5) * .75 + ss(0, .2, f2 - f1) * .25)[:, None]; fl = ss(5.2, 2.6, np.hypot(v[:, 0] - 14.6, v[:, 1] - 17.0)); v[:, 2] = np.minimum(v[:, 2], zt + 3 * (1 - fl)); set_verts(ar, v); smooth(ar, 1, .4); decimate(ar, 3800); rock_paint(ar, *LIM, MO, 5, .42); put(ar, 'A', 'paint'); col(ar, 1700)
for k, (x, y, zz, r) in enumerate([(4.4, 11.4, 4.5, 1.5), (6.2, 14.8, 5.6, 1.5), (9.0, 17.6, 6.7, 1.6), (12.4, 20.4, 7.7, 1.7)]): b0 = z0(A, x, y); zz -= b0; o = rock(520 + k, (r * 1.25, r * 1.2, zz + 2.2), 24, 760, .03, None, sub=5, soft=1); v = verts(o); v[:, 2] = np.minimum(v[:, 2], zz + .05 * fbm(v * 1.2, 2, k)); set_verts(o, v); rock_paint(o, *LIM, MO, k, .5); place(o, (x, y, b0)); put(o, 'A', 'paint'); col(o, 240); LV['motes'].append(R3(x, y, b0 + zz + .95)); LV.setdefault('tops', []).append(R3(x, y, b0 + zz))
bz = BVHTree.FromPolygons([Vector(p) for p in verts(ar)], [tuple(p.vertices) for p in ar.data.polygons]).ray_cast(Vector((14.9, 17.3, 30)), Vector((0, 0, -1)))[0].z; shrine('A', 0, 14.9, 17.3, bz - .04, math.radians(38), .92)
for k, (x, y, s) in enumerate([(-8.5, 5.5, 'pin2'), (-14.5, 5.0, 'pin1'), (-12.5, 9.5, 'pin3'), (-17.5, -2, 'pin1'), (11.6, 5.2, 'pin2'), (15.0, -8.5, 'pin3'), (5.2, 3.4, 'pin3'), (16.0, 2.0, 'pin1')]): inst(s, x, y, z0(A, x, y) - .1, k * 1.3, 1.0 + .1 * (k % 3), True); colcyl(x, y, z0(A, x, y) - .5, .38, 4)
for k, (x, y, r) in enumerate([(-20.5, 14.5, 2.0), (19.5, -14.5, 2.2), (24.5, 4.5, 2.6), (-24, -6, 1.9), (3.5, -24, 1.7), (-5, 25.5, 1.8)]): lrock('A', 540 + k, x, y, -.4, r, r * .8, r * 1.1, k)

# ── village en terrasses
bx, by = B.c[0] + TC[0], B.c[1] + TC[1]; V_ = lambda a, r: (bx + r * cos(math.radians(a)), by + r * sin(math.radians(a))); zb = lambda k: Tz[k]
def rampart(k, seed):
    """mur de soutènement chaulé"""
    r = Tr[k] + .1; n = int(r * 2 * pi / 1.25)
    for i in range(n):
        a = i / n * 2 * pi; x, y = bx + r * cos(a), by + r * sin(a); r2 = r - float(wob(np.array([x - B.c[0]]), np.array([y - B.c[1]]))[0]); x, y = bx + r2 * cos(a), by + r2 * sin(a); da = math.degrees(a)
        if any(abs((da - g + 180) % 360 - 180) < w for g, w in GAP[k]): continue
        o = stone(1.36, .55, Tz[k] - Tz[k - 1] + .62, (x, y, (Tz[k] + Tz[k - 1]) / 2 + .02), a + pi / 2, seed + i, ('#b9aca6', '#efe4d2', '#fffaf0'), .12); put(o, 'B', 'paint'); col(o, 24)
def W_(a, r): x, y = V_(a, r); return V_(a, r - float(wob(np.array([x - B.c[0]]), np.array([y - B.c[1]]))[0]))
GAP = {1: ((-96, 9.5),), 2: ((-12, 13),), 3: ()}
for k in (1, 2, 3): rampart(k, 900 + k * 100)
W2 = lambda a, r, r0: (lambda e: V_(a, r - r0 + e))(math.hypot(W_(a, r0)[0] - bx, W_(a, r0)[1] - by))
stairs('B', (*W2(-96, Tr[1] + 5.6, Tr[1]), Tz[0] - .05), (*W2(-96, Tr[1] + .45, Tr[1]), Tz[1] + .04), 2.5, 8, 3); stairs('B', (*W2(-12, Tr[2] + 3.1, Tr[2]), Tz[1] - .05), (*W2(-12, Tr[2] + .4, Tr[2]), Tz[2] + .04), 2.3, 8, 23)
H_ = lambda a, r, k, w, d, h, t, s, face=0, **kw: maison('B', *W_(a, r), Tz[k] - .06, math.radians(a + 90 + face), w, d, h, t, s, **kw)
H_(-128, 16.9, 0, 4.0, 3.2, 2.5, 'tuile', 11); H_(-62, 17.0, 0, 3.8, 3.2, 2.5, 'plat', 12); H_(-36, 17.0, 0, 4.0, 3.2, 2.7, 'tuile', 13); H_(-158, 17.0, 0, 3.8, 3.0, 2.4, 'plat', 14); H_(172, 17.0, 0, 3.6, 3.0, 2.5, 'dome', 15)
H_(-70, 11.4, 1, 3.6, 2.7, 2.7, 'tuile', 16); H_(-124, 12.0, 1, 4.0, 3.1, 2.6, 'dome', 17); H_(-43, 11.4, 1, 3.4, 2.7, 2.5, 'plat', 18); H_(-154, 12.0, 1, 3.7, 3.0, 2.6, 'tuile', 19); H_(26, 12.1, 1, 3.7, 3.0, 2.6, 'tuile', 24)
H_(-46, 7.9, 2, 3.5, 2.8, 2.4, 'plat', 20); H_(-84, 7.9, 2, 3.4, 2.7, 2.5, 'tuile', 21); H_(-126, 7.9, 2, 3.4, 2.8, 2.4, 'dome', 22); H_(158, 7.9, 2, 3.4, 2.7, 2.5, 'tuile', 23)
# auvent-trampoline contre le mur du haut, puis cour de la cloche
x, y = V_(33, Tr[3] + 2.0); rz = math.radians(33 + 90); inst('auvent', x, y, Tz[2] - .02, rz, 1.0, True); LV['bounces'].append(dict(p=R3(*V_(33, Tr[3] + 2.9), Tz[2] + 1.72), r=1.5, v=14.5)); LV['motes'] += [R3(*V_(33, Tr[3] + 2.6), Tz[2] + z) for z in (3.2, 4.6)]
def phare(x, y, z):
    P = []; G = []; H = 9.5; r = lambda t: 1.75 - .55 * t; o = lathe([(r(k / 14), H * k / 14) for k in range(15)], 30); v = verts(o); bd = np.floor(v[:, 2] / H * 5) % 2 == 1; paint(o, np.where(bd[:, None], srgb('#e2684a'), ramp([(0, '#e6d8c8'), (1, '#fffaf0')], v[:, 2] / H)) * (.92 + .12 * fbm(v * 1.1, 2, 4))[:, None]); P.append(o); g = lathe([(1.1, H - .2), (1.85, H), (1.85, H + .16), (1.0, H + .16)], 28); paint(g, srgb('#fff4e0')); P.append(g)
    for k in range(14): a = k / 14 * 2 * pi; P.append(plank(.06, .06, .8, (1.74 * cos(a), 1.74 * sin(a), H + .5), (0, 0, a), k, BLEU))
    t = tube([(1.74 * cos(a), 1.74 * sin(a), H + .92) for a in np.linspace(0, 2 * pi, 30)], .05, 5); paint(t, srgb('#3f86c0')); P.append(t); l = lathe([(.78, H + .1), (.78, H + 1.7)], 16); paint(l, srgb('#ffd27a')); G.append(l); d = lathe([(1.1, H + 1.66), (1.05, H + 1.85), (.78, H + 2.35), (.35, H + 2.7), (.08, H + 2.85), (.06, H + 3.3), (.0001, H + 3.35)], 24); v = verts(d); paint(d, ramp([(0, BLEU[0]), (1, BLEU[2])], (v[:, 2] - H - 1.6) / 1.6)); P.append(d)
    for o in adoor(.85, 1.7): o.data.transform(Matrix.Rotation(math.radians(-150) + pi / 2, 4, 'Z') @ Matrix.Translation((0, -1.74, 0))); P.append(o)
    for o in P: place(o, (x, y, z)); put(o, 'B', 'paint')
    for o in G: place(o, (x, y, z)); put(o, 'B', 'glow')
    c = lathe([(r(k / 5), H * k / 5) for k in range(6)] + [(1.85, H), (1.0, H + .2), (1.0, H + 1.8), (.0001, H + 3)], 16); COL.append(shelve(place(c, (x, y, z)))); LV['lanterns'].append(R3(x, y, z + H + .9))
phare(bx - 1.9, by + 1.6, Tz[3] - .05); shrine('B', 1, bx + 1.6, by - 1.8, Tz[3] - .03, math.radians(38), .9)
for a, r, s in ((60, 4.6, 'cypres'), (150, 4.7, 'cypres'), (-150, 4.6, 'cypres'), (95, 8.0, 'cypres'), (118, 8.2, 'cypres'), (75, 12.4, 'cypres'), (100, 12.2, 'cypres'), (55, 17, 'pin1'), (85, 17.4, 'pin2'), (118, 17.2, 'pin1'), (140, 12.4, 'cypres'), (145, 17.4, 'pin3'), (5, 17.6, 'pin3'), (-78, 20.3, 'pin3')): x, y = V_(a, r); z = z0(B, x, y); inst(s, x, y, z - .08, a, 1.0 if s[0] == 'p' else .85, True); colcyl(x, y, z - .3, .32, 3)
for a, r, k, s in ((-96 + 8, Tr[1] + .55, 0, 1.0), (-96 - 9, Tr[1] + .5, 0, 1.2), (-52, Tr[1] + .5, 0, 1.3), (-142, Tr[1] + .5, 0, 1.3), (-27, Tr[2] + .5, 1, 1.1), (-100, Tr[2] + .5, 1, 1.4), (-140, Tr[2] + .4, 1, 1.0), (8, Tr[2] + .5, 1, 1.2), (52, Tr[3] + .5, 2, 1.2), (8, Tr[3] + .5, 2, 1.3), (-108, Tr[3] + .4, 2, 1.1), (-64, Tr[3] + .4, 2, 1.0), (180, Tr[2] + .5, 1, 1.4)):
    x, y = V_(a, r); 
    for j in range(4): inst('bougain', x + RS.normal() * .5, y + RS.normal() * .5, Tz[k] + .3 + j * .75, RS.uniform(0, 6), s * RS.uniform(.75, 1.1))
pier('B', (B.c[0] - 13.0, B.c[1] - 16.0), (B.c[0] - 17.5, B.c[1] - 24.5), 2.0, .75); inst('barque', B.c[0] - 13.4, B.c[1] - 22.5, -.18, 1.9, 1.05, True); inst('barque', B.c[0] - 20.5, B.c[1] - 19.5, -.18, 2.3, .95, True); inst('barque', 6, 52, -.18, .3, 1.2); inst('barque', 66, 40, -.18, 2.4, 1.3); inst('barque', 62, 88, -.18, 5.0, 1.2)

# ───────────── le Géant
def ell(c, r, rot=(0, 0, 0), sub=4): o = ico(1, sub); return place(o, c, rot, r)
def groove(v, seed, s=(3.4, 3.4, 2.6)): f1, f2, cid = worley(v / np.array(s) + seed, seed); return ss(0, .10, f2 - f1), cid
def stonebody(objs, vox, tr, seed, g=.16):
    b = remesh(join(objs, 'corps'), vox, None, 3); v = verts(b); e, cid = groove(v, seed); set_verts(b, v + normals(b) * ((e - 1) * g + (cid - .5) * .10 + .10 * fbm(v * .5, 3, seed))[:, None]); decimate(b, tr); rock_paint(b, '#a8a398', '#6a6878', '#e6dcc4', ('#4f7a44', '#a4bd5c'), seed, .52); v = verts(b); e, cid = groove(v, seed); c = get_col(b) * (.62 + .38 * e)[:, None] * (.9 + .2 * cid)[:, None]; wet = ss(1.4, .2, v[:, 2] + .3 * fbm(v * .8, 2, 3)); c = mix(c, c * np.array([.50, .62, .55]), wet); paint(b, c); return b
def geant(I, M, seed=1, col_=True, tr=(9000, 7000)):
    """géant assis, genoux relevés, tête penchée ; une main ouverte au ras de l'eau, l'autre sur le genou"""
    G = [ell((0, 5.2, 8.0), (7.6, 6.2, 9.6), (-.10, 0, 0)), ell((0, 4.6, 1.0), (10.0, 7.6, 5.0)), ell((-7.2, 4.2, 15.0), (3.3, 3.2, 3.1)), ell((7.2, 4.2, 15.0), (3.3, 3.2, 3.1)), ell((0, 3.2, 17.2), (3.8, 3.6, 2.6))]
    for s in (-1, 1): G += [tube(catmull([(s * 5.0, 2.5, 3.0), (s * 6.6, -4.0, 7.4), (s * 7.4, -8.6, 9.6)], 6), np.linspace(3.5, 2.9, 13), 16), ell((s * 7.4, -8.8, 9.4), (3.1, 3.1, 3.0)), tube(catmull([(s * 7.4, -9.4, 9.0), (s * 7.6, -11.6, 4.0), (s * 7.4, -12.6, -2.5)], 6), np.linspace(2.8, 2.7, 13), 16), ell((s * 7.3, -14.6, -.6), (2.7, 4.0, 1.7))]
    # bras droit posé sur le genou est ; bras gauche tendu, paume ouverte à l'ouest
    G += [tube(catmull([(7.6, 4.2, 15.2), (11.2, 1.0, 12.8), (11.6, -3.0, 11.8)], 6), np.linspace(2.5, 2.1, 13), 14), tube(catmull([(11.6, -3.0, 11.8), (9.8, -6.4, 12.6), (7.8, -9.2, 13.2)], 6), np.linspace(2.15, 1.8, 13), 14), ell((7.4, -10.0, 12.9), (2.6, 2.6, 1.3)), tube(catmull([(-7.6, 4.2, 15.2), (-12.0, 1.6, 12.0), (-14.2, -3.4, 8.2)], 6), np.linspace(2.5, 2.1, 13), 14), tube(catmull([(-14.2, -3.4, 8.2), (-14.4, -9.4, 4.8), (-13.8, -14.6, 2.4)], 6), np.linspace(2.15, 1.7, 13), 14), ell((-13.6, -18.0, 1.55), (3.4, 3.5, 1.15))]
    for k in range(4): x = -16.0 + k * 1.62; G.append(tube(catmull([(x, -20.6, 1.7), (x * 1.0 - .1, -22.6, 1.9), (x, -23.6, 3.0 + .15 * k)], 5), [.92, .90, .88, .86, .84, .82, .80, .78, .74, .70, .62], 10))
    G.append(tube(catmull([(-10.6, -17.0, 1.6), (-9.4, -18.6, 2.2), (-9.3, -20.0, 3.2)], 5), np.linspace(1.0, .68, 11), 10))
    for k in range(4): x = 5.6 + k * 1.25; G.append(tube(catmull([(x, -11.4, 13.0), (x + .05, -12.6, 12.3), (x, -12.9, 10.9)], 4), np.linspace(.70, .56, 9), 9))
    b = stonebody(G, .34, tr[0], seed); v = verts(b); p = np.hypot(v[:, 0] + 13.6, v[:, 1] + 18.0); m = (p < 3.0) & (v[:, 2] > 1.4) & (v[:, 2] < 3.6); v[m, 2] = 2.55 + .035 * p[m] ** 2; set_verts(b, v)
    H = [ell((0, 1.6, 23.2), (5.5, 5.1, 5.2)), ell((0, -.6, 21.2), (4.2, 3.8, 3.2)), ell((-2.5, -2.0, 21.4), (2.0, 1.7, 1.7)), ell((2.5, -2.0, 21.4), (2.0, 1.7, 1.7)), tube([(0, -3.4, 24.6), (0, -4.1, 23.0), (0, -4.35, 22.2)], [.50, .72, .85], 10), tube(catmull([(-3.9, -2.4, 24.2), (-2.3, -3.5, 25.2), (-.7, -3.5, 25.6)], 5), .42, 9), tube(catmull([(3.9, -2.4, 24.2), (2.3, -3.5, 25.2), (.7, -3.5, 25.6)], 5), .42, 9), ell((-5.3, 1.6, 22.6), (.9, 1.6, 2.2)), ell((5.3, 1.6, 22.6), (.9, 1.6, 2.2))]
    h = stonebody(H, .22, tr[1], seed + 3, .07); v = verts(h); fl = np.hypot(v[:, 0], v[:, 1] - 2.0) < 4.6; v[:, 2] = np.where(fl & (v[:, 2] > 26.9), 26.9 + (v[:, 2] - 26.9) * .30, v[:, 2]); set_verts(h, v); hb = BVHTree.FromPolygons([Vector(p) for p in v], [tuple(p.vertices) for p in h.data.polygons]); hit = lambda x, z, k=0.: (lambda r: np.array(r[0]) + np.array(r[1]) * k if r[0] is not None else np.array([x, -3., z]))(hb.ray_cast(Vector((x, -14, z)), Vector((0, 1, 0))))
    out = [(b, 'paint', 'G'), (h, 'paint', 'G')]
    for s in (-1, 1):
        L = np.array([hit(s * (1.95 + 1.15 * cos(a)), 23.25 - .55 * sin(a), .02) for a in np.linspace(0, pi, 17)]); o = tube(L, np.interp(np.linspace(0, 1, 17), [0, .5, 1], [.07, .17, .07]), 7); paint(o, srgb('#3a3640')); out.append((o, 'paint', 'avant_yeux'))
        for kk, (rr, dd, cc, mt) in enumerate(((1.20, -.30, '#4a4650', 'paint'), (1.04, -.10, '#7df3e1', 'rune'), (.42, .22, '#f4fffb', 'glow'))): e = ico(1, 3); p = hit(s * 1.95, 23.2); d_ = np.array([s * .30, -1, .05]); d_ /= np.linalg.norm(d_); e.data.transform(Matrix.Translation(Vector(p + d_ * dd)) @ Vector(d_).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((rr, rr, rr * .42, 1))); paint(e, srgb(cc)); out.append((e, mt, 'fin_yeux'))
    L = np.array([hit(q, 20.05 + .20 * q * q * .55, .02) for q in np.linspace(-1.5, 1.5, 15)]); o = tube(L, np.interp(np.linspace(0, 1, 15), [0, .5, 1], [.05, .12, .05]), 6); paint(o, srgb('#3a3640')); out.append((o, 'paint', 'G'))
    # gravures qui s'illuminent
    bb = BVHTree.FromPolygons([Vector(p) for p in verts(b)], [tuple(p.vertices) for p in b.data.polygons]); hb2 = hb
    def spiral(bv, cx, cz, R, w, turns=2.4, y0=-40):
        P = []
        for i in range(80): t = i / 79; a = w * t * turns * 2 * pi; q = .10 + R * t; r_ = bv.ray_cast(Vector((cx + q * cos(a), y0, cz + q * sin(a))), Vector((0, 1, 0))); P.append(np.array(r_[0]) + np.array(r_[1]) * .04) if r_[0] else None
        o = tube(np.array(P), .10, 6); paint(o, srgb('#7df3e1')); out.append((o, 'rune', 'G'))
    spiral(hb, 0, 25.9, .85, 1, 1.8); spiral(bb, -7.5, 6.2, 1.5, 1); spiral(bb, 7.5, 6.2, 1.5, -1); spiral(bb, 0, 12.6, 1.9, 1, 2.6)
    def band(c, ax, R, n=60):
        ax = Vector(ax).normalized(); q = ax.to_track_quat('Z', 'Y').to_matrix(); P = []
        for i in range(n + 1): a = i / n * 2 * pi; d = q @ Vector((cos(a), sin(a), .16 * sin(a * 6))); r_ = bb.ray_cast(Vector(c) + d * R * 2.2, -d.normalized()); P.append(np.array(r_[0]) + np.array(r_[1]) * .04) if r_[0] and (Vector(r_[0]) - Vector(c)).length < R * 1.8 else None
        if len(P) > n * .6: o = tube(np.array(P), .085, 6); paint(o, srgb('#7df3e1')); out.append((o, 'rune', 'G'))
    band((11.5, -1.4, 12.2), (.1, -1, -.1), 2.3); band((-14.3, -6.0, 6.8), (0, -1, -.5), 2.3); band((-13.9, -12.6, 3.2), (.1, -1, -.4), 1.9)
    for o, m, i in out: o.data.transform(M); o.data.update(); put(o, i if I == 'G' else I, m)
    for o, n in ((b, 4200), (h, 1700)):      # collisions adoucies : on marche sur les joints sans buter
        c = o.copy(); c.data = o.data.copy(); link(c); smooth(c, 7, .5); col(c, n); bpy.data.objects.remove(c)
    return b, h
M = Matrix.Translation((gx, gy, 0)); body, head = geant('G', M); LV['coeur'] = R3(gx, gy, 12)
bv = BVHTree.FromPolygons([Vector(p) for o in (body,) for p in verts(o)], [tuple(p.vertices) for p in body.data.polygons]); hv = BVHTree.FromPolygons([Vector(p) for p in verts(head)], [tuple(p.vertices) for p in head.data.polygons])
top = lambda x, y, b=bv: (lambda r: r[0].z if r[0] else 0)(b.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1))))
# jardin sur la tête : pré, pin, cloche 3
hz = top(gx, gy + 2, hv); hf = lambda a, b: .06 * fbm(p2(a, b, .6), 2, 3) - 1.1 * ss(3.2, 4.8, np.hypot(a, b)); T_ = island('T', (gx, gy + 2.0, hz + .34), 4.4, hf, 17, 1.2, SG, (), step=.36, main=False); sh_ = STATIC[('T', 'terrain')][0]; vv = verts(sh_); lo = vv[:, 2] < hz - .5; vv[lo, 2] = hz - .5 + (vv[lo, 2] - hz + .5) * .1; set_verts(sh_, vv)
shrine('G', 2, gx + .3, gy + 1.4, T_.H(gx + .3, gy + 1.4) - .02, 0, .92); inst('pin1', gx - 2.7, gy + 4.0, T_.H(gx - 2.7, gy + 4.0) - .1, 1, .72, True); colcyl(gx - 2.7, gy + 4.0, hz, .3, 3); inst('pin3', gx + 3.0, gy + 4.0, T_.H(gx + 3.0, gy + 4.0) - .1, 2, .62, True)
r = np.random.RandomState(3)
for k in range(150):
    if k < 46: a, q = r.uniform(0, 6.283), 3.9 * math.sqrt(r.uniform(.05, 1)); x, y = gx + q * cos(a), gy + 2 + q * sin(a); z = T_.H(x, y)
    else:
        x, y = gx + r.uniform(-15, 13), gy + r.uniform(-13, 9); h_ = bv.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1)))
        if h_[0] is None or h_[1].z < .8 or h_[0].z < 3 or abs(x - gx) < 6 and y - gy > -3: continue
        z = h_[0].z
    if math.hypot(x - gx, y - gy - 1.2) < 1.9 and z > 20: continue
    inst(('fl_daisy', 'fern', 'fl_gold', 'lavande', 'fl_poppy', 'mush_s')[k % 6], x, y, z - .05, a if k < 46 else k, r.uniform(.8, 1.4), False)
# corniches d'accès à la tête
def corn(x, y, z, r, s): o = rock(s, (r, r * .85, .62), 16, 420, .03, .30, soft=1); rock_paint(o, '#a8a398', '#6a6878', '#e6dcc4', ('#4f7a44', '#a4bd5c'), s, .7); place(o, (x, y, z - .19), (0, 0, s)); put(o, 'G', 'paint'); col(o, 150); LV['motes'].append(R3(x, y, z + .95))
corn(gx + 8.0, gy + 7.0, 19.3, 1.7, 71); corn(gx + 4.8, gy + 10.2, 21.4, 1.6, 72); corn(gx + .4, gy + 11.2, 23.5, 1.7, 73); corn(gx - 3.9, gy + 9.4, 25.6, 1.6, 74)
for k, (x, y, r_) in enumerate([(12, -22, 2.0), (-20, -14, 2.4), (18, -8, 2.6), (-22, 4, 2.8), (17, 10, 3.0), (3, -27, 1.6)]): lrock('C', 560 + k, gx + x, gy + y, -.5, r_, r_ * .85, r_ * 1.15, k)

# ───────────── traversée : piliers, méduses, tortues
def stack(n, x, y, z, r, seed):
    o = rock(seed, (r * 1.15, r * 1.1, z + 3.4), 22, 620, .03, None, sub=5, soft=1); v = verts(o); v[:, 2] = np.minimum(v[:, 2], z + .04 * fbm(v * 1.3, 2, seed)); set_verts(o, v); rock_paint(o, *LIM, MO, seed, .5); v = verts(o); paint(o, mix(get_col(o), get_col(o) * np.array([.5, .62, .55]), ss(.7, .1, v[:, 2]))); place(o, (x, y, 0)); put(o, n, 'paint'); col(o, 240)
for k, (x, y, z, r_) in enumerate([(23.5, 30.5, 2.4, 1.8), (22.0, 36.2, 1.8, 1.7)]): stack('A', x, y, z, r_, 580 + k); LV['motes'].append(R3(x, y, z + .95))
LV['movers'] = [dict(a=R3(-12.9, 27.2, .52), b=R3(15.2, 38.6, .52), t=8, k='tortue', dy=0, until=0), dict(a=R3(22.5, 88, .52), b=R3(6.0, 93.5, .52), t=7, k='tortue', dy=0, until=1), dict(a=R3(-24, 98, .52), b=R3(-15.5, 98.8, .52), t=6, k='tortue', dy=0, until=1)]
def jel(x, y, z, v, s=1.0): inst('champi_meduse', x, y, z, x, s); LV['bounces'].append(dict(p=R3(x, y, z + .82 * s), r=1.45 * s, v=v)); LV['motes'].append(R3(x, y, z + 3.4)); LV['lanterns'].append(R3(x, y, z - .3))
jel(gx - 10.9, gy - 15.1, 2.1, 20.5); jel(gx + 2.0, gy - 15.6, 1.6, 16.5); jel(-6.5, 36.0, 1.3, 15); jel(B.c[0] + 25.0, B.c[1] - 12, 1.2, 15)
LV['updrafts'] = [dict(p=R3(gx + 3.0, gy - 9.5, 0), r=2.0, top=16.5, until=1), dict(p=R3(13.0, 86.0, 0), r=2.4, top=17, until=1)]

# ───────────── au loin : îlots, main et tête d'autres géants
for k, (x, y, z, r_) in enumerate([(-50, 44, 0, 8), (78, 30, 0, 9), (-58, 92, 0, 7), (84, 104, 0, 8), (-34, 150, 0, 8), (52, 142, 0, 7), (-48, -22, 0, 6), (56, -26, 0, 7)]):
    I = isle(f'd{k}', (x, y, z), r_ + 3, lambda a, b, R=r_, k=k: (2.4 + k % 3) * ss(R, R * .3, np.hypot(a, b)) - 2.4 * ss(R * .6, R + 3, np.hypot(a, b)) + .4 * fbm(p2(a, b, .25), 2, k), 40 + k, (), dry=.7, dep=5); COL.pop(); 
    for j in range(4): a = j * 1.7 + k; q = r_ * .4; X, Y = x + q * cos(a), y + q * sin(a); inst(('pin1', 'pin2', 'cypres', 'pin3')[(j + k) % 4], X, Y, I.H(X, Y) - .1, a, .9 + .3 * (j % 2))
    for j in range(2): a = j * 3 + k * 1.3; lrock(f'd{k}', 600 + k * 3 + j, x + r_ * .7 * cos(a), y + r_ * .7 * sin(a), 0, 2.4, 2.0, 3.4 + j, a, 200, None, 0)
def far_part(kind, M, seed):
    if kind == 'main': G = [tube(catmull([(0, 0, -6), (0, .4, 2), (0, 0, 7)], 5), np.linspace(2.6, 2.2, 11), 14), ell((0, 0, 9.4), (3.6, 1.5, 3.4))] + [tube(catmull([(-2.5 + 1.65 * k, 0, 11.6), (-2.7 + 1.8 * k, -.5, 14.4 + (k in (1, 2)) * .9), (-2.7 + 1.8 * k, -1.8, 16.4 + (k in (1, 2)) * 1.2)], 5), np.linspace(.92, .62, 11), 9) for k in range(4)] + [tube(catmull([(3.0, 0, 8.4), (5.0, -.6, 9.6), (5.6, -1.4, 11.6)], 5), np.linspace(1.0, .66, 11), 9)]; o = stonebody(G, .42, 3000, seed)
    else: G = [ell((0, 0, 3.5), (7.6, 7.0, 7.2)), ell((0, -2.4, .6), (5.8, 5.4, 4.4)), tube([(0, -6.2, 5.2), (0, -7.2, 3.0), (0, -7.5, 2.0)], [.8, 1.05, 1.2], 9), tube(catmull([(-5, -4.6, 5.4), (-2.8, -6.2, 6.2), (-.4, -6.6, 5.6)], 5), .75, 8), tube(catmull([(5, -4.6, 5.4), (2.8, -6.2, 6.2), (.4, -6.6, 5.6)], 5), .75, 8)]; o = stonebody(G, .5, 3000, seed)
    o.data.transform(M); o.data.update(); put(o, 'd_g', 'paint')
far_part('main', Matrix.Translation((-44, 74, 0)) @ Matrix.Rotation(.7, 4, 'Z') @ Matrix.Scale(1.25, 4), 5); far_part('tete', Matrix.Translation((70, 74, -.5)) @ Matrix.Rotation(-1.0, 4, 'Z') @ Matrix.Rotation(.22, 4, 'Y'), 6); far_part('main', Matrix.Translation((44, 112, -3)) @ Matrix.Rotation(-.6, 4, 'Z') @ Matrix.Rotation(.3, 4, 'Y'), 7)

# ───────────── la mer
def depth(x, y):
    d = np.full(len(x), 7.)
    for I in ISL:
        lx, ly = x - I.c[0], y - I.c[1]; q = np.hypot(lx, ly) / I.rad(np.arctan2(ly, lx)); h = np.where(q < 1, I.hf(lx, ly) - .55 * ss(.9, 1, q), -3.2 - 6 * ss(1, 1.35, q)); d = np.minimum(d, -h)
    return d
def sea(ISL_, cx, cy, R):
    g = np.arange(-R, R, 1.15); X, Y = [a.ravel() for a in np.meshgrid(g + cx, g * 1.25 + cy)]; X = X + RS.uniform(-.25, .25, X.shape); Y = Y + RS.uniform(-.25, .25, Y.shape); d = depth(X, Y); fine = (d > -.5) & (d < 3.0); co = np.zeros(len(X), bool); n = len(g); ii, jj = np.divmod(np.arange(len(X)), n); co = (ii % 5 == 0) & (jj % 5 == 0) & (d >= 3.0); k = fine | co; P = np.column_stack([X[k], Y[k]]); D = d[k]; ring = [(cx + r * cos(a), cy + r * sin(a)) for r in (R * 1.6, 420, 1000, 2600) for a in np.linspace(0, 2 * pi, 40, endpoint=False)]; P = np.vstack([P, ring]); D = np.concatenate([D, np.full(len(ring), 9.)]); tri = Delaunay(P).simplices; tri = tri[~(D[tri] < -.12).all(1)]; e1 = P[tri[:, 1]] - P[tri[:, 0]]; e2 = P[tri[:, 2]] - P[tri[:, 0]]; fl = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0] < 0; tri[fl] = tri[fl][:, ::-1]
    o = mesh('mer', np.column_stack([P, np.zeros(len(P))]), tri); paint(o, (1, 1, 1)); set_uv(o, 'UVMap', np.stack([np.clip(D / 4.5 + .01, 0, 1), np.zeros(len(P))], -1)); put(o, 'mer', 'water'); print('mer', len(tri))
ISL = [A, B, Cc]
sea(ISL, 14, 62, 92)

# ───────────── végétation
rA = lambda x, y: float(hA(np.array([x]), np.array([y]))[0]) < 1.25; rB = lambda x, y: float(hV(np.array([x]), np.array([y]))[0]) < 1.2; rC = lambda x, y: float(hC(np.array([x]), np.array([y]))[0]) < .9
avA = [near(pathA, 1.9), rA, cir(9.4, -3.4, 4.6), cir(9.0, -9.9, 3.2), cir(14.6, 17, 5), near([(4.4, 11.4), (6.2, 14.8), (9.0, 17.6), (12.4, 20.4)], 2.0), cir(-9.5, 12.5, 2)]
avB = [rB, lambda x, y: math.hypot(x - TC[0], y - TC[1]) < 14.8, near([(-13, -16), (-6, -14), (0, -13.6), (2, -16)], 2.2)] + [cir(TC[0] + 17 * cos(math.radians(a)), TC[1] + 17 * sin(math.radians(a)), 3.2) for a in (-128, -62, -36, -158, 172)]
avC = [rC, near([(0, -10), (-2, -4), (-5, 1)], 1.5), lambda x, y: bv.ray_cast(Vector((x + Cc.c[0], y + Cc.c[1], 40)), Vector((0, 0, -1)))[0] is not None]
for I, av, sd, FL in ((A, avA, 1, ['lavande', 'fl_poppy', 'fl_daisy']), (B, avB, 2, ['fl_daisy', 'lavande', 'fl_poppy']), (Cc, avC, 3, ['fl_daisy', 'fl_gold', 'lavande'])):
    scatter(I, (12, 8, 4)[sd - 1], av, sd + 20, ['bush1', 'bougain', 'bush3'], sc=(.7, 1.2), mind=2.2); scatter(I, 22, av[:3], sd + 40, ['fern'], sc=(.7, 1.3), mind=.9, occ=False); scatter(I, 16, [av[0]] if sd == 1 else [], sd + 60, [f'rock{k}' for k in range(5)], sc=(.2, .7), mind=1.6)
    r = np.random.RandomState(sd)
    for c in range((26, 16, 9)[sd - 1]):
        a = r.uniform(0, 6.283); q = float(I.rad(np.array(a))) * math.sqrt(r.uniform(.02, .8)); x0, y0 = q * cos(a), q * sin(a); kd = FL[r.randint(3)]
        for j in range(r.randint(8, 20)):
            x, y = x0 + r.normal() * 1.1, y0 + r.normal() * 1.1
            if any(f(x, y) for f in av[:4]): continue
            inst(kd, x + I.c[0], y + I.c[1], I.H(x + I.c[0], y + I.c[1]) - .03, r.uniform(0, 6.28), r.uniform(.8, 1.35), False, (r.normal() * .10, r.normal() * .10))
for x, y, I in ((-.6, -11.6, A), (3.2, -1.2, A), (-.8, 7.4, A), (-8.0, 11.0, A), (B.c[0] - 10.8, B.c[1] - 14.2, B), (B.c[0] - 3.0, B.c[1] - 16.2, B), (gx - 3.6, gy - 20, Cc)): z = I.H(x, y); inst('lantern', x, y, z - .04, x, 1.0, True); LV['lanterns'].append(R3(x, y, z + 1.1)); colcyl(x, y, z, .3, 1.5, 8)
for a, r_, k in ((-108, 13.6, 1), (-83, 13.4, 1), (-24, 9.2, 2), (0, 9.0, 2), (60, 8.8, 2), (-20, 5.2, 3), (100, 5.2, 3)): x, y = V_(a, r_); inst('lantern', x, y, Tz[k] - .02, a, .85, True); LV['lanterns'].append(R3(x, y, Tz[k] + 1.0)); colcyl(x, y, Tz[k], .26, 1.3, 8)

# ───────────── gameplay
g = lambda I, x, y, h=0: R3(x, y, I.H(x, y) + h)
LV['spawn'] = g(A, -3, -13, .1)
LV['buds'] = [g(A, 13.8, -6.4), R3(-12.2, 23.4, .78), g(A, -16.0, 8.4), R3(*V_(-62, 17.0), Tz[0] + 2.64), R3(*V_(-154, 15.4), Tz[0] + .02), R3(*V_(128, 8.0), Tz[2] + .02), R3(gx + 7.4, gy - 9.0, top(gx + 7.4, gy - 9.0) + .02), g(Cc, gx + 6.0, gy - 19.5)]
LV['motes'] += [g(A, -1.6, -9.5, .9), g(A, .2, -5, .9), g(A, 1, 0, .9), g(A, 1.2, 5, .9)] + line((18.0, 21.6, 7.4), (22.2, 28.2, 4.6), 3, .8) + line((20.6, 40.0, 1.6), (20.4, 45.6, 1.7), 3, .5) + [R3(*V_(-96, r_), z) for r_, z in ((18.4, 2.6), (16.2, 4.4), (13.4, 5.7))] + [R3(*W_(a, 13.4), Tz[1] + .95) for a in (-80, -68, -56, -44, -30)] + [R3(*V_(-12, r_), z) for r_, z in ((12.3, 6.0), (10.9, 7.4), (8.9, 8.9))] + [R3(*V_(a, 7.9), Tz[2] + .95) for a in (4, 16, 26)]
LV['motes'] += [R3(13.0, 86.0, z) for z in (5, 8, 11, 14)] + line((6, 90.5, 13), (-10.5, 101.8, 5.4), 5, 0) + [R3(gx + 3.0, gy - 9.5, z) for z in (6, 9, 12, 15)] + [R3(gx + x, gy + y, top(gx + x, gy + y) + 1.0) for x, y in ((9.4, -6.8), (11.4, -2.6), (10.2, 1.6), (7.8, 4.0))]
finish('_3', keep_leaf=())
