"""
Procedural Obamus coronatus (Ediacaran, South Australia): a small, ring-shaped (torus) animal
0.5-2 cm across with raised ridges winding spirally round the ring like a crown, lying on
the microbial mat. Buff-ochre ring with darker grooves. Fixed style: pivot on the seabed (z = 0).

Usage:
  blender --background --python tools/blender/obamus_coronatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Obamus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

RING = (0.84, 0.66, 0.40)
GROOVE = (0.46, 0.32, 0.18)
TWIST = 2       # ridges wind diagonally round the tube, like a twisted cruller
RIDGES = 9      # broad cruller-like twisted ridges (Tamura 2018 restoration, fossil mould)
RM, RN = 0.32, 0.165  # thick ring, small central hole (~0.25 of the outer diameter)


def build():
    mb = nh.MeshBuilder()
    bm = bmesh.new()
    nu, nv = 108, 30
    grid = []
    for i in range(nu):
        u = i / nu * math.tau
        row = []
        for j in range(nv):
            v = j / nv * math.tau
            ridge = math.cos(RIDGES * u + TWIST * v)
            r = RN * (1 + 0.12 * ridge)
            x = (RM + r * math.cos(v)) * math.cos(u)
            y = (RM + r * math.cos(v)) * math.sin(u)
            z = max(r * math.sin(v) * 0.8, -RN * 0.35)   # flat underside, sunk into the mat
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            a, b = grid[i][j], grid[(i + 1) % nu][j]
            c, d = grid[(i + 1) % nu][(j + 1) % nv], grid[i][(j + 1) % nv]
            bm.faces.new([a, b, c, d])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def col(co, n):
        u = math.atan2(co.y, co.x)
        rr = math.hypot(co.x, co.y) - RM
        v = math.atan2(co.z / 0.8, rr)
        ridge = math.cos(RIDGES * u + TWIST * v)
        return nh.lerp(nh.lerp(GROOVE, RING, 0.45), RING, nh.smoothstep(-0.8, 0.6, ridge))   # soft grooves (avoid sawtooth bands)
    mb.add(bm, col)
    return ec.ground(mb.to_object("Obamus", roughness=0.6))


if __name__ == "__main__":
    ec.export(build, "Obamus", fixed=True)
