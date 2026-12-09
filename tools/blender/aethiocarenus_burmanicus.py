"""
Procedural Aethiocarenus burmanicus (mid-Cretaceous Burmese amber, order Aethiocarenodea)
walking, for map colonies.

A tiny, flat insect 4-5 mm long with a head unlike any other insect's: a flat, upright
triangle (point down, at the mouth) on a long thin neck, its two upper corners carrying the
bulging eyes, the antennae springing from the face; a narrow flattened thorax and a long
slender, flattened abdomen, and long thin legs. Amber-brown, the head darker.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/aethiocarenus_burmanicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Aethiocarenus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.55, 0.36, 0.16)
EDGE = (0.36, 0.22, 0.09)
HEAD = (0.38, 0.24, 0.10)
LEG = (0.62, 0.45, 0.24)
EYE = (0.12, 0.08, 0.05)
BASE = 0.08
HIP = BASE + 0.015


def head_panel(cy, cz, w, h, depth):
    """Upright inverted triangle (rounded corners) in the XZ plane, centred at (0, cy, cz)."""
    pts = []
    corners = [(-w, h * 0.5), (w, h * 0.5), (0, -h * 0.5)]
    for i, (ax, az) in enumerate(corners):
        bx, bz = corners[(i + 1) % 3]
        for k in range(6):
            t = 0.12 + 0.76 * k / 5
            pts.append((ax + (bx - ax) * t, az + (bz - az) * t, 0))
    bm = nh.flat_panel(pts, depth)
    # bevel-ish: slight bulge isn't needed at map scale; stand it upright facing -Y
    nh.transform(bm, Matrix.Translation(Vector((0, cy, cz))) @ Matrix.Rotation(math.radians(90), 4, "X"))
    return bm


def build():
    mb = nh.MeshBuilder()
    col = hk.seg_col(BODY, EDGE, -0.10, 0.45, 9, edge_frac=0.18, gloss=0.5)
    # narrow flat thorax and long flat abdomen
    mb.add(ik.body([(0, -0.22, BASE + 0.03, 0.0, 0.0), (0, -0.21, BASE + 0.03, 0.05, 0.022),
                    (0, -0.14, BASE + 0.035, 0.065, 0.028), (0, -0.04, BASE + 0.035, 0.07, 0.028),
                    (0, 0.12, BASE + 0.035, 0.085, 0.03), (0, 0.32, BASE + 0.035, 0.07, 0.026),
                    (0, 0.44, BASE + 0.035, 0.035, 0.018), (0, 0.48, BASE + 0.035, 0.0, 0.0)],
                   sides=14, power=2.4, steps=6), col)
    # long thin neck rising to the head
    mb.add(nh.tube([(0, -0.20, BASE + 0.035), (0, -0.26, BASE + 0.06), (0, -0.31, BASE + 0.09)], [0.022, 0.016, 0.016], sides=8),
           ik.shade(BODY, 0.3))
    # the triangular head, point down, eyes at its upper corners
    hc = Vector((0, -0.33, BASE + 0.12))
    W, H = 0.15, 0.17
    mb.add(head_panel(hc.y, hc.z, W, H, 0.045), ik.shade(HEAD, 0.4, power=8))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * (W - 0.02), hc.y - 0.005, hc.z + H * 0.5 - 0.02), (0.035, 0.032, 0.035), EYE, (0.7, 0.6, 0.5))
        ik.antenna(mb, [(s * 0.025, hc.y - 0.03, hc.z + 0.01), (s * 0.06, hc.y - 0.12, hc.z + 0.06),
                        (s * 0.10, hc.y - 0.22, hc.z + 0.05)], 0.006, 0.003, LEG, segs=12)
        # short cerci
        hk.filament(mb, [(s * 0.01, 0.47, BASE + 0.035), (s * 0.04, 0.53, BASE + 0.04), (s * 0.06, 0.56, BASE + 0.04)],
                    0.006, 0.003, LEG, segs=5)
    # mouthparts at the point of the head
    mb.add(nh.uv_ellipsoid((0, hc.y - 0.01, hc.z - H * 0.5 + 0.01), (0.02, 0.02, 0.02), 8, 6), EDGE)
    feet = hk.six_legs(mb, [
        ((0.04, -0.17), (0.14, -0.20, BASE + 0.07), (0.20, -0.26, 0.03), (0.22, -0.30), 0),
        ((0.05, -0.08), (0.18, -0.05, BASE + 0.08), (0.25, 0.03, 0.03), (0.27, 0.07), 1),
        ((0.05, 0.0), (0.18, 0.18, BASE + 0.08), (0.24, 0.34, 0.03), (0.25, 0.42), 2),
    ], HIP, LEG, radii=(0.012, 0.01, 0.007, 0.004), tarsi=3)
    return ik.ground_finish(mb, "Aethiocarenus", HIP, roughness=0.4, feet=feet)


if __name__ == "__main__":
    nh.run(build, "Aethiocarenus", **ik.GROUND_VIEWS)
