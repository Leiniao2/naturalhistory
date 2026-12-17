"""
Procedural Aethiocarenus burmanicus (mid-Cretaceous Burmese amber, order Aethiocarenodea)
walking, for map colonies.

A tiny, flat insect 4-5 mm long with a head unlike any other insect's: flat, and seen from
above a right-angled triangle whose point sits on a long thin neck and whose broad
hypotenuse faces forward, its two outer corners carrying the bulging eyes (so it could look
behind), the long antennae springing from the front edge; a narrow flattened thorax and a long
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


def build():
    mb = nh.MeshBuilder()
    col = hk.seg_col(BODY, EDGE, -0.10, 0.45, 9, edge_frac=0.18, gloss=0.5)
    # narrow flat thorax (long pronotum, slight waist) and a long flat abdomen
    mb.add(ik.body([(0, -0.22, BASE + 0.03, 0.0, 0.0), (0, -0.215, BASE + 0.032, 0.035, 0.02),
                    (0, -0.17, BASE + 0.036, 0.048, 0.026), (0, -0.115, BASE + 0.036, 0.044, 0.025),
                    (0, -0.08, BASE + 0.037, 0.058, 0.028), (0, -0.01, BASE + 0.037, 0.064, 0.029),
                    (0, 0.03, BASE + 0.036, 0.06, 0.027),
                    # broad oval abdomen, widest at ~2/3 (0.23 of body length wide: Poinar photo)
                    (0, 0.10, BASE + 0.037, 0.088, 0.031), (0, 0.24, BASE + 0.037, 0.108, 0.034),
                    (0, 0.34, BASE + 0.036, 0.096, 0.031), (0, 0.42, BASE + 0.035, 0.055, 0.022),
                    (0, 0.455, BASE + 0.035, 0.0, 0.0)],
                   sides=16, power=2.2, steps=6), col)
    # long thin neck (with its glands) running forward to the point of the head
    # (short in the dorsal photo: ~0.04 of body length)
    mb.add(nh.tube([(0, -0.20, BASE + 0.034), (0, -0.23, BASE + 0.042), (0, -0.26, BASE + 0.052)],
                   [0.022, 0.018, 0.018], sides=10), ik.shade(BODY, 0.3))
    # the head: flat, seen from above a right-angled triangle with its point on the neck
    # and the broad hypotenuse in front; the bulging eyes sit on its two outer corners.
    hz = BASE + 0.066
    W = 0.15
    D = 0.04  # head moved back onto the short neck
    mb.add(ik.body([(0, -0.478 + D, hz, 0.0, 0.0), (0, -0.475 + D, hz, 0.11, 0.014),
                    (0, -0.465 + D, hz, 0.145, 0.024), (0, -0.445 + D, hz, 0.15, 0.028),
                    (0, -0.40 + D, hz, 0.132, 0.03), (0, -0.35 + D, hz - 0.004, 0.085, 0.027),
                    (0, -0.31 + D, hz - 0.008, 0.025, 0.018), (0, -0.295 + D, hz - 0.01, 0.0, 0.0)],
                   sides=16, power=2.4, steps=4), ik.shade(HEAD, 0.4, power=8))
    hc = Vector((0, -0.45 + D, hz))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * (W - 0.008), hc.y + 0.002, hz + 0.008), (0.036, 0.042, 0.034), EYE, (0.7, 0.6, 0.5))
        # long thin antennae, about half the body length
        ik.antenna(mb, [(s * 0.035, hc.y - 0.02, hz + 0.01), (s * 0.10, hc.y - 0.17, hz + 0.05),
                        (s * 0.20, hc.y - 0.32, hz + 0.05), (s * 0.28, hc.y - 0.42, hz + 0.03)], 0.006, 0.003, LEG, segs=18)
        # short, nearly straight, slightly diverging setose cerci (~0.11 of body length)
        hk.filament(mb, [(s * 0.02, 0.44, BASE + 0.035), (s * 0.03, 0.49, BASE + 0.037), (s * 0.04, 0.54, BASE + 0.037)],
                    0.008, 0.004, LEG, segs=12)
    # mouthparts under the front edge of the head
    mb.add(nh.uv_ellipsoid((0, hc.y - 0.02, hz - 0.03), (0.03, 0.02, 0.014), 8, 6), EDGE)
    feet = hk.six_legs(mb, [
        ((0.04, -0.17), (0.14, -0.20, BASE + 0.07), (0.20, -0.26, 0.03), (0.22, -0.30), 0),
        ((0.05, -0.08), (0.18, -0.05, BASE + 0.08), (0.25, 0.03, 0.03), (0.27, 0.07), 1),
        ((0.05, 0.0), (0.18, 0.18, BASE + 0.08), (0.24, 0.34, 0.03), (0.25, 0.42), 2),
    ], HIP, LEG, radii=(0.012, 0.01, 0.007, 0.004), tarsi=3)
    return ik.ground_finish(mb, "Aethiocarenus", HIP, roughness=0.4, feet=feet)


if __name__ == "__main__":
    nh.run(build, "Aethiocarenus", **ik.GROUND_VIEWS)
