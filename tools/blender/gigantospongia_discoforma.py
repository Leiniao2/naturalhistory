"""
Procedural Gigantospongia discoforma (Middle Permian giant inozoid sponge) for map colonies.

The largest known Permian sponge, from the Capitan reef of the Guadalupe Mountains (New Mexico
and west Texas): a huge, thin, calcareous plate up to ~2.5 m across but only 8-20 mm thick
(Rigby & Senowbari-Daryan 1996). It grew roughly horizontally over the reef framework and roofed
cavities ("crypts") in which other sponges hung upside down. Modelled as a low, slightly domed,
irregular plate whose rim settles onto the reef at a few lobes and lifts elsewhere, leaving dark
cavity mouths; a few small inverted cone sponges (Lemonea) hang in the shade beneath. The upper
(dermal) surface is pale cream-ochre with concentric growth bands and fine pores; the underside
(gastral) is darker. Faces -Y, pivot on the sea floor (Fixed style).

Usage:
  blender --background --python tools/blender/gigantospongia_discoforma.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Gigantospongia.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_ord_echino as oe  # noqa: E402

TOP = (0.86, 0.76, 0.54)
RIDGE = (0.95, 0.88, 0.68)
PORE = (0.40, 0.30, 0.18)
UNDER = (0.44, 0.36, 0.24)
CRYPT = (0.70, 0.56, 0.40)
R = 0.85
H = 0.22          # height of the plate centre above the floor (a crypt roof)
TH = 0.022        # ~1-2 cm on a ~2.5 m plate, thickened a little so it reads at map size
LOBES = (0.4, 1.55, 2.6, 3.7, 5.0)   # angles where the rim settles onto the reef


def radius(a):
    """Irregular, not quite circular outline."""
    return R * (1.0 + 0.06 * math.sin(2 * a + 0.4) + 0.04 * math.sin(3 * a + 1.9) + 0.025 * math.sin(7 * a))


def rim_drop(a):
    """1 where the rim rests on the reef, 0 where it lifts over a cavity mouth."""
    d = 0.0
    for c in LOBES:
        x = math.atan2(math.sin(a - c), math.cos(a - c))
        d = max(d, math.exp(-(x / 0.26) ** 2))
    return d


def mid_z(t, a):
    dome = H * (1.0 - 0.25 * t * t)
    z = dome * (1.0 - 0.95 * rim_drop(a) * nh.smoothstep(0.45, 1.0, t))
    return z + 0.012 * math.sin(a * 6 + 1.3) * t * t


def disc():
    bm = bmesh.new()
    nr, na = 24, 112
    rings_top, rings_bot = [], []
    for side in (1, -1):
        rows = []
        for i in range(nr + 1):
            t = i / nr
            row = []
            for j in range(na):
                a = j / na * math.tau
                rr = radius(a) * t
                z = mid_z(t, a) + side * TH * 0.5 * (1.0 - 0.5 * t ** 4)
                row.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
            rows.append(row)
        (rings_top if side > 0 else rings_bot).extend(rows)
    for rows, flip in ((rings_top, False), (rings_bot, True)):
        for i in range(nr):
            for j in range(na):
                k = (j + 1) % na
                q = [rows[i][j], rows[i][k], rows[i + 1][k], rows[i + 1][j]]
                if flip:
                    q.reverse()
                try:
                    bm.faces.new(q)
                except ValueError:
                    pass
    for j in range(na):            # close the rounded rim
        k = (j + 1) % na
        bm.faces.new([rings_top[nr][j], rings_bot[nr][j], rings_bot[nr][k], rings_top[nr][k]])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def top_col(co, n):
    if n.z < 0.0:
        return tuple(x * (0.9 + 0.15 * noise.noise(co * 14.0)) for x in UNDER)
    a = math.atan2(co.y, co.x)
    r = math.hypot(co.x, co.y) / radius(a)
    # concentric growth bands, slightly wobbly
    band = 0.5 + 0.5 * math.cos((r + 0.03 * noise.noise(co * 5.0)) * 22.0)
    c = nh.lerp(TOP, nh.lerp(UNDER, TOP, 0.55), 0.55 * nh.smoothstep(0.6, 1.0, band))
    # fine pores (canal openings)
    pore = nh.smoothstep(0.84, 0.94, 1.0 - noise.cell(Vector((co.x, co.y, 0)) * 90.0))
    c = nh.lerp(c, PORE, 0.2 * pore)
    c = nh.lerp(c, UNDER, 0.25 * nh.smoothstep(0.85, 1.0, r))      # darker, older rim
    k = 0.92 + 0.12 * noise.noise(co * 18.0)
    return tuple(x * k for x in c)


def crypt_sponges(mb):
    """Small inverted cone sponges (Lemonea) hanging from the underside in the cavity."""
    for i, (a, t, ln) in enumerate(((0.95, 0.45, 0.07), (2.1, 0.55, 0.06), (3.15, 0.35, 0.08),
                                    (4.35, 0.6, 0.05), (5.6, 0.5, 0.065), (1.0, 0.2, 0.06))):
        r = radius(a) * t
        z = mid_z(t, a) - TH * 0.5
        top = Vector((r * math.cos(a), r * math.sin(a), z + 0.004))
        tip = top - Vector((0, 0, min(ln, z - 0.01)))
        mb.add(nh.tube([top, top.lerp(tip, 0.6), tip], [0.022, 0.016, 0.004], sides=10),
               lambda co, n: tuple(x * (0.9 + 0.15 * noise.noise(co * 30)) for x in CRYPT))


def build():
    mb = nh.MeshBuilder()
    mb.add(disc(), top_col)
    crypt_sponges(mb)
    return oe._finish(mb, "Gigantospongia", roughness=0.85)


if __name__ == "__main__":
    nh.run(build, "Gigantospongia", ground=(0.62, 0.58, 0.48), views=((30, 25), (10, 70), (-100, 12)))
