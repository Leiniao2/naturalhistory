"""
Procedural Panorpa communis (common scorpionfly, male, Europe) in flight, for map swarms.

A slender insect about 1.5-2 cm long with a 3 cm wingspan. The head is drawn down into a
long yellow-brown beak (rostrum) with chewing jaws at its tip; the body is shiny black with
yellow sides; the four narrow, clear wings are boldly spotted and banded black. The male
carries the end of his abdomen curled up over his back like a scorpion's tail, ending in a
swollen red genital bulb - harmless. It scavenges dead insects, even from spiders' webs.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/panorpa_communis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CommonScorpionfly.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

BLACK = (0.05, 0.04, 0.03)
YELLOW = (0.85, 0.66, 0.15)
HEAD = (0.70, 0.40, 0.12)        # orange-brown head and beak
RED = (0.82, 0.30, 0.08)         # the orange-red genital bulb
TAILSEG = (0.55, 0.25, 0.08)
MEMBRANE = (0.80, 0.80, 0.75)    # clear, see-through (nh_model.WING_ALPHA); the spots opaque
VEIN = (0.14, 0.11, 0.08)
SPOT = (0.08, 0.06, 0.05)

# Panorpa communis forewing pattern (u along the span 0 root .. 1 tip, v across the chord
# 0 front .. 1 hind): a few small basal spots, a broken band across the middle, the dark
# pterostigma band forking toward the hind margin, and a broad dark apical band with a
# clear tip spot
SPOTS = [(0.18, 0.25, 0.035, 0.12), (0.22, 0.75, 0.03, 0.10), (0.42, 0.20, 0.035, 0.16),
         (0.46, 0.62, 0.03, 0.14), (0.40, 0.92, 0.03, 0.08)]


def wing_col(u, v):
    for cu, cv, ru, rv in SPOTS:
        if ((u - cu) / ru) ** 2 + ((v - cv) / rv) ** 2 < 1.0:
            return SPOT
    # pterostigma band, slanting back and forking
    if abs(u - 0.64 - 0.06 * v) < 0.045:
        return SPOT
    if v > 0.45 and abs(u - 0.70 - 0.16 * (v - 0.45)) < 0.03:
        return SPOT
    # apical band with a pale spot near the very tip
    if 0.80 < u < 0.93 and not (u > 0.86 and 0.3 < v < 0.6):
        return SPOT
    return MEMBRANE


def spot(u, v):
    return wing_col(u, v) == SPOT


# long veins forking toward the tip and a sprinkling of crossveins
FORE_VEINS = dict(n_long=7, forks=0.7, cross=0.09, open_cells=3.0, depth=0, wobble=0.010, samples=36)
HIND_VEINS = dict(FORE_VEINS, n_long=6)


def build():
    mb = nh.MeshBuilder()
    blk = ik.shade(BLACK, 0.6, power=12)
    yel = ik.shade(YELLOW, 0.3)

    def body_col(co, n):
        if co.y < -0.06:                                   # thorax: yellow, black down the back
            return blk(co, n) if (n.z > 0.6 and abs(co.x) < 0.018) else yel(co, n)
        if n.z < 0.2 or (co.y * 30.0) % 1.0 < 0.18:       # abdomen: black above, yellow sides, seams
            return yel(co, n)
        return blk(co, n)
    mb.add(ik.body([(0, -0.20, 0.02, 0.0, 0.0), (0, -0.19, 0.02, 0.026, 0.032), (0, -0.12, 0.02, 0.04, 0.046),
                    (0, -0.04, 0.012, 0.036, 0.04), (0, 0.08, 0.004, 0.032, 0.032), (0, 0.18, 0.012, 0.026, 0.026),
                    (0, 0.24, 0.026, 0.018, 0.018)], sides=16), body_col)
    # the male's upturned tail: segments 6-8 slender, curving up and forward over the back,
    # ending in the big swollen orange-red genital bulb with its small hooked claspers
    tail = [Vector((0, 0.23, 0.026)), Vector((0, 0.275, 0.042)), Vector((0, 0.31, 0.072)),
            Vector((0, 0.325, 0.105))]
    mb.add(kit.limb(tail, [0.018, 0.015, 0.0135, 0.014], sides=10), ik.shade(TAILSEG, 0.4))
    bulb_c = Vector((0, 0.318, 0.142))
    mb.add(nh.uv_ellipsoid(bulb_c, (0.034, 0.042, 0.046), 16, 10), ik.shade(RED, 0.5))
    for s in (-1, 1):
        mb.add(kit.limb([bulb_c + Vector((s * 0.01, -0.03, 0.02)), bulb_c + Vector((s * 0.012, -0.055, 0.012)),
                         bulb_c + Vector((s * 0.006, -0.06, -0.005))], [0.006, 0.004, 0.001], sides=5), TAILSEG)
    # head: orange-brown, big dark eyes, drawn down into a long beak with jaws at the tip
    hd = ik.shade(HEAD, 0.35)
    mb.add(nh.uv_ellipsoid((0, -0.22, 0.02), (0.032, 0.028, 0.034), 14, 10), hd)
    beak = [Vector((0, -0.235, 0.0)), Vector((0, -0.255, -0.05)), Vector((0, -0.27, -0.11)), Vector((0, -0.272, -0.15))]
    mb.add(kit.limb(beak, [0.02, 0.015, 0.012, 0.009], sides=10), ik.shade((0.78, 0.50, 0.18), 0.35))
    for s in (-1, 1):
        mb.add(kit.cone((s * 0.005, -0.272, -0.148), (-s * 0.004, -0.28, -0.168), 0.005, sides=5), BLACK)  # mandibles
        ik.compound_eye(mb, (s * 0.03, -0.225, 0.03), (0.019, 0.021, 0.024), (0.12, 0.09, 0.07))
        # long thread antennae, about as long as the body
        ik.antenna(mb, [(s * 0.01, -0.245, 0.05), (s * 0.05, -0.34, 0.11), (s * 0.11, -0.46, 0.15),
                        (s * 0.17, -0.58, 0.15)], 0.0045, 0.0025, BLACK, segs=20)
        # long, slender yellow legs hanging down and back in flight
        for y, d, L in ((-0.15, -0.02, 0.9), (-0.10, 0.03, 1.0), (-0.05, 0.08, 1.15)):
            h = Vector((s * 0.026, y, -0.025))
            k = h + Vector((s * 0.05, d * L, -0.06 * L))
            a = k + Vector((s * 0.012, 0.08 * L, -0.07 * L))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.05 * L, -0.015))], [0.0065, 0.0055, 0.0045, 0.0025], YELLOW,
                   tarsi=5, claw=True)
    ik.place_wing(mb, lambda: ik.wing(0.42, ik.ellipse_chord(0.10, offset=0.3, tip_round=0.35, root=0.4), wing_col,
                                      nu=36, nv=7, thickness=0.004, clear=True, solid=spot, vein_col=VEIN,
                                      vein_w=0.0016, venation=FORE_VEINS, seed=121),
                  hinge=(0.025, -0.11, 0.04), sweep=-2, lift=8)
    ik.place_wing(mb, lambda: ik.wing(0.40, ik.ellipse_chord(0.095, offset=0.3, tip_round=0.35, root=0.4), wing_col,
                                      nu=36, nv=7, thickness=0.004, clear=True, solid=spot, vein_col=VEIN,
                                      vein_w=0.0016, venation=HIND_VEINS, seed=122),
                  hinge=(0.025, -0.04, 0.035), sweep=16, lift=6)
    return ik.flier_finish(mb, "CommonScorpionfly", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "CommonScorpionfly", **ik.FLIER_VIEWS)
