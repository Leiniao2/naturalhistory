"""
Procedural Yunnanozoon lividum (Chengjiang possible early chordate, a few cm).

A small, laterally flattened, leaf-shaped swimmer: a deep body tapering to both ends,
a low segmented dorsal fin-fold along the back marked by a row of rectangular blocks,
zig-zag muscle blocks down the flanks, a short snout and paired dark gill arches in the
lower front. Bluish grey-green with darker banding. Swim style (undulates): pivot at
the body centre, faces -Y.

Output: Assets/Resources/Models/Species/Yunnanozoon.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.66, 0.62, 0.52)
BAND = (0.44, 0.40, 0.32)
BELLY = (0.86, 0.82, 0.70)
PHARYNX = (0.76, 0.72, 0.62)
ARCH = (0.30, 0.24, 0.26)
GUT = (0.46, 0.36, 0.28)


def top(t):
    """Dorsal outline (head t=0 -> tail t=1): low pharyngeal region, then the tall arched
    segmented dorsal unit peaking at ~60% length, falling to a pointed posterior projection
    (Tian et al. 2022 Science; Mussini et al. 2024; fossils RCCBYU 10310, YKLP 13005)."""
    if t < 0.62:
        return 0.045 + 0.095 * nh.smoothstep(0.2, 0.62, t) ** 1.2
    u = (t - 0.62) / 0.38
    return -0.06 + 0.20 * math.cos(math.pi / 2 * u) ** 0.85


def bottom(t):
    return -0.08 + 0.02 * nh.smoothstep(0.55, 1.0, t)


def build():
    mb = nh.MeshBuilder()
    L = 1.0
    n = 120
    pts, radii = [], []
    for i in range(n + 1):
        t = i / n
        tp, bt = top(t), bottom(t)
        hh = 0.5 * (tp - bt) * (0.45 + 0.55 * nh.smoothstep(0.0, 0.06, t) ** 0.5)
        pts.append((0.0, -0.5 + t * L, 0.5 * (tp + bt)))
        radii.append(hh)
    radii[0] = 0.02
    radii[-1] = 0.0

    def col(co, nrm):
        t = co.y + 0.5
        tp, bt = top(t), bottom(t)
        zr = (co.z - 0.5 * (tp + bt)) / max(1e-3, 0.5 * (tp - bt))
        c = nh.lerp(BELLY, BODY, nh.smoothstep(-0.7, 0.0, zr))
        if t < 0.4:
            c = nh.lerp(c, PHARYNX, 0.5 * nh.smoothstep(0.42, 0.3, t))
            # gill (filamentous) arches seen through the pharynx wall
            ph = (t - 0.07) / 0.045
            if 0.0 < ph < 7.0 and zr < 0.75:
                c = nh.lerp(c, ARCH, 0.75 * nh.smoothstep(0.25, 0.0, abs(ph - round(ph) - 0.0)))
        if t > 0.22 and zr > -0.45:
            # dorsal repetitive units (segments), ~25 vertical bands
            ph = (t - 0.22) / 0.031
            c = nh.lerp(c, BAND, 0.6 * nh.smoothstep(0.2, 0.0, abs(ph - round(ph))))
        c = nh.lerp(c, GUT, 0.4 * math.exp(-((zr + 0.55) / 0.12) ** 2) * nh.smoothstep(0.3, 0.4, t) * nh.smoothstep(0.98, 0.85, t))
        return c

    mb.add(nh.tube(pts, radii, sides=18, scale_xy=(0.36, 1.0)), col)
    # seven paired gill arches, slightly raised on the flanks of the pharynx
    for k in range(7):
        t = 0.07 + k * 0.045
        y = -0.5 + t
        tp, bt = top(t), bottom(t)
        zc, hh = 0.5 * (tp + bt), 0.5 * (tp - bt)
        for s in (-1, 1):
            arc = []
            for j in range(6):
                a = -0.75 + 1.4 * j / 5
                z = zc + hh * a
                x = s * (0.36 * hh * math.sqrt(max(0.0, 1 - a * a)) + 0.002)
                arc.append((x, y + 0.012 * a, z))
            mb.add(nh.tube(arc, [0.004] * 5 + [0.0], sides=5), ARCH)
    return ec.centre(mb.to_object("Yunnanozoon", roughness=0.4))


if __name__ == "__main__":
    ec.export(build, "Yunnanozoon")
