"""
Procedural Mesopithecus pentelicus (Late Miocene of Europe and western Asia, ~8-5 Ma)
for map colonies: an early colobine monkey, a langur-like relative of today's
leaf monkeys (dossier: tools/dossiers/animals/mesopithecus_pentelicus.md).

A slender, semi-terrestrial monkey (males ~13 kg, head-body ~45-50 cm) caught
mid-stride on all fours, built from its own primate parts (no shared quadruped
builder fitted: their heads are dog-like and their eyes look sideways):
  * an egg-section trunk, deep at the chest, slim at the waist, hips a little
    higher than the shoulders (Stromer 1910 / Gaudry 1862 skeletal reconstruction);
  * long, slim arms and legs of nearly equal length, elbows pointing back and knees
    forward; digitigrade hands (palm lifted, weight on the fingers) and long feet with
    the heel raised, as in langurs and macaques walking on the ground;
  * a round cranium over a short, flat colobine face with forward-facing eyes under
    a brow ridge, small ears half in the fur, a pale cheek fringe;
  * a long tail (~1.2 x head-body) arched up from the rump and then hanging back.
Coat colour is unknown: grey-brown, darker on the back, pale below, with dark bare
face and dark hands and feet, after langurs (inferred).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/mesopithecus_pentelicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MesopithecusPentelicus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

NAME = "MesopithecusPentelicus"

COAT = (0.47, 0.44, 0.39)       # grey-brown (inferred, after Semnopithecus)
BACK = (0.34, 0.32, 0.29)
PALE = (0.80, 0.77, 0.70)       # belly, inner limbs, cheek fringe
FACE = (0.13, 0.12, 0.12)       # bare dark face skin
HAND = (0.23, 0.21, 0.20)       # dark hands and feet
TAIL_TIP = (0.40, 0.37, 0.33)
NAIL = (0.10, 0.09, 0.09)

# key points (model units ~ metres for a 50 cm head-body animal)
SHOULDER_Y, HIP_Y = -0.13, 0.14
HEAD_C = Vector((0, -0.245, 0.375))   # cranium centre
MAX_TRIS = 9000
HEAD_TRIS = 4000


def egg_trunk():
    """Trunk as rings of an egg-shaped section: (y, axis z, half-width, half-depth above, below)."""
    rows = [
        (-0.205, 0.322, 0.032, 0.032, 0.032),
        (-0.185, 0.318, 0.056, 0.056, 0.068),
        (-0.150, 0.315, 0.068, 0.064, 0.088),   # chest, deepest below
        (-0.100, 0.316, 0.069, 0.062, 0.090),
        (-0.040, 0.322, 0.061, 0.056, 0.074),
        (0.020, 0.330, 0.056, 0.053, 0.064),    # waist
        (0.080, 0.338, 0.059, 0.055, 0.062),
        (0.135, 0.342, 0.065, 0.057, 0.063),    # hips
        (0.180, 0.340, 0.058, 0.050, 0.057),
        (0.210, 0.334, 0.037, 0.035, 0.037),
        (0.222, 0.330, 0.012, 0.012, 0.012),
    ]
    bm = bmesh.new()
    sides = 24
    rings = []
    for y, z, w, up, dn in rows:
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            s, c = math.sin(a), math.cos(a)
            h = up if s > 0 else dn
            # egg: a little fuller on the flanks below the midline
            wx = w * (1.0 + 0.06 * max(0.0, -s) * (1 - abs(s)))
            ring.append(bm.verts.new((c * wx, y, z + s * h)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def hand(b, wrist, fwd, digits, length, r, nails):
    """A flat hand or foot: a palm and four digits fanned a little, tips flat on the ground."""
    fwd = Vector(fwd).normalized()
    side = Vector((1, 0, 0))
    base = wrist + fwd * length * 0.35
    b.add(nh.tube([tuple(wrist), tuple(base)], [r, r * 0.95], sides=10, scale_xy=(1.25, 0.8)), HAND)
    for i in range(digits):
        off = (i - (digits - 1) / 2) * r * 0.55
        spread = (i - (digits - 1) / 2) * 0.08
        d = (fwd + side * spread).normalized()
        k0 = base + side * off
        k1 = k0 + d * length * 0.65
        k1.z = max(k1.z, r * 0.3)
        b.add(nh.tube([tuple(k0), tuple(k1)], [r * 0.34, r * 0.27], sides=6), HAND)
        nails.append((k1, d))


def leg_front(b, x, stride, nails):
    sh = Vector((x * 0.92, SHOULDER_Y, 0.330))
    elbow = Vector((x * 1.08, SHOULDER_Y + 0.035 + stride * 0.2, 0.195))
    wrist = Vector((x, SHOULDER_Y - 0.02 + stride, 0.040))
    b.add(nh.ellipsoid(tuple(sh + Vector((0, 0.005, -0.015))), (0.030, 0.036, 0.046)), COAT)   # shoulder / deltoid
    b.add(nh.tube([tuple(sh), tuple(elbow)], [0.034, 0.026], sides=12), COAT)
    b.add(nh.ellipsoid(tuple(elbow + (wrist - elbow) * 0.28), (0.026, 0.027, 0.058)), COAT)     # forearm muscle
    b.add(nh.tube([tuple(elbow), tuple(wrist)], [0.025, 0.017], sides=12), COAT)
    # digitigrade hand: palm lifted, fingers flat forward
    knuckle = Vector((x, wrist.y - 0.030, 0.010))
    b.add(nh.tube([tuple(wrist), tuple(knuckle)], [0.012, 0.012], sides=10, scale_xy=(1.3, 0.8)), HAND)
    hand(b, knuckle, (0, -1, -0.05), 4, 0.034, 0.011, nails)


def leg_hind(b, x, stride, nails):
    hip = Vector((x * 0.85, HIP_Y, 0.345))
    knee = Vector((x * 1.12, HIP_Y - 0.075 + stride * 0.3, 0.200))
    heel = Vector((x, HIP_Y + 0.040 + stride, 0.052))
    b.add(nh.ellipsoid(tuple(hip + Vector((0, 0.01, -0.02))), (0.038, 0.048, 0.055)), COAT)     # haunch
    b.add(nh.ellipsoid(tuple(hip + (knee - hip) * 0.45), (0.040, 0.043, 0.080)), COAT)          # thigh
    b.add(nh.tube([tuple(hip), tuple(knee)], [0.039, 0.026], sides=12), COAT)
    b.add(nh.ellipsoid(tuple(knee + (heel - knee) * 0.3 + Vector((0, 0.006, 0))), (0.024, 0.027, 0.058)), COAT)  # calf
    b.add(nh.tube([tuple(knee), tuple(heel)], [0.025, 0.016], sides=12), COAT)
    # long foot, heel raised: sole slopes down to the ball, toes flat
    ball = Vector((x, heel.y - 0.075, 0.010))
    b.add(nh.tube([tuple(heel), tuple(ball)], [0.014, 0.012], sides=10, scale_xy=(1.2, 0.85)), HAND)
    hand(b, ball, (0, -1, -0.05), 4, 0.040, 0.0115, nails)
    # opposable big toe, along the inside of the foot
    t0 = heel + (ball - heel) * 0.65 + Vector((-math.copysign(0.010, x), 0, 0))
    t1 = t0 + Vector((-math.copysign(0.012, x), -0.026, -0.004))
    t1.z = max(t1.z, 0.004)
    b.add(nh.tube([tuple(t0), tuple(t1)], [0.006, 0.005], sides=6), HAND)


def h(x, y, z):
    """Head-local point (origin HEAD_C, -y forward) to model space."""
    return (HEAD_C.x + x, HEAD_C.y + y, HEAD_C.z + z)


# Langur face landmarks, head-local, measured on grey langur photos (front: Udaipur head and
# S. dussumieri female; side: "Hanuman Langur side view") scaled to a 0.10 head width:
# eyes 0.27 head-width apart, eye diameter 0.09 head width; nose 0.016 below the eyes and
# 0.027 ahead of them; mouth 0.034 and chin 0.046 below the eyes; ear centre 0.057 behind.
EYE = Vector((0.0145, -0.041, -0.002))
EYE_R = 0.0068


def head(b):
    b.add(nh.tube([(0, -0.170, 0.330), (0, -0.200, 0.348), (0, -0.228, 0.360)], [0.040, 0.037, 0.035], sides=14,
                  scale_xy=(1.0, 0.95)), COAT)                                                        # short neck
    # rounded braincase, a little longer than wide, highest above the ears
    b.add(nh.ellipsoid(h(0, 0.006, 0.006), (0.043, 0.050, 0.039), subdivisions=4), COAT)
    # low crown crest of fur swept back (langur cap)
    b.add(nh.ellipsoid(h(0, 0.010, 0.036), (0.026, 0.040, 0.016), subdivisions=3), COAT)
    # flat face plate: forehead to upper lip, a forward-facing shield
    b.add(nh.ellipsoid(h(0, -0.026, -0.010), (0.029, 0.020, 0.036), subdivisions=4), FACE)
    # brow ridge: a bar over both orbits, overhanging the eyes, highest at the middle
    b.add(nh.tube([h(-0.027, -0.036, 0.006), h(-0.013, -0.045, 0.011), h(0, -0.0455, 0.010),
                   h(0.013, -0.045, 0.011), h(0.027, -0.036, 0.006)],
                  [0.004, 0.0062, 0.0058, 0.0062, 0.004], sides=10, scale_xy=(1.0, 0.75)), FACE)
    # short, rounded muzzle: the snout from below the eyes to the nose and upper lip
    b.add(nh.ellipsoid(h(0, -0.041, -0.026), (0.0150, 0.0145, 0.0140), subdivisions=3), FACE)
    b.add(nh.ellipsoid(h(0, -0.0545, -0.022), (0.0075, 0.005, 0.0050), subdivisions=3), FACE)        # nose pad
    b.add(nh.ellipsoid(h(0, -0.0525, -0.030), (0.0145, 0.008, 0.0058), subdivisions=3), FACE)        # upper lip
    b.add(nh.ellipsoid(h(0, -0.048, -0.038), (0.0130, 0.0085, 0.0062), subdivisions=3), FACE)        # lower lip
    b.add(nh.ellipsoid(h(0, -0.039, -0.045), (0.013, 0.012, 0.0085), subdivisions=3), FACE)         # receding chin
    # jaws and furred throat back into the neck (pale beard under the chin)
    b.add(nh.ellipsoid(h(0, -0.016, -0.036), (0.032, 0.034, 0.022), subdivisions=3), COAT)
    for sx in (-1, 1):
        # cheekbones under the eyes, then the pale cheek fringe sweeping back and out
        b.add(nh.ellipsoid(h(sx * 0.020, -0.035, -0.016), (0.012, 0.012, 0.013), subdivisions=3), FACE)
        b.add(nh.ellipsoid(h(sx * 0.032, -0.006, -0.021), (0.011, 0.028, 0.017), subdivisions=3), PALE)
        # small dark ears, upright on the side of the head, a little above eye level
        ear = nh.ellipsoid((0, 0, 0), (0.0050, 0.0105, 0.0155), subdivisions=3)
        nh.transform(ear, Matrix.Rotation(math.radians(sx * 32), 4, "Z"))
        nh.transform(ear, Matrix.Translation(Vector(h(sx * 0.042, 0.007, 0.009))))
        b.add(ear, FACE)


def carve(bm):
    """Sculpts the face on the fused surface: orbits sunk under the brow, nostrils, the mouth line."""
    for v in bm.verts:
        q = v.co - HEAD_C
        if q.y > -0.02 or abs(q.x) > 0.05 or abs(q.z) > 0.06:
            continue
        d = 0.0
        for sx in (-1, 1):
            r2 = ((q.x - sx * EYE.x) / 0.0108) ** 2 + ((q.z - EYE.z) / 0.0098) ** 2
            if r2 < 1.0 and q.y < -0.030:
                d = max(d, 0.0042 * (1.0 - r2) ** 1.3)
        for sx in (-1, 1):
            r2 = ((q.x - sx * 0.0042) / 0.0030) ** 2 + ((q.z + 0.0235) / 0.0024) ** 2
            if r2 < 1.0 and q.y < -0.055:
                d = max(d, 0.0022 * (1.0 - r2))
        if q.y < -0.045 and abs(q.x) < 0.016:
            zc = -0.0340 - 0.0055 * (q.x / 0.016) ** 2
            t = abs(q.z - zc) / 0.0018
            if t < 1.0:
                d = max(d, 0.0022 * (1.0 - t * t) * (1.0 - (abs(q.x) / 0.016) ** 4))
        if d > 0:
            v.co -= v.normal * d
    bm.normal_update()


def fuse_fine(b, voxel, smooth, max_tris, head_tris, keep=0.065):
    """Like MeshBuilder.fuse, but the decimation spares the head (within `keep` of HEAD_C) so the
    face keeps its detail while the body is thinned. Colours are repainted later, so none are kept."""
    import bpy
    src = b.bm
    mesh = bpy.data.meshes.new("_ff_src")
    src.to_mesh(mesh)
    obj = bpy.data.objects.new("_ff_src", mesh)
    bpy.context.scene.collection.objects.link(obj)
    rem = obj.modifiers.new("remesh", "REMESH")
    rem.mode, rem.voxel_size, rem.adaptivity = "VOXEL", voxel, 0.0
    sm = obj.modifiers.new("smooth", "SMOOTH")
    sm.factor, sm.iterations = 0.5, smooth
    dg = bpy.context.evaluated_depsgraph_get()
    m2 = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    o2 = bpy.data.objects.new("_ff_dec", m2)
    bpy.context.scene.collection.objects.link(o2)
    vg = o2.vertex_groups.new(name="head")
    for v in m2.vertices:
        d = (v.co - HEAD_C).length
        vg.add([v.index], 1.0 - nh.smoothstep(keep * 0.75, keep, d), "REPLACE")
    n = sum(len(p.vertices) - 2 for p in m2.polygons)
    nhead = sum(len(p.vertices) - 2 for p in m2.polygons
                if (m2.vertices[p.vertices[0]].co - HEAD_C).length < keep * 0.85)
    # pass 1 thins everything evenly so the head keeps about head_tris; pass 2 thins the rest
    # of the body (the head is spared by the vertex group) down to the whole budget
    r1 = min(1.0, head_tris / max(nhead, 1))
    d1 = o2.modifiers.new("dec1", "DECIMATE")
    d1.decimate_type, d1.ratio = "COLLAPSE", r1
    d2 = o2.modifiers.new("dec2", "DECIMATE")
    d2.decimate_type = "COLLAPSE"
    d2.vertex_group, d2.invert_vertex_group, d2.vertex_group_factor = "head", True, 1.0
    d2.ratio = min(1.0, max_tris / max(n * r1, 1))
    dg.update()
    ev = o2.evaluated_get(dg).data
    nh2 = sum(len(p.vertices) - 2 for p in ev.polygons
              if (ev.vertices[p.vertices[0]].co - HEAD_C).length < keep * 0.85)
    print(f"fuse_fine: remeshed {n} tris, head {nhead} -> {nh2}, total {sum(len(p.vertices) - 2 for p in ev.polygons)}")
    out = bmesh.new()
    out.from_mesh(o2.evaluated_get(dg).to_mesh())
    o2.evaluated_get(dg).to_mesh_clear()
    for o, me in ((o2, m2), (obj, mesh)):
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)
    out.loops.layers.color.new("Col")
    for f in out.faces:
        f.smooth = True
    src.free()
    b.bm = bmesh.new()
    b.col = b.bm.loops.layers.color.new("Col")
    return out


def tail(b):
    pts = [(0, 0.200, 0.345), (0, 0.240, 0.375), (0, 0.290, 0.402), (0, 0.350, 0.410), (0, 0.410, 0.392),
           (0, 0.465, 0.350), (0, 0.510, 0.290), (0, 0.545, 0.225), (0, 0.575, 0.160), (0, 0.600, 0.100),
           (0, 0.620, 0.058)]
    n = len(pts) - 1
    radii = [0.022 - 0.009 * (i / n) for i in range(n + 1)]
    b.add(nh.tube(pts, radii, sides=12), COAT)
    b.add(nh.ellipsoid(pts[-1], (0.011,) * 3, subdivisions=2), COAT)


def paint(co, n):
    """Coat repaint: darker back, pale belly and inner limbs, dark face, hands and feet, a faint grizzle."""
    c = COAT
    c = nh.lerp(c, BACK, nh.smoothstep(0.3, 0.9, n.z) * 0.7)
    c = nh.lerp(c, PALE, nh.smoothstep(-0.1, -0.7, n.z) * 0.8 * nh.smoothstep(0.08, 0.2, co.z))
    # inner faces of the limbs
    if 0.06 < co.z < 0.30 and abs(co.x) < 0.07:
        c = nh.lerp(c, PALE, 0.35 * nh.smoothstep(0.1, 0.7, -co.x * n.x / max(abs(co.x), 1e-3)))
    # tail: darker toward the tip
    if co.y > 0.24:
        c = nh.lerp(c, TAIL_TIP, nh.smoothstep(0.30, 0.62, co.y) * 0.8)
    # dark hands and feet
    c = nh.lerp(c, HAND, 1.0 - nh.smoothstep(0.045, 0.085, co.z))
    # head: paler crown and a pale fringe framing a dark bare face (brow to chin), dark ears
    q = Vector(co) - HEAD_C
    if q.length < 0.075 and q.y < 0.045 and co.z > 0.30:
        c = nh.lerp(c, PALE, 0.30 * nh.smoothstep(0.01, 0.04, q.z) * nh.smoothstep(0.04, 0.0, q.y))
        fr = nh.smoothstep(-0.005, -0.030, q.y) * (1.0 - nh.smoothstep(0.02, 0.04, q.z))
        c = nh.lerp(c, PALE, 0.55 * fr)
        hw = 0.0255 - 0.010 * nh.smoothstep(-0.012, -0.046, q.z)
        top = 0.0135 - 0.012 * (q.x / 0.026) ** 2
        r = max(abs(q.x) / hw, (q.z - top) / 0.003 + 1.0 if q.z > top - 0.003 else 0.0,
                (-0.051 - q.z) / 0.004 + 1.0 if q.z < -0.047 else 0.0)
        bare = (1.0 - nh.smoothstep(0.85, 1.05, r)) * nh.smoothstep(-0.024, -0.032, q.y)
        c = nh.lerp(c, FACE, bare)
        # dark brow hairs just above the brow ridge, fading into the pale crown
        brow = nh.smoothstep(0.030, 0.020, abs(q.x)) * nh.smoothstep(-0.028, -0.040, q.y) * \
            nh.smoothstep(0.024, 0.014, q.z) * nh.smoothstep(0.008, 0.013, q.z)
        c = nh.lerp(c, BACK, 0.75 * brow)
        er = math.hypot((q.y - 0.007) / 0.0115, (q.z - 0.009) / 0.0165)
        if abs(q.x) > 0.039 and er < 1.0:
            c = nh.lerp(c, FACE, 0.9 * (1.0 - nh.smoothstep(0.75, 1.0, er)))
    g = noise.noise(Vector(co) * 90.0)
    return nh.lerp(c, PALE if g > 0 else BACK, min(0.18, abs(g) * 0.25))


def face_details(mb, tree):
    """Eyes set in the orbits (mostly brown iris, as in langurs), upper lids, nostrils, mouth line."""
    for sx in (-1, 1):
        c = Vector(h(sx * EYE.x, EYE.y, EYE.z))
        loc, _n, _i, _d = tree.ray_cast(c + Vector((0, 0.02, 0)), Vector((0, -1, 0)))
        if loc is not None:
            c.y = loc.y + EYE_R * 0.58
        look = Vector((sx * 0.12, -1, 0.02)).normalized()
        mb.add(nh.ellipsoid(tuple(c), (EYE_R, EYE_R * 0.9, EYE_R * 0.86), subdivisions=3), (0.07, 0.05, 0.04))
        mb.add(nh.ellipsoid(tuple(c + look * EYE_R * 0.62), (EYE_R * 0.78, EYE_R * 0.42, EYE_R * 0.74),
                            subdivisions=2), (0.25, 0.12, 0.05))                                       # iris
        mb.add(nh.ellipsoid(tuple(c + look * EYE_R * 0.86), (EYE_R * 0.30, EYE_R * 0.2, EYE_R * 0.30),
                            subdivisions=2), (0.01, 0.01, 0.01))                                       # pupil
        mb.add(nh.ellipsoid(tuple(c + look * EYE_R * 0.92 + Vector((sx * 0.0012, 0, 0.0017))),
                            (EYE_R * 0.13,) * 3, subdivisions=1), (0.95, 0.95, 0.92))                # catchlight
        lid = [Vector(h(sx * (EYE.x - EYE_R * 1.05), 0, EYE.z + 0.0012)),
               Vector(h(sx * EYE.x, 0, EYE.z + EYE_R * 0.74)),
               Vector(h(sx * (EYE.x + EYE_R * 1.05), 0, EYE.z + 0.0008))]
        for p in lid:
            p.y = c.y - EYE_R * 0.60
        mb.add(nh.tube([tuple(p) for p in lid], [0.0012, 0.0022, 0.0012], sides=8), FACE)
        # nostrils: small dark slits on the front of the nose pad, angled down and out
        hit, n, _i, _d = tree.find_nearest(Vector(h(sx * 0.0042, -0.0615, -0.0235)))
        nos = nh.ellipsoid((0, 0, 0), (0.0020, 0.0010, 0.0013), subdivisions=2)
        nh.transform(nos, Matrix.Rotation(math.radians(sx * 35), 4, "Y"))
        nh.transform(nos, Matrix.Translation(hit - n * 0.0003))
        mb.add(nos, (0.02, 0.02, 0.02))
    line = []
    for t in (-1, -0.6, -0.25, 0, 0.25, 0.6, 1):
        hit, n, _i, _d = tree.find_nearest(Vector(h(t * 0.0145, -0.0605, -0.0340 - 0.0055 * t * t)))
        line.append(tuple(hit - n * 0.0004))
    mb.add(nh.tube(line, [0.0006, 0.0009, 0.0011, 0.0011, 0.0011, 0.0009, 0.0006], sides=6), (0.03, 0.025, 0.025))


def build():
    b = nh.MeshBuilder()
    nails = []
    b.add(egg_trunk(), COAT)
    b.add(nh.ellipsoid((0, -0.155, 0.300), (0.058, 0.060, 0.070), subdivisions=3), COAT)   # chest / shoulder girdle
    b.add(nh.ellipsoid((0, 0.150, 0.338), (0.058, 0.060, 0.060), subdivisions=3), COAT)    # rump
    x = 0.046
    leg_front(b, -x, -0.040, nails)
    leg_front(b, x, 0.030, nails)
    leg_hind(b, -x, 0.035, nails)
    leg_hind(b, x, -0.040, nails)
    head(b)
    tail(b)
    fused = fuse_fine(b, voxel=0.0024, smooth=6, max_tris=MAX_TRIS, head_tris=HEAD_TRIS)
    fused.normal_update()
    carve(fused)
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused, paint)
    face_details(mb, tree)
    for tip, d in nails:
        mb.add(nh.ellipsoid(tuple(tip + d * 0.002 + Vector((0, 0, 0.002))), (0.0035, 0.004, 0.0018), subdivisions=1),
               NAIL, alpha=nh.HORN_ALPHA)
    obj = mb.to_object(NAME)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{NAME}: belly ~0.227 (chest underside), height {top:.3f}, mapHip ~ {0.227 / top:.2f}")
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))
