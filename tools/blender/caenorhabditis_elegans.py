"""
Caenorhabditis elegans, the laboratory nematode: a slender, smooth, glassy-cream worm
crawling on its side in a sinuous S-wave, blunt rounded head, long whip-like pointed tail.
Through the clear cuticle show the muscular pharynx with its two bulbs (darker amber),
the granular brown intestine along the body and a row of oval eggs in the middle of the
hermaphrodite. Drift style: pivot at the body centre, faces -Y.

Output: Assets/Resources/Models/Species/CaenorhabditisElegans.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b3_nematodes_minor_worm as wm  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

CUT = (0.90, 0.88, 0.78)
PHAR = (0.78, 0.60, 0.36)
GUT = (0.56, 0.42, 0.24)
EGG = (0.74, 0.68, 0.50)
R = 0.05


def build():
    mb = nh.MeshBuilder()
    ctrl = [Vector((0.06 * math.sin(i * 1.1) + 0.2 * math.sin(i / 8 * math.tau * 1.5), -1.0 + i * 0.25, 0.0))
            for i in range(9)]

    def rad(t):
        return R * wm.taper(t, head=0.05, tail=0.22, head_min=0.45, tail_min=0.03, tail_pow=1.4)

    def col(t, co, n, k):
        c = CUT
        if t < 0.17:  # pharynx: two bulbs
            b = math.exp(-((t - 0.07) / 0.02) ** 2) + math.exp(-((t - 0.15) / 0.02) ** 2)
            c = nh.lerp(CUT, PHAR, min(1.0, 0.45 + 0.6 * b))
        elif t < 0.8:  # intestine
            g = 0.5 + 0.5 * noise.noise(co * 40)
            c = nh.lerp(CUT, GUT, (0.25 + 0.35 * g) * (0.4 + 0.6 * max(0.0, n.z)))
        if 0.36 < t < 0.62:  # the row of eggs in the uterus, seen through the cuticle as pale ovals
            e = math.cos((t - 0.36) / 0.035 * math.pi)
            if e > 0.2 and n.z > -0.2:
                c = nh.lerp(c, EGG, 0.75)
        return wm.annuli(wm.underside(c, n), k, every=2, k=0.97)
    pts, frame = wm.worm(mb, ctrl, rad, col, rings=180, sides=12)
    # eggs: painted in the colour above (the real cuticle outline stays smooth, no egg bumps)
    # mouth
    c, d, side, up = frame(0.0)
    mb.add(nh.ellipsoid(c - d * R * 0.2, (R * 0.18,) * 3, subdivisions=1), (0.40, 0.28, 0.18))
    return ec.centre(mb.to_object("CaenorhabditisElegans", roughness=0.25))


if __name__ == "__main__":
    nh.run(build, "CaenorhabditisElegans", background=(0.10, 0.12, 0.10), views=((0, 85), (35, 30)))
