"""Chapitre 4, le Sommet des Étoiles : auberge aux sources chaudes, lac de cristal, spirale de portiques rouges jusqu'au ciel.
Sorties : world_4.glb, col_4.glb, kit_4.glb, level_4.json. La neige se pose toute seule sur ce qui regarde le ciel (nuanceur)."""
from atelier import *
from kit import crown
cos, sin, pi = math.cos, math.sin, math.pi
SN = ('#33646c', '#6f9d9a', '#bcd6c6'); GR = ('#8b8fa6', '#4d5270', '#c8d0e0'); MO = ('#3f6a5a', '#86a878'); BOIS = ('#3a2826', '#6e4a38', '#a87a54'); VERM = ('#8e1f22', '#dc4530', '#ff8a5c'); INDI = ('#23305c', '#40599a', '#8aa8dc')
GLACE = [(0, '#1d4c94'), (.35, '#3f97d2'), (.7, '#9be2f4'), (1, '#f0fdff')]

# ───────────── kit du sommet
def sapin(seed, H, w, n=6, m=28):
    r = np.random.RandomState(seed); tr = tube([(0, 0, -.6), (0, 0, H * .5)], [.26, .12], 9); bark(tr, BOIS, None, seed); P = [tr]
    for k in range(n):
        t = k / (n - 1); R = w * (1 - t) ** .85 * .94 + .16 * w * (1 - t * .6); z1 = H * (.16 + .70 * t); z0 = z1 + H * (.30 - .10 * t); ph = r.uniform(0, 6); cnt = 8 - k // 2; V = []; F = []; prof = [(.04, 0), (.42, .40), (.78, .74), (1.0, 1.0), (.80, .90), (.30, .62)]
        for i, (q, d) in enumerate(prof):
            for j in range(m): a = j / m * 2 * pi; lob = abs(math.sin(a * cnt / 2 + ph)) ** .7; e = q ** 2; V.append((R * q * (1 - .24 * e * (1 - lob)) * cos(a), R * q * (1 - .24 * e * (1 - lob)) * sin(a), z0 - (z0 - z1) * d - .10 * H / 6 * e * lob + .05 * R * sin(a * 2 + ph) * q))
        for i in range(5):
            for j in range(m): a, b = i * m + j, i * m + (j + 1) % m; F.append((a, a + m, b + m, b))
        o = mesh('jupe', V, F); v = verts(o); q = np.repeat([p[0] for p in prof], m); under = np.repeat(np.arange(6) > 3, m); c = ramp([(0, '#0f3a44'), (.55, '#1f6660'), (1, '#6fae88')], np.clip(q * .75 + .22 * fbm(v * 1.6, 2, seed + k) + .1, 0, 1)); c = np.where(under[:, None], srgb('#0d2b38'), c); paint(o, c); P.append(o)
    tip = tube([(0, 0, H * .95), (0, 0, H * 1.18)], [.10, .015], 7); paint(tip, srgb('#4f8f78')); P.append(tip); return [set_mat(join(P, 'sapin'), 'paint')]
def torii():
    P = []
    for s in (-1, 1): P.append(place(cyl(.19, .165, 3.5, 14, bevel=.02), (s * 1.42, 0, -.25), (0, s * -.035, 0))); paint(P[-1], ramp([(0, VERM[0]), (.4, VERM[1]), (1, VERM[2])], .45 + .3 * fbm(verts(P[-1]) * np.array([4, 4, .6]), 2, 3))); b = cyl(.27, .24, .5, 14, bevel=.03); place(b, (s * 1.43, 0, -.2)); paint(b, srgb('#2c2838')); P.append(b)
    x = np.linspace(-2.35, 2.35, 21); hi = lambda x: 3.42 + .34 * np.abs(x / 2.35) ** 2.6
    for dz, hh, dy, L, c in ((0, .15, .24, 1.0, VERM[1]), (.24, .10, .31, 1.05, '#2c2838')):
        V = []; F = []
        for q in x * L: V += [(q, -dy, hi(q) + dz - hh), (q, dy, hi(q) + dz - hh), (q, dy, hi(q) + dz + hh), (q, 0, hi(q) + dz + hh + .06), (q, -dy, hi(q) + dz + hh)]
        for i in range(20):
            for j in range(5): a, b = i * 5 + j, i * 5 + (j + 1) % 5; F.append((a, a + 5, b + 5, b))
        F += [(0, 1, 2, 3, 4), (104, 103, 102, 101, 100)]; o = mesh('poutre', V, F, False); paint(o, srgb(c) * (.85 + .2 * fbm(verts(o) * np.array([1, 5, 5]), 2, 4))[:, None]); P.append(o)
    P.append(plank(3.7, .16, .24, (0, 0, 2.72), seed=2, pal=VERM)); P.append(plank(.42, .10, .52, (0, -.05, 3.05), seed=3, pal=('#2c2838', '#3a3450', '#5a5478'))); st = [ico(.09, 1)] + [ico(.045, 1) for _ in range(5)]
    for k, o in enumerate(st): place(o, (0, -.12, 3.05) if k == 0 else (.15 * cos(k * 1.257), -.12, 3.05 + .15 * sin(k * 1.257)), (0, 0, 0), (1, .4, 1)); paint(o, srgb('#ffd76a')); P.append(o)
    return [set_mat(join(P, 'torii'), 'paint')]
def cristaux(seed, n, H, w):
    r = np.random.RandomState(seed); P = []
    for k in range(n):
        h = H * (1 if k == 0 else r.uniform(.35, .75)); q = w * (.36 if k == 0 else r.uniform(.16, .30)); a = k * 2.4 + seed; d = 0 if k == 0 else w * r.uniform(.45, .85); t = 0 if k == 0 else r.uniform(.25, .60); o = cyl(q * .82, q, h, 6, rings=3); v = verts(o); m = v[:, 2] > h * .97; o2 = lathe([(q, h), (q * .55, h + q * .9), (.0001, h + q * 1.7)], 6)
        for e in (o, o2):
            v = verts(e); th = v[:, 2] / (h + q * 1.7); paint(e, ramp(GLACE, np.clip(th * .85 + .12 * fbm(v * 2.2, 2, k + seed), 0, 1)), aux=np.clip(.25 + .75 * th, 0, 1)); e.data.transform(Matrix.Translation((d * cos(a), d * sin(a), -.25)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(t, 4, 'Y') @ Matrix.Rotation(r.uniform(0, 1), 4, 'Z')); P.append(e)
    return [set_mat(join(P, 'cristal'), 'paint')]
def tambour():
    """grand tambour laqué : la peau fait rebondir"""
    b = lathe([(.0001, .20), (.86, .20), (.98, .28), (1.16, .72), (1.0, 1.16), (.94, 1.20)], 34); v = verts(b); paint(b, ramp([(0, VERM[0]), (.5, VERM[1]), (1, VERM[2])], .45 + .35 * fbm(v * np.array([3, 3, .5]), 2, 2))); sk = lathe([(1.02, 1.12), (1.02, 1.21), (.90, 1.25), (.55, 1.235), (.0001, 1.22)], 34); v = verts(sk); a = np.arctan2(v[:, 1], v[:, 0]); paint(sk, srgb('#fbeed0')); P = [b, sk]; sp = tube([((.08 + .62 * t) * cos(t * 11), (.08 + .62 * t) * sin(t * 11), 1.262) for t in np.linspace(0, 1, 60)], .035, 5, flat=.3); paint(sp, srgb('#d8402e')); P.append(sp)
    for z, q in ((.36, 1.05), (1.06, 1.06)):
        for k in range(20): a = k / 20 * 2 * pi; o = ico(.055, 1); place(o, (q * cos(a), q * sin(a), z)); paint(o, srgb('#ffd76a')); P.append(o)
    for k in range(4): a = k * pi / 2 + pi / 4; P.append(plank(.24, .5, .5, (.82 * cos(a), .82 * sin(a), .12), (0, 0, a), k, BOIS))
    return [set_mat(join(P, 'tambour'), 'paint')]
def papier(R, H, z, c0, c1, n=9, seg=26):
    """lanterne de papier plissé"""
    pts = [(R * .42, z)]
    for k in range(n): t = (k + .5) / n; q = R * math.sin(pi * (.14 + .72 * t)) ** .6; pts += [(q * .95, z + H * k / n), (q * 1.02, z + H * (k + .5) / n)]
    pts += [(R * .42, z + H)]; o = lathe(pts, seg); v = verts(o); return paint(o, ramp([(0, c0), (.55, c1), (1, c0)], (v[:, 2] - z) / H))
def lampion_r():
    g = papier(.30, .56, -.62, '#ff6a2e', '#ffc46a', 6, 16); P = [];
    for z in (-.66, -.06): o = lathe([(.0001, z), (.15, z), (.15, z + .07), (.0001, z + .07)], 12); paint(o, srgb('#2c2838')); P.append(o)
    t = tube([(0, 0, 0), (0, 0, .12)], .012, 4); paint(t, srgb('#2c2838')); q = tube([(0, 0, -.66), (0, 0, -.98)], [.03, .012], 5); paint(q, srgb('#d8402e')); return [set_mat(g, 'glow'), set_mat(join(P + [t, q], 'laque'), 'paint')]
def ballon():
    """lanterne volante : nacelle ronde (origine = plancher), grand ballon de papier"""
    P = [plank(3.3 * math.sqrt(max(.02, 1 - ((k + .5) / 7 * 2 - 1) ** 2)) , .45, .14, (0, ((k + .5) / 7 * 2 - 1) * 1.62, -.07), seed=k, pal=BOIS) for k in range(7)]; rg = tube([(1.62 * cos(a), 1.62 * sin(a), -.06) for a in np.linspace(0, 2 * pi, 30)], .11, 7); paint(rg, srgb('#dc4530')); P.append(rg)
    for k in range(4): a = k * pi / 2 + pi / 4; t = tube([(1.6 * cos(a), 1.6 * sin(a), 0), (1.45 * cos(a), 1.45 * sin(a), 2.6), (.95 * cos(a), .95 * sin(a), 4.0)], .035, 5); paint(t, srgb('#d9c08c')); P.append(t)
    r2 = tube([(.98 * cos(a), .98 * sin(a), 4.0) for a in np.linspace(0, 2 * pi, 26)], .10, 6); paint(r2, srgb('#2c2838')); P.append(r2)
    for k in range(6): a = k * pi / 3; o = ico(.10, 1); place(o, (1.66 * cos(a), 1.66 * sin(a), -.28)); paint(o, srgb('#ffd76a')); P.append(o)
    return [set_mat(papier(2.15, 3.9, 4.0, '#ff7434', '#ffd48a', 11, 30), 'glow'), set_mat(join(P, 'nacelle'), 'paint')]
def lapin(seed):
    b = ico(1, 2 + (seed > 1)); v = verts(b) * np.array([.42, .58, .40]); v[:, 2] = np.maximum(v[:, 2], -.16) + .14; v[:, 2] += .05 * ss(-.2, -.5, v[:, 1]); set_verts(b, v); paint(b, ramp([(0, '#9fb8e6'), (.5, '#e8f1ff'), (1, '#ffffff')], v[:, 2] / .5 + .1)); P = [b]
    for s in (-1, 1): e = ico(.045, 1); place(e, (s * .20, -.47, .30)); paint(e, srgb('#d8263a')); P.append(e); f = kit.bigleaf(.46, .17, 5, cup=.1, pal=('#1f5a3c', '#4f9440', '#a8d062')); f.data.transform(Matrix.Translation((s * .13, -.22, .46)) @ Matrix.Rotation(s * -.25, 4, 'Z') @ Matrix.Rotation(.75, 4, 'X') @ Matrix.Translation((0, .20, 0))); P.append(f)
    return [set_mat(join(P, 'lapin'), 'paint')]
kit_plus('_4', sapin1=sapin(1, 6.2, 2.3), sapin2=sapin(2, 8.8, 2.9, 7), sapin3=sapin(3, 3.8, 1.6, 4, 20), torii=torii(), champi_c1=cristaux(1, 6, 2.6, 1.3), champi_c2=cristaux(4, 5, 1.3, .8), champi_c3=cristaux(8, 7, 5.2, 2.2), tambour=tambour(), lampion=lampion_r(), ballon=ballon(), lapin=lapin(1),
         prunier1=kit.tree(5, 4.4, .55, ('#a0264e', '#f0709a', '#ffd6e2'), 300, .95, 1.75, 'blossom', .25), prunier2=kit.tree(9, 3.6, -.6, ('#8e2450', '#e65a8c', '#ffc4d6'), 230, .9, 1.45, 'blossom', .22))

# ───────────── auberge
def jupe_toit(L, W, ov, z0, h, pal=INDI, rows=26):
    """auvent de tuiles sur quatre pans, coins relevés"""
    V = []; F = []; U = []; per = []; a, b = L / 2, W / 2
    for (x0, y0, x1, y1) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
        n = 14 if y0 == y1 else 10
        for i in range(n): t = i / n; per.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, abs(2 * t - 1)))
    n = len(per)
    for j in range(6):
        q = j / 5
        for (u, w, e) in per: o_ = ov * (1 - q); V.append((u * (a + o_), w * (b + o_), z0 + h * q ** 1.25 + .42 * e ** 4 * (1 - q) ** 2)); U.append((u * a + w * b) if abs(w) < 1 else u * a)
    for j in range(5):
        for i in range(n): p, r_ = j * n + i, j * n + (i + 1) % n; F.append((p, r_, r_ + n, p + n))
    o = mesh('auvent', V, F); modify(o, 'SOLIDIFY', thickness=.14, offset=-1); v = verts(o); st = np.where(np.abs(v[:, 0]) / (a + ov) > np.abs(v[:, 1]) / (b + ov), v[:, 1], v[:, 0]); paint(o, ramp([(0, pal[0]), (.5, pal[1]), (1, pal[2])], .42 + .3 * np.sin(st * 9) + .2 * fbm(v * 1.4, 2, 3))); return o
def shoji(w, h, n=4, m=3):
    P = []; G = cube(w, .05, h, 0); paint(G, srgb('#ffcf86')); set_mat(G, 'glow')
    for k in range(n + 1): P.append(plank(.05 if 0 < k < n else .11, .10, h + .1, ((k / n - .5) * w, -.02, 0), seed=k, pal=BOIS))
    for k in range(m + 1): P.append(plank(w + .1, .10, .05 if 0 < k < m else .11, (0, -.02, (k / m - .5) * h), seed=k + 9, pal=BOIS))
    return P, [G]
def auberge(I, x, y, rz):
    z = I.H(x, y) - .05; P = []; G = []; CL = []; ct = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z'); L, W, h1, h2 = 9.0, 5.4, 2.75, 2.2; at = lambda o, a, b, c, r=0: (o.data.transform(Matrix.Translation((a, b, c)) @ Matrix.Rotation(r, 4, 'Z')), o)[1]
    dk = .45
    for k in range(int((L + 2.4) / .5)): P.append(plank(.47, W + 2.6, .14, (-(L + 2.4) / 2 + .25 + k * .5, 0, dk - .07), seed=k, pal=BOIS))
    for k in range(12): a = k / 12; P.append(stone(.6, .6, .7, ((a - .5) * (L + 2), -W / 2 - 1.1, .05), k, k, (GR[1], GR[0], GR[2]), 0))
    def corps(L, W, h, z0, seed):
        w = cube(L, W, h, .06, 1, 'mur', sub=4, jitter=.03, seed=seed); v = verts(w); v[:, 2] += h / 2 + z0; set_verts(w, v); paint(w, ramp([(0, '#c9ac8c'), (.3, '#f2dfc2'), (1, '#fff4de')], (v[:, 2] - z0) / h + .2 * fbm(v, 3, seed))); P.append(w); nx = int(L / 1.5)
        for k in range(nx + 1):
            for s in (-1, 1): P.append(plank(.17, .17, h, ((k / nx - .5) * L, s * (W / 2 + .02), z0 + h / 2), seed=k, pal=BOIS))
        for s in (-1, 1): P.append(plank(L + .2, .20, .20, (0, s * (W / 2 + .03), z0 + h - .1), seed=3, pal=BOIS)); P.append(plank(L + .2, .16, .14, (0, s * (W / 2 + .03), z0 + .12), seed=4, pal=BOIS)); P.append(plank(.20, W + .2, .20, (s * (L / 2 + .03), 0, z0 + h - .1), seed=5, pal=BOIS)); P.append(plank(.17, .17, h, (s * (L / 2 + .03), 0, z0 + h / 2), seed=6, pal=BOIS))
        return nx
    corps(L, W, h1, dk, 1); corps(L * .68, W * .68, h2, dk + h1 + .75, 2)
    for a, w in ((-3.0, 1.35), (3.0, 1.35), (1.5, 1.35), (-1.5, 1.35)): wp, wg = shoji(w, 1.6); P += [at(o, a, -W / 2 - .05, dk + 1.25) for o in wp]; G += [at(o, a, -W / 2 - .05, dk + 1.25) for o in wg]
    for s in (-1, 1): wp, wg = shoji(1.5, 1.2); P += [at(o, s * (L / 2 + .05), -1.3, dk + 1.45, s * pi / 2) for o in wp]; G += [at(o, s * (L / 2 + .05), -1.3, dk + 1.45, s * pi / 2) for o in wg]
    for a in (-2.0, 0, 2.0): wp, wg = shoji(1.3, 1.15, 3, 3); P += [at(o, a, -W * .34 - .05, dk + h1 + 2.0) for o in wp]; G += [at(o, a, -W * .34 - .05, dk + h1 + 2.0) for o in wg]
    for s in (-1, 1): wp, wg = shoji(1.2, 1.1, 3, 3); P += [at(o, s * (L * .34 + .05), 0, dk + h1 + 2.0, s * pi / 2) for o in wp]; G += [at(o, s * (L * .34 + .05), 0, dk + h1 + 2.0, s * pi / 2) for o in wg]
    dg = plank(1.3, .08, 2.0, (0, -W / 2 - .06, dk + 1.0), seed=8, pal=('#4a2f28', '#80543c', '#b88a5c')); P.append(dg)
    P.append(at(jupe_toit(L * .70, W * .70, 2.3, 0, 1.15), 0, 0, dk + h1 - .15)); P.append(place(roof(L * .68 + 1.7, W * .34 + 1.15, 1.75, 7, 13, .45, INDI, 5), (0, 0, dk + h1 + .75 + h2 - .15))); zf = dk + h1 + .75 + h2
    g = mesh('pignon', [(s * (L * .34 - .02), q * W * .34, zf - .1 + (1.5 if q == 0 else 0)) for s in (-1, 1) for q in (-1, 1, 0)], [(1, 0, 2), (3, 4, 5)], False); paint(g, srgb('#f6e6c8')); P.append(g); f = tube(catmull([(-L * .34 - 1.0, 0, zf + 1.85), (0, 0, zf + 1.55), (L * .34 + 1.0, 0, zf + 1.85)], 6), .17, 8); paint(f, srgb('#2f4478')); P.append(f)
    for k in range(8): a = (k / 7 - .5) * (L + 1.9); P.append(plank(.14, .14, h1 - .2, (a, -W / 2 - 1.15, dk + h1 / 2 - .1), seed=k, pal=BOIS)); p = ct @ Vector((a + .62, -W / 2 - 1.25, dk + h1 - .28)); (inst('lampion', p.x, p.y, p.z, k, 1.15), LV['lanterns'].append(R3(p.x, p.y, p.z - .5)) if k % 2 else None) if k < 7 else None
    for k in range(3): P.append(stone(2.6 - .3 * k, .55, .26, (0, -W / 2 - 2.1 + .42 * k, .02 + .15 * k), 0, k + 40, (GR[1], GR[0], GR[2]), 0))
    for a, b, c_, s in ((6.55, .2, .62, 1.24), (6.7, 1.45, .45, .9), (6.45, .25, 1.55, .62)):       # caisses : on monte par là sur l'auvent
        o = cube(s, s, s, .05, 1, 'caisse', sub=1, jitter=.02, seed=int(a * 9)); paint(o, ramp([(0, BOIS[0]), (.5, BOIS[1]), (1, BOIS[2])], .5 + .4 * fbm(verts(o) * np.array([5, 5, .8]), 2, 3))); P.append(place(o, (a, b, c_), (0, 0, .1 * a)))
    V = []; F = []       # rideau d'entrée
    for i in range(6):
        for j in range(13): u = j / 12; V.append(((u - .5) * 1.7, -W / 2 - .30 - .05 * sin(u * 15), dk + 2.15 - .95 * i / 5 * (1 if j % 4 else .97)))
    for i in range(5):
        for j in range(12):
            if i > 0 and j % 4 == 3 and False: continue
            a = i * 13 + j; F.append((a, a + 1, a + 14, a + 13))
    c = mesh('rideau', V, F); vv = np.array(V); paint(c, np.where((np.hypot(vv[:, 0], vv[:, 2] - dk - 1.68) < .28)[:, None], srgb('#fff6e2'), srgb('#c23a34')), aux=np.repeat(np.linspace(0, 1, 6), 13)); CL.append(c)
    for S, m in ((P, 'paint'), (G, 'glow'), (CL, 'cloth')):
        for o in S: o.data.transform(ct); o.data.update(); put(o, I.n, m)
    B_ = lambda sx, sy, sz, a, b, c: (lambda q: (q.data.transform(ct @ Matrix.Translation((a, b, c))), COL.append(shelve(q))))(cube(sx, sy, sz)); B_(L + 2.4, W + 2.6, .5, 0, 0, dk - .25); B_(L, W, h1 + .8, 0, 0, dk + (h1 + .8) / 2); B_(L * .68, W * .68, h2, 0, 0, dk + h1 + .75 + h2 / 2); B_(2.3, .9, .4, 0, -W / 2 - 1.75, .0); B_(1.24, 1.24, 1.24, 6.55, .2, .62); B_(.9, .9, .9, 6.7, 1.45, .45); B_(.62, .62, .62, 6.45, .25, 1.55)
    j = jupe_toit(L * .70, W * .70, 2.3, 0, 1.15); j.data.transform(ct @ Matrix.Translation((0, 0, dk + h1 - .15))); col(j, 160); bpy.data.objects.remove(j)
    u, e = W * .34 + 1.1, L * .34 + .85; pr = mesh('cr', [(-e, -u, zf - .1), (e, -u, zf - .1), (e, u, zf - .1), (-e, u, zf - .1), (-e, 0, zf + 1.5), (e, 0, zf + 1.5)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]); pr.data.transform(ct); COL.append(shelve(pr)); return ct, zf
def hexa(I, x, y, z, r, h, seed):
    o = cyl(r, r * .985, h, 6, bevel=.05, rings=4); v = verts(o); paint(o, ramp(GLACE, np.clip(.36 + .60 * v[:, 2] / max(h, 3) + .30 * fbm(np.column_stack([v[:, :2] * 1.6, v[:, 2:] * .5]) + seed, 3, seed), 0, 1))); place(o, (x, y, z), (0, 0, pi / 6)); put(o, I, 'paint'); COL.append(shelve(place(cyl(r * 1.02, r * 1.02, h, 6), (x, y, z), (0, 0, pi / 6))))
def allee(I, pts, d, s=1.0, t0=0., t1=1.):
    """portiques rouges espacés le long d'un chemin"""
    c = catmull(np.array([(x, y, 0) for x, y in pts], float), 24)[:, :2]; L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))]); n = int(L[-1] * (t1 - t0) / d)
    for k in range(n + 1): q = L[-1] * t0 + k * d; x, y = np.interp(q, L, c[:, 0]), np.interp(q, L, c[:, 1]); u, w = np.interp(q + .4, L, c[:, 0]) - np.interp(q - .4, L, c[:, 0]), np.interp(q + .4, L, c[:, 1]) - np.interp(q - .4, L, c[:, 1]); portique(I, x + I.c[0], y + I.c[1], math.atan2(w, u) + pi / 2, s)
def portique(I, x, y, rz, s=1.0):
    zs = [I.H(x + e * 1.42 * s * cos(rz), y + e * 1.42 * s * sin(rz)) for e in (-1, 1)]; z = min(zs); inst('torii', x, y, z, rz, s, True); [colcyl(x + e * 1.42 * s * cos(rz), y + e * 1.42 * s * sin(rz), z - .3, .24 * s, 3.4 * s, 8) for e in (-1, 1)]

# ───────────── les îles
def isle4(n, c, R, hf, seed, dep, path, pw=1.2, rockf=None): I = island(n, c, R, hf, seed, dep, SN, path, pw, lambda x, y: .32 * ss(.12, .34, fbm(p2(x, y, .22, seed), 2, seed + 5)) * ss(.72, .84, 1 - 0 * x), rockf=rockf); I.depth = dep; return I
gA = (8.5, 12.5); ON = (-5.2, -5.6)
def hA(x, y): d = np.hypot(x - gA[0], y - gA[1]); q = np.hypot(x - ON[0], y - ON[1]); h = .55 * fbm(p2(x, y, .10), 3, 5) + 6.2 * ss(10.8, 2.6, d) + 1.8 * gauss(x, y, -15, 9, 8) + .5 * ss(14, 23, np.hypot(x, y)); return h * ss(3.2, 5.6, q) - .85 * ss(3.9, 2.6, q)
pathA = [(0, -16), (0, -9), (.6, -3), (3.6, .8), (9, 3.4), (14.0, 7.0), (14.0, 12.5), (10.6, 15.4), (8.5, 12.8)]
A = isle4('A', (0, 0, 0), 23, hA, 3, 20, pathA)
bA, bB, bC = 0, 8., 20.; cB = (10., 58.); cC = (-4., 122.); LK = (-5.5, -2.5); HX = (5.6, 7.6)
def hB(x, y): q = np.hypot(x - LK[0], y - LK[1]); return (.5 * fbm(p2(x, y, .11), 3, 8) + 2.4 * gauss(x, y, -12, 9, 7) + 1.6 * gauss(x, y, 14, -6, 6) + .5) * ss(5.8, 9.5, q) - .9 * ss(7.2, 4.8, q)
pathB = [(1.4, -18), (2.6, -11), (3.6, -4), (3.4, 1.0), (2.4, 4.0)]
B = isle4('B', (*cB, bB), 20, hB, 6, 18, pathB)
TU, R0, ST, A0 = 1.9, 13.6, 6.6, math.radians(-105); r1 = 3.7; TOP = ST * 1.06
def hC(x, y):
    r = np.hypot(x, y); th = np.mod(np.arctan2(y, x) - A0, 2 * pi) / (2 * pi); s = TU * (1 - r / R0); v = s - th; k = np.floor(v); h = ST * (k + th + ss(.64, 1.0, v - k)); h = np.maximum(h, 0) + .12 * fbm(p2(x, y, .5), 2, 3); w = ss(4.9, 3.7, r); return h * (1 - w) + TOP * w + .4 * fbm(p2(x, y, .12), 2, 9) * ss(13, 16, r)
sp = lambda t, off=.31: (lambda k, th: (lambda r: (r * cos(A0 + 2 * pi * th), r * sin(A0 + 2 * pi * th)))(R0 * (1 - (k + th + off) / TU)))(math.floor(t), t - math.floor(t))
pathC = [(-3.6, -17.5)] + [sp(t) for t in np.linspace(.0, 1.06, 30)] + [(1.6, 1.8)]
C_ = isle4('C', (*cC, bC), 19.5, hC, 9, 17, pathC, 1.25)
RK = ('#8b8fa6', '#4d5270', '#c8d0e0')
for I, n, s in ((A, 26, 2), (B, 22, 5), (C_, 22, 8)): crag(I, n, s, pal=RK, moss=MO)

# ── A : le relais
AU = (-9.6, 4.6); ct, zf = auberge(A, *AU, math.radians(38)); LV['smoke'] = R3(*(ct @ Vector((2.4, .6, zf + 1.6)))); wl = -.18
w = disc(*ON, 3.9, wl); v = verts(w); dep = np.array([wl - A.H(x, y) for x, y, _ in v]); paint(w, (1, 1, 1)); set_uv(w, 'UVMap', np.stack([np.clip(dep / .9 + .03, 0, 1), np.zeros(len(v))], -1)); put(w, 'A', 'water'); LV['vapeur'] = [R3(ON[0] + 1.3 * cos(a), ON[1] + 1.3 * sin(a), wl + .2) for a in (0, 2.1, 4.2)]; LV['water'] = LV.get('water') or []
r = np.random.RandomState(5); boulders(A, [(ON[0] + 4.0 * cos(a), ON[1] + 4.0 * sin(a), A.H(ON[0] + 4.0 * cos(a), ON[1] + 4.0 * sin(a)) + .02, r.uniform(.55, .95), r.uniform(.5, .8), r.uniform(.45, .8), a) for a in np.linspace(.5, 5.9, 17)], 7, MO, RK)
for a, R_ in ((3.6, 5.6), (4.4, 5.8), (2.9, 5.7)): x, y = ON[0] + R_ * cos(a), ON[1] + R_ * sin(a); inst('prunier1' if a < 4 else 'prunier2', x, y, A.H(x, y) - .1, a * 3, 1.0, True); colcyl(x, y, A.H(x, y), .28, 3)
allee(A, pathA, 2.55, .92, .52, .93); shrine('A', 0, 8.5, 12.5, A.H(8.5, 12.5) - .04, math.radians(-30), .92)
for x, y, s, k in ((-16, -6, 1, 1), (-13, -12, 1, 2), (-17.5, 1.5, 1.05, 1), (-6.5, 14.5, 1.05, 2), (-2.0, 17.5, .95, 1), (-13.5, 14, 1.1, 1), (13.5, -8.5, 1.05, 2), (9.0, -13.5, 1, 1), (17.5, -1.5, 1, 1), (5.5, -9.5, .9, 3), (17.8, -6.0, .9, 3), (-18.5, 7.5, .9, 3), (1.5, 11.5, 1, 3), (18.5, 9.5, .95, 2), (-7, -15.5, 1, 3), (3.4, 18.6, 1.0, 3)): inst(f'sapin{k}', x, y, A.H(x, y) - .1, x * 2, s, True); colcyl(x, y, A.H(x, y) - .4, .42, 4)
inst('prunier1', 4.8, -5.6, A.H(4.8, -5.6) - .1, 2, 1.1, True); colcyl(4.8, -5.6, A.H(4.8, -5.6), .28, 3); inst('prunier2', -2.6, 6.6, A.H(-2.6, 6.6) - .1, 5, 1.1, True); colcyl(-2.6, 6.6, A.H(-2.6, 6.6), .28, 3)
def corde(I, a, b, n, sag=.7):
    a, b = np.array(a, float), np.array(b, float); f = lambda t: a + (b - a) * t - np.array([0, 0, sag * 4 * t * (1 - t)]); o = tube(np.array([f(t) for t in np.linspace(0, 1, 15)]), .018, 4); paint(o, srgb('#3a3450')); put(o, I, 'paint')
    for k in range(n): p = f((k + .6) / (n + .2)); inst('lampion', *p, k * 1.3, .85 + .25 * (k % 2)); LV['lanterns'].append(R3(p[0], p[1], p[2] - .4)) if k % 2 else None
def mat_(I, x, y, h=3.6): z = I.H(x, y); put(plank(.16, .16, h + .4, (x, y, z + h / 2 - .2), seed=int(x * 7), pal=BOIS), I.n, 'paint'); colcyl(x, y, z, .15, h, 6); return (x, y, z + h)
m1, m2, m3, m4 = mat_(A, -2.2, -13.2), mat_(A, 2.4, -11.0), mat_(A, -1.8, -7.2), mat_(A, 3.0, -1.8); corde('A', m1, m2, 4); corde('A', m2, m3, 5); corde('A', m3, m4, 6)

# ── B : le lac de cristal et l'escalier de glace
wb = bB - .22; w = disc(cB[0] + LK[0], cB[1] + LK[1], 7.4, wb); v = verts(w); dep = np.array([wb - B.H(x, y) for x, y, _ in v]); paint(w, (1, 1, 1)); set_uv(w, 'UVMap', np.stack([np.clip(dep / 1.0 + .03, 0, 1), np.zeros(len(v))], -1)); put(w, 'B', 'water')
hx, hy = cB[0] + HX[0], cB[1] + HX[1]; cel = []; a_ = 1.72
for i in range(-5, 6):
    for j in range(-5, 6): x, y = a_ * (i + j / 2), a_ * j * math.sqrt(3) / 2; cel.append((math.hypot(x, y), math.atan2(y, x), x, y))
s0 = math.radians(-125); ring2 = sorted([c for c in cel if 2.4 < c[0] < 3.6], key=lambda c: (c[1] - s0) % (2 * pi)); HT = 8.2; hz_ = lambda ang: .55 + .60 * (((ang - s0) % (2 * pi)) / (2 * pi) * 12)
for q, (d, ang, x, y) in enumerate(cel):
    X, Y = hx + x, hy + y; g0 = B.H(X, Y); r = np.random.RandomState(q)
    if d < 2.0: h = HT
    elif d < 3.6: h = hz_(ang)
    elif d < 7.2 and ((ang - s0) % (2 * pi)) > 1.1 and r.rand() < 1.25 - d / 9: h = max(.25, hz_(ang) * (.80 - .10 * (d - 3.6)) - r.uniform(1.2, 2.6))
    else: continue
    b = bB + .5; hexa('B', X, Y, min(g0, b) - .8, .985, h + .8 + b - min(g0, b), q)
    if 2.4 < d < 3.6: LV['motes'].append(R3(X, Y, b + h + .95)) if ring2.index((d, ang, x, y)) % 2 else None
shrine('B', 1, hx, hy, bB + .5 + HT - .02, math.radians(-40), .92)
for x, y, s, k in ((-12.5, -3, 1.0, 3), (-10.0, -10.0, .9, 1), (-13.0, 2.5, 1.0, 1), (-2.0, -11.0, .8, 1), (10.5, -8, .9, 3), (13.5, -2, .8, 1), (-1.5, 9.5, 1.0, 1), (-8.5, 8.0, 1.0, 3), (1.0, 14.0, .9, 1), (8.2, -14.5, .8, 1)): X, Y = cB[0] + x, cB[1] + y; z = B.H(X, Y); inst(f'champi_c{k}', X, Y, z - .1, x, s, True); colcyl(X, Y, z - .3, (.95 if k == 3 else .55) * s, (4.8 if k == 3 else 2.4) * s, 8); LV['lanterns'].append(R3(X, Y, z + 1.2)) if k == 3 else None
for k in range(26): r = np.random.RandomState(k + 60); a = r.uniform(0, 6.28); q = 7.6 + r.uniform(0, 1.6); X, Y = cB[0] + LK[0] + q * cos(a), cB[1] + LK[1] + q * sin(a); inst('champi_c2', X, Y, B.H(X, Y) - .06, a, r.uniform(.45, .95)) if polydist(np.array([X - cB[0]]), np.array([Y - cB[1]]), pathB)[0] > 1.6 else None
arc = catmull([(-15.5, -8, -1.5), (-13.5, -3.5, 7), (-6, 3, 11.5), (0, 9, 8.5), (1.8, 12.5, -1.5)], 8); ar = tube(arc, np.interp(np.linspace(0, 1, len(arc)), [0, .3, .5, .8, 1], [1.8, 1.25, 1.35, 1.35, 1.7]), 12); v = verts(ar); ac = ar.copy(); ac.data = ar.data.copy(); link(ac); f1, f2, cid = worley(v / 1.5, 4); set_verts(ar, v + normals(ar) * ((cid - .5) * .32)[:, None]); v = verts(ar); paint(ar, ramp(GLACE, np.clip(.62 + .35 * fbm(v * .5, 3, 4) + .02 * v[:, 2], 0, 1))); place(ar, (cB[0], cB[1], bB)); put(ar, 'B', 'paint'); place(ac, (cB[0], cB[1], bB)); col(ac); bpy.data.objects.remove(ac)
for x, y, s, k in ((14.5, 3.5, 1, 1), (12.5, 11.5, 1.1, 2), (5.5, 15.8, .9, 3), (-5, 14.5, 1.05, 2), (-10.5, 13, 1, 1), (-15.5, 6, 1, 1), (15.5, -9.5, 1, 2), (6.5, -9.0, .9, 3), (-6.8, -14.5, .95, 1)): X, Y = cB[0] + x, cB[1] + y; inst(f'sapin{k}', X, Y, B.H(X, Y) - .1, x, s, True); colcyl(X, Y, B.H(X, Y) - .4, .42, 4)

# ── C : la spirale des portiques
for t in np.arange(.02, 1.0, .056): x, y = sp(t); x1, y1 = sp(t + .01); portique(C_, cC[0] + x, cC[1] + y, math.atan2(y1 - y, x1 - x) + pi / 2, .90)
shrine('C', 2, cC[0], cC[1], C_.H(*cC) - .04, math.radians(20), 1.12); LV['coeur'] = R3(cC[0], cC[1], bC + TOP + 2)
for k in range(7): a = A0 + 2 * pi * (.20 + k * .11); x, y = cC[0] + 3.3 * cos(a), cC[1] + 3.3 * sin(a); inst('champi_c1' if k % 2 else 'champi_c2', x, y, C_.H(x, y) - .1, k, .62, True); colcyl(x, y, C_.H(x, y) - .2, .4, 1.4, 6)
for a, q, k, s in ((-60, 16.2, 1, 1), (-25, 16.6, 2, 1), (10, 16.4, 1, 1.05), (45, 16.6, 2, .95), (80, 16.2, 3, 1), (118, 16.5, 2, 1), (150, 16.4, 1, 1), (185, 16.4, 2, 1.0), (215, 16.6, 1, 1)): x, y = cC[0] + q * cos(math.radians(a)), cC[1] + q * sin(math.radians(a)); inst(f'sapin{k}', x, y, C_.H(x, y) - .1, a, s, True); colcyl(x, y, C_.H(x, y) - .4, .42, 4)
for a, q in ((-80, 15.6), (-128, 15.4)): x, y = cC[0] + q * cos(math.radians(a)), cC[1] + q * sin(math.radians(a)); inst('prunier1', x, y, C_.H(x, y) - .1, a, 1.1, True); colcyl(x, y, C_.H(x, y), .28, 3)

# ───────────── traversées
LV['movers'] = [dict(a=R3(8.8, 23.6, 2.7), b=R3(11.6, 36.4, 9.3), t=7, k='ballon', r=1.7, dy=.12, until=0), dict(a=R3(-2.6, 25.4, 1.0), b=R3(3.0, 38.0, 9.3), t=9, k='ballon', r=1.7, dy=.12, until=0), dict(a=R3(-6.2, 70.6, 9.5), b=R3(-11.0, 100.4, 21.0), t=11, k='ballon', r=1.7, dy=.12, until=1)]
P1 = plat('p1', 13.6, 76.4, 15.6, 2.0, 51, SN, 2); P2 = plat('p2', 8.6, 84.2, 15.0, 2.3, 52, SN, 2); P3 = plat('p3', 1.2, 92.4, 20.6, 2.3, 53, SN, 2)
def tamb(n, x, y, z, s, v): INST.setdefault(f'tambour@{n}' if n else 'tambour', []).append(R3(x, y, z - .04, x, s, 0, 0)); LV['bounces'].append(dict(p=R3(x, y, z + 1.24 * s), r=1.12 * s, v=v)); colcyl(x, y, z - .1, .98 * s, 1.02 * s + .1, 12)
tamb('p2', 8.6, 84.2, 15.0, 1.15, 19.8); tamb('p3', 1.2, 92.4, 20.6, 1.15, 17.5); x, y = -4.5, -12.8; tamb('', x, y, A.H(x, y), 1.1, 15)
LV['updrafts'] = [dict(p=R3(-14.5, 108.5, 19), r=2.0, top=31, until=1)]

# ───────────── au loin : grands pics enneigés, îlots, lanternes volantes
def pic(x, y, z, R, H, seed):
    n, m = 16, 48; V = [(0, 0, H)]; F = []; r = np.random.RandomState(seed); ph = r.uniform(0, 6, 4)
    for i in range(1, n + 1):
        t = i / n
        for j in range(m): a = j / m * 2 * pi; rg = .34 * abs(sin(a * 2.5 + ph[0] + 1.1 * t)) + .22 * abs(sin(a * 4.5 + ph[1] - .9 * t)) + .10 * abs(sin(a * 9.5 + ph[2])); q = R * t * (1 + .25 * sin(a * 2 + ph[3])); V.append((q * cos(a), q * sin(a), H * ((1 - t) ** 1.45 * (1 + .25 * t) - rg * t ** .7 * (1.12 - t) + .10 * float(fbm(np.array([[cos(a) * t * 4, sin(a) * t * 4, seed]]), 3, seed)[0]))))
    F += [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)]
    for i in range(n - 1):
        for j in range(m): a, b = 1 + i * m + j, 1 + i * m + (j + 1) % m; F.append((a, a + m, b + m, b))
    o = mesh('pic', V, F); v = verts(o); nn = normals(o); k = ss(.25, .50, .55 * v[:, 2] / H + .9 * (nn[:, 2] - .45) + .22 * fbm(v / R * 6, 3, seed)); paint(o, mix(ramp([(0, '#3c4a7a'), (1, '#8a93b8')], .5 + .5 * fbm(v / R * 7, 3, seed + 1)), srgb('#eef4ff'), k)); place(o, (x, y, z)); put(o, 'loin', 'paint')
for k, (a, d, R, H) in enumerate([(92, 215, 92, 128), (70, 190, 60, 88), (112, 200, 66, 96), (48, 170, 52, 70), (134, 180, 58, 82), (20, 165, 50, 62), (160, 165, 54, 70), (-12, 190, 60, 74), (194, 180, 56, 68), (-50, 180, 56, 60), (232, 185, 60, 64), (-88, 200, 66, 72)]): pic(62 * 0 + d * cos(math.radians(a)), 60 + d * sin(math.radians(a)), -58, R, H, 300 + k)
for k, (x, y, z, r_) in enumerate([(-32, 30, 4, 5.5), (40, 26, 7, 5.0), (-34, 74, 12, 6.0), (44, 82, 15, 5.5), (-40, 118, 22, 5), (32, 126, 24, 5.5), (-20, 154, 26, 5), (22, 158, 30, 4.5), (-30, -14, 0, 4.5), (34, -12, 2, 5)]):
    I = plat(f'i{k}', x, y, z, r_, 80 + k, SN); LV['platforms'].pop(); COL.pop()
    for j in range(3): a = j * 2.1 + k; q = r_ * .5; X, Y = x + q * cos(a), y + q * sin(a); inst(('sapin1', 'sapin3', 'sapin2')[(j + k) % 3], X, Y, I.H(X, Y) - .1, a, .7)
    if k % 3 == 0: inst('torii', x, y, I.H(x, y), k, .9)
    else: inst('champi_c3' if k % 3 == 1 else 'prunier1', x, y, I.H(x, y) - .1, k, .8)
for k, (x, y, z) in enumerate([(-18, 40, 14), (28, 48, 20), (-22, 60, 24), (30, 96, 28), (-30, 92, 30), (24, 12, 13), (-24, 8, 16), (14, 138, 40), (-26, 134, 38)]): inst('ballon', x, y, z, k, .8 + .25 * (k % 3))

# ───────────── semis
rk_ = near(pathA, 1.8); avA = [rk_, cir(*ON, 5.4), cir(*AU, 7.0), cir(8.5, 12.5, 3.4)]; avB = [near(pathB, 1.7), cir(*LK, 8.6), cir(*HX, 7.4)]; avC = [lambda x, y: math.hypot(x, y) < R0 + .6]
for I, av, sd in ((A, avA, 1), (B, avB, 2), (C_, avC, 3)):
    scatter(I, (20, 14, 12)[sd - 1], av, sd + 20, ['lapin'], sc=(.75, 1.15), mind=1.4, occ=False); scatter(I, 18, av, sd + 30, [f'rock{k}' for k in range(5)], sc=(.4, 1.1), mind=2.0); scatter(I, 9, av, sd + 40, ['sapin3'], sc=(.35, .6), mind=2.4, colr=.25)
for x, y, I in ((-1.6, -10.4, A), (2.0, -5.4, A), (6.4, .2, A), (-4.6, .6, A), (cB[0] + .2, cB[1] - 13.5, B), (cB[0] + 5.8, cB[1] - 6.5, B), (cB[0] + .8, cB[1] + 2.4, B), (cC[0] - 5.4, cC[1] - 15.8, C_), (cC[0] - 1.4, cC[1] - 15.8, C_)): z = I.H(x, y); inst('lantern', x, y, z - .04, x, 1.0, True); LV['lanterns'].append(R3(x, y, z + 1.1)); colcyl(x, y, z, .3, 1.5, 8)
for t in np.arange(.06, 1.0, .155): x, y = sp(t, .56); x, y = cC[0] + x, cC[1] + y; z = C_.H(x, y); inst('lantern', x, y, z - .05, t, .72); LV['lanterns'].append(R3(x, y, z + .8))

# ───────────── gameplay
g = lambda I, x, y, h=0: R3(x, y, I.H(x, y) + h); LV['spawn'] = g(A, 0, -14.5, .1)
LV['buds'] = [g(A, 15.6, -11.5), R3(*(ct @ Vector((-4.3, 0, 3.62)))), g(A, -11.8, 12.2), g(B, cB[0] - 13.2, cB[1] + 6.0), g(B, cB[0] + 15.2, cB[1] + 6.6), R3(cB[0] - 6, cB[1] + 3, bB + 12.95), g(C_, cC[0] + 14.6, cC[1] - 9.0), g(C_, cC[0] - 12.0, cC[1] + 11.0)]
LV['motes'] += [g(A, *p, .9) for p in ((0, -11.6), (0, -8), (.6, -4), (3.6, .8), (6.4, 2.4), (9.2, 3.6), (12, 5.2), (14.2, 8), (14, 12), (11.6, 15))] + line((9.2, 25.5, 4.8), (11.2, 34.5, 9.9), 3, .4) + [g(B, cB[0] + a, cB[1] + b, .9) for a, b in ((1.8, -15), (3.0, -9), (3.6, -4), (3.2, 1))] + line((14.6, 70.5, 17.8), (13.8, 74.6, 17.3), 2, .3) + line((11.8, 79.4, 17.6), (9.6, 82.6, 17.6), 2, .3) + [R3(8.6, 84.2, z) for z in (19.6, 21.4, 23)] + [R3(1.2, 92.4, z) for z in (24.0, 25.8, 27.2)] + line((-.6, 97, 27.0), (-3, 102.5, 24.6), 3, 0) + [g(C_, cC[0] + sp(t)[0], cC[1] + sp(t)[1], .9) for t in np.arange(.05, 1.06, .08)]
finish('_4', keep_leaf=())
