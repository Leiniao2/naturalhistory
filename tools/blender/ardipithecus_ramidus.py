"""
Procedural Ardipithecus ramidus (Early Pliocene, about 4.4 million years ago,
Middle Awash, Ethiopia) for map colonies, after the "Ardi" skeleton.

A chimp-sized early hominin (about 120 cm, 50 kg) that walked upright on the
ground but still climbed well: long arms with long curved fingers (fingertips
near the knees), a deep, pot-bellied ape trunk on short legs, a small head with
a projecting muzzle and a small brow, and flat feet with a splayed, grasping big
toe. Shown walking, covered in dark brown hair with a bare grey-brown face,
hands and feet and a thinly haired chest.

Custom body (elliptical lofted trunk, muscled limbs, real hands and feet); the
head, eye and paint scheme follow nh_neo_hominin.py, which is shared with the
other hominins and is not changed here.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ardipithecus_ramidus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArdipithecusRamidus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_hominin as q  # noqa: E402

SPEC = q.Spec(
    name="ArdipithecusRamidus",
    stature=1.20, leg=0.44, arm=0.53, shoulder=0.112, hip=0.095, chest=0.085,
    head=0.088, muzzle=0.6, brow=0.8, stoop=17, toe_splay=1.0, fur=1.0,
    hair=(0.19, 0.135, 0.095), skin=(0.42, 0.34, 0.29), shag=0.0, stride=0.12,
    voxel=0.012, max_tris=3800,
)
HEAD = {}
CHEST_SKIN = 0.45   # the chest is thinly haired: skin shows through (Uchytel, Matternes)
PALM = (0.24, 0.19, 0.16)


def loft(rings, sides=24):
    """Closed tube through elliptical rings: [(center, half_width_x, half_depth_y), ...]; the rings
    stay horizontal-ish (they follow the path direction), so the cross-section is a true ellipse."""
    bm = bmesh.new()
    pts = [Vector(c) for c, _, _ in rings]
    loops = []
    for i, (c, rx, ry) in enumerate(rings):
        fwd = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = Vector((1, 0, 0))
        depth = fwd.cross(side).normalized()   # points to -Y (front) for an upward path
        loop = []
        for k in range(sides):
            a = k / sides * math.tau
            loop.append(bm.verts.new(pts[i] + side * math.cos(a) * rx + depth * math.sin(a) * ry))
        loops.append(loop)
    for a, b in zip(loops, loops[1:]):
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build(s):
    S = s.stature
    b = nh.MeshBuilder()
    HAIR, SKIN, CHEST = (1, 0, 0), (0, 1, 0), (0, 0, 1)   # tags, painted after fusing
    zh = S * s.leg
    lean = math.radians(s.stoop)
    up = Vector((0, -math.sin(lean), math.cos(lean)))
    fw = Vector((0, -math.cos(lean), -math.sin(lean)))      # trunk's forward (belly side)
    torso_len = S * 0.30
    pelvis = Vector((0, S * 0.01, zh + S * 0.035))
    shoulder = pelvis + up * torso_len

    def at(t, f=0.0):
        return pelvis + up * (torso_len * t) + fw * (S * f)

    # trunk: an ape's deep, pot-bellied barrel, widest across the lower ribs, egg-shaped in section
    rows = [(-0.14, 0.0, 0.060, 0.055), (-0.04, 0.0, 0.086, 0.070), (0.12, 0.014, 0.084, 0.080),
            (0.32, 0.022, 0.086, 0.088), (0.52, 0.016, 0.096, 0.090), (0.70, 0.008, 0.102, 0.085),
            (0.86, 0.0, 0.098, 0.074), (0.97, -0.006, 0.080, 0.060), (1.04, -0.008, 0.050, 0.045)]
    b.add(loft([(at(t, f), S * rx, S * ry) for t, f, rx, ry in rows]), HAIR)
    # thinly haired chest and belly front
    b.add(nh.ellipsoid(tuple(at(0.62, 0.05)), (S * 0.085, S * 0.045, S * 0.13)), CHEST)
    # buttocks
    for sx in (-1, 1):
        b.add(nh.ellipsoid(tuple(at(-0.04, -0.045) + Vector((sx * S * 0.045, 0, 0))), (S * 0.05, S * 0.045, S * 0.06)), HAIR)
    # shoulders: high and broad, the trapezius rising straight into the short neck
    for sx in (-1, 1):
        b.add(nh.ellipsoid(tuple(shoulder + Vector((sx * S * 0.085, 0, -S * 0.025))), (S * 0.06, S * 0.055, S * 0.05)), HAIR)
    b.add(nh.ellipsoid(tuple(shoulder + Vector((0, S * 0.02, -S * 0.015))), (S * 0.085, S * 0.045, S * 0.035)), HAIR)
    # neck + head (as in nh_neo_hominin, carried forward on the short neck)
    neck_top = shoulder + up * S * 0.045 + Vector((0, -S * 0.05, 0))
    b.add(nh.tube([tuple(shoulder - up * S * 0.02), tuple(neck_top)], [S * 0.065, S * 0.058], sides=12), HAIR)
    b.add(nh.ellipsoid(tuple(neck_top.lerp(shoulder, 0.5) + Vector((0, S * 0.03, 0))), (S * 0.05, S * 0.04, S * 0.05)), HAIR)  # nape
    hr = S * s.head
    hc = neck_top + Vector((0, -hr * 0.3, hr * 0.55))
    HEAD["c"], HEAD["r"] = hc.copy(), hr
    b.add(nh.ellipsoid(tuple(hc + Vector((0, hr * 0.08, 0))), (hr * 0.76, hr * 0.88, hr * 0.72)), HAIR)
    # face: a flat, near-vertical upper face, then a muzzle that juts forward low down (chimp-like,
    # a little shorter); the muzzle is broad and flat-fronted, not a ball
    b.add(nh.ellipsoid(tuple(hc + Vector((0, -hr * 0.55, -hr * 0.1))), (hr * 0.66, hr * 0.40, hr * 0.55)), SKIN)
    face_c = hc + Vector((0, -hr * (0.62 + 0.38 * s.muzzle), -hr * 0.6))
    b.add(nh.ellipsoid(tuple(face_c), (hr * 0.48, hr * (0.26 + 0.2 * s.muzzle), hr * 0.32)), SKIN)
    b.add(nh.ellipsoid(tuple(face_c + Vector((0, -hr * 0.10, -hr * 0.04))), (hr * 0.40, hr * 0.14, hr * 0.20)), SKIN)
    # lower jaw and chin: the muzzle's underside
    b.add(nh.ellipsoid(tuple(face_c + Vector((0, hr * 0.15, -hr * 0.2))), (hr * 0.44, hr * 0.40, hr * 0.24)), SKIN)
    # brow: a low continuous bar over both eyes
    b.add(nh.tube([tuple(hc + Vector((sx * hr * 0.30 + sx * sx * hr * 0.12 * 0, -hr * (0.97 - 0.08 * abs(sx)), hr * 0.12)))
                   for sx in (-1.25, -0.6, 0, 0.6, 1.25)],
                  [hr * 0.16 * s.brow + 0.005] * 5, sides=10), SKIN)
    for sx in (-1, 1):  # ears: round, low on the side of the head
        b.add(nh.ellipsoid(tuple(hc + Vector((sx * hr * 0.84, hr * 0.05, -hr * 0.12))), (hr * 0.09, hr * 0.2, hr * 0.24)), SKIN)
    # arms (right arm forward), long: fingertips at the knees
    L = S * s.arm
    for sx, sw in ((-1, -1), (1, 1)):
        sh = shoulder + Vector((sx * S * s.shoulder, 0, -S * 0.035))
        elbow = sh + Vector((sx * S * 0.02, -sw * L * 0.06, -L * 0.36))
        wrist = elbow + Vector((sx * S * 0.012, -sw * L * 0.10 - L * 0.03, -L * 0.33))
        b.add(nh.tube([tuple(sh), tuple(sh.lerp(elbow, 0.45)), tuple(elbow)],
                      [S * 0.046, S * 0.043, S * 0.032], sides=14), HAIR)
        b.add(nh.tube([tuple(elbow), tuple(elbow.lerp(wrist, 0.3)), tuple(wrist)],
                      [S * 0.032, S * 0.036, S * 0.022], sides=14), HAIR)
        # hand: a long palm (palm turned to the thigh) and long fingers loosely curled toward it
        d = (wrist - elbow).normalized()
        palm_c = wrist + d * S * 0.035
        b.add(nh.ellipsoid(tuple(palm_c), (S * 0.016, S * 0.027, S * 0.042)), SKIN)
        f0 = wrist + d * S * 0.06
        for oy in (-0.009, 0.009):
            o = Vector((0, S * oy, 0))
            b.add(nh.tube([tuple(f0 + o), tuple(f0 + o + d * S * 0.03), tuple(f0 + o + d * S * 0.05 + Vector((-sx * S * 0.012, 0, 0))),
                           tuple(f0 + o + d * S * 0.055 + Vector((-sx * S * 0.026, 0, 0)))],
                          [S * 0.012, S * 0.012, S * 0.011, S * 0.009], sides=10), SKIN)
        th = wrist + d * S * 0.02 + Vector((-sx * S * 0.006, -S * 0.02, 0))
        b.add(nh.tube([tuple(th), tuple(th + d * S * 0.03 + Vector((-sx * S * 0.008, -S * 0.008, 0)))],
                      [S * 0.01, S * 0.008], sides=8), SKIN)
    # legs (left leg forward): short, with knees a little bent
    for sx, sw in ((-1, 1), (1, -1)):
        hp = pelvis + Vector((sx * S * 0.062, 0, -S * 0.025))
        st = s.stride * S * sw
        ankle = Vector((sx * S * 0.07, -st, S * 0.045))
        knee = hp.lerp(ankle, 0.52) + Vector((sx * S * 0.004, -S * 0.042, 0))
        b.add(nh.tube([tuple(hp + Vector((0, 0, S * 0.03))), tuple(hp.lerp(knee, 0.4)), tuple(knee)],
                      [S * 0.07, S * 0.062, S * 0.042], sides=14), HAIR)
        b.add(nh.tube([tuple(knee), tuple(knee.lerp(ankle, 0.3) + Vector((0, S * 0.008, 0))), tuple(ankle)],
                      [S * 0.042, S * 0.046, S * 0.026], sides=14), HAIR)
        b.add(nh.ellipsoid(tuple(knee + Vector((0, -S * 0.004, 0))), (S * 0.042, S * 0.044, S * 0.055)), HAIR)
        # foot: flat, no arch; four toes together, the big toe splayed inward like a thumb
        heel = ankle + Vector((0, S * 0.022, -S * 0.022))
        ball = ankle + Vector((sx * S * 0.006, -S * 0.075, -S * 0.033))
        b.add(nh.tube([tuple(heel), tuple(ankle + Vector((0, -S * 0.02, -S * 0.016))), tuple(ball)],
                      [S * 0.024, S * 0.03, S * 0.028], sides=12, scale_xy=(1.0, 0.6)), SKIN)
        for ox in (-0.010, 0.010):
            t0 = ball + Vector((sx * S * (ox + 0.006), 0, 0))
            b.add(nh.tube([tuple(t0), tuple(t0 + Vector((sx * S * ox * 0.4, -S * 0.04, -S * 0.004)))],
                          [S * 0.014, S * 0.010], sides=10, scale_xy=(1.0, 0.75)), SKIN)
        if s.toe_splay > 0:
            hb = ankle + Vector((-sx * S * 0.022, -S * 0.045, -S * 0.03))
            ht = hb + Vector((-sx * S * 0.04 * s.toe_splay, -S * 0.038, -S * 0.002))
            b.add(nh.tube([tuple(hb), tuple(hb.lerp(ht, 0.5)), tuple(ht)], [S * 0.017, S * 0.016, S * 0.012],
                          sides=10), SKIN)

    fused = b.fuse(voxel=s.voxel * q.DETAIL, smooth=q.SMOOTH, smooth_factor=0.6, max_tris=int(s.max_tris * q.TRIS))
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            t = l[col]
            p = l.vert.co
            hair_w = t[0] * s.fur + t[2] * (1.0 - CHEST_SKIN)
            qv = p - hc
            if qv.length < hr * 1.3 and qv.z > -hr * 0.2 and qv.y > -hr * 0.72:
                hair_w = max(hair_w, 1.0)   # head hair over the crown, back and sides of the head
            c = nh.lerp(s.skin, s.hair, min(1.0, hair_w))
            if t[1] > 0.5 and p.z < zh * 0.8 and qv.length > hr * 2:   # hands and feet: darker, greyer
                c = nh.lerp(c, PALM, 0.6)
            c = nh.lerp(c, nh.lerp(c, (0, 0, 0), 0.3), 0.3 * max(0.0, noise.noise(p * 25)))
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    mb.add(fused)
    for sx in (-1, 1):
        e = hc + Vector((sx * hr * 0.25, -hr * 0.88, -hr * 0.1))
        out = Vector((sx * 0.35, -1, 0)).normalized()
        nh.eye(mb, e, out, hr * 0.14, s.skin, forward=(0, -1, 0))
    obj = mb.to_object(s.name)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{s.name}: hip at {zh:.3f}, height {top:.3f}, mapHip ~ {zh / top:.2f}")
    return obj


if __name__ == "__main__":
    nh.run(lambda: build(SPEC), SPEC.name, ground=(0.45, 0.42, 0.30), views=((35, 15), (-90, 5), (0, 5)))
    if "--headshot" in sys.argv:  # a close-up of the face, for checking against photos
        import bpy
        nh.render_preview(bpy.data.objects[SPEC.name], sys.argv[sys.argv.index("--headshot") + 1],
                          focus=(HEAD["c"] + Vector((0, -HEAD["r"] * 0.3, -HEAD["r"] * 0.2)), HEAD["r"] * 1.8),
                          views=((-90, 5), (0, 5), (-40, 10)))
