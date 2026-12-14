"""
Procedural Pteronarcys californica (giant salmonfly, a stonefly) for map swarms.

A big stonefly: females about 4-5 cm long, males 3-4 cm. A long, soft, dark brown-black
body; a broad, flat head as wide as the squarish, flattened pronotum, which carries the
orange-red collar (orange front edge and the orange neck membrane); orange-red seams and
side margins along the abdomen and underside; long thread antennae; two short cerci;
dark legs. At rest the two pairs of long smoky wings with a dense net of dark veins lie
FLAT over the back, the forewings overlapping along the midline and curling a little down
over the abdomen's sides, their tips well past the abdomen. A heavy, clumsy flier, legs
hanging down.

Salmonfly.fbx (default): the adult resting, wings folded flat (sizeCm = body length).
--flight: SalmonflyFlight.fbx, the same insect in flight (species.json "flightModel").
Faces -Y.

Usage:
  blender --background --python tools/blender/pteronarcys_californica.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/Salmonfly.fbx, SalmonflyFlight.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import bmesh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

DARK = (0.10, 0.07, 0.05)
ORANGE = (0.85, 0.35, 0.10)
WING = (0.44, 0.38, 0.30)        # smoky amber-brown, see-through (nh_model.WING_ALPHA)
VEIN = (0.10, 0.08, 0.06)
LEG = (0.16, 0.11, 0.07)


def wing_col(u, v):
    return nh.lerp(WING, (0.55, 0.48, 0.38), v * 0.6)


# a dense net of dark veins: long veins forking toward the margin, many uneven crossveins
FORE_VEINS = dict(preset="net", n_long=7, samples=48, max_cross=380)
HIND_VEINS = dict(preset="net", n_long=10, samples=48, max_cross=380)  # the broad fan behind


def abdomen_col(y0, y1, nseg):
    """Dark plates; orange-red seams between them and along the side margins; paler orange
    underneath."""
    sh = ik.shade(DARK, gloss=0.35, under=0.3, power=10)

    def fn(co, n):
        c = sh(co, n)
        t = (co.y - y0) / (y1 - y0)
        seam = 0 <= t <= 1 and (t * nseg) % 1.0 > 0.84
        side = abs(n.x) > 0.75 and n.z < 0.25
        if n.z < -0.4:
            return nh.lerp(ORANGE, DARK, 0.45)
        if side or (seam and n.z > -0.4):
            return nh.lerp(ORANGE, DARK, 0.2 if side else 0.35)
        return c
    return fn


def build_body(mb, zc, flight=False):
    """Head, antennae, thorax, abdomen, cerci and legs about the body axis height zc.
    flight: legs drawn in, hanging under the body."""
    # ---- abdomen: ten soft segments, a little flattened, tapering to the tip
    y0, y1, nseg = -0.07, 0.40, 10
    rows = [(0, y0 - 0.01, zc, 0.05, 0.034)]
    for k in range(nseg):
        ya = y0 + (y1 - y0) * k / nseg
        yb = y0 + (y1 - y0) * (k + 1) / nseg
        t = (k + 0.5) / nseg
        hw = 0.052 * (1.0 - 0.42 * t ** 1.8)
        hh = 0.034 * (1.0 - 0.35 * t ** 1.6)
        z = zc - 0.008 * t
        rows.append((0, ya + 0.004, z, hw * 0.94, hh * 0.93))
        rows.append((0, (ya + yb) / 2, z, hw, hh))
    rows.append((0, y1 + 0.008, zc - 0.01, 0.022, 0.016))
    rows.append((0, y1 + 0.018, zc - 0.011, 0.0, 0.0))
    mb.add(kit.Spine(rows, steps=3).mesh(sides=20, power=2.2), abdomen_col(y0, y1, nseg))
    # ---- meso- and metathorax: the wing-bearing segments
    th = ik.shade(DARK, gloss=0.35, under=0.4, power=8)
    mb.add(kit.Spine([(0, -0.225, zc, 0.042, 0.03), (0, -0.2, zc + 0.003, 0.058, 0.04),
                      (0, -0.14, zc + 0.006, 0.062, 0.044), (0, -0.09, zc + 0.004, 0.06, 0.04),
                      (0, -0.06, zc + 0.002, 0.052, 0.035)], steps=3).mesh(sides=20, power=2.3), th)
    # ---- the broad, flat, squarish pronotum with its orange-red front collar
    pc = Vector((0, -0.27, zc + 0.008))

    def pro_col(co, n, base=th):
        if co.y < pc.y - 0.028 or n.z < -0.3:
            return nh.lerp(ORANGE, DARK, 0.15)
        if abs(co.x) > 0.058:
            return nh.lerp(ORANGE, DARK, 0.5)
        return base(co, n)
    mb.add(nh.uv_ellipsoid(pc, (0.066, 0.046, 0.022), 20, 12, deform=squarish(3.6)), pro_col)
    mb.add(nh.uv_ellipsoid(pc + Vector((0, -0.04, -0.006)), (0.034, 0.02, 0.016), 12, 8), ik.shade(ORANGE, 0.3))  # neck
    # ---- head: broad and flat, about as wide as the pronotum, eyes at the sides
    hc = Vector((0, -0.345, zc + 0.004))
    head = ik.shade(DARK, gloss=0.35, under=0.4, power=8)
    mb.add(nh.uv_ellipsoid(hc, (0.058, 0.045, 0.024), 22, 12, deform=squarish(2.8)), head)
    mb.add(nh.uv_ellipsoid(hc + Vector((0, -0.044, -0.008)), (0.03, 0.016, 0.012), 12, 6), head)   # clypeus/labrum
    for s in (-1, 1):
        ik.compound_eye(mb, hc + Vector((s * 0.055, -0.006, 0.006)), (0.017, 0.02, 0.018), (0.06, 0.05, 0.04), sub=2)
        mb.add(nh.uv_ellipsoid(hc + Vector((s * 0.02, -0.004, 0.022)), (0.006, 0.006, 0.003), 8, 4), (0.55, 0.45, 0.3))
        # long thread antennae, about half the body length
        a0 = hc + Vector((s * 0.03, -0.035, 0.012))
        ik.antenna(mb, [a0, a0 + Vector((s * 0.04, -0.07, 0.03)), a0 + Vector((s * 0.1, -0.17, 0.04)),
                        a0 + Vector((s * 0.16, -0.27, 0.03))], 0.0055, 0.0025, LEG, segs=18)
        # two short, stiff cerci
        c0 = Vector((s * 0.012, y1 + 0.01, zc - 0.012))
        hk.filament(mb, [c0, c0 + Vector((s * 0.016, 0.03, 0.004)), c0 + Vector((s * 0.03, 0.055, 0.006))],
                    0.005, 0.0025, LEG, segs=6)
    # ---- legs: long, dark, sprawling (femur up and out, tibia down)
    leg = ik.shade(LEG, gloss=0.3, under=0.4, power=8)
    for s in (-1, 1):
        for y, fx, fy in ((-0.26, 0.12, -0.12), (-0.15, 0.16, -0.01), (-0.08, 0.17, 0.13)):
            hip = Vector((s * 0.04, y, zc - 0.025))
            if flight:
                knee = hip + Vector((s * 0.05, fy * 0.2, -0.03))
                ankle = knee + Vector((-s * 0.01, 0.06, -0.04))
                foot = ankle + Vector((0, 0.04, -0.01))
            else:
                knee = Vector((s * fx * 0.62, y + fy * 0.45, zc + 0.02))
                ankle = Vector((s * fx, y + fy * 0.9, 0.01))
                foot = Vector((s * (fx + 0.015), y + fy * 1.3, 0.002))
            ik.leg(mb, [hip, knee, ankle, foot], [0.011, 0.009, 0.006, 0.003], leg, tarsi=3, claw=True, sides=8)


def squarish(p):
    """deform for nh.uv_ellipsoid: a superellipsoid (exponent p > 2 squares it off)."""
    def fn(n):
        return 1.0 / max(abs(n.x) ** p + abs(n.y) ** p + abs(n.z) ** p, 1e-6) ** (1.0 / p)
    return fn


def fold_wing(mb, length, width, side, root, roof, venation, seed, offset=0.22, curl=0.0, over=0.0):
    """One wing folded flat along the back: span along +Y, chord from the midline (hind
    margin) out to the costal edge, `roof` degrees below horizontal; curl bends the outer
    (costal) part down over the body's side; over = how far the hind margin crosses the
    midline (overlapping forewings)."""
    chord = ik.ellipse_chord(width, offset=offset, tip_round=0.5, root=0.4, skew=0.03)
    bm = ik.wing(length, chord, wing_col, nu=20, nv=7, vein_col=VEIN, vein_w=0.0019, clear=True,
                 venation=venation, seed=seed)
    # curl: chord coordinate y (leading edge negative) -> drop z toward the leading edge
    for v in bm.verts:
        u = max(0.0, min(1.0, v.co.x / length))
        lead = max(0.0, -v.co.y) / max(1e-6, width)
        v.co.z -= curl * lead ** 2 * width * math.sin(math.pi * min(1.0, 0.15 + u))
    c, s_ = math.cos(math.radians(roof)), math.sin(math.radians(roof))
    m = Matrix(((0, -c, s_, 0), (1, 0, 0, 0), (0, s_, c, 0), (0, 0, 0, 1)))
    _, back = chord(0.5)
    hinge = Vector(root) + Vector((c * back - over, 0, -s_ * back))
    nh.transform(bm, Matrix.Translation(hinge) @ m)
    if side < 0:
        nh.transform(bm, Matrix.Scale(-1, 4, Vector((1, 0, 0))))
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    mb.add(bm, None, smooth=False)


def build():
    mb = nh.MeshBuilder()
    zc = 0.075
    build_body(mb, zc)
    # hind wings first (folded fan tucked under), forewings on top; flat over the back,
    # the right forewing lying a little over the left, tips ~0.12 past the abdomen
    for side in (1, -1):
        fold_wing(mb, 0.6, 0.13, side, (0, -0.215, zc + 0.04 + (0.004 if side > 0 else 0)), 5,
                  HIND_VEINS, 82 + side, offset=0.2, curl=0.25, over=0.02)
    for side in (1, -1):
        fold_wing(mb, 0.64, 0.145, side, (0, -0.232, zc + 0.05 + (0.006 if side > 0 else 0)), 4,
                  FORE_VEINS, 80 + side, offset=0.3, curl=0.3, over=0.045)
    obj = mb.to_object("Salmonfly", roughness=0.5)
    nh.ground_to_zero(obj)
    return obj


def build_flight():
    mb = nh.MeshBuilder()
    build_body(mb, 0.0, flight=True)
    # hind wings: broad; forewings: long, narrower, ahead
    ik.place_wing(mb, lambda: ik.wing(0.58, ik.ellipse_chord(0.24, offset=0.2, tip_round=0.3, root=0.5, skew=0.05),
                                      wing_col, nu=14, nv=6, vein_col=VEIN, vein_w=0.0019, clear=True,
                                      venation=HIND_VEINS, seed=82),
                  hinge=(0.05, -0.12, 0.03), sweep=10, lift=6)
    ik.place_wing(mb, lambda: ik.wing(0.62, ik.ellipse_chord(0.15, offset=0.3, tip_round=0.25, root=0.55),
                                      wing_col, nu=14, nv=5, vein_col=VEIN, vein_w=0.0019, clear=True,
                                      venation=FORE_VEINS, seed=81),
                  hinge=(0.05, -0.21, 0.04), sweep=-8, lift=9)
    return ik.flier_finish(mb, "SalmonflyFlight", roughness=0.5)


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, "SalmonflyFlight", **ik.FLIER_VIEWS)
    else:
        nh.run(build, "Salmonfly", ground=(0.40, 0.34, 0.24), views=((35, 25), (0, 80), (-90, 8)))
