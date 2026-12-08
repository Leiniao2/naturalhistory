"""
Procedural Cypraea tigris (tiger cowrie; Indo-Pacific coral reefs, shell up to about 10-15 cm)
for the map (Swim style).

An egg-shaped, high-domed, glassy-smooth shell with a flat base, white to bluish-cream and
covered with round black-brown spots, a pale line along the back where the two mantle flaps
meet; the long narrow aperture runs underneath, its lips lined with teeth. The mottled grey
mantle, studded with little white-tipped papillae, is shown drawn halfway up the sides of the
shell (it covers the shell completely when the cowrie is active and keeps it polished).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/cypraea_tigris.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CypraeaTigris.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_gastropods_shell as gs  # noqa: E402

CREAM = (0.90, 0.86, 0.78)
SPOT = (0.10, 0.07, 0.05)
SPOT_RING = (0.45, 0.30, 0.18)
LINE = (0.86, 0.68, 0.42)
MANTLE = (0.42, 0.40, 0.36)
MANTLE_DARK = (0.22, 0.20, 0.18)
PAPILLA = (0.92, 0.90, 0.86)
FOOT = (0.40, 0.38, 0.34)

L, Wd, H = 0.55, 0.36, 0.38   # half length, half width, height of the shell
Z0 = 0.06


def shell():
    def deform(n):
        return 1.0
    bm = nh.uv_ellipsoid((0, 0, 0), (Wd, L, H), segments=110, rings=64)
    for v in bm.verts:
        x, y, z = v.co
        if z < 0:
            z *= 0.25                         # flat base
        # slightly narrower front, the two ends drawn out a little
        x *= 1.0 - 0.10 * max(0.0, -y / L)
        v.co = Vector((x, y, z + Z0 + H * 0.25))
    return bm


def shell_col(co, n):
    x, y, z = co.x, co.y, co.z - Z0
    if n.z < -0.6:                            # base: white with the toothed slit
        c = (0.95, 0.93, 0.88)
        if abs(x) < 0.03 + 0.01 * math.sin(y * 120):
            c = (0.30, 0.22, 0.18)
        return c
    c = CREAM
    # spots: voronoi cells, dark centres
    d, _ = noise.voronoi(Vector((x * 9.0, y * 9.0, z * 9.0)), distance_metric="DISTANCE")
    k = 1.0 - nh.smoothstep(0.28, 0.42, d[0])
    c = nh.lerp(c, SPOT_RING, nh.smoothstep(0.0, 0.3, k))
    c = nh.lerp(c, SPOT, nh.smoothstep(0.35, 0.7, k))
    if abs(x - 0.015 * math.sin(y * 5)) < 0.018 and z > 0.2:   # the mantle line
        c = LINE
    return c


def build():
    mb = nh.MeshBuilder()
    mb.add(shell(), shell_col)
    # mantle flaps drawn up the sides, with papillae
    mantle = gs.mottle(MANTLE, MANTLE_DARK, 18, 0.8)
    for sx in (-1, 1):
        bm = nh.uv_ellipsoid((sx * 0.02, 0, Z0 + 0.06), (Wd * 1.04, L * 1.02, 0.13), segments=40, rings=16)
        mb.add(bm, mantle)
        for i in range(14):
            t = (i + 0.5) / 14
            y = -L * 0.85 + t * L * 1.7
            xr = Wd * 1.02 * math.sqrt(max(0.0, 1 - (y / L) ** 2))
            p = Vector((sx * xr, y, Z0 + 0.14 + 0.03 * math.sin(i * 2.1)))
            mb.add(nh.tube([tuple(p), tuple(p + Vector((sx * 0.02, 0, 0.05)))], [0.012, 0.0], sides=5), PAPILLA)
    # foot, head, tentacles, siphon at the front
    mb.add(nh.ellipsoid((0, -0.05, 0.03), (0.26, 0.56, 0.035), subdivisions=3), FOOT)
    mb.add(nh.ellipsoid((0, -0.58, 0.06), (0.07, 0.07, 0.04), subdivisions=2), FOOT)
    for sx in (-1, 1):
        b = Vector((sx * 0.035, -0.62, 0.07))
        mb.add(nh.tube([tuple(b), tuple(b + Vector((sx * 0.07, -0.12, 0.04)))], [0.012, 0.0], sides=6), MANTLE)
        mb.add(nh.ellipsoid(tuple(b + Vector((sx * 0.015, -0.01, 0.012))), (0.011,) * 3, subdivisions=1), (0.02,) * 3)
    mb.add(nh.tube([(0, -0.52, 0.12), (0, -0.62, 0.17), (0, -0.66, 0.23)], [0.025, 0.022, 0.026], sides=8,
                   cap_end=False), MANTLE)
    obj = mb.to_object("CypraeaTigris", roughness=0.15)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "CypraeaTigris", ground=(0.80, 0.74, 0.58), views=((35, 30), (-90, 8), (160, 30), (0, 85)))
