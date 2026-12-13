"""
Procedural Namapoikia rietoogensis (latest Ediacaran, Namibia, ~548 Ma): an early skeletal
reef builder, a wide, flat encrusting dome up to 1 m across and 25 cm high (Wood et al. 2002;
Mehra et al. 2020 PNAS). Its skeleton is a labyrinth of millimetre-thick meandering partitions
separated by voids: on the upper (transverse) surface a vermiform maze of pale walls and dark
channels, on the flanks the partitions run up from the base as close-set ridges.
Cream-grey with ochre staining (colour inferred). Fixed style: pivot on the seabed (z = 0).

The dome is a polar grid (no UV-sphere pole, no lobes): a gently irregular outline, a flat top
and a rounded, steeper rim; the maze is exaggerated ~10x so it reads at map size.

Usage:
  blender --background --python tools/blender/namapoikia_rietoogensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Namapoikia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

WALL = (0.86, 0.82, 0.70)
CHANNEL = (0.30, 0.25, 0.19)
STAIN = (0.74, 0.56, 0.32)

R = 0.50     # mean radius (1 m across)
H = 0.24     # dome height
NA = 144     # segments round the rim
NR = 36      # rings from the crown to the rim


def outline(a):
    """Rim radius at angle a: slightly oval, gently lobed, never two separate lobes."""
    r = R * (1.0 - 0.07 * math.cos(2 * a) + 0.035 * math.cos(3 * a + 1.1) + 0.025 * math.sin(5 * a + 0.4))
    return r


def profile(t):
    """Height (0..1) at relative radius t (0 crown .. 1 rim): flat top, rounded steep edge."""
    return max(0.0, 1.0 - t ** 3.2) ** 0.55


def maze(co):
    """0 on a channel, 1 on a wall crest: zero lines of a warped noise give a vermiform maze."""
    p = Vector((co.x, co.y, co.z * 0.6)) * 22.0
    w = Vector((noise.noise(p * 0.35 + Vector((3, 1, 0))), noise.noise(p * 0.35 + Vector((7, 5, 2))), 0)) * 0.8
    v = abs(noise.noise(p + w))
    return nh.smoothstep(0.05, 0.24, v)


def build():
    bm = bmesh.new()
    crown = bm.verts.new((0, 0, H))
    rings = []
    for i in range(1, NR + 1):
        t = i / NR
        ring = []
        for j in range(NA):
            a = j / NA * math.tau
            rr = outline(a) * t
            z = H * profile(t) * (1.0 + 0.10 * t * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, t * 2))))
            # flank: the partitions run up from the base as close-set vertical ridges
            flank = nh.smoothstep(0.55, 0.95, t)
            rib = math.sin(a * 90 + 3 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 0)))) * 0.006 * flank
            rr += rib
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
        rings.append(ring)
    # rim skirt down to the seabed
    skirt = [bm.verts.new((v.co.x * 1.01, v.co.y * 1.01, 0.0)) for v in rings[-1]]
    rings.append(skirt)
    for j in range(NA):
        bm.faces.new((crown, rings[0][j], rings[0][(j + 1) % NA]))
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for j in range(NA):
            k = (j + 1) % NA
            bm.faces.new((a[j], b[j], b[k], a[k]))
    bm.faces.new(list(reversed(skirt)))  # flat base
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()

    # sink the channels a little so the maze catches light
    for v in bm.verts:
        rr = math.hypot(v.co.x, v.co.y) / R
        if v.co.z > 0.004 and rr > 0.08:
            v.co -= v.normal * (0.005 * (1.0 - maze(v.co)) * nh.smoothstep(0.08, 0.2, rr))
    bm.normal_update()

    def color(co, n):
        c = nh.lerp(CHANNEL, WALL, maze(co))
        st = noise.noise(Vector((co.x * 3.0 + 7, co.y * 3.0, co.z * 3.0))) * 0.5 + 0.5
        c = nh.lerp(c, STAIN, 0.30 * st)
        return nh.lerp(c, nh.lerp(c, CHANNEL, 0.4), nh.smoothstep(0.05, 0.0, co.z))  # darker foot
    mb = nh.MeshBuilder()
    mb.add(bm, color)
    return ec.ground(mb.to_object("Namapoikia", roughness=0.8))


if __name__ == "__main__":
    ec.export(build, "Namapoikia", fixed=True)
