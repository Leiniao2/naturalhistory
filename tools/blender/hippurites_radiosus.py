"""
Procedural Hippurites radiosus (Late Cretaceous hippuritid rudist bivalve, southern Europe)
for map colonies (Fixed style).

A reef-building rudist: the right (lower) valve is a tall, thick, horn-shaped cone,
ribbed lengthwise and cemented upright in the sea floor, with the three characteristic
longitudinal furrows (over the internal pillars); the left (upper) valve is a low, flat
lid riddled with radial pores, through which it strained food. A small clump of three of
different heights. Grey-cream shell, darker growth lines, a brown
lid and a hint of greenish mantle at the gape (colours conjectural).
Pivot on the sea floor (z = 0), faces -Y.

Usage:
  blender --background --python tools/blender/hippurites_radiosus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Hippurites.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b2_cretaceous_inverts as iv  # noqa: E402

SHELL = (0.82, 0.78, 0.68)
SHELL_DARK = (0.56, 0.50, 0.42)
LID = (0.50, 0.38, 0.26)
PORE = (0.22, 0.16, 0.12)
MANTLE = (0.40, 0.48, 0.30)


def horn(mb, base, height, r_top, lean, seed, bend=0.0):
    furrows = (0.3 + seed, 1.15 + seed, 1.75 + seed)
    n_rows = 26
    z0 = -0.08 * height                                            # apex buried in sediment

    def radial(th, t):
        m = 1.0 + 0.022 * math.cos(th * 24) + 0.012 * math.cos(th * 13 + seed)   # fine ribs
        for f in furrows:
            m -= 0.13 * math.exp(-((math.atan2(math.sin(th - f), math.cos(th - f))) / 0.16) ** 2)
        return m

    def color(th, t, z):
        c = nh.lerp(SHELL_DARK, SHELL, nh.smoothstep(-0.05, 0.6, z / height))
        band = 0.5 + 0.5 * math.sin(z / height * 34.0 + seed)
        c = nh.lerp(c, SHELL_DARK, 0.35 * nh.smoothstep(0.7, 1.0, band))
        return nh.lerp(c, SHELL, 0.2 * (0.5 + 0.5 * math.cos(th * 24)))

    prof = []
    for k in range(n_rows + 1):
        u = k / n_rows
        z = z0 + (height - z0) * u
        r = r_top * (0.22 + 0.78 * u ** 0.7)
        if k % 4 == 2 and 0 < k < n_rows - 2:                       # growth lamellae (flared rims)
            r *= 1.05
        prof.append((r, z))
    prof += [(r_top * 1.04, height + 0.006), (r_top * 0.93, height + 0.012)]
    prof = [(prof[0][0] * 0.5, z0 - 0.02)] + prof
    bm = iv.revolve(prof, segments=48, radial=radial, color=color)
    for v in bm.verts:                                             # horn curve: lower part swept aside
        w = max(0.0, 1.0 - (v.co.z - z0) / (height - z0)) ** 2
        v.co.x += bend * height * w
    rot = Matrix.Rotation(lean[0], 4, "X") @ Matrix.Rotation(lean[1], 4, "Y")
    nh.transform(bm, Matrix.Translation(Vector(base)) @ rot)
    mb.add(bm, None)
    # the gape: a thin dark-green mantle ring, then the porous lid
    top = Vector(base) + rot.to_3x3() @ Vector((0, 0, height + 0.012))
    up = rot.to_3x3() @ Vector((0, 0, 1))
    ring = nh.ellipsoid((0, 0, 0), (r_top * 0.95, r_top * 0.95, 0.012), subdivisions=2)
    nh.transform(ring, Matrix.Translation(top) @ rot)
    mb.add(ring, MANTLE)

    def lid_col(co, n):
        q = rot.to_3x3().inverted() @ (Vector(co) - top)
        rr = math.hypot(q.x, q.y) / r_top
        th = math.atan2(q.y, q.x)
        pore = nh.smoothstep(0.75, 0.95, 0.5 + 0.5 * math.cos(th * 24)) * nh.smoothstep(0.25, 0.4, rr)
        return nh.lerp(LID, PORE, 0.7 * pore)
    lid = nh.ellipsoid((0, 0, 0), (r_top * 0.98, r_top * 0.98, r_top * 0.12), subdivisions=3)
    nh.transform(lid, Matrix.Translation(top + up * 0.012) @ rot)
    mb.add(lid, lid_col)


def build():
    mb = nh.MeshBuilder()
    horn(mb, (0.0, 0.05, 0.0), 0.95, 0.20, (0.05, -0.04), 0.0, bend=0.10)
    horn(mb, (0.27, -0.12, 0.0), 0.66, 0.16, (0.10, 0.18), 1.0, bend=-0.12)
    horn(mb, (-0.26, -0.10, 0.0), 0.50, 0.14, (0.12, -0.22), 2.0, bend=0.14)
    horn(mb, (0.05, -0.33, 0.0), 0.34, 0.12, (-0.18, 0.05), 3.0, bend=-0.10)
    obj = mb.to_object("Hippurites", roughness=0.7)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Hippurites", background=(0.05, 0.15, 0.18), ground=(0.30, 0.29, 0.26),
           views=((30, 25), (0, 70), (-90, 8)))
