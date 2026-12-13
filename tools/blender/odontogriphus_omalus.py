"""
Procedural Odontogriphus omalus (Burgess Shale stem mollusc, up to ~12 cm).

A flat, broadly oval, soft-bodied, slug-like animal with no shell or sclerites: a low
dorsal dome with faint transverse wrinkles, a slightly paler margin, a broad flat foot,
and at the front underside a mouth with a toothed radula flanked by a pair of small
sensory lobes. Pale pinkish grey-brown. Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Odontogriphus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

TOP = (0.60, 0.45, 0.40)
WRINKLE = (0.47, 0.34, 0.30)
RIM = (0.72, 0.58, 0.52)
FOOT = (0.90, 0.80, 0.74)
MOUTH = (0.30, 0.18, 0.16)


HL, HW, HT = 0.50, 0.22, 0.075   # half-length, half-width, dorsal dome height


def half_w(y):
    """stadium outline: parallel sides, semicircular ends (Caron et al. 2006)"""
    d = abs(y) - (HL - HW)
    if d <= 0:
        return HW
    return HW * math.sqrt(max(0.0, 1 - (d / HW) ** 2))


def body():
    ys = []
    for k in range(13):                       # rounded front cap
        a = (k / 12) * math.pi / 2
        ys.append(-(HL - HW) - HW * math.cos(a))
    for k in range(1, 24):
        ys.append(-(HL - HW) + 2 * (HL - HW) * k / 24)
    for k in range(13):                       # rounded rear cap
        a = (1 - k / 12) * math.pi / 2
        ys.append((HL - HW) + HW * math.cos(a))
    pts = [(0.0, y, 0.0) for y in ys]
    radii = [1.0] * len(ys)
    radii[0] = radii[-1] = 0.0
    bm = nh.tube(pts, radii, sides=36)
    for v in bm.verts:
        y = v.co.y
        w = half_w(y)
        f = w / HW
        x, z = v.co.x, v.co.z
        v.co.x = x * w
        if z > 0:
            # low, broad dome; broad straight transverse wrinkles across the mid-body
            wr = 0.006 * math.cos(y * 38) * (1 - nh.smoothstep(0.12, 0.28, abs(y))) * (1 - abs(x) ** 2)
            v.co.z = HT * math.sqrt(f) * (z ** 0.7) + wr
        else:
            v.co.z = 0.022 * z * math.sqrt(f)
    return bm


def col(co, n):
    y = co.y
    w = max(half_w(y), 1e-3)
    e = abs(co.x) / w
    wr = (0.5 + 0.5 * math.cos(y * 38)) * (1 - nh.smoothstep(0.12, 0.28, abs(y)))
    c = nh.lerp(TOP, WRINKLE, 0.5 * wr)
    c = nh.lerp(c, RIM, nh.smoothstep(0.8, 1.0, max(e, abs(y) / HL)))
    return nh.lerp(FOOT, c, nh.smoothstep(-0.7, -0.2, n.z))


def build():
    mb = nh.MeshBuilder()
    mb.add(body(), col)
    # muscular U-shaped foot (sole) on the underside, ~0.55 of the body width
    sole = nh.uv_ellipsoid((0, 0.04, -0.022), (0.12, 0.38, 0.012), segments=20, rings=8)
    mb.add(sole, FOOT)
    # ventral mouth with the radula ~15% of the length from the front, flanked by
    # the paired circular (salivary?) structures
    yf = -HL + 0.15
    mb.add(nh.uv_ellipsoid((0, yf, -0.026), (0.035, 0.028, 0.01), segments=12, rings=5), MOUTH)
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid((s * 0.065, yf - 0.01, -0.024), (0.022, 0.022, 0.008), segments=10, rings=5), WRINKLE)
    return ec.centre(mb.to_object("Odontogriphus", roughness=0.6))


if __name__ == "__main__":
    ec.export(build, "Odontogriphus")
