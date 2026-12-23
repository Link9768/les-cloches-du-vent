"""Le monde : quatre îles flottantes, chaumière, moulin, ruines, Grand Arbre. Sortie : world.glb, col.glb, level.json"""
from atelier import *

# ───────────── îles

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
P = [plat('p1', 21.8, 20.8, .7, 2.3, 21, GA), plat('p2', 27.4, 22.6, 1.9, 1.9, 22, GA), plat('p3', 28.8, 29.0, 3.1, 2.5, 23, GB),
     plat('p4', 36.6, 75.2, 7.8, 2.1, 24, GB), plat('p5', 26.6, 81.2, 12.4, 2.2, 25, GC),
     plat('p6', 17.8, 121.2, 17.8, 1.9, 26, GD, 3), plat('p7', 14.6, 126.0, 19.8, 1.8, 27, GD, 3), plat('p8', 19.8, 129.4, 21.8, 1.9, 28, GD, 3), plat('p9', 16.4, 133.8, 23.8, 1.8, 29, GD, 3)]
for i in (5, 6, 7, 8): I = P[i]; a = 2.2 * i; q = I.R * .62; x, y = I.c[0] + q * math.cos(a), I.c[1] + q * math.sin(a); LV['lanterns'].append(R3(x, y, I.c[2] + 1.1)); INST.setdefault('lantern@' + I.n, []).append(R3(x, y, I.H(x, y) - .05, a, .8, 0, 0))
# îlots de décor lointains
for k, (x, y, z, r) in enumerate([(-46, 34, 9, 6), (-38, 66, 18, 4), (88, 20, 1, 7), (92, 84, 20, 5.5), (-30, 128, 30, 6.5), (74, 120, 30, 5), (-60, -8, -4, 5), (60, -14, -7, 5), (78, 150, 40, 4)]):
    I = island(f'd{k}', (x, y, z), r, lambda a, b: .5 * fbm(p2(a, b, .25), 2, k), 40 + k, r * 1.9, (GA, GB, GC, GD)[k % 4], step=.8, main=False); COL.pop()
    for j in range(2 + k % 3): a = j * 2.3 + k; q = r * .45; inst(('tree1', 'tree2', 'tree3', 'tree4')[(j + k) % 4], x + q * math.cos(a), y + q * math.sin(a), I.H(x + q * math.cos(a), y + q * math.sin(a)) - .1, a, .75 + .2 * (j % 2))

# ───────────── petites briques d'architecture

cottage(A, -11.5, -4.5, math.radians(72))
# clôture, étendage, puits
fence(A, [(5, -20), (5.4, -15), (3.8, -10), (4.8, -5)]); fence(A, [(-3, -20), (-1.6, -15), (-3.2, -11)]); fence(B, [(-10, -18), (-9.4, -13), (-8.6, -9)] and [(50 - 18, 52 - 8), (50 - 15.5, 52 - 2), (50 - 14.5, 52 + 4)])
laundry(A, -13.5, -14.5, -7.5, -16.2)

# butte de la cloche 1
for x, y, h, r, s in ((1.6, 10.2, 1.25, 1.9, 1), (5.2, 12.4, 2.6, 1.9, 2), (3.2, 16.6, 4.1, 3.1, 3)):
    z = A.H(x, y); o = rock(500 + s, (r * 1.32, r * 1.26, h * 2.3), 26, 1500, .03, None, sub=5, soft=1); v = verts(o); v[:, 2] = np.minimum(v[:, 2], h + .05 * fbm(v * 1.2, 2, s)); set_verts(o, v); rock_paint(o, '#a09a92', '#62606e', '#dccfb8', ('#4a7a3a', '#86a84a'), s, .52); place(o, (x, y, z)); put(o, 'A', 'paint'); col(o, 260); LV.setdefault('tops', []).append(R3(x, y, z + h))
shrine('A', 0, 3.2, 17.0, A.H(3.2, 16.6) + 4.05, 0)
# passerelle rompue + ronces
za = A.H(15.2, 14.6); bridge('A', (15.2, 14.6, za + .1), (18.8, 18.0, za + .35), 9)
LV['brambles'].append(dict(p=R3(14.8, 14.2, za), r=1.7, until=0)); inst('bramble', 14.8, 14.2, za - .4, .78, .9)

# ───────────── île B : étang, moulin
wl = 6 - .62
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
fall('B', ex, ey, wl + .02, a0, 4.0, 34)
lp = [(-8.6, -8.2, 1.05), (-6.3, -5.6, 1.1), (-3.2, -7.4, 1.25), (-.2, -5.0, 1.15), (2.2, -7.6, 1.2), (4.8, -5.4, 1.1), (-2.6, -10.6, 1.0), (1.6, -11.2, .9)]
for k, (x, y, s) in enumerate(lp): inst('lotus' if k in (3, 6) else 'lily', 50 + x, 52 + y, wl + .02, k * 1.3, s); colcyl(50 + x, 52 + y, wl - .5, s * .95, .56, 14)
for k in range(16): a = RS.uniform(0, 6.28); q = RS.uniform(2, 7.4); inst('lily' if k % 4 else 'lotus', 48.5 + q * math.cos(a), 44.5 + q * math.sin(a), wl + .01, a, RS.uniform(.28, .5))
mx, my = 57., 61.; zd = windmill(B, mx, my); ab = math.radians(118); shrine('B', 1, mx + 4.05 * math.cos(ab), my + 4.05 * math.sin(ab), zd, ab + math.pi / 2, .82)

# ───────────── île C : ruines
cx, cy = 10, 100
for k in range(3): o = stone(13 - k * 1.7, 9.4 - k * 1.5, 1.2, (cx, cy + 7.2 + k * .35, C.H(cx, cy + 4) + .15 + k * .82), 0, 700 + k, CP, .5); put(o, 'C', 'paint'); col(o)
zt = C.H(cx, cy + 4) + .15 + 2 * .82 + .6
cols4 = [(-4.6, 4.6), (4.6, 4.6), (-4.6, 10.2), (4.6, 10.2)]
for k, (x, y) in enumerate(cols4): column(cx + x, cy + y, zt - .1, 4.4, .55, 30 + k, True)
o = stone(11.6, 8.0, .75, (cx, cy + 7.4, zt + 5.05), 0, 750, CP, .8); v = verts(o); m = (v[:, 0] - cx > 2.6) & (v[:, 1] - cy < 6.0); v[m, 1] = np.maximum(v[m, 1], cy + 5.6); set_verts(o, v); put(o, 'C', 'paint'); col(o); zr = zt + 5.45
arch(cx + 9.3, cy - 9.8, C.H(cx + 9.3, cy - 9.8) - .3, math.radians(38), 2.5, 13, 800); arch(cx - 9.2, cy - 1.0, C.H(cx - 9.2, cy - 1) - .3, math.radians(80), 2.2, 12, 840, (3, 4, 5)); 
column(cx - 5.4, cy - 7.4, C.H(cx - 5.4, cy - 7.4) - .2, 2.3, .5, 51, False); column(cx + 1.5, cy - 9.8, C.H(cx + 1.5, cy - 9.8) - .2, 1.3, .5, 52, False)
column(cx + 9.4, cy + 1.4, C.H(cx + 9.4, cy + 1.4) - .2, 5.0, .72, 53, True); column(cx + 8.0, cy + 5.6, C.H(cx + 8, cy + 5.6) - .2, 6.7, .7, 54, True)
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
for I, pts in ((A, [(1.2, -9), (.6, -5), (2, 0), (2.6, 4)]), (B, [(37, 43.5), (38.6, 48.5), (41, 54)]), (C, [(19, 89), (14.6, 93.6)]), (Dn, [(22.4, 139), (24, 145), (28, 151)])): LV['motes'] += [g(I, x, y, .9) for x, y in pts]
LV['motes'] += [R3(1.6, 10.2, A.H(1.6, 10.2) + 2.2), R3(5.2, 12.4, A.H(5.2, 12.4) + 3.6)] + line((18.6, 17.6, 2.0), (21.8, 20.8, 1.9), 3, .8) + line((23.6, 21.4, 2.4), (26, 22.2, 3), 3, 1) + line((27.8, 24.6, 3.4), (28.6, 27, 4.2), 3, 1) + [R3(32.6, 33, z) for z in (4, 6.5, 9, 11.5)]
LV['motes'] += [R3(50 + x, 52 + y, wl + 1.0) for x, y, _ in lp[:6]] + [R3(29.6, 76.6, z) for z in (11, 13.5, 16)] + [R3(24.2, 86, z) for z in (14, 17, 20)] + [R3(cx + 7.6, cy - 2.4, zt + z) for z in (3, 5)] + [R3(I.c[0], I.c[1], I.c[2] + 1.1) for I in P[3:]] + [R3(18.6, 137.2, z) for z in (26, 28.5)]

# ───────────── export
finish(extra=[bpy.data.objects['sails'], bpy.data.objects['sails_cloth']])
