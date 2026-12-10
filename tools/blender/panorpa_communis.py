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
RED = (0.75, 0.18, 0.06)
MEMBRANE = (0.80, 0.80, 0.75)    # clear, see-through (nh_model.WING_ALPHA); the spots opaque
VEIN = (0.14, 0.11, 0.08)
SPOT = (0.08, 0.06, 0.05)


def wing_col(u, v):
    for b, w in ((0.30, 0.04), (0.55, 0.06)):
        if abs(u - b - 0.08 * v) < w:
            return SPOT                                  # cross bands
    if u > 0.86:
        return SPOT                                      # dark tip
    if abs(u - 0.15) < 0.03 and v < 0.5:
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

    def body_col(co, n):
        if abs(n.x) > 0.7 and co.y < 0.15:
            return ik.shade(YELLOW, 0.3)(co, n)
        return blk(co, n)
    mb.add(ik.body([(0, -0.20, 0.02, 0.0, 0.0), (0, -0.19, 0.02, 0.03, 0.035), (0, -0.12, 0.02, 0.045, 0.05),
                    (0, -0.02, 0.01, 0.04, 0.045), (0, 0.12, 0.0, 0.035, 0.035), (0, 0.22, 0.01, 0.03, 0.03),
                    (0, 0.27, 0.03, 0.022, 0.022)], sides=12), body_col)
    # scorpion-like upturned tail with a red bulb
    tail = [Vector((0, 0.26, 0.03)), Vector((0, 0.32, 0.08)), Vector((0, 0.30, 0.15)), Vector((0, 0.24, 0.18))]
    mb.add(kit.limb(tail, [0.022, 0.016, 0.014, 0.014], sides=8), blk)
    mb.add(nh.uv_ellipsoid((0, 0.22, 0.185), (0.03, 0.035, 0.028), 10, 8), ik.shade(RED, 0.5))
    mb.add(kit.cone((0, 0.19, 0.19), (0, 0.16, 0.175), 0.01, sides=5), RED)
    # head with a long downward beak
    mb.add(nh.uv_ellipsoid((0, -0.22, 0.02), (0.035, 0.03, 0.035), 10, 8), blk)
    beak = [Vector((0, -0.24, 0.0)), Vector((0, -0.28, -0.04)), Vector((0, -0.30, -0.10))]
    mb.add(kit.limb(beak, [0.022, 0.016, 0.01], sides=8), ik.shade((0.70, 0.45, 0.15), 0.35))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.032, -0.225, 0.03), (0.02, 0.02, 0.022), (0.10, 0.08, 0.06))
        ik.antenna(mb, [(s * 0.012, -0.25, 0.05), (s * 0.05, -0.34, 0.10), (s * 0.10, -0.45, 0.12)], 0.004, 0.003, BLACK, segs=14)
        for y, d in ((-0.13, -0.04), (-0.08, 0.02), (-0.03, 0.07)):
            h = Vector((s * 0.03, y, -0.03))
            k = h + Vector((s * 0.05, d, -0.04))
            a = k + Vector((s * 0.01, 0.05, -0.05))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.03, -0.01))], [0.007, 0.006, 0.005, 0.003], YELLOW, tarsi=3, claw=False)
    ik.place_wing(mb, lambda: ik.wing(0.42, ik.ellipse_chord(0.10, offset=0.3, tip_round=0.3, root=0.4), wing_col,
                                      nu=30, nv=6, thickness=0.004, clear=True, solid=spot, vein_col=VEIN,
                                      vein_w=0.0016, venation=FORE_VEINS, seed=121),
                  hinge=(0.03, -0.10, 0.04), sweep=-2, lift=8)
    ik.place_wing(mb, lambda: ik.wing(0.40, ik.ellipse_chord(0.095, offset=0.3, tip_round=0.3, root=0.4), wing_col,
                                      nu=30, nv=6, thickness=0.004, clear=True, solid=spot, vein_col=VEIN,
                                      vein_w=0.0016, venation=HIND_VEINS, seed=122),
                  hinge=(0.03, -0.03, 0.035), sweep=16, lift=6)
    return ik.flier_finish(mb, "CommonScorpionfly", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "CommonScorpionfly", **ik.FLIER_VIEWS)
