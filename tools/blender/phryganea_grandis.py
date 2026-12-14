"""
Procedural Phryganea grandis (great red sedge, Europe's largest caddisfly) for map swarms: at rest
with its wings folded like a steep roof over the body (GreatRedSedge, the sitting swarm) and in
flight (--flight: GreatRedSedgeFlight, swapped in when it flies).

A moth-like insect, body about 2 cm long (with the folded wings about 3 cm), 4-6 cm wingspan; the
forewings are hairy, grey-brown and mottled with a dark stripe along the middle (bold in females),
the hindwings paler and broader and folded under the forewings at rest. Long thread antennae as
long as the body, held forward at rest; long spurred legs; no tongue.
Faces -Y; at rest the pivot is on the ground, in flight at the body centre.

Usage:
  blender --background --python tools/blender/phryganea_grandis.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/GreatRedSedge.fbx (GreatRedSedgeFlight.fbx with --flight)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import math  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

BODY = (0.28, 0.20, 0.13)
FORE = (0.60, 0.43, 0.26)
DARK = (0.16, 0.11, 0.07)
HIND = (0.72, 0.64, 0.52)
LEG = (0.55, 0.40, 0.25)


def fore_col(u, v):
    if abs(v - 0.5) < 0.13 and 0.12 < u < 0.9:
        return DARK                                   # dark central streak
    m = noise.noise(Vector((u * 9, v * 5, 0.3)))
    c = ik.darker(FORE, 1.0 + 0.8 * m)
    if noise.noise(Vector((u * 26, v * 7, 1.7))) > 0.32:
        c = nh.lerp(c, (0.86, 0.80, 0.68), 0.7)       # pale hair flecks between the veins
    if v > 0.9 or u > 0.96:
        c = nh.lerp(c, (0.85, 0.78, 0.65), 0.5)       # pale hair fringe
    return c


def hind_col(u, v):
    c = HIND
    if v > 0.88:
        c = nh.lerp(c, (0.88, 0.82, 0.72), 0.6)
    return ik.darker(c, 1.0 - 0.25 * u)


BODY_FLIGHT = [(0, -0.20, 0.01, 0.0, 0.0), (0, -0.19, 0.01, 0.04, 0.04), (0, -0.10, 0.01, 0.06, 0.06),
               (0, 0.0, 0.0, 0.05, 0.05), (0, 0.15, -0.01, 0.045, 0.04), (0, 0.30, -0.02, 0.03, 0.03),
               (0, 0.36, -0.02, 0.0, 0.0)]
# at rest the slim abdomen lies low under the wing roof; the thorax is humped in front
BODY_REST = [(0, -0.20, 0.01, 0.0, 0.0), (0, -0.19, 0.01, 0.045, 0.045), (0, -0.11, 0.015, 0.06, 0.065),
             (0, -0.02, 0.0, 0.05, 0.05), (0, 0.12, -0.015, 0.042, 0.038), (0, 0.26, -0.025, 0.028, 0.026),
             (0, 0.32, -0.025, 0.0, 0.0)]
FORE_VEINS = dict(n_long=7, forks=0.8, cross=0.12, open_cells=99.0, depth=0, wobble=0.010, samples=40)
HIND_VEINS = dict(n_long=8, forks=0.6, cross=0.16, open_cells=99.0, depth=0, wobble=0.010, samples=36)


def fore_wing(length):
    # hairy, opaque wings: a caddisfly's long, forking veins with few crossveins, fine and only a
    # little darker than the hairs, so they show faintly through the mottling
    return ik.wing(length, ik.ellipse_chord(0.29 * length, offset=0.25, tip_round=0.30, root=0.35, skew=0.4), fore_col,
                   nu=40, nv=14, vein_col=(0.34, 0.28, 0.22), vein_w=0.0017, thickness=0.006, venation=FORE_VEINS, seed=71)


def hind_wing(length):
    return ik.wing(length, ik.ellipse_chord(0.40 * length, offset=0.2, tip_round=0.35, root=0.3, skew=0.2), hind_col,
                   nu=16, nv=6, thickness=0.005, vein_col=(0.52, 0.46, 0.38), vein_w=0.0014, venation=HIND_VEINS, seed=72)


def head(mb, rest):
    mb.add(nh.uv_ellipsoid((0, -0.23, 0.01), (0.042, 0.035, 0.04), 12, 9), ik.shade((0.40, 0.28, 0.16), 0.3))
    for s in (-1, 1):
        # hairy palps under the head
        mb.add(kit.limb([(s * 0.015, -0.26, -0.01), (s * 0.02, -0.29, -0.02), (s * 0.02, -0.31, 0.0)], [0.009, 0.008, 0.005], sides=5),
               ik.shade(BODY, 0.2))
        ik.compound_eye(mb, (s * 0.036, -0.235, 0.02), (0.021, 0.022, 0.024), (0.05, 0.04, 0.03))
        if rest:   # held forward together, close to the ground line, a little longer than the body
            pts = [(s * 0.015, -0.26, 0.04), (s * 0.035, -0.40, 0.05), (s * 0.06, -0.60, 0.03), (s * 0.085, -0.80, 0.0)]
        else:
            pts = [(s * 0.015, -0.26, 0.04), (s * 0.06, -0.40, 0.08), (s * 0.12, -0.58, 0.06), (s * 0.17, -0.72, 0.02)]
        ik.antenna(mb, pts, 0.006, 0.0035, (0.40, 0.30, 0.18), segs=26)


def legs(mb, rest):
    for s in (-1, 1):
        if rest:
            # standing high on long spurred legs: fore legs forward, mid out, hind legs long and back
            for y, kn, ft in ((-0.15, (0.09, -0.21, -0.02), (0.12, -0.29, -0.09)),
                              (-0.09, (0.12, -0.06, 0.00), (0.18, -0.02, -0.09)),
                              (-0.04, (0.11, 0.10, -0.01), (0.17, 0.24, -0.09))):
                h = Vector((s * 0.03, y, -0.03))
                k = Vector((s * kn[0], kn[1], kn[2]))
                a = Vector((s * ft[0], ft[1], ft[2] + 0.01))
                ik.leg(mb, [h, k, a, a + (a - k).normalized() * 0.05 + Vector((0, 0, -0.01))],
                       [0.009, 0.0075, 0.0055, 0.0035], LEG, tarsi=4, claw=False, spines=2, spine_col=(0.2, 0.14, 0.08))
        else:
            for y, d in ((-0.13, -0.04), (-0.07, 0.03), (-0.02, 0.10)):
                h = Vector((s * 0.03, y, -0.03))
                k = h + Vector((s * 0.05, d, -0.03))
                a = k + Vector((s * 0.01, 0.08, -0.03))
                ik.leg(mb, [h, k, a, a + Vector((0, 0.05, -0.005))], [0.008, 0.007, 0.005, 0.003], LEG, tarsi=4, claw=False,
                       spines=2, spine_col=(0.2, 0.14, 0.08))


def place_folded(bm, mb, mirror, hinge, roll_deg, droop_deg, toe_deg=91.5):
    """A wing folded back along the body (tip toward +y), rolled so its trailing edge rises to the
    mid-line and its leading edge runs down the flank: the caddisfly's steep roof."""
    m = (Matrix.Translation(Vector(hinge))
         @ Matrix.Rotation(math.radians(-droop_deg), 4, "X")
         @ Matrix.Rotation(math.radians(roll_deg), 4, "Y")
         @ Matrix.Rotation(math.radians(toe_deg), 4, "Z"))
    if mirror:
        m = Matrix.Scale(-1, 4, Vector((1, 0, 0))) @ m
    nh.transform(bm, m)
    if mirror:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    mb.add(bm, None, smooth=False)


def build():
    """At rest (the map's sitting swarm): forewings folded over the body like a steep roof, reaching
    a third of the body length past the abdomen; the hindwings folded under them."""
    mb = nh.MeshBuilder()
    mb.add(ik.body(BODY_REST, sides=14), ik.shade(BODY, 0.35))
    head(mb, True)
    legs(mb, True)
    for mirror in (False, True):
        # the costa (leading edge) hinges low on the flank; the wing rolls up so its trailing edge
        # meets its partner's on the mid-line: a steep roof
        place_folded(hind_wing(0.66), mb, mirror, hinge=(0.085, -0.09, -0.02), roll_deg=66, droop_deg=5)
        place_folded(fore_wing(0.80), mb, mirror, hinge=(0.10, -0.16, -0.025), roll_deg=63 + 0.5 * mirror, droop_deg=6)
    return ik.ground_finish(mb, "GreatRedSedge", hip=-0.03, roughness=0.7)


def build_flight():
    mb = nh.MeshBuilder()
    mb.add(ik.body(BODY_FLIGHT, sides=12), ik.shade(BODY, 0.35))
    head(mb, False)
    legs(mb, False)
    ik.place_wing(mb, lambda: fore_wing(0.80), hinge=(0.04, -0.13, 0.04), sweep=10, lift=6)
    ik.place_wing(mb, lambda: hind_wing(0.66), hinge=(0.035, -0.06, 0.03), sweep=28, lift=4)
    return ik.flier_finish(mb, "GreatRedSedgeFlight", roughness=0.7)


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, "GreatRedSedgeFlight", **ik.FLIER_VIEWS)
    else:
        nh.run(build, "GreatRedSedge", **ik.GROUND_VIEWS)
