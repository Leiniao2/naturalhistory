"""
Procedural Sahelanthropus tchadensis ("Toumai", Late Miocene of Chad, about
7 million years ago) for map colonies: one of the oldest known members of the
human lineage.

A chimpanzee-sized ape (about 105-120 cm) known mainly from the TM 266 cranium
plus a femur and two ulnae: a small, long, low braincase, a massive continuous
brow torus (thicker than any chimp's), a fairly flat mid-face with only a
moderately projecting muzzle, and small canines. The femur and ulnae suggest a
habitual but not exclusive biped that still clambered in trees with strong grips
(Daver et al. 2022), so it is shown walking upright, a little stooped, with long
arms, a deep ape trunk, short legs and grasping big toes, in dark brown hair with
a bare grey-pink face.

Custom body copied from ardipithecus_ramidus.py (elliptical lofted trunk,
muscled limbs, real hands and feet), with its own Toumai head; eyes and paint
follow nh_neo_hominin.py, which is not changed here.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/sahelanthropus_tchadensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SahelanthropusTchadensis.fbx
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
    name="SahelanthropusTchadensis",
    stature=1.20, leg=0.43, arm=0.54, shoulder=0.116, hip=0.097, chest=0.088,
    head=0.09, muzzle=0.5, brow=1.35, stoop=19, toe_splay=1.0, fur=1.0,
    hair=(0.16, 0.115, 0.085), skin=(0.46, 0.35, 0.32), shag=0.0, stride=0.11,
    voxel=0.012, max_tris=3400,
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


FACE = (0.40, 0.31, 0.29)      # bare face: grey-brown with a pink cast (SahelanthropusCL, chimp faces)
NOSE = (0.20, 0.15, 0.14)
LIP = (0.33, 0.22, 0.21)
DARK = (0.05, 0.035, 0.03)


def _hp(hc, hr, x, y, z):
    return hc + Vector((x, y, z)) * hr


def face_shells(b, hc, hr, tag):
    """The fused part of Toumai's face (units of hr; -Y forward, eye level z = -0.22), measured on the
    TM 266 casts (front/lateral) and the SahelanthropusCL restoration: a massive continuous brow torus
    jutting over the orbits with a hollow behind it, a tall broad flat mid-face, big cheekbones, a
    short (not snouty) subnasal muzzle and a receding chin."""
    P = lambda x, y, z: tuple(_hp(hc, hr, x, y, z))
    # brow torus: thickest over each orbit, slightly thinner at glabella, swept back at the ends and
    # turning down into the lateral orbital pillars, so it reads as one bony ledge, not a bar
    xs = (-0.62, -0.48, -0.27, 0.0, 0.27, 0.48, 0.62)
    rs = (0.12, 0.165, 0.18, 0.16, 0.18, 0.165, 0.12)
    b.add(nh.tube([P(x, -1.00 + 0.28 * (abs(x) / 0.62) ** 2.2, 0.05 - 0.07 * (abs(x) / 0.62) ** 2) for x in xs],
                  [r * hr for r in rs], sides=16), tag)
    # the ledge's upper back: fills up to the low receding forehead (a shallow post-toral hollow only)
    b.add(nh.tube([P(x, -0.80 + 0.24 * (abs(x) / 0.56) ** 2.2, 0.16) for x in (-0.56, -0.3, 0.0, 0.3, 0.56)],
                  [hr * 0.12] * 5, sides=12), tag)
    for sx in (-1, 1):   # lateral orbital pillars: torus ends down into the cheekbones
        b.add(nh.tube([P(sx * 0.60, -0.70, -0.04), P(sx * 0.58, -0.64, -0.24), P(sx * 0.52, -0.58, -0.42)],
                      [hr * 0.11, hr * 0.10, hr * 0.12], sides=12), tag)
    # mid-face block behind the eyes, between brow and muzzle (flat, tall, broad)
    b.add(nh.ellipsoid(P(0, -0.50, -0.42), (hr * 0.62, hr * 0.30, hr * 0.50)), tag)
    # nasal bridge: low and narrow between the orbits, widening to the nose
    b.add(nh.tube([P(0, -0.78, -0.12), P(0, -0.84, -0.34), P(0, -0.88, -0.50)], [hr * 0.08, hr * 0.10, hr * 0.13],
                  sides=12), tag)
    for sx in (-1, 1):
        # cheeks under the eyes (infraorbital plates + zygomatic bodies): broad and flat-fronted
        b.add(nh.ellipsoid(P(sx * 0.34, -0.64, -0.52), (hr * 0.22, hr * 0.17, hr * 0.17)), tag)
        b.add(nh.ellipsoid(P(sx * 0.55, -0.42, -0.42), (hr * 0.14, hr * 0.26, hr * 0.13)), tag)   # arch
        b.add(nh.ellipsoid(P(sx * 0.60, 0.04, -0.36), (hr * 0.14, hr * 0.16, hr * 0.20)), tag)    # ear base
        # jaw: from the muzzle back and up to below the ear
        b.add(nh.tube([P(sx * 0.26, -0.72, -1.00), P(sx * 0.40, -0.40, -0.92), P(sx * 0.44, -0.15, -0.72)],
                      [hr * 0.15, hr * 0.18, hr * 0.17], sides=12), tag)
    # muzzle: the moderate subnasal prognathism - a broad rounded-square upper jaw, not a ball
    for sx in (-1, 1):
        b.add(nh.ellipsoid(P(sx * 0.13, -0.80, -0.84), (hr * 0.27, hr * 0.27, hr * 0.27)), tag)
    # throat and jaw angle: fill under the jaw back to the neck (no tunnel between jaw and neck)
    b.add(nh.ellipsoid(P(0, -0.28, -0.88), (hr * 0.46, hr * 0.42, hr * 0.32)), tag)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(P(sx * 0.40, -0.12, -0.62), (hr * 0.18, hr * 0.24, hr * 0.26)), tag)
    # chin and lower jaw: smaller than the upper, receding
    b.add(nh.ellipsoid(P(0, -0.70, -1.12), (hr * 0.33, hr * 0.26, hr * 0.17)), tag)


def face_details(mb, hc, hr, skin):
    """Crisp face parts added after fusing (the smoothing would melt them): nose pad with flared
    nostrils, protruding upper and lower lips with a dark mouth line, large cupped ears, eyes."""
    P = lambda x, y, z: tuple(_hp(hc, hr, x, y, z))
    mb.add(nh.ellipsoid(P(0, -0.91, -0.57), (hr * 0.16, hr * 0.065, hr * 0.10), subdivisions=2), NOSE)
    for sx in (-1, 1):
        mb.add(nh.ellipsoid(P(sx * 0.07, -0.955, -0.62), (hr * 0.045, hr * 0.025, hr * 0.03), subdivisions=2), DARK)
    mb.add(nh.ellipsoid(P(0, -1.00, -0.94), (hr * 0.25, hr * 0.085, hr * 0.075), subdivisions=3), LIP)   # upper lip
    mb.add(nh.ellipsoid(P(0, -0.96, -1.07), (hr * 0.21, hr * 0.085, hr * 0.07), subdivisions=3), LIP)    # lower lip
    mb.add(nh.ellipsoid(P(0, -1.01, -1.005), (hr * 0.23, hr * 0.06, hr * 0.012), subdivisions=2), DARK)  # mouth line
    from mathutils import Euler
    for sx in (-1, 1):
        rot = Euler((0.0, sx * 0.15, -sx * 0.65)).to_matrix()
        c = _hp(hc, hr, sx * 0.74, 0.04, -0.24)
        # a chimp-like ear: a thin, tall, cupped shell standing out from the head, its rim
        # rolled and its bowl a little darker (the cup is a dent: the bowl sits inside the shell)
        mb.add(nh.ellipsoid(tuple(c), (hr * 0.05, hr * 0.21, hr * 0.29), rotation=rot, subdivisions=2), skin)
        n = rot @ Vector((sx, 0, 0))
        mb.add(nh.tube([tuple(c + rot @ Vector((sx * 0.03, 0.20 * math.sin(a), 0.28 * math.cos(a))) * hr)
                        for a in [k * 0.4 - 2.4 for k in range(13)]], [hr * 0.03] * 13, sides=10), skin)  # rim
        mb.add(nh.ellipsoid(tuple(c + n * hr * 0.035), (hr * 0.025, hr * 0.12, hr * 0.18), rotation=rot, subdivisions=2),
               tuple(v * 0.85 for v in skin))   # the bowl
        e = _hp(hc, hr, sx * 0.27, -0.80, -0.28)
        nh.eye(mb, e, Vector((sx * 0.3, -1, 0.05)).normalized(), hr * 0.10, skin, forward=(0, -1, 0))


def face_paint(p, hc, hr, c, skin, hair):
    """Bare face and the hair round it (crown down to the brow, sides behind the cheekbones,
    sideburns down the jaw as in the restoration); darker round the eyes."""
    X, Y, Z = ((p - hc) / hr)
    if (p - hc).length > hr * 1.6:
        return c
    w = 0.0
    if Z > 0.10 and Y > -0.92:
        w = 1.0                                   # crown, above the torus
    if Y > -0.40 and Z > -1.0:
        w = 1.0                                   # sides and back of the head
    if abs(X) > 0.42 and Z < -0.40:
        w = max(w, min(1.0, (abs(X) - 0.42) / 0.12))   # sideburns / beard down the jaw
    if Z < -1.18:
        w = max(w, 0.6)                           # chin hair
    if Z < -1.06 and Y > -0.7:
        w = 1.0                                   # under the jaw
    col = nh.lerp(FACE, hair, w)
    for sx in (-1, 1):
        d = (Vector((X, Y, Z)) - Vector((sx * 0.27, -0.80, -0.28))).length
        if d < 0.30:
            col = nh.lerp(col, nh.lerp(FACE, (0, 0, 0), 0.3), 1.0 - d / 0.30)   # deep, dark-ringed orbits
    return col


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
        b.add(nh.ellipsoid(tuple(at(-0.04, -0.030) + Vector((sx * S * 0.045, 0, 0))), (S * 0.05, S * 0.036, S * 0.058)), HAIR)  # flatter: an ape's buttocks, not a bustle
    # shoulders: high and broad, the trapezius rising straight into the short neck
    for sx in (-1, 1):
        b.add(nh.ellipsoid(tuple(shoulder + Vector((sx * S * 0.085, 0, -S * 0.025))), (S * 0.06, S * 0.055, S * 0.05)), HAIR)
    b.add(nh.ellipsoid(tuple(shoulder + Vector((0, S * 0.02, -S * 0.015))), (S * 0.085, S * 0.045, S * 0.035)), HAIR)
    # neck + head (as in nh_neo_hominin, carried forward on the short neck)
    neck_top = shoulder + up * S * 0.06 + Vector((0, -S * 0.045, 0))
    b.add(nh.tube([tuple(shoulder - up * S * 0.02), tuple(neck_top)], [S * 0.065, S * 0.058], sides=12), HAIR)
    b.add(nh.ellipsoid(tuple(neck_top.lerp(shoulder, 0.5) + Vector((0, S * 0.03, 0))), (S * 0.05, S * 0.04, S * 0.05)), HAIR)  # nape
    hr = S * s.head
    hc = neck_top + Vector((0, -hr * 0.3, hr * 0.55))
    HEAD["c"], HEAD["r"] = hc.copy(), hr
    # braincase: small, long and low (TM 266 is elongated, flat-topped, with a nuchal crest behind)
    b.add(nh.ellipsoid(tuple(hc + Vector((0, hr * 0.20, -hr * 0.02))), (hr * 0.74, hr * 0.96, hr * 0.60)), HAIR)
    b.add(nh.ellipsoid(tuple(hc + Vector((0, hr * 0.78, -hr * 0.30))), (hr * 0.58, hr * 0.30, hr * 0.34)), HAIR)  # nuchal crest
    face_shells(b, hc, hr, SKIN)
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
            c = nh.lerp(s.skin, s.hair, min(1.0, hair_w))
            if qv.length < hr * 1.6 and qv.z > -hr * 1.4:
                c = face_paint(p, hc, hr, c, s.skin, s.hair)
            if t[1] > 0.5 and p.z < zh * 0.8 and qv.length > hr * 2:   # hands and feet: darker, greyer
                c = nh.lerp(c, PALM, 0.6)
            c = nh.lerp(c, nh.lerp(c, (0, 0, 0), 0.3), 0.3 * max(0.0, noise.noise(p * 25)))
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    mb.add(fused)
    face_details(mb, hc, hr, FACE)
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
