"""
Procedural low-poly Arborea arborea (Ediacaran arboreomorph frond, Ediacara, South Australia).

A leaf-shaped frond on a long, cylindrical stalk anchored by a bulbous,
partly buried holdfast disc: the broad, lanceolate petalodium has a stout
central stalk running up its face and many primary branches set side by side
like the leaflets of a fern, each slanting up and out from the midline and
finely ribbed. Unlike Charnia, the stem is long and bare. Sandy rose frond,
paler branches, darker stalk and a buff holdfast.
Pivot on the seabed (Fixed). The flat face of the frond faces -Y.

Output: Assets/Resources/Models/Species/Arborea.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402

CREST = (0.88, 0.70, 0.60)
BLADE = (0.76, 0.56, 0.48)
FURROW = (0.42, 0.27, 0.24)
AXIS = (0.66, 0.46, 0.40)
STALK = (0.58, 0.42, 0.36)
DISC = (0.72, 0.62, 0.50)


def leaf(length, prim, nv=64, nu=36):
    """Petalodium: lanceolate, ~0.34 as wide as long, pointed tip, a raised rachis and ~20
    parallel, straight primary branches per side slanting up at ~45 deg from the axis
    (Royal Tyrrell C. arboreus specimen; Dunn et al. 2022 reconstruction)."""
    width = length * 0.17

    def wfn(v):
        return math.sin(math.pi * min(1.0, 0.10 + 0.90 * v)) ** 0.6 * (1.0 - 0.35 * v ** 2)

    def stripes(s, v):
        t = (v * prim - 1.3 * abs(s) ** 1.1 + (0.5 if s < 0 else 0)) % 1.0
        return 1.0 - nh.smoothstep(0.0, 0.18, min(t, 1 - t))

    def relief(s, v, front):
        edge = 1.0 - nh.smoothstep(0.8, 1.0, abs(s))
        return (0.016 * length * (1.0 - stripes(s, v)) * edge * (0.5 + 0.5 * abs(s))
                + 0.03 * length * nh.smoothstep(0.09, 0.0, abs(s)))

    def color(s, v, front):
        c = nh.lerp(CREST, BLADE, 0.25 + 0.35 * abs(s))
        c = nh.lerp(c, FURROW, stripes(s, v) * 0.8)
        return nh.lerp(c, AXIS, nh.smoothstep(0.09, 0.0, abs(s)))

    return ep.blade(length, width, wfn, relief, color, nv=nv, nu=nu, thick=0.05 * length,
                    cup=0.10, bend=lambda v: -0.05 * length * v * v)


def disc_height(r, th):
    # bulbous, fluid-filled holdfast (Dunn et al. 2019): a high dome with faint rings
    return 0.075 * (1 - r ** 2) ** 0.6 + 0.004 * math.cos(r * 4 * math.tau) + 0.004


def disc_color(r, th, co):
    ring = 0.5 + 0.5 * math.cos(r * 4 * math.tau)
    c = nh.lerp(DISC, (0.55, 0.45, 0.36), ring * 0.4)
    return ep.mottle(nh.lerp(c, STALK, nh.smoothstep(0.3, 0.0, r)), co)


def frond(mb, x, y, h, yaw, prim=20, nv=64, nu=36):
    stalk = h * 0.30
    pts = [(0, 0, 0.0), (0, -0.01 * h, stalk * 0.5), (0, -0.02 * h, stalk + 0.02 * h)]
    st = nh.tube(pts, [0.035 * h, 0.03 * h, 0.026 * h], sides=10)
    mb.add(ep.place(st, x, y, yaw), STALK)
    p = leaf(h - stalk, prim, nv, nu)
    ep.place(p[0], 0, -0.02 * h, 0, 0, z=stalk)
    ep.place(p[0], x, y, yaw)
    ep.add(mb, p)
    d = ep.polar_disc(0.12 * h, lambda r, th: disc_height(r, th) * h, disc_color, rings=10, segs=28)
    ep.place(d[0], x, y)
    ep.add(mb, d)


def build():
    mb = nh.MeshBuilder()
    frond(mb, 0.0, 0.0, 0.25, 8)
    frond(mb, 0.075, -0.035, 0.18, -30, 16, 50, 28)
    frond(mb, -0.06, -0.03, 0.12, 40, 12, 38, 22)
    obj = ep.finish(mb, "Arborea")
    from mathutils import Matrix
    obj.data.transform(Matrix.Scale(0.6, 4))  # sizeCm 15: frond blade ~10 cm (7.6-10.2 cm) on stalk + holdfast
    return obj


if __name__ == "__main__":
    ep.export(build, "Arborea")
