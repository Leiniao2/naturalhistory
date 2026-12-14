"""
Procedural Corydalus cornutus (eastern dobsonfly, male, eastern North America) for map swarms.

A big, soft-bodied insect, the body about 5-7 cm long and the wings spanning up to 12-14 cm.
The male's broad, flat, squarish head (wider than the prothorax, with a blunt tooth behind each
small rounded eye and three pale ocelli on top) carries enormous, slender, sickle-shaped
mandibles up to 4 cm long, curving in so they cross near the tips, with a small tooth on the
inner edge; they serve in courtship and sparring rather than biting. Long, thread-like
(filiform) antennae of many small segments. A flattened, squarish prothorax, a stouter
wing-bearing meso- and metathorax, and a long, soft abdomen of ten ring-like segments, paler
underneath. Six legs, each with coxa, femur, tibia, a five-segmented tarsus and a pair of claws.
Four large, smoky grey-brown, translucent wings under a dense net of dark veins, with scattered
pale spots: at rest held roof-like (tectiform) over the body and reaching well past the
abdomen's tip. Its larva, the hellgrammite, is a fierce predator under stones in fast streams.

The default model sits on the ground with its wings folded roof-like (faces -Y, pivot on the
ground: feet at z = 0).

Usage:
  blender --background --python tools/blender/corydalus_cornutus.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/EasternDobsonfly.fbx
--flight: EasternDobsonflyFlight.fbx, the same insect in flight (species.json "flightModel"):
the four wings held out along X (what the map's wing beat swings), legs drawn in under the
body; pivot at the body centre.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

BROWN = (0.40, 0.29, 0.17)          # head, pronotum, thorax
BROWN_DARK = (0.22, 0.15, 0.09)
ABDOMEN = (0.52, 0.40, 0.24)        # the soft abdomen: paler, yellowish brown
ABDOMEN_DARK = (0.30, 0.21, 0.12)   # its intersegmental rings
LEG = (0.55, 0.43, 0.26)
MANDIBLE = (0.42, 0.28, 0.13)
MANDIBLE_TIP = (0.16, 0.10, 0.06)
OCELLUS = (0.85, 0.80, 0.62)
EYE = (0.12, 0.10, 0.07)
WING = (0.52, 0.48, 0.40)           # smoky grey-brown membrane (see-through, nh_model.WING_ALPHA)
WING_ROOT = (0.44, 0.38, 0.29)
SPOT = (0.86, 0.84, 0.76)           # the pale spots between the veins
VEIN = (0.20, 0.15, 0.10)

# smoky see-through membranes under a net of fine dark veins: many crossveins, the
# longitudinal veins forking toward the margin
FORE_VEINS = dict(preset="net", n_long=8, samples=48, max_cross=360)
HIND_VEINS = dict(preset="net", n_long=9, samples=36, max_cross=180)
# at rest the hind wings lie folded under the forewings, only their margins showing: fewer veins
HIND_VEINS_FOLDED = dict(preset="net", n_long=7, samples=24, max_cross=40)


def wing_col(u, v):
    c = nh.lerp(WING_ROOT, WING, nh.smoothstep(0.0, 0.3, u))
    c = nh.lerp(c, (0.46, 0.42, 0.34), u * 0.35)
    if noise.noise(Vector((u * 30, v * 12, 5.3))) > 0.42:
        c = SPOT
    return c


def squarish(p):
    """deform for nh.uv_ellipsoid: a superellipsoid (exponent p > 2 squares it off)."""
    def fn(n):
        return 1.0 / max(abs(n.x) ** p + abs(n.y) ** p + abs(n.z) ** p, 1e-6) ** (1.0 / p)
    return fn


def segmented(base, dark, y0, y1, n, under=0.45):
    """fn(co, n) for a ringed body part: base colour with a darker band at each of the n
    segment boundaries between y0 and y1, paler underneath, a soft highlight on top."""
    sh = ik.shade(base, gloss=0.25, under=0.0, power=6)

    def fn(co, nrm):
        c = sh(co, nrm)
        t = (co.y - y0) / (y1 - y0) * n
        if 0.0 < t < n:
            f = t - math.floor(t)
            band = math.exp(-((min(f, 1.0 - f)) / 0.12) ** 2)
            c = nh.lerp(c, dark, 0.65 * band)
        if nrm.z < 0:  # the soft, paler belly
            c = nh.lerp(c, nh.lerp(base, (0.80, 0.72, 0.52), 0.35), min(1.0, -nrm.z) * under)
        return c
    return fn


def ringed(base, root, seg):
    """fn(co, n) for a thread-like antenna: faint paler rings every `seg` from the root."""
    sh = ik.shade(base, gloss=0.3, under=0.3, power=6)
    root = Vector(root)

    def fn(co, n):
        f = ((Vector(co) - root).length / seg) % 1.0
        return nh.lerp(sh(co, n), nh.lerp(base, (0.6, 0.5, 0.36), 0.5), 0.5 * math.exp(-(f / 0.18) ** 2))
    return fn


def build_body(mb, z0, flight=False):
    """Head, mandibles, antennae, thorax, abdomen and legs, the body's underside about z0.
    flight: the legs drawn in under the body instead of standing (feet at z = 0)."""
    zc = z0 + 0.035  # body axis
    # ---- the soft abdomen: ten ring-like segments, each swelling between narrow joints
    y0, y1, nseg = 0.03, 0.42, 10
    rows = [(0, y0 - 0.01, zc + 0.002, 0.05, 0.036)]
    for k in range(nseg):
        ya = y0 + (y1 - y0) * k / nseg
        yb = y0 + (y1 - y0) * (k + 1) / nseg
        t = (k + 0.5) / nseg
        hw = 0.052 * (1.0 - 0.45 * t ** 1.6)
        hh = 0.034 * (1.0 - 0.4 * t ** 1.4)
        z = zc - 0.012 * t
        rows.append((0, ya + 0.004, z, hw * 0.93, hh * 0.92))
        rows.append((0, (ya + yb) / 2, z, hw, hh))
    rows.append((0, y1 + 0.006, zc - 0.016, 0.022, 0.016))
    rows.append((0, y1 + 0.016, zc - 0.017, 0.0, 0.0))
    mb.add(kit.Spine(rows, steps=3).mesh(sides=20, power=2.2), segmented(ABDOMEN, ABDOMEN_DARK, y0, y1, nseg))
    # the male's short cerci at the tip
    for s in (-1, 1):
        a = Vector((s * 0.012, y1 + 0.005, zc - 0.016))
        mb.add(nh.tube([a, a + Vector((s * 0.012, 0.022, 0.002)), a + Vector((s * 0.014, 0.036, 0.0))],
                       [0.004, 0.003, 0.0], sides=6), ik.shade(ABDOMEN_DARK, 0.2))

    # ---- meso- and metathorax: the stout, arched wing-bearing segments
    th = ik.shade(BROWN, gloss=0.3, under=0.45, power=8)
    mb.add(kit.Spine([(0, -0.115, zc, 0.04, 0.03), (0, -0.09, zc + 0.004, 0.056, 0.042),
                      (0, -0.04, zc + 0.006, 0.06, 0.045), (0, 0.0, zc + 0.004, 0.058, 0.042),
                      (0, 0.04, zc + 0.002, 0.05, 0.036)], steps=3).mesh(sides=20, power=2.3), th)
    # ---- the flattened, squarish prothorax, a little narrower than the head
    pro = ik.shade(nh.lerp(BROWN, BROWN_DARK, 0.25), gloss=0.35, under=0.45, power=8)
    mb.add(nh.uv_ellipsoid((0, -0.165, zc + 0.006), (0.054, 0.058, 0.022), 20, 12, deform=squarish(4.0)), pro)
    # its paler raised side margins
    for s in (-1, 1):
        mb.add(nh.tube([(s * 0.05, -0.21, zc + 0.008), (s * 0.054, -0.165, zc + 0.01), (s * 0.05, -0.12, zc + 0.008)],
                       [0.006, 0.007, 0.006], sides=8), ik.shade(nh.lerp(BROWN, (0.7, 0.58, 0.38), 0.4), 0.3))
    # ---- the broad, flat, squarish head
    hc = Vector((0, -0.27, zc + 0.006))
    head = ik.shade(BROWN_DARK, gloss=0.35, under=0.4, power=8)
    mb.add(nh.uv_ellipsoid(hc, (0.08, 0.052, 0.024), 24, 12, deform=squarish(3.6)), head)
    mb.add(nh.uv_ellipsoid(hc + Vector((0, 0.05, -0.002)), (0.036, 0.02, 0.016), 12, 8), head)  # the neck
    for s in (-1, 1):
        # small, rounded eyes at the front corners and a blunt tooth behind each
        ik.compound_eye(mb, hc + Vector((s * 0.072, -0.016, 0.006)), (0.018, 0.02, 0.018), EYE, sub=2)
        mb.add(kit.cone(hc + Vector((s * 0.072, 0.03, 0.002)), hc + Vector((s * 0.088, 0.046, 0.0)), 0.009, sides=8),
               head)
        # clypeus / labrum lobes at the front
        mb.add(nh.uv_ellipsoid(hc + Vector((s * 0.02, -0.05, -0.004)), (0.022, 0.012, 0.01), 10, 6), head)
    for x, y in ((0.0, -0.012), (-0.014, 0.0), (0.014, 0.0)):  # the three ocelli
        mb.add(nh.uv_ellipsoid(hc + Vector((x, y, 0.023)), (0.0055, 0.0055, 0.003), 8, 4), OCELLUS)

    # ---- the male's long, slender sickle mandibles, curving in to cross near the tips
    for s in (-1, 1):
        b = hc + Vector((s * 0.034, -0.05, -0.004))
        pts = [b, b + Vector((s * 0.018, -0.07, 0.002)), b + Vector((s * 0.022, -0.15, 0.006)),
               b + Vector((s * 0.004, -0.22, 0.008)), b + Vector((-s * 0.03, -0.27, 0.006 + 0.004 * s)),
               b + Vector((-s * 0.052, -0.285, 0.004 + 0.004 * s))]
        rad = [0.014, 0.011, 0.009, 0.0075, 0.005, 0.0]
        root, tip = b, pts[-1]
        mcol = nh.horn_gradient(root, tip, MANDIBLE, MANDIBLE_TIP, start=0.45)
        mb.add(kit.limb(pts, rad, sides=10, steps=4), mcol)
        # a small tooth on the inner edge
        t0 = b + Vector((s * 0.012, -0.13, 0.004))
        mb.add(kit.cone(t0, t0 + Vector((-s * 0.016, -0.006, 0.0)), 0.004, sides=6), mcol)

    # ---- long filiform antennae: smooth threads of many short segments (faint rings, not
    # beads), reaching forward and out
    for s in (-1, 1):
        a0 = hc + Vector((s * 0.05, -0.035, 0.012))
        pts = [a0, a0 + Vector((s * 0.06, -0.08, 0.04)), a0 + Vector((s * 0.13, -0.2, 0.05)),
               a0 + Vector((s * 0.2, -0.33, 0.035))]
        mb.add(kit.limb(pts, [0.0048, 0.004, 0.0034, 0.0024], sides=6, steps=10), ringed(BROWN_DARK, a0, 0.012))
    # ---- legs: coxa, femur, tibia, five tarsomeres and claws
    leg = ik.shade(LEG, gloss=0.3, under=0.4, power=8)
    joint = nh.lerp(LEG, BROWN_DARK, 0.5)
    for s in (-1, 1):
        for y, fx, fy in ((-0.165, 0.10, -0.13), (-0.06, 0.15, -0.03), (0.01, 0.16, 0.11)):
            cx = Vector((s * 0.024, y, zc - 0.022))
            hip = Vector((s * 0.042, y + 0.008, zc - 0.03))
            mb.add(nh.tube([cx, cx.lerp(hip, 0.5), hip], [0.012, 0.012, 0.01], sides=10), leg)  # coxa
            if flight:
                knee = hip + Vector((s * 0.05, fy * 0.25, -0.012))
                ankle = knee + Vector((-s * 0.01, 0.07, -0.02))
                foot = ankle + Vector((-s * 0.005, 0.05, -0.004))
            else:
                knee = Vector((s * fx * 0.62, y + fy * 0.4, zc - 0.012))
                ankle = Vector((s * fx, y + fy * 0.9, 0.012))
                foot = Vector((s * (fx + 0.012), y + fy * 1.25, 0.002))
            ik.leg(mb, [hip, knee, ankle, foot], [0.0095, 0.0085, 0.0055, 0.0028], leg, joint=joint,
                   tarsi=5, claw=True, sides=8)


def fold_wing(mb, length, width, side, root, roof, venation, seed, offset=0.22, bend=0.0):
    """One wing folded roof-like along the back: its span runs back along +Y, its chord slopes
    from the midline ridge (the hind margin) down and out to the costal edge, `roof` degrees
    below the horizontal."""
    chord = ik.ellipse_chord(width, offset=offset, tip_round=0.6, root=0.18, skew=0.05)
    bm = ik.wing(length, chord, wing_col, nu=20, nv=7, vein_col=VEIN, vein_w=0.0019, clear=True,
                 venation=venation, seed=seed,
                 bend=lambda u, v: -bend * v * (1 - v) * math.sin(math.pi * min(1.0, u * 1.4)))
    c, s_ = math.cos(math.radians(roof)), math.sin(math.radians(roof))
    # wing x (span) -> body +Y; wing y (chord, leading edge negative) -> up-and-in toward the
    # ridge (so the leading, costal edge lies out and down); wing z -> out-and-up (upper face)
    m = Matrix(((0, -c, s_, 0), (1, 0, 0, 0), (0, s_, c, 0), (0, 0, 0, 1)))
    _, back = chord(0.5)
    hinge = Vector(root) + Vector((c * back, 0, -s_ * back))  # puts the hind margin on the ridge
    nh.transform(bm, Matrix.Translation(hinge) @ m)
    if side < 0:
        nh.transform(bm, Matrix.Scale(-1, 4, Vector((1, 0, 0))))
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    mb.add(bm, None, smooth=False)


def build():
    mb = nh.MeshBuilder()
    z0 = 0.07
    build_body(mb, z0)
    zc = z0 + 0.035
    # hind wings first, tucked under the forewings; forewings on top, their hind margins meeting
    # along the ridge over the back, the tips well past the abdomen
    for side in (1, -1):
        # a low roof (photos: wings held nearly flat, slightly tectiform), broad oval wings
        fold_wing(mb, 0.54, 0.215, side, (side * 0.006, -0.09, zc + 0.072), 20, HIND_VEINS_FOLDED, 22 + side,
                  offset=0.7, bend=0.02)
        fold_wing(mb, 0.6, 0.205, side, (side * 0.004, -0.11, zc + 0.084), 24, FORE_VEINS, 21 + side,
                  offset=0.75, bend=0.02)
    obj = mb.to_object("EasternDobsonfly", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


def build_flight():
    mb = nh.MeshBuilder()
    build_body(mb, -0.035, flight=True)
    ik.place_wing(mb, lambda: ik.wing(0.70, ik.ellipse_chord(0.19, offset=0.2, tip_round=0.3, root=0.4, skew=0.1), wing_col,
                                      nu=16, nv=6, vein_col=VEIN, vein_w=0.0019, clear=True, venation=FORE_VEINS, seed=21),
                  hinge=(0.04, -0.10, 0.03), sweep=4, lift=6)
    ik.place_wing(mb, lambda: ik.wing(0.62, ik.ellipse_chord(0.21, offset=0.15, tip_round=0.3, root=0.55, skew=0.1), wing_col,
                                      nu=16, nv=6, vein_col=VEIN, vein_w=0.0019, clear=True, venation=HIND_VEINS, seed=22),
                  hinge=(0.04, -0.0, 0.025), sweep=18, lift=4)
    return ik.flier_finish(mb, "EasternDobsonflyFlight", roughness=0.55)


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, "EasternDobsonflyFlight", **ik.FLIER_VIEWS)
    else:
        nh.run(build, "EasternDobsonfly", ground=(0.40, 0.34, 0.24), views=((35, 25), (0, 80), (-90, 8), (150, 20)))
