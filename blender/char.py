"""Mina, son chapeau de paille et son écharpe ; les Bourgeons. Modèle, rig et animations entièrement scriptés dans Blender."""
from lib import *
from mathutils import Quaternion
import kit
reset(); S = bpy.context.scene; S.render.fps = 30
parts = []      # (objet, fonction de poids)
SK, SK2 = '#f9bd94', '#e88a68'

def add(o, w): set_mat(o, 'char'); parts.append((o, w)); return o
const = lambda b: (lambda v: {b: np.ones(len(v))})
def seg2(p, q, b0, b1, soft=.05):
    """mélange lisse entre deux os au passage du plan perpendiculaire à (p→q) en p"""
    p, q = np.array(p, float), np.array(q, float); d = (q - p) / np.linalg.norm(q - p)
    def f(v): t = ss(-soft, soft, (v - p) @ d); return {b0: 1 - t, b1: t}
    return f

# ── tête
h = ico(1, 5, 'head'); v = verts(h); v *= np.array([.186, .172, .180]); f = -v[:, 1]
v[:, 0] *= 1 + .10 * np.exp(-((v[:, 2] + .055) / .06) ** 2) - .16 * ss(-.08, -.19, v[:, 2]); v[:, 2] -= .012 * ss(.05, .16, f) * np.exp(-((v[:, 2] + .12) / .06) ** 2)
v[:, 1] -= .018 * np.exp(-((v[:, 0]) ** 2 + (v[:, 2] + .040) ** 2) / .00045)                       # nez
v[:, 1] += .007 * (np.exp(-((np.abs(v[:, 0]) - .078) ** 2 / .0016 + (v[:, 2] - .002) ** 2 / .0022)))    # orbites
bl = np.exp(-((np.abs(v[:, 0]) - .108) ** 2 / .0011 + (v[:, 2] + .058) ** 2 / .0006)) * (v[:, 1] < 0); c = mix(np.tile(srgb(SK), (len(v), 1)), srgb('#ff7f6e'), bl * .62); c = mix(c, srgb(SK2), np.exp(-((v[:, 0]) ** 2 + (v[:, 2] + .046) ** 2) / .0004) * .4 * (v[:, 1] < 0)); HC = np.array([0, -.004, .845]); set_verts(h, v + HC); paint(h, c, ao=.62 + .38 * ss(-.19, -.06, v[:, 2])); add(h, const('head'))
bvh = BVHTree.FromObject(h, bpy.context.evaluated_depsgraph_get())
def face(x, z, out=0.0): hit = bvh.ray_cast(Vector((x, -1, HC[2] + z)), Vector((0, 1, 0))); return np.array(hit[0]) + np.array(hit[1]) * out, np.array(hit[1])
def patch(x, z, rx, rz, th, colr, out=.0, tilt=0, name='p', grad=None):
    p, n = face(x, z, out); e = ico(1, 3, name); M = Matrix.Translation(Vector(p)) @ Vector((0, -1, 0)).rotation_difference(Vector(n)).to_matrix().to_4x4() @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Diagonal((rx, th, rz, 1)); lv = verts(e); e.data.transform(M); paint(e, srgb(colr) if grad is None else ramp(grad, (lv[:, 2] + 1) / 2)); return add(e, const('head'))
for s in (-1, 1):
    patch(s * .074, .004, .0325, .0455, .012, '#fff8f0', -.004); patch(s * .073, .002, .0275, .040, .0125, '#2a1a1e', -.001, grad=[(0, '#a8623a'), (.35, '#5c2f2a'), (.7, '#1f1420'), (1, '#140d18')])
    patch(s * .073 + .010, .020, .0095, .012, .006, '#ffffff', .0105); patch(s * .073 - .010, -.018, .0055, .0065, .005, '#ffe6cf', .0105)
    p0, _ = face(s * .036, .038, .003); p1, _ = face(s * .072, .053, .004); p2_, _ = face(s * .110, .034, .003); t = tube(catmull([p0, p1, p2_], 5), np.array([.002, .004, .005, .0055, .006, .006, .006, .005, .004, .003, .0015]), 6); paint(t, srgb('#2a1a1e')); add(t, const('head'))
    p0, _ = face(s * .044, .078, .004); p1, _ = face(s * .078, .088, .005); p2_, _ = face(s * .106, .078, .004); t = tube(catmull([p0, p1, p2_], 4), np.array([.004, .006, .007, .0075, .007, .006, .005, .004, .002]), 6); paint(t, srgb('#6b3a2c')); add(t, const('head'))
    e = ico(1, 3, 'ear'); place(e, (s * .186, .012, .838), (0, s * .15, s * -.4), (.018, .034, .044)); paint(e, mix(srgb(SK), srgb(SK2), .35)); add(e, const('head'))
mp = [face(x, z, .002)[0] for x, z in ((-.026, -.088), (-.013, -.0965), (0, -.099), (.013, -.0965), (.026, -.088))]; t = tube(catmull(mp, 4), np.concatenate([np.linspace(.0015, .0042, 9), np.linspace(.0042, .0015, 8)]), 6); paint(t, srgb('#a8463c')); add(t, const('head'))
# ── cheveux : calotte + mèches
hb = ('#4a2620', '#7c4030', '#b5694a')
cp = ico(1, 4, 'calotte'); v = verts(cp) * np.array([.199, .190, .196]); v[:, 1] += .012; m = (v[:, 1] < -.05); v[:, 2] = np.where(m & (v[:, 2] < .085), .085 + (v[:, 2] - .085) * .1, v[:, 2]); v[m, 1] = np.maximum(v[m, 1], -.165); v[:, 2] = np.maximum(v[:, 2], -.10); set_verts(cp, v + HC); paint(cp, ramp([(0, hb[0]), (.6, hb[1]), (1, hb[2])], .4 + 2 * v[:, 2] + .2 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * 22)), ao=.8); add(cp, const('head'))
r = np.random.RandomState(3)
def lock(a, z0, z1, rad, curl=0., w=.040, out=1.0, seed=0):
    P = []; 
    for i in range(6): t = i / 5; z = z0 + (z1 - z0) * t; q = math.sqrt(max(1 - (z / .2) ** 2, .12)) if z > -.05 else .95; q = q * (1.02 + rad * math.sin(t * 2.6)) ; aa = a + curl * t * t; P.append((.198 * q * math.cos(aa) * out, .190 * q * math.sin(aa) * out + .010, z))
    P = catmull(np.array(P) + HC, 4); t = np.linspace(0, 1, len(P)); o = tube(P, w * np.sin(np.pi * (t * .80 + .16)) ** .7 * (1 - .55 * t ** 3), 8, flat=.45, up=(math.cos(a), math.sin(a), 0)); k = .35 + .45 * np.abs(np.sin(np.repeat(t, 8) * 3 + seed)) + .2 * r.rand(); paint(o, ramp([(0, hb[0]), (.5, hb[1]), (1, hb[2])], k), ao=np.repeat(.7 + .3 * t, 8)); add(o, const('head'))
for k in range(17): a = math.radians(-12 + 204 * k / 16); lock(a, .12, -.155 - .02 * r.rand() - .02 * math.sin(k * 2.2), .10, r.normal() * .14, .046, 1.02, k)
for k, a in enumerate(np.radians([-150, -134, -119, -104, -88, -72, -57, -42, -28])): lock(a, .165, .062 + .022 * math.sin(k * 1.9) - (.05 if k in (0, 8) else 0), .10, (.22 if k < 5 else -.18), .036, 1.03, k + 30)
for s in (-1, 1): lock(math.radians(-90 + s * 74), .10, -.13, .09, s * -.05, .034, 1.0, 70 + s)
# ── chapeau de paille
a = np.linspace(0, 2 * math.pi, 48, endpoint=False)
prof = [(.0001, .172), (.07, .170), (.125, .152), (.158, .115), (.172, .070), (.180, .056), (.235, .046), (.300, .036), (.345, .034), (.352, .029), (.300, .026), (.235, .034), (.176, .042), (.160, .052)]
hat = lathe(prof[::-1], 48, 'hat'); v = verts(hat); q = np.hypot(v[:, 0], v[:, 1]); th = np.arctan2(v[:, 1], v[:, 0]); v[:, 2] += (.030 * np.cos(th * 2 + .4) + .012 * np.sin(th * 3)) * ss(.17, .35, q) - .022 * ss(.2, .35, q); pl = .5 + .5 * np.sin(q * 330) * np.where(q > .17, 1, 0) + .3 * np.sin(v[:, 2] * 260) * (q < .17); pl2 = .5 + .5 * np.sin(th * 48 + q * 60); c = ramp([(0, '#c98f3e'), (.5, '#efc46a'), (1, '#ffe7a4')], .30 + .4 * pl * .6 + .25 * pl2)
v = np.stack([v[:, 0], v[:, 1] * math.cos(-.16) - v[:, 2] * math.sin(-.16), v[:, 1] * math.sin(-.16) + v[:, 2] * math.cos(-.16)], -1); set_verts(hat, v + HC + np.array([0, .018, .046])); n = normals(hat); paint(hat, c, ao=np.where(n[:, 2] < -.3, .55, 1)); add(hat, const('hat'))
rb = lathe([(.1745, .058), (.1775, .066), (.172, .098), (.166, .104)], 40, 'ruban'); v = verts(rb); v = np.stack([v[:, 0], v[:, 1] * math.cos(-.16) - v[:, 2] * math.sin(-.16), v[:, 1] * math.sin(-.16) + v[:, 2] * math.cos(-.16)], -1); set_verts(rb, v + HC + np.array([0, .018, .046])); paint(rb, srgb('#d8402f')); add(rb, const('hat'))
for k in range(5): a_ = k * 1.2566; e = ico(1, 2); place(e, tuple(HC + np.array([.150 + .020 * math.cos(a_), -.105 + .010 * math.cos(a_), .122 + .020 * math.sin(a_)])), (0, 0, .9), (.014, .008, .014)); paint(e, srgb('#fffaf0')); add(e, const('hat'))
e = ico(1, 2); place(e, tuple(HC + np.array([.156, -.112, .122])), (0, 0, 0), .010); paint(e, srgb('#ffc23a')); add(e, const('hat'))
# ── corps
SH, EL, WR = (.105, 0, .615), (.195, .006, .500), (.268, -.012, .392); HP, KN, AN = (.062, 0, .345), (.066, -.004, .195), (.068, .004, .060)
b = lathe([(.0001, .30), (.095, .315), (.125, .36), (.118, .44), (.112, .54), (.108, .60), (.075, .655), (.052, .69), (.05, .72)], 24, 'tunique'); v = verts(b); v[:, 1] *= .82; set_verts(b, v); paint(b, ramp([(0, '#d9c4a0'), (1, '#fff3d8')], ss(.3, .6, v[:, 2])), ao=.75)
def wb(v): z = v[:, 2]; a1 = ss(.36, .44, z); a2 = ss(.50, .58, z); return {'hips': 1 - a1, 'spine': a1 * (1 - a2), 'chest': a2}
add(b, wb); nk = cyl(.05, .046, .09, 12); place(nk, (0, .004, .655)); paint(nk, srgb(SK), ao=.55); add(nk, const('neck'))
for s, L in ((1, 'L'), (-1, 'R')):
    f = lambda p: np.array([p[0] * s, p[1], p[2]])
    st = tube(catmull([f((.075, 0, .630)), f(SH), f(EL), f(tuple(np.array(EL) + .62 * (np.array(WR) - np.array(EL))))], 6), np.interp(np.linspace(0, 1, 19), [0, .3, .7, 1], [.028, .036, .042, .060]), 12); paint(st, ramp([(0, '#fff3d8'), (.86, '#fff3d8'), (.88, '#d8402f'), (1, '#d8402f')], np.repeat(np.linspace(0, 1, 19), 12)), ao=np.repeat(np.interp(np.linspace(0, 1, 19), [0, .4, 1], [.55, .9, 1]), 12))
    def wa(v, s=s, L=L): u = {}; t = seg2(f(SH) - np.array([s * .02, 0, 0]), f(EL), 'chest', 'arm' + L, .035)(v); e = seg2(f(EL), f(WR), 'a', 'b', .035)(v)['b']; return {'chest': t['chest'], 'arm' + L: t['arm' + L] * (1 - e), 'fore' + L: t['arm' + L] * e}
    add(st, wa); fo = tube([f(EL), (f(EL) + f(WR)) / 2, f(WR)], [.026, .025, .022], 10); paint(fo, srgb(SK), ao=.85); add(fo, const('fore' + L))
    ha = ico(1, 3); v = verts(ha) * np.array([.033, .036, .042]); v[:, 1] *= 1 - .15 * ss(0, -.04, v[:, 2]); set_verts(ha, v); place(ha, tuple(f(WR) + np.array([s * .018, -.004, -.026])), (0, -s * .55, 0)); paint(ha, srgb(SK)); add(ha, const('hand' + L)); tb = tube([f(WR) + np.array([s * .008, -.024, -.010]), f(WR) + np.array([s * .010, -.046, -.026]), f(WR) + np.array([s * .016, -.054, -.044])], [.013, .013, .008], 8); paint(tb, srgb(SK)); add(tb, const('hand' + L))
    lg = tube(catmull([f((.050, 0, .375)), f(HP), f(KN), f((.068, 0, .115))], 6), np.interp(np.linspace(0, 1, 19), [0, .35, .8, 1], [.070, .071, .060, .066]), 12); paint(lg, ramp([(0, '#3b4a6b'), (.9, '#4c6088'), (.93, '#7f94b8'), (1, '#7f94b8')], np.repeat(np.linspace(0, 1, 19), 12)), ao=np.repeat(np.interp(np.linspace(0, 1, 19), [0, .5, 1], [.45, .8, 1]), 12))
    def wl(v, L=L): t = ss(.31, .385, v[:, 2]); k = ss(.235, .16, v[:, 2]); return {'hips': t, 'thigh' + L: (1 - t) * (1 - k), 'shin' + L: (1 - t) * k}
    add(lg, wl); bt = tube(catmull([f((.068, 0, .155)), f((.068, 0, .10)), f((.068, .004, .05))], 4), np.linspace(.052, .046, 9), 14); paint(bt, ramp([(0, '#e0a566'), (.2, '#8a4f33'), (1, '#74402b')], np.repeat(np.linspace(0, 1, 9), 14))); add(bt, const('shin' + L))
    ft = ico(1, 4); v = verts(ft) * np.array([.054, .092, .056]); v[:, 2] = np.maximum(v[:, 2], -.034); v[:, 0] *= 1 + .16 * ss(0, -.08, v[:, 1]); set_verts(ft, v + f((.070, -.028, .036))); paint(ft, ramp([(0, '#4c2a20'), (.18, '#4c2a20'), (.26, '#8a4f33'), (1, '#b87a4c')], (v[:, 2] + .034) / .09)); add(ft, const('foot' + L))
# ── poncho indigo brodé
rows, seg = 18, 56; V = []; F = []; C = []; A = []
for i in range(rows + 1):
    t = i / rows
    for j in range(seg):
        a = j / seg * 2 * math.pi; q = .062 + .222 * t ** .56 + .010 * math.sin(a * 7 + .6) * t ** 2; z = .698 - .335 * t ** 1.18 - .020 * math.cos(a * 2) * t ** 2 + .008 * math.sin(a * 7) * t ** 2; V.append((q * math.cos(a), q * .88 * math.sin(a), z)); zz = abs(((j / seg * 28) % 1) * 2 - 1); base = mix(srgb('#27466f'), srgb('#4678a6'), t * .8 + .1 * math.sin(a * 7))
        if .70 < t < .92: base = srgb('#fff0cf') if (.76 + .10 * zz < t < .82 + .10 * zz) else srgb('#e0a83e') if t < .73 or t > .905 else base
        if t > .955: base = srgb('#fff0cf')
        C.append(base); A.append(.6 + .4 * t)
for i in range(rows):
    for j in range(seg): a = i * seg + j; b_ = i * seg + (j + 1) % seg; F.append((a, a + seg, b_ + seg, b_))
po = mesh('poncho', V, F); paint(po, np.array(C), ao=np.array(A)); modify(po, 'SOLIDIFY', thickness=.012, offset=-1); n0 = len(verts(po)); uv = get_uv(po, 'Aux')
def wp(v):
    x, y, z = v.T; dn = ss(.64, .42, z); a = np.arctan2(y, x); bk = np.clip(np.sin(a), 0, 1) * dn; fr = np.clip(-np.sin(a), 0, 1) * dn; l = np.clip(np.cos(a), 0, 1) ** 1.5 * dn; r_ = np.clip(-np.cos(a), 0, 1) ** 1.5 * dn; s = bk + fr + l + r_ + 1e-6; k = dn / np.maximum(s, 1e-6); return {'capeB': bk * k, 'capeF': fr * k, 'capeL': l * k, 'capeR': r_ * k, 'chest': 1 - dn}
add(po, wp)
# ── écharpe (tour de cou ; les pans sont simulés en jeu)
for k in range(2): a = np.linspace(0, 2 * math.pi, 26); t = tube(np.stack([.088 * np.cos(a), .080 * np.sin(a) - .004, .700 + .020 * k + .012 * np.sin(a * 2 + k * 2)], -1), .031 - .004 * k, 9, cap=False); paint(t, ramp([(0, '#a82a26'), (.6, '#e2453b'), (1, '#ff7a5c')], .5 + .45 * normals(t)[:, 2])); add(t, const('chest'))
kn = ico(1, 3); place(kn, (.035, .098, .705), (0, 0, 0), (.034, .026, .032)); paint(kn, srgb('#e2453b')); add(kn, const('chest'))
# ── feuille roulée dans le dos
rl = tube(catmull([(-.17, .235, .405), (-.02, .262, .555), (.15, .238, .715)], 8), np.interp(np.linspace(0, 1, 17), [0, .12, .5, .9, 1], [.010, .034, .043, .034, .012]), 10); v = verts(rl); paint(rl, ramp([(0, '#2f7a40'), (.5, '#6fbf4e'), (1, '#c4ea7c')], .5 + .45 * np.sin(np.arctan2(v[:, 2] - .56, v[:, 1] - .25) * 3 + v[:, 0] * 30))); set_mat(rl, 'char'); rl.name = 'roll'
# ── armature
arm = bpy.data.armatures.new('rig'); rig = link(bpy.data.objects.new('Mina', arm)); active(rig); bpy.ops.object.mode_set(mode='EDIT')
def bone(n, a, b, p=None): e = arm.edit_bones.new(n); e.head = a; e.tail = b; e.parent = arm.edit_bones[p] if p else None; return e
bone('root', (0, 0, 0), (0, 0, .1)); bone('hips', (0, 0, .36), (0, 0, .44), 'root'); bone('spine', (0, 0, .42), (0, 0, .54), 'hips'); bone('chest', (0, 0, .54), (0, 0, .66), 'spine'); bone('neck', (0, 0, .66), (0, 0, .72), 'chest'); bone('head', (0, 0, .715), (0, 0, .95), 'neck'); bone('hat', (0, .01, .90), (0, .01, 1.05), 'head')
for s, L in ((1, 'L'), (-1, 'R')):
    f = lambda p: (p[0] * s, p[1], p[2]); bone('arm' + L, f((.085, 0, .625)), f(EL), 'chest'); bone('fore' + L, f(EL), f(WR), 'arm' + L); bone('hand' + L, f(WR), f((.295, -.016, .335)), 'fore' + L); bone('thigh' + L, f(HP), f(KN), 'hips'); bone('shin' + L, f(KN), f(AN), 'thigh' + L); bone('foot' + L, f(AN), f((.070, -.08, .02)), 'shin' + L)
for n, d in (('capeB', (0, .1)), ('capeF', (0, -.1)), ('capeL', (.1, 0)), ('capeR', (-.1, 0))): bone(n, (d[0] * .5, d[1] * .5, .66), (d[0] * 1.8, d[1] * 1.8, .42), 'chest')
bpy.ops.object.mode_set(mode='OBJECT')
def skin(o, wf):
    v = verts(o); W = wf(v); tot = sum(W.values())
    for b_, w in W.items():
        g = o.vertex_groups.new(name=b_)
        for i in np.nonzero(w > .003)[0]: g.add([int(i)], float(w[i] / tot[i]), 'REPLACE')
for o, w in parts: skin(o, w)
skin(rl, const('chest')); body = join([o for o, _ in parts], 'mina_body')
for o in (body, rl): o.parent = rig; m = o.modifiers.new('arm', 'ARMATURE'); m.object = rig
# ── animations
B = {b.name: b.matrix_local.to_quaternion() for b in arm.bones}; rig.animation_data_create()
for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
def rot(x=0, y=0, z=0): return Euler((math.radians(x), math.radians(y), math.radians(z)), 'XYZ').to_quaternion()
def action(name, n, fn, step=1):
    act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act
    for f_ in range(0, n + 1, step):
        P = fn(f_ / n); 
        for b_ in B:
            if b_ in ('root',): continue
            q = P.get(b_); pb = rig.pose.bones[b_]; pb.rotation_quaternion = B[b_].inverted() @ (rot(*q) if q else Quaternion()) @ B[b_]; pb.keyframe_insert('rotation_quaternion', frame=f_)
        pb = rig.pose.bones['hips']; pb.location = B['hips'].inverted() @ Vector(P.get('loc', (0, 0, 0))); pb.keyframe_insert('location', frame=f_)
sn, cs = math.sin, math.cos; TAU = 2 * math.pi
AD = 46     # bras le long du corps : rotation Y depuis la pose en A
def arms(l, r, el=20, er=20, dl=AD, dr=AD): return {'armL': (l, dl * .55, 0), 'armR': (r, -dr * .55, 0), 'foreL': (-el, 0, 8), 'foreR': (-er, 0, -8)}
def idle(t): a = t * TAU; return {'loc': (.004 * sn(a), 0, -.006 + .005 * sn(a * 2)), 'hips': (0, 1.2 * sn(a), 2 * sn(a)), 'spine': (2 + 1.2 * sn(a * 2), 0, 0), 'chest': (1.5 * sn(a * 2 - .5), 0, 0), 'head': (-2 + 2 * sn(a * 2 - 1), 3 * sn(a - .6), 10 * sn(a) * abs(sn(a))), **arms(4 * sn(a * 2 - .8), 4 * sn(a * 2 - .8), 24, 24), 'thighL': (-2, -1.2 * sn(a), 0), 'thighR': (3, -1.2 * sn(a), 0), 'shinL': (3, 0, 0), 'shinR': (1, 0, 0), 'capeB': (3 * sn(a * 2), 0, 0)}
def leg(p, A, K, off): th = -A * sn(p) + off; kn_ = 10 + K * max(0, sn(p - 2.25)) ** 1.3 + 12 * max(0, sn(p + .3)); ft = 14 * sn(p - 1.7) - 6; return th, kn_, ft
def gait(A, K, lean, bob, arm_, el, tw, off):
    def f(t):
        a = t * TAU; tl, kl, fl = leg(a, A, K, off); tr, kr, fr = leg(a + math.pi, A, K, off); s = sn(a)
        return {'loc': (.010 * s, 0, bob * (cs(a * 2 + .5)) - bob * .4), 'hips': (lean * .35, 3 * s, tw * s), 'spine': (lean * .4, 0, -tw * .7 * s), 'chest': (lean * .35 + 2 * cs(a * 2), 0, -tw * .9 * s), 'head': (-lean * .75 - 3 * cs(a * 2), 0, tw * .7 * s), 'hat': (-3 * cs(a * 2 - .6), 0, 0), 'thighL': (tl, 0, 0), 'shinL': (kl, 0, 0), 'footL': (fl, 0, 0), 'thighR': (tr, 0, 0), 'shinR': (kr, 0, 0), 'footR': (fr, 0, 0), **arms(arm_ * s + 8, -arm_ * s + 8, el + 14 * s, el - 14 * s, 38, 38), 'capeB': (lean * .8 + 8 + 6 * cs(a * 2 - .9), 0, 4 * s), 'capeF': (-3 + 5 * cs(a * 2), 0, 0), 'capeL': (0, -6 - 5 * cs(a * 2 - .5), 0), 'capeR': (0, 6 + 5 * cs(a * 2 - .5), 0)}
    return f
def jump(t):
    k = ss(0, .35, t); e = float(k); return {'hips': (6 * e, 0, 0), 'spine': (-6 * e, 0, 0), 'chest': (-8 * e, 0, 0), 'head': (-10 * e, 0, 0), **arms(-60 * e, 30 * e, 40, 50, 46 - 70 * e, 46 - 60 * e), 'thighL': (-72 * e, 0, 0), 'shinL': (82 * e, 0, 0), 'footL': (18 * e, 0, 0), 'thighR': (16 * e, 0, 0), 'shinR': (22 * e, 0, 0), 'footR': (34 * e, 0, 0), 'capeB': (-10 * e, 0, 0), 'capeL': (0, 6 * e, 0), 'capeR': (0, -6 * e, 0)}
def fall(t): a = t * TAU; return {'hips': (8, 0, 3 * sn(a)), 'spine': (4, 0, 0), 'chest': (-4, 0, 0), 'head': (14, 0, 0), 'hat': (-10 + 3 * sn(a * 2), 0, 0), 'armL': (10 * sn(a), -34 + 9 * sn(a * 2), 0), 'armR': (-10 * sn(a), 34 - 9 * sn(a * 2), 0), 'foreL': (-26, 0, 0), 'foreR': (-26, 0, 0), 'thighL': (-34 + 8 * sn(a), -6, 0), 'shinL': (46, 0, 0), 'footL': (24, 0, 0), 'thighR': (-8 - 8 * sn(a), 6, 0), 'shinR': (34, 0, 0), 'footR': (28, 0, 0), 'capeB': (38 + 7 * sn(a * 2), 0, 0), 'capeF': (-26 - 6 * sn(a * 2 + 1), 0, 0), 'capeL': (0, -34 - 6 * sn(a * 2), 0), 'capeR': (0, 34 + 6 * sn(a * 2), 0)}
def glide(t): a = t * TAU; return {'hips': (16 + 3 * sn(a), 2 * sn(a), 0), 'spine': (4, 0, 0), 'chest': (-10, 0, 0), 'head': (-12, 0, 5 * sn(a)), 'armL': (-14, -104, 0), 'armR': (-14, 104, 0), 'foreL': (-10, -16, 0), 'foreR': (-10, 16, 0), 'thighL': (14 + 9 * sn(a), -2, 0), 'shinL': (30 + 8 * sn(a - 1), 0, 0), 'footL': (34, 0, 0), 'thighR': (26 - 9 * sn(a), 2, 0), 'shinR': (38 - 8 * sn(a - 1), 0, 0), 'footR': (34, 0, 0), 'capeB': (26 + 6 * sn(a * 2), 0, 0), 'capeF': (-4, 0, 0), 'capeL': (0, -14 - 4 * sn(a * 2), 0), 'capeR': (0, 14 + 4 * sn(a * 2), 0)}
def land(t): e = float(math.exp(-t * 4.2) * (1 - math.exp(-t * 40))) * 1.25; return {'loc': (0, 0, -.115 * e), 'hips': (18 * e, 0, 0), 'spine': (12 * e, 0, 0), 'head': (-14 * e, 0, 0), 'hat': (-12 * sn(t * 9) * math.exp(-t * 4), 0, 0), **arms(24 * e, 24 * e, 20 + 24 * e, 20 + 24 * e, 46 - 44 * e, 46 - 44 * e), 'thighL': (-58 * e, -10 * e, 0), 'thighR': (-58 * e, 10 * e, 0), 'shinL': (92 * e, 0, 0), 'shinR': (92 * e, 0, 0), 'footL': (-34 * e, 0, 0), 'footR': (-34 * e, 0, 0), 'capeB': (20 * e, 0, 0), 'capeL': (0, -26 * e, 0), 'capeR': (0, 26 * e, 0)}
def ring(t):
    u = float(ss(0, .28, t)) ; d = float(ss(.30, .46, t)) * (1 - float(ss(.66, .95, t))); u = u * (1 - float(ss(.72, 1, t))); return {'loc': (0, 0, .02 * u - .09 * d), 'hips': (12 * d, 0, 0), 'spine': (-6 * u + 14 * d, 0, 0), 'head': (-26 * u + 14 * d, 0, 0), 'armL': (-164 * u + 58 * d, 25 * (1 - u), 0), 'armR': (-164 * u + 58 * d, -25 * (1 - u), 0), 'foreL': (-20 - 30 * d, 0, 0), 'foreR': (-20 - 30 * d, 0, 0), 'thighL': (-44 * d, 0, 0), 'thighR': (-44 * d, 0, 0), 'shinL': (66 * d, 0, 0), 'shinR': (66 * d, 0, 0), 'footL': (-22 * d + 20 * u * (1 - d), 0, 0), 'footR': (-22 * d + 20 * u * (1 - d), 0, 0), 'capeB': (-8 * u + 14 * d, 0, 0)}
def cheer(t): a = t * TAU; j = max(0, sn(a)); return {'loc': (0, 0, .15 * j - .05 * max(0, -sn(a))), 'spine': (-6 * j, 0, 0), 'head': (-12 * j, 6 * sn(a), 0), 'hat': (-10 * j, 0, 0), 'armL': (-10, -92 - 14 * sn(a), 0), 'armR': (-10, 92 + 14 * sn(a), 0), 'foreL': (-16, -10, 0), 'foreR': (-16, 10, 0), 'thighL': (-20 * j - 16 * max(0, -sn(a)), 0, 0), 'thighR': (-6 * j - 16 * max(0, -sn(a)), 0, 0), 'shinL': (50 * j + 30 * max(0, -sn(a)), 0, 0), 'shinR': (24 * j + 30 * max(0, -sn(a)), 0, 0), 'capeB': (18 * j, 0, 0), 'capeL': (0, -16 * j, 0), 'capeR': (0, 16 * j, 0)}
for n, fr_, fn in (('idle', 120, idle), ('walk', 24, gait(30, 34, 5, .012, 26, 18, 6, -4)), ('run', 16, gait(56, 84, 15, .030, 50, 66, 11, -14)), ('jump', 14, jump), ('fall', 24, fall), ('glide', 60, glide), ('land', 16, land), ('ring', 42, ring), ('cheer', 22, cheer)): action(n, fr_, fn, 2 if fr_ > 50 else 1)
rig.animation_data.action = None
for pb in rig.pose.bones: pb.rotation_quaternion = Quaternion(); pb.location = (0, 0, 0)
print('mina', tris(body), 'tris'); export('mina.glb', [rig, body, rl], anim=True)

# ── les Bourgeons
reset(); P = []
b = ico(1, 4, 'corps'); v = verts(b) * np.array([.150, .140, .138]); v[:, 2] = np.where(v[:, 2] < 0, v[:, 2] * .86, v[:, 2]); v[:, :2] *= (1 + .10 * ss(.02, -.1, v[:, 2]))[:, None]; set_verts(b, v + np.array([0, 0, .15])); bl = np.exp(-((np.abs(v[:, 0]) - .082) ** 2 / .0006 + (v[:, 2] + .022) ** 2 / .0003)) * (v[:, 1] < 0); paint(b, mix(ramp([(0, '#f0cfa8'), (1, '#fff6e6')], ss(-.12, .06, v[:, 2])), srgb('#ff8c86'), bl * .8), ao=.7 + .3 * ss(-.12, 0, v[:, 2])); P.append(b); bv = BVHTree.FromObject(b, bpy.context.evaluated_depsgraph_get())
def on(x, z, rx, rz, th, c_, out=0.): hit = bv.ray_cast(Vector((x, -1, .15 + z)), Vector((0, 1, 0))); e = ico(1, 2); e.data.transform(Matrix.Translation(hit[0] + hit[1] * out) @ Vector((0, -1, 0)).rotation_difference(hit[1]).to_matrix().to_4x4() @ Matrix.Diagonal((rx, th, rz, 1))); paint(e, srgb(c_)); P.append(e)
for s in (-1, 1): on(s * .052, .012, .0165, .024, .010, '#2a1a24'); on(s * .052 + .006, .021, .0058, .0066, .005, '#ffffff', .008); e = ico(1, 2); place(e, (s * .058, -.012, .018), (0, 0, 0), (.034, .046, .022)); paint(e, srgb('#e9b98c')); P.append(e); e = ico(1, 2); place(e, (s * .148, -.02, .12), (0, s * .5, 0), (.026, .022, .034)); paint(e, srgb('#fff0dc')); P.append(e)
hit = [np.array(bv.ray_cast(Vector((x, -1, .15 + z)), Vector((0, 1, 0)))[0]) + np.array([0, -.002, 0]) for x, z in ((-.014, -.020), (0, -.027), (.014, -.020))]; t = tube(catmull(hit, 4), .0032, 5); paint(t, srgb('#8a3f3c')); P.append(t); set_mat(join(P, 'bud_body'), 'char')
def petals(name, openk, n=6, L=.20, W=.105):
    Q = []
    for ring_ in range(2):
        for k in range(n):
            a = k / n * TAU + ring_ * .52; d = np.array([cs(a), sn(a), 0]); s = np.array([-d[1], d[0], 0]); V = []; F = []; C = []
            for i in range(8):
                t = i / 7; w = W * (sn(math.pi * min(1, t * .82 + .14)) ** .8) * (1 - .35 * ring_ * 0); 
                if openk: q = .105 + L * (1.05 - .28 * ring_) * t; z = .235 + .10 * t * (1 + ring_ * 1.4) - .11 * t ** 3
                else: q = .150 * math.cos(t * 1.42) * (1 + .12 * sn(t * 3)) + .004 * ring_; z = .180 + .215 * t + .05 * t ** 3
                for u in (-1, -.5, 0, .5, 1): V.append(d * (q - .035 * u * u * (0 if openk else 1)) + s * u * w * (1 if openk else (1 - t * .55)) + np.array([0, 0, z + (.02 * u * u if openk else 0)])); C.append(.25 + .75 * t - .12 * abs(u))
            for i in range(7):
                for j in range(4): m = i * 5 + j; F.append((m, m + 1, m + 6, m + 5))
            o = mesh('p', V, F); modify(o, 'SOLIDIFY', thickness=.008); c_ = np.resize(np.array(C), len(verts(o))); paint(o, ramp([(0, '#8a8a8a'), (1, '#ffffff')], c_)); Q.append(o)
    return set_mat(join(Q, name), 'char')
petals('bud_closed', False); petals('bud_open', True); G = []
for k in range(5): a = k * 1.2566; d = np.array([cs(a), sn(a), 0]); s = np.array([-d[1], d[0], 0]); z = lambda h_: np.array([0, 0, h_]); o = mesh('s', [d * .135 + s * .055 + z(.215), d * .135 - s * .055 + z(.215), d * .19 + z(.195)], [(0, 1, 2)]); modify(o, 'SOLIDIFY', thickness=.012); paint(o, srgb('#6fae4a')); G.append(o)
st = tube([(0, 0, .40), (.01, 0, .46), (.035, 0, .50)], [.012, .010, .006], 6); paint(st, srgb('#6fae4a')); G.append(st); lf = kit.bigleaf(.055, .035, 6, thick=.006); place(lf, (.075, 0, .515), (0, .3, 1.57)); G.append(lf); set_mat(join(G, 'bud_leaf'), 'char'); export('bud.glb')
