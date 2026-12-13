"""
Procedural Naraoia compacta (Burgess Shale nektaspid, ~4 cm).

Two smooth, gently domed, unmineralised shields and no thorax (Whittington 1977; ROM 3D model):
a semicircular head shield (~0.4 of the length) and a longer oval trunk shield whose front edge
tucks under the head shield's rear; each shield is a thin lens with a broad, flattened margin
and a low, broad axial swelling along the midline. Long, slender antennae curve out from under
the head front; the tips of many spiny biramous legs show under the shield margins.
Pale greyish tan with a faint darker axis (colour inferred). Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Naraoia.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b2_cambrian_kit as ck  # noqa: E402
from mathutils import Vector  # noqa: E402

SHIELD = (0.72, 0.64, 0.50)
SHIELD_DARK = (0.54, 0.46, 0.34)
RIM = (0.80, 0.74, 0.60)
UNDER = (0.62, 0.52, 0.40)
LEG = (0.62, 0.48, 0.32)


def shield(y0, y1, width_fn, height, z0=0.0, tilt=0.0, nx=28, ny=26):
    """Closed thin lens-shaped shield between y0 (front) and y1 (back).
    width_fn(u) gives the half-width at u = 0..1; the top is a low dome with a flattened margin
    and a broad axial swelling; the underside is shallowly concave."""
    bm = bmesh.new()
    loops = []
    for i in range(ny + 1):
        u = i / ny
        y = y0 + (y1 - y0) * u
        X = max(width_fn(u), 1e-3)
        prof = math.sin(math.pi * min(1.0, max(0.0, u))) ** 0.35
        top, bot = [], []
        for k in range(nx + 1):
            x = -X * math.cos(math.pi * k / nx)
            q = abs(x) / X
            dome = height * prof * (1 - q * q) ** 0.9
            margin = nh.smoothstep(0.78, 1.0, q)          # flattened rim
            dome *= 1 - 0.55 * margin
            axis = 0.25 * height * prof * math.exp(-(x / (0.11 * X / 0.3 * 0.3 + 0.06)) ** 2)
            zt = dome + axis + 0.006
            zb = 0.35 * dome - 0.006
            zz = z0 + tilt * (y - y0)
            top.append((x, y, zt + zz))
            bot.append((x, y, zb + zz))
        ring = top + list(reversed(bot[1:-1]))
        loops.append([bm.verts.new(p) for p in ring])
    n = len(loops[0])
    for a, b in zip(loops, loops[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new([a[k], a[j], b[j], b[k]])
    for ring, rev in ((loops[0], True), (loops[-1], False)):
        c = sum((v.co for v in ring), Vector()) / len(ring)
        cv = bm.verts.new(c)
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new([ring[j], ring[k], cv] if rev else [ring[k], ring[j], cv])
    return nh.outward(bm)


def colour(co, n):
    if n.z < -0.2:
        return UNDER
    ax = 1.0 - nh.smoothstep(0.03, 0.1, abs(co.x))
    c = nh.lerp(SHIELD, SHIELD_DARK, 0.45 * ax)
    return c


def head_w(u):
    """Semicircular head shield: rounded front, nearly straight, full-width rear."""
    return 0.31 * math.sqrt(max(0.0, 1 - (1 - min(1.0, u / 0.75)) ** 2)) * (0.96 + 0.04 * u)


def trunk_w(u):
    """Oval trunk shield, widest a third back, rounded rear."""
    return 0.335 * math.sin(math.pi * (0.16 + 0.84 * u)) ** 0.42 * (1 - 0.1 * u)


def build():
    mb = nh.MeshBuilder()
    # trunk first (its front tucks under the head shield's rear margin)
    mb.add(shield(-0.18, 0.52, trunk_w, 0.1, z0=-0.004, tilt=-0.02), colour)
    mb.add(shield(-0.48, -0.1, head_w, 0.088, z0=0.012, tilt=-0.02), colour)
    # soft body under the shields
    mb.add(nh.uv_ellipsoid((0, 0.02, -0.012), (0.16, 0.46, 0.025), segments=16, rings=6), UNDER)
    for s in (-1, 1):
        ck.antenna(mb, (s * 0.05, -0.42, 0.0), s, 0.55, 0.012, LEG, spread=0.8, droop=0.02, n=10)
    # spiny biramous legs: only the tips show beyond the margins
    ck.legs_under(mb, -0.36, 0.42, 14, lambda t: 0.36 - 0.12 * t * t, LEG, z=-0.01, reach=0.06, drop=0.035,
                  r=0.011)
    return ec.centre(mb.to_object("Naraoia", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Naraoia")
