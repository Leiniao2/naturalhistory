"""
Procedural Phryganea grandis (great red sedge, Europe's largest caddisfly) in flight, for map
swarms. A moth-like insect about 2-2.5 cm long with a 4-6 cm wingspan; the forewings are hairy,
grey-brown and mottled with a dark stripe along the middle (bold in females), the hindwings
paler and broader. Long thread antennae as long as the body, long spurred legs, no tongue.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/phryganea_grandis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GreatRedSedge.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

BODY = (0.28, 0.20, 0.13)
FORE = (0.55, 0.44, 0.33)
DARK = (0.16, 0.11, 0.07)
HIND = (0.72, 0.64, 0.52)
LEG = (0.55, 0.40, 0.25)


def fore_col(u, v):
    if abs(v - 0.5) < 0.13 and 0.12 < u < 0.9:
        return DARK                                   # dark central streak
    m = noise.noise(Vector((u * 9, v * 5, 0.3)))
    c = ik.darker(FORE, 1.0 + 0.5 * m)
    if v > 0.9 or u > 0.96:
        c = nh.lerp(c, (0.85, 0.78, 0.65), 0.5)       # pale hair fringe
    return c


def hind_col(u, v):
    c = HIND
    if v > 0.88:
        c = nh.lerp(c, (0.88, 0.82, 0.72), 0.6)
    return ik.darker(c, 1.0 - 0.25 * u)


def build():
    mb = nh.MeshBuilder()
    bc = ik.shade(BODY, 0.35)
    mb.add(ik.body([(0, -0.20, 0.01, 0.0, 0.0), (0, -0.19, 0.01, 0.04, 0.04), (0, -0.10, 0.01, 0.06, 0.06),
                    (0, 0.0, 0.0, 0.05, 0.05), (0, 0.15, -0.01, 0.045, 0.04), (0, 0.30, -0.02, 0.03, 0.03),
                    (0, 0.36, -0.02, 0.0, 0.0)], sides=12), bc)
    mb.add(nh.uv_ellipsoid((0, -0.23, 0.01), (0.04, 0.035, 0.038), 10, 8), ik.shade((0.40, 0.28, 0.16), 0.3))
    # hairy palps under the head
    for s in (-1, 1):
        mb.add(kit.limb([(s * 0.015, -0.26, -0.01), (s * 0.02, -0.29, -0.02), (s * 0.02, -0.31, 0.0)], [0.009, 0.008, 0.005], sides=5),
               ik.shade(BODY, 0.2))
        ik.compound_eye(mb, (s * 0.035, -0.235, 0.02), (0.02, 0.022, 0.024), (0.05, 0.04, 0.03))
        ik.antenna(mb, [(s * 0.015, -0.26, 0.04), (s * 0.06, -0.40, 0.08), (s * 0.12, -0.58, 0.06), (s * 0.17, -0.72, 0.02)],
                   0.006, 0.004, (0.40, 0.30, 0.18), segs=22)
        for y, d in ((-0.13, -0.04), (-0.07, 0.03), (-0.02, 0.10)):
            h = Vector((s * 0.03, y, -0.03))
            k = h + Vector((s * 0.05, d, -0.03))
            a = k + Vector((s * 0.01, 0.08, -0.03))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.05, -0.005))], [0.008, 0.007, 0.005, 0.003], LEG, tarsi=4, claw=False,
                   spines=2, spine_col=(0.2, 0.14, 0.08))
    # hairy, opaque wings: a caddisfly's long, forking veins with few crossveins, fine and only a
    # little darker than the hairs, so they show faintly through the mottling
    fore_veins = dict(n_long=7, forks=0.8, cross=0.12, open_cells=99.0, depth=0, wobble=0.010, samples=40)
    hind_veins = dict(n_long=8, forks=0.6, cross=0.16, open_cells=99.0, depth=0, wobble=0.010, samples=36)
    ik.place_wing(mb, lambda: ik.wing(0.62, ik.ellipse_chord(0.18, offset=0.25, tip_round=0.25, root=0.35, skew=0.4), fore_col,
                                      nu=20, nv=8, vein_col=(0.34, 0.28, 0.22), vein_w=0.0017, thickness=0.006,
                                      venation=fore_veins, seed=71),
                  hinge=(0.04, -0.13, 0.04), sweep=10, lift=6)
    ik.place_wing(mb, lambda: ik.wing(0.52, ik.ellipse_chord(0.22, offset=0.2, tip_round=0.35, root=0.3, skew=0.2), hind_col,
                                      nu=16, nv=6, thickness=0.005, vein_col=(0.52, 0.46, 0.38), vein_w=0.0014,
                                      venation=hind_veins, seed=72),
                  hinge=(0.035, -0.06, 0.03), sweep=28, lift=4)
    return ik.flier_finish(mb, "GreatRedSedge", roughness=0.7)


if __name__ == "__main__":
    nh.run(build, "GreatRedSedge", **ik.FLIER_VIEWS)
