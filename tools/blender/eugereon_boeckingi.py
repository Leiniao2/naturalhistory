"""
Procedural Eugereon boeckingi (Early Permian of the Saar-Nahe Basin, Germany; a
palaeodictyopteran insect) for map colonies (Swarm style).

Its hallmark is a very long, slender sucking beak, over 3 cm, held down and back under the
body, on a small head with long antennae. Small prothoracic winglets sit in front of two pairs
of long, rather narrow wings held flat out: a see-through amber-brown membrane
(nh_model.WING_ALPHA) with smoky tips and a dense, irregular archaic vein net (nh_venation:
forking long veins, uneven crossveins, small cells). Long forelegs reach forward; slim ringed abdomen with two cerci.
Faces -Y, pivot at the body centre (flier).

Output: Assets/Resources/Models/Species/Eugereon.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402

BODY = (0.20, 0.14, 0.09)
RING = (0.48, 0.34, 0.18)
BEAK = (0.12, 0.08, 0.05)
WING = (0.62, 0.50, 0.36)        # amber-brown, smoky, see-through
ROOT = (0.35, 0.24, 0.14)
VEIN = (0.16, 0.10, 0.06)
TIP = (0.18, 0.12, 0.08)
VENATION = dict(preset="net", n_long=9, forks=0.8, cross=0.034, open_cells=2.6, depth=2)


def wcol(u, v):
    c = nh.lerp(ROOT, WING, nh.smoothstep(0.0, 0.2, u))
    return nh.lerp(c, TIP, nh.smoothstep(0.72, 0.95, u) * 0.7)


def build():
    mb = nh.MeshBuilder()
    r = 0.05
    parts = [
        (nh.ellipsoid((0, -0.30, 0.0), (0.036, 0.035, 0.034), 2), BODY),                    # small head
        (nh.uv_ellipsoid((0, -0.245, 0.0), (0.034, 0.032, 0.035), 12, 8), BODY),            # prothorax
        (nh.uv_ellipsoid((0, -0.15, 0.0), (r * 1.3, 0.085, r * 1.25), 14, 10), k.shade(BODY)),  # thorax
    ] + k.abdomen(-0.07, 0.40, r * 1.05, r * 0.45, n=10, cols=(BODY, RING))
    k.segs(mb, parts, voxel=0.008, max_tris=3000)
    k.eyes(mb, 0.03, -0.31, 0.012, 0.016)
    # the long beak: from under the head, down and back between the legs
    k.tube_col(mb, [(0, -0.33, -0.02), (0, -0.36, -0.08), (0, -0.37, -0.15), (0, -0.35, -0.22), (0, -0.31, -0.27)],
               [0.016, 0.014, 0.012, 0.009, 0.0], k.shade(BEAK, 0.5), sides=6)
    for s in (-1, 1):
        k.antenna(mb, (s * 0.015, -0.33, 0.02), (s * 0.3, -1.0, 0.25), 0.30, 0.005, BODY, curl=0.1)
        # cerci
        k.tube_col(mb, [(s * 0.008, 0.40, 0.0), (s * 0.05, 0.62, 0.02), (s * 0.10, 0.80, 0.03)], [0.006, 0.004, 0.0],
                   BODY, sides=4)
        # long forelegs reaching forward, shorter mid and hind legs folded
        k.tube_col(mb, [(s * 0.025, -0.24, -0.03), (s * 0.08, -0.30, -0.06), (s * 0.07, -0.40, -0.07),
                        (s * 0.05, -0.47, -0.09)], [0.009, 0.008, 0.006, 0.003], BODY, sides=5)
        for y in (-0.17, -0.11):
            k.tube_col(mb, [(s * 0.03, y, -0.035), (s * 0.08, y + 0.01, -0.07), (s * 0.07, y + 0.07, -0.11)],
                       [0.008, 0.007, 0.003], BODY, sides=5)
        # wings: forewing narrower, hind wing broader at the base
        veined = dict(clear=True, venation=VENATION, vein_col=VEIN, vein_w=0.0014, th=0.0035, max_cross=130, nu=20,
                      nv=5)
        mb.add(k.wing((0.04, -0.215, 0.015), 0.95, k.round_chord(0.06, 0.15, 0.4, 0.35), wcol,
                      lead_fn=lambda u: 0.015 * u, sx=s, seed=1 + 2 * (s > 0), **veined), smooth=False)
        mb.add(k.wing((0.04, -0.14, 0.01), 0.88, k.round_chord(0.10, 0.18, 0.3, 0.35), wcol,
                      lead_fn=lambda u: 0.05 * u, sx=s, seed=2 + 2 * (s > 0), **veined), smooth=False)
        # small prothoracic winglet
        mb.add(k.wing((0.03, -0.265, 0.02), 0.09, lambda u: 0.045 * (1 - 0.5 * u), lambda u, v: ROOT, nu=3, nv=2,
                      lead_fn=lambda u: 0.02 * u, sx=s), smooth=False)
    return k.finish_flier(mb, "Eugereon", half_body=0.05)


if __name__ == "__main__":
    nh.run(build, "Eugereon", background=(0.20, 0.28, 0.18), views=((35, 30), (0, 80), (-90, 8)))
