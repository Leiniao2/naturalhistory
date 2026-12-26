"""
Procedural Cathaymyrus diadexus (Chengjiang early chordate, Lower Cambrian, a couple of cm).

A slender, segmented swimmer predating Pikaia by about ten million years: a laterally
flattened, lanceolate body with zigzag (chevron) muscle blocks along the flanks, a dark
notochord line, and faint paired structures near the front read as early gill slits. No
head differentiation is preserved, so the front end is simply blunt and rounded. Pale
translucent tan. Faces -Y, pivot at the body centre (Swim). Straight along Y so the map's
body wave can bend it.

Output: Assets/Resources/Models/Species/CathaymyrusDiadexus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402

BACK = (0.64, 0.60, 0.50)
BELLY = (0.88, 0.84, 0.74)
MYOMERE = (0.46, 0.42, 0.34)
CORD = (0.40, 0.34, 0.42)
GILL = (0.56, 0.30, 0.30)


def half_depth(t):
    u = min(1.0, max(0.0, t))
    return 0.055 * math.sin(math.pi * u) ** 0.9 + 0.004 * (1.0 - t)


def build():
    mb = nh.MeshBuilder()
    n = 160
    pts, radii = [], []
    for i in range(n + 1):
        t = i / n
        pts.append((0.0, -0.5 + t, 0.0))
        radii.append(half_depth(t))
    radii[-1] = 0.0
    radii[0] = radii[0] * 0.7

    def col(co, nrm):
        t = co.y + 0.5
        h = max(half_depth(t), 1e-3)
        zr = co.z / h
        c = nh.lerp(BELLY, BACK, nh.smoothstep(-0.5, 0.4, zr))
        if 0.08 < t < 0.96:
            ph = co.y / 0.016
            band = nh.smoothstep(0.55, 1.0, 0.5 + 0.5 * math.cos(ph * math.tau))
            c = nh.lerp(c, MYOMERE, 0.5 * band)
            c = nh.lerp(c, CORD, 0.45 * math.exp(-((zr - 0.3) / 0.1) ** 2))
        return c

    mb.add(nh.tube(pts, radii, sides=16, scale_xy=(0.34, 1.0)), col)
    # faint paired gill-slit marks just behind the blunt front
    for k in range(6):
        y = -0.46 + k * 0.012
        t = y + 0.5
        h = half_depth(t)
        for s in (-1, 1):
            p = (s * 0.26 * h, y, 0.1 * h)
            mb.add(nh.ellipsoid(p, (0.012, 0.004, 0.02), subdivisions=1), GILL)
    return ec.centre(mb.to_object("CathaymyrusDiadexus", roughness=0.35))


if __name__ == "__main__":
    ec.export(build, "CathaymyrusDiadexus")
