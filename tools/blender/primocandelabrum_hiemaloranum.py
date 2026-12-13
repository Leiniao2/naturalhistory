"""
Procedural Primocandelabrum hiemaloranum (Ediacaran rangeomorph) for the map, Fixed style.

A "feather duster": a short, thick, uniform stem (~1/3 of the height, Wikipedia: up to 12.4 cm
long, 3 cm wide) on a ringed disc holdfast (up to 7.8 cm across), crowned by a wide fan
(~23 cm tall, 20 cm wide) whose three first-order branches fork twice (3 -> 6 -> 12) like a
candelabrum, the sheets of rangeomorph frondlets bulging between the branch arms
(Hofmann et al. 2008; Kenchington & Wilby 2014 reconstruction).
Ochre-tan crown on a darker stalk.
Only the animals are modelled (no microbial mat). Pivot at the base (z = 0), faces -Y.

Output: Assets/Resources/Models/Species/Primocandelabrum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

CREST = (0.92, 0.72, 0.48)
BLADE = (0.80, 0.56, 0.34)
FURROW = (0.28, 0.18, 0.10)
STALK = (0.56, 0.40, 0.28)
DISC = (0.60, 0.50, 0.38)
TISSUE = (0.66, 0.50, 0.32)
ARM = (0.90, 0.78, 0.58)


def crown_shape(f, th, Rc, rs):
    """Outer radius of the crown at relative height f (0 stem top .. 1 rim) and angle th:
    an inverted cone that flares to the rim, lobed between the branch arms."""
    r = rs + (Rc - rs) * (1 - (1 - f) ** 2.2)
    w3 = 1 - nh.smoothstep(0.30, 0.45, f)
    w12 = nh.smoothstep(0.60, 0.75, f)
    w6 = 1 - w3 - w12
    lob = w3 * math.cos(3 * th) + w6 * math.cos(6 * th + math.pi / 6 * 0) + w12 * math.cos(12 * th)
    return r * (1 - 0.07 * (0.3 + 0.7 * f) * (lob * 0.5 + 0.5))


def branch_angle(f, a0, s1, s2):
    return a0 + s1 * math.radians(30) * nh.smoothstep(0.30, 0.45, f) + s2 * math.radians(15) * nh.smoothstep(0.60, 0.75, f)


def tissue_color(co, f):
    q = Vector(co) * 90.0
    lumps = abs(noise.noise(q)) + 0.5 * abs(noise.noise(q * 2.3 + Vector((3, 1, 2))))
    c = nh.lerp(FURROW, TISSUE, nh.smoothstep(0.05, 0.6, lumps))
    return nh.lerp(c, BLADE, 0.25 * (1 - f))


def one(mb, x, y, H, a0, nu=60, nv=30, tube_sides=6):
    zs = H * 0.34                      # stem top / crown base
    Hc = H - zs - 0.04 * H
    Rc = H * 0.29                      # crown half-width (20 cm across at 35 cm)
    rs = H * 0.045
    # stem: uniform, slightly bent
    st = nh.tube([(0, 0, 0.0), (0.004 * H, 0, zs * 0.5), (0, 0, zs), (0, 0, zs + 0.05 * H)],
                 [0.05 * H, 0.042 * H, 0.046 * H, 0.06 * H], sides=10)
    mb.add(ep.place(st, x, y), STALK)
    d = ep.polar_disc(0.11 * H, lambda r, th: (0.03 * (1 - r * r) + 0.004 * math.cos(r * 4 * math.tau) + 0.006) * H,
                      lambda r, th, co: ep.mottle(nh.lerp(DISC, STALK, nh.smoothstep(0.35, 0.0, r)), co), rings=8, segs=28)
    ep.place(d[0], x, y)
    ep.add(mb, d)

    # crown: outer wall up to the rim, then a lumpy, slightly domed top of frondlets
    def shape(u, v):
        th = u * math.tau - math.pi / 2 - a0
        if v <= 0.72:
            f = v / 0.72
            r = crown_shape(f, th, Rc, rs)
            z = zs + Hc * f
        else:
            g = (v - 0.72) / 0.28
            r = crown_shape(1.0, th, Rc, rs) * ((1 - g) ** 0.8 if g > 0.15 else 1 - 0.07 * g / 0.15)
            z = zs + Hc + 0.06 * Rc * math.sin(min(1.0, g / 0.15) * math.pi / 2) + 0.06 * Rc * g
        return r, z

    def col(u, v, co):
        return ep.mottle(tissue_color(co, min(1.0, v / 0.72)), co)

    bm, vc = ep.lathe(nv, nu, shape, col, cap_start=True, cap_end=True)
    for vtx in bm.verts:  # frondlet lumps
        q = vtx.co * (60.0 / H * 0.35)
        radial = Vector((vtx.co.x, vtx.co.y, 0.0))
        if radial.length > 1e-6 and vtx.co.z > zs + 0.05 * Hc:
            vtx.co += radial.normalized() * (0.010 * H * noise.noise(q))
        if vtx.co.z > zs + Hc * 0.98:  # lumpy top
            vtx.co.z += 0.015 * H * noise.noise(q * 1.7)
    ep.place(bm, x, y)
    ep.add(mb, (bm, vc))

    # branch arms: 3 -> 6 -> 12, raised on the crown surface
    for k in range(3):
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                pts, radii = [], []
                n = 12
                for i in range(n + 1):
                    f = i / n
                    th = branch_angle(f, k * math.tau / 3, s1, s2)
                    r = crown_shape(f, th, Rc, rs) * 0.99 + 0.006 * H
                    ang = th + a0 - math.pi / 2 + math.pi / 2
                    pts.append((x + r * math.cos(ang), y + r * math.sin(ang), zs + Hc * f + 0.01 * H * f))
                    radii.append(H * (0.034 - 0.020 * f))
                radii[-1] = H * 0.008
                mb.add(nh.tube(pts, radii, sides=tube_sides), lambda co, n_: nh.lerp(STALK, ARM, nh.smoothstep(-0.2, 0.6, (co.z - zs) / Hc) * 0.8 + 0.2))


def build():
    mb = nh.MeshBuilder()
    one(mb, 0.0, 0.02, 0.35, 0.2)
    one(mb, 0.20, -0.10, 0.24, 1.0, nu=48, nv=24, tube_sides=5)
    return ep.finish(mb, "Primocandelabrum")


if __name__ == "__main__":
    ep.export(build, "Primocandelabrum")


