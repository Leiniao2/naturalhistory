"""
Procedural Carlito syrichta (Philippine tarsier) (Philippines, living) for map colonies.
See tools/dossiers/animals/carlito_syrichta.md.

A fist-sized nocturnal insect hunter (head-body 12-15 cm, 80-160 g) shown crouched on all fours,
ready to hop: a huge round head on a short neck with the largest eyes for its body of any mammal
(each ~16 mm, as big as its brain), facing forward in a flat face, a tiny snout with a small nose
and a wide mouth line, big thin naked ears; a small pear-shaped body; short arms with long thin
fingers ending in round disc pads; enormously long hind legs folded at the knee with very long
tarsi (ankles) and long toes on the ground; a thin, almost naked tail about twice the body length,
ending in a sparse tuft. Fur soft, grey-brown to buff, paler grey below.

Also provides `build_tarsiiform(T)`, used by archicebus_achilles.py (an early Eocene relative
with the same small-leaper plan but shorter ankles, smaller eyes and a furred tail).
The old nh_primate/nh_pal_quad build is no longer used here.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/carlito_syrichta.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CarlitoSyrichta.fbx
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

NAME = "CarlitoSyrichta"

# Units: head-body length ~0.60 (x5 real decimetres); faces -Y.
T = dict(
    name=NAME,
    hip=(0.075, 0.150, 0.190), shoulder=(0.060, -0.135, 0.215),
    body_r=(0.112, 0.100),          # rump / chest radius (compact, fluffy)
    head_c=(0, -0.262, 0.338), head_r=(0.100, 0.092, 0.094),   # half-width, half-length, half-height
    neck_r=0.074,
    eye_r=0.045, eye_at=(0.045, -0.313, 0.352), eye_out=(0.30, -1.0, 0.05),
    iris=(0.50, 0.34, 0.10), pupil=0.34,  # pupil radius as a fraction of the iris (bright light: small)
    snout=(0.0, -0.349, 0.294), snout_r=(0.030, 0.026, 0.024),
    nose_col=(0.30, 0.20, 0.17),
    ear=dict(at=(0.078, -0.227, 0.400), h=0.105, w=0.044, tilt=30, turn=30, col=(0.50, 0.42, 0.34), inner=(0.58, 0.46, 0.40)),
    # leg chain: hip -> knee -> heel -> toe tips (x mirrored)
    knee=(0.115, -0.060, 0.140), heel=(0.100, 0.220, 0.030), toe=(0.090, -0.100, 0.008),
    thigh_r=0.056, shin_r=0.028, tarsus_r=0.016,
    elbow=(0.098, -0.118, 0.112), wrist=(0.074, -0.235, 0.026), arm_r=0.022,
    finger_len=0.065, pad_r=0.011, toe_len=0.070,
    tail=[(0, 0.230, 0.170), (0, 0.320, 0.080), (0.004, 0.440, 0.025), (0.025, 0.698, 0.012), (0.075, 0.972, 0.018), (0.140, 1.162, 0.040)],  # lies on the ground, swinging aside
    tail_r=(0.018, 0.009), tuft=0.020, tail_fur=False,
    coat=(0.50, 0.44, 0.33), back=(0.42, 0.37, 0.27), pale=(0.68, 0.65, 0.56), skin=(0.48, 0.38, 0.36),
    voxel=0.0060, tris=7000,
)


def _ear_shell(at, h, w, sx, tilt, turn):
    """A thin, cupped, rounded ear: a bowl-shaped oval sheet (membranous tarsier ear)."""
    bm = nh.uv_ellipsoid((0, 0, 0), (w, w * 0.30, h * 0.5), segments=14, rings=10)
    for v in bm.verts:
        # bowl: pull the front face back towards the rear so the sheet is cupped
        if v.co.y < 0:
            v.co.y = v.co.y * 0.25 + w * 0.10 * (1 - (v.co.x / w) ** 2 - (v.co.z / (h * 0.5)) ** 2)
        if v.co.z > 0:   # narrower, slightly pointed upper half
            v.co.x *= 1.0 - 0.35 * (v.co.z / (h * 0.5)) ** 2
        v.co.z += h * 0.5
    rot = Matrix.Rotation(math.radians(sx * turn), 4, "Z") @ Matrix.Rotation(math.radians(-sx * tilt), 4, "Y")
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Translation(Vector(at)))
    return bm


def build_tarsiiform(T):
    b = nh.MeshBuilder()
    g = T["coat"]
    hip, sh = Vector(T["hip"]), Vector(T["shoulder"])
    hc = Vector(T["head_c"])
    rr, rc = T["body_r"]
    # body: pear-shaped, rump fuller, inclined up to the chest
    mid = (hip + sh) / 2
    b.add(nh.tube([(0, hip.y + rr * 0.6, hip.z), (0, hip.y, hip.z + 0.005), tuple(mid + Vector((0, 0, 0.01))),
                   (0, sh.y, sh.z), (0, sh.y - rc * 0.55, sh.z + 0.02)],
                  [rr * 0.5, rr, (rr + rc) * 0.5, rc, rc * 0.7], sides=20, scale_xy=(1.0, 0.95)), g)
    # neck and head
    b.add(nh.tube([(0, sh.y - 0.02, sh.z + 0.03), tuple(hc + Vector((0, 0.05, -0.05)))], [T["neck_r"], T["neck_r"] * 0.9], sides=16), g)
    hw, hl, hh = T["head_r"]
    b.add(nh.uv_ellipsoid(tuple(hc), (hw, hl, hh), segments=28, rings=18), g)
    # flat facial plate round the eyes, cheeks, small snout and chin
    ex, ey, ez = T["eye_at"]
    er = T["eye_r"]
    b.add(nh.uv_ellipsoid((0, ey + er * 0.25, ez - er * 0.1), (ex + er * 1.05, er * 0.9, er * 1.25), segments=24, rings=14), g)
    sn = Vector(T["snout"])
    b.add(nh.uv_ellipsoid(tuple(sn), T["snout_r"], segments=16, rings=10), g)
    b.add(nh.uv_ellipsoid(tuple(sn + Vector((0, 0.010, -0.022))), (T["snout_r"][0] * 0.8, T["snout_r"][1] * 0.8, T["snout_r"][2] * 0.6), segments=14, rings=8), g)
    for sx in (-1, 1):
        # furry rim round each huge eye (the eyes sit in deep cups of fur)
        c = Vector((sx * ex, ey, ez))
        out = Vector((sx * T["eye_out"][0], T["eye_out"][1], T["eye_out"][2])).normalized()
        u = out.cross(Vector((0, 0, 1))).normalized()
        v = u.cross(out).normalized()
        rim = [tuple(c + out * er * 0.15 + (u * math.cos(a) + v * math.sin(a)) * er * 1.08)
               for a in [k / 16 * math.tau for k in range(17)]]
        b.add(nh.tube(rim, [er * 0.14] * 17, sides=8, cap_start=False, cap_end=False), g)
        # cheeks
        b.add(nh.uv_ellipsoid((sx * (ex + er * 0.6), ey + er * 1.1, ez - er * 1.0), (er * 0.8, er * 0.9, er * 0.7), segments=14, rings=8), g)
        # arms: short, from the chest down to the hands
        s0 = Vector((sx * T["shoulder"][0], sh.y, sh.z - rc * 0.35))
        el = Vector((sx * T["elbow"][0], T["elbow"][1], T["elbow"][2]))
        wr = Vector((sx * T["wrist"][0], T["wrist"][1], T["wrist"][2]))
        ar = T["arm_r"]
        b.add(nh.tube([tuple(s0), tuple(el), tuple(wr)], [ar * 1.5, ar * 1.05, ar * 0.75], sides=12), g)
        # hind legs: haunch, folded thigh, shin back to the heel, long tarsus and foot forward on the ground
        h0 = Vector((sx * T["hip"][0], hip.y, hip.z))
        kn = Vector((sx * T["knee"][0], T["knee"][1], T["knee"][2]))
        he = Vector((sx * T["heel"][0], T["heel"][1], T["heel"][2]))
        to = Vector((sx * T["toe"][0], T["toe"][1], T["toe"][2]))
        b.add(nh.tube([tuple(h0), tuple((h0 + kn) / 2 + Vector((sx * 0.012, 0, 0.012))), tuple(kn)],
                      [T["thigh_r"] * 1.15, T["thigh_r"], T["thigh_r"] * 0.62], sides=14), g)
        b.add(nh.tube([tuple(kn), tuple((kn + he) / 2), tuple(he)], [T["thigh_r"] * 0.58, T["shin_r"], T["shin_r"] * 0.75], sides=12), g)
        mt = he + (to - he) * 0.62   # end of the tarsus / metatarsus: toes start here
        b.add(nh.tube([tuple(he), tuple(mt)], [T["tarsus_r"] * 1.1, T["tarsus_r"]], sides=10), g)
        b.add(nh.uv_ellipsoid(tuple(mt + Vector((0, 0.01, 0.004))), (T["tarsus_r"] * 1.5, T["tarsus_r"] * 2.0, T["tarsus_r"] * 0.8), segments=12, rings=8), g)
    # tail
    tp = T["tail"]
    r0, r1 = T["tail_r"]
    rads = [r0 + (r1 - r0) * (i / (len(tp) - 1)) ** 0.6 for i in range(len(tp))]
    b.add(nh.tube(tp, rads, sides=12), g)
    fused = b.fuse(voxel=T["voxel"], smooth=5, smooth_factor=0.5, max_tris=T["tris"])
    fused.normal_update()
    tree = BVHTree.FromBMesh(fused)

    coat, back, pale = T["coat"], T["back"], T["pale"]
    tail_start = Vector(tp[1])

    def paint(co, n):
        c = nh.lerp(pale, coat, nh.smoothstep(-0.6, 0.1, n.z))
        c = nh.lerp(c, back, nh.smoothstep(0.4, 0.95, n.z))
        c = nh.lerp(c, back, 0.25 * max(0.0, noise.noise(co * 40.0)))
        c = nh.lerp(c, pale, 0.18 * max(0.0, noise.noise(co * 90.0 + Vector((2, 3, 1)))))
        if not T["tail_fur"] and co.y > tail_start.y + 0.02 and co.z < 0.07:   # thin, almost naked tail
            c = nh.lerp(c, T["skin"], 0.65)
        if T.get("pale_face") and co.y < T["head_c"][1] - T["head_r"][1] * 0.25 and n.y < -0.2:
            c = nh.lerp(c, pale, 0.8 * nh.smoothstep(-0.2, -0.6, n.y))   # pale face (Archicebus restoration)
        if co.z < 0.022 and abs(co.x) > 0.03:     # bare soles, fingers
            c = nh.lerp(c, T["skin"], 0.6)
        return c

    mb = nh.MeshBuilder()
    mb.add(fused, color=paint)
    for sx in (-1, 1):
        # huge eye: dark-rimmed eyeball, a big amber-brown iris cap, black pupil, catchlight
        c = Vector((sx * ex, ey, ez))
        out = Vector((sx * T["eye_out"][0], T["eye_out"][1], T["eye_out"][2])).normalized()
        mb.add(nh.uv_ellipsoid(tuple(c), (er, er, er), segments=18, rings=12), (0.10, 0.07, 0.05))
        ir = nh.uv_ellipsoid((0, 0, 0), (er * 0.86, er * 0.86, er * 0.24), segments=24, rings=8)
        nh.transform(ir, Vector((0, 0, 1)).rotation_difference(out).to_matrix().to_4x4())
        nh.transform(ir, Matrix.Translation(c + out * er * 0.80))
        mb.add(ir, T["iris"])
        pu = nh.uv_ellipsoid((0, 0, 0), (er * 0.86 * T["pupil"], er * 0.86 * T["pupil"], er * 0.10), segments=16, rings=6)
        nh.transform(pu, Vector((0, 0, 1)).rotation_difference(out).to_matrix().to_4x4())
        nh.transform(pu, Matrix.Translation(c + out * er * 1.02))
        mb.add(pu, (0.01, 0.01, 0.01))
        up = Vector((0, 0, 1))
        mb.add(nh.ellipsoid(tuple(c + (out + up * 0.45 + Vector((sx * 0.2, 0, 0))).normalized() * er * 1.03), (er * 0.10,) * 3,
                            subdivisions=1), (0.95, 0.95, 0.92))
        # ears
        E = T["ear"]
        mb.add(_ear_shell((sx * E["at"][0], E["at"][1], E["at"][2]), E["h"], E["w"], sx, E["tilt"], E["turn"]), E["col"])
        # inner ear: paler pink membrane just in front of the shell
        inner = _ear_shell((sx * E["at"][0], E["at"][1] - 0.004, E["at"][2] + 0.004), E["h"] * 0.86, E["w"] * 0.8, sx, E["tilt"], E["turn"])
        mb.add(inner, E["inner"])
        # fingers with round disc pads, splayed on the ground
        wr = Vector((sx * T["wrist"][0], T["wrist"][1], T["wrist"][2]))
        for k in range(5):
            a = math.radians(-40 + 20 * k) * sx
            d = Vector((math.sin(a), -math.cos(a), 0))
            ln = T["finger_len"] * (0.55 if k == 0 else (1.0 if k in (2, 3) else 0.85))
            p0 = wr + Vector((0, 0, -0.012))
            tip = p0 + d * ln + Vector((0, 0, -0.012))
            mb.add(nh.tube([tuple(p0), tuple(p0 + d * ln * 0.5), tuple(tip)], [0.0055, 0.0045, 0.0042], sides=6), T["coat"])
            mb.add(nh.uv_ellipsoid(tuple(tip + d * 0.004), (T["pad_r"], T["pad_r"], T["pad_r"] * 0.55), segments=8, rings=5), T["skin"])
        # long toes with disc pads
        he = Vector((sx * T["heel"][0], T["heel"][1], T["heel"][2]))
        to = Vector((sx * T["toe"][0], T["toe"][1], T["toe"][2]))
        mt = he + (to - he) * 0.62
        for k in range(5):
            a = math.radians(-30 + 15 * k) * sx
            d = Vector((math.sin(a), -math.cos(a), 0))
            if k == 0:
                d = Vector((sx * 0.9, -0.4, 0)).normalized()   # opposable big toe, out to the side
            ln = T["toe_len"] * (0.6 if k == 0 else (1.0 if k in (2, 3) else 0.85))
            p0 = mt + Vector((0, 0, -0.004))
            tip = Vector((p0.x + d.x * ln, p0.y + d.y * ln, 0.006))
            mb.add(nh.tube([tuple(p0), tuple((p0 + tip) / 2 + Vector((0, 0, 0.004))), tuple(tip)], [0.0065, 0.005, 0.0045], sides=6), T["coat"])
            mb.add(nh.uv_ellipsoid(tuple(tip + d * 0.003), (T["pad_r"] * 0.9, T["pad_r"] * 0.9, T["pad_r"] * 0.5), segments=8, rings=5), T["skin"])
    # nose, nostrils and the wide mouth line
    hit = tree.ray_cast(sn + Vector((0, -0.2, 0.004)), Vector((0, 1, 0)))[0]
    if hit is not None:
        mb.add(nh.uv_ellipsoid(tuple(hit + Vector((0, 0.002, 0))), (0.012, 0.005, 0.008), segments=12, rings=8), T["nose_col"])
        for sx in (-1, 1):
            mb.add(nh.ellipsoid(tuple(hit + Vector((sx * 0.006, -0.002, 0.001))), (0.0028, 0.0018, 0.0022), subdivisions=1), (0.05, 0.03, 0.03))
    mouth = []
    for k in range(9):
        u = (k / 8.0 - 0.5) * 2
        x = u * T["snout_r"][0] * 1.5
        y0 = sn.y - T["snout_r"][1] * 0.8 * (1 - 0.55 * u * u) - 0.10
        h = tree.ray_cast(Vector((x, y0, sn.z - T["snout_r"][2] * 0.75 + 0.008 * u * u)), Vector((0, 1, 0)))[0]
        if h is not None:
            mouth.append(tuple(h + Vector((0, -0.0008, 0))))
    if len(mouth) > 2:
        mb.add(nh.tube(mouth, [0.0016] * len(mouth), sides=5), (0.10, 0.06, 0.05))
    # whiskers: a few fine ones from the snout sides
    for sx in (-1, 1):
        for k in range(5):
            p0 = sn + Vector((sx * T["snout_r"][0] * 0.8, 0.004 * k, -0.004 * k))
            d = Vector((sx * 0.9, 0.25, 0.05 - 0.08 * k)).normalized()
            mb.add(nh.tube([tuple(p0), tuple(p0 + d * 0.035), tuple(p0 + d * 0.065 + Vector((0, 0, -0.006)))], [0.0010, 0.0007, 0.0], sides=3), (0.12, 0.10, 0.09))
    # tail tuft
    tip = Vector(tp[-1])
    if T["tuft"] > 0:
        for k in range(14):
            a = k * 2.4
            d = Vector((math.cos(a) * 0.35, 1.0, math.sin(a) * 0.35)).normalized()
            p0 = tip + Vector((0, -0.12 + 0.008 * k, 0))
            mb.add(nh.tube([tuple(p0), tuple(p0 + d * 0.07)], [T["tuft"] * 0.35, 0.0], sides=4), T["back"])
    obj = mb.to_object(T["name"], roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


def run(T):
    nh.run(lambda: build_tarsiiform(T), T["name"], ground=(0.32, 0.40, 0.24), views=((35, 25), (-90, 8), (160, 60)))


if __name__ == "__main__":
    run(T)
