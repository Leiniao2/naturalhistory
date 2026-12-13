"""
Procedural Auroralumina attenboroughii (Ediacaran crown-group cnidarian, Charnwood Forest, ~560 Ma).

A short stem on a small holdfast forks almost at once into a V of two long branches (Dunn et al.
2022 Nat. Ecol. Evol.: holotype ~20 cm tall); each branch is an organic periderm tube with four
longitudinal ridges (sulci, a tetraradial medusozoan skeleton) that flares upward into a
trumpet-shaped cup with a ruffled rim; from each cup a polyp spreads a crown of ~20 short, thick,
curling tentacles ("dawn lantern"). Tan periderm, pink tentacles (reconstruction; inferred). Fixed style: pivot on the seabed (z = 0).

Usage:
  blender --background --python tools/blender/auroralumina_attenboroughii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Auroralumina.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

PERI = (0.82, 0.68, 0.42)
PERI_DARK = (0.58, 0.44, 0.24)
POLYP = (0.86, 0.50, 0.48)
TENT = (0.92, 0.56, 0.56)
TENT_TIP = (0.98, 0.72, 0.70)
MOUTH = (0.50, 0.22, 0.20)
HOLD = (0.52, 0.42, 0.32)

H = 0.20          # holotype ~20 cm tall
FORK = 0.022      # the stem forks just above the holdfast
RIM = 0.168       # cup rim height
SPREAD = 0.066    # x of each cup centre


def branch_path(sx, n=22):
    return kit.curve((0, 0, FORK * 0.6), (sx * SPREAD * 0.35, 0, RIM * 0.45), (sx * SPREAD, 0, RIM), n)


def radius(t):
    """Periderm tube radius along the branch: slender, then a trumpet flare into the cup."""
    return 0.0080 + 0.0040 * t + 0.019 * t ** 4.0


def cup(sx):
    """Swept periderm tube with 4 sulcus ridges, ruffled open rim, inner wall and oral floor.
    Returns (bmesh, top centre, axis)."""
    pts = branch_path(sx)
    nseg, na = len(pts) - 1, 32
    bm = bmesh.new()
    rings = []
    Y = Vector((0, 1, 0))
    for i, p in enumerate(pts):
        t = i / nseg
        tan = (pts[min(i + 1, nseg)] - pts[max(i - 1, 0)]).normalized()
        n1 = Y.cross(tan).normalized()
        r = radius(t)
        ring = []
        for k in range(na):
            th = k / na * math.tau + math.pi / 4
            ridge = 1.0 + 0.16 * (0.5 + 0.5 * math.cos(4 * th)) ** 3 - 0.05 * (0.5 + 0.5 * math.cos(4 * th + math.pi)) ** 4
            rr = r * ridge
            q = p + (n1 * math.cos(th) + Y * math.sin(th)) * rr
            if i == nseg:
                q += tan * 0.004 * math.sin(8 * th) * 1.0     # ruffled rim
            ring.append(bm.verts.new(q))
        rings.append(ring)
    top, axis = pts[-1], (pts[-1] - pts[-3]).normalized()
    n1 = Y.cross(axis).normalized()
    # rim lip turning inward, inner wall down to the oral floor
    for f, d in ((0.86, 0.0), (0.80, -0.012)):
        r = radius(1.0) * f
        ring = []
        for k in range(na):
            th = k / na * math.tau + math.pi / 4
            q = top + axis * d + (n1 * math.cos(th) + Y * math.sin(th)) * r
            if d == 0.0:
                q += axis * 0.004 * math.sin(8 * th)
            ring.append(bm.verts.new(q))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(na):
            j = (k + 1) % na
            bm.faces.new((a[k], a[j], b[j], b[k]))
    floor = bm.verts.new(top + axis * -0.010)
    for k in range(na):
        bm.faces.new((rings[-1][k], rings[-1][(k + 1) % na], floor))
    base = bm.verts.new(pts[0] - axis * 0.002)
    for k in range(na):
        bm.faces.new((rings[0][(k + 1) % na], rings[0][k], base))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm, top, axis


def build():
    mb = nh.MeshBuilder()
    mb.add(ec.frond_disc(0.014, 0.004), HOLD)
    mb.add(nh.tube([(0, 0, 0.0), (0, 0, FORK * 0.6), (0, 0, FORK + 0.006)], [0.011, 0.0095, 0.0095], sides=12),
           PERI_DARK)

    def peri(co, n):
        c = kit.ringed(PERI, nh.lerp(PERI, PERI_DARK, 0.5), period=0.012, sharp=0.25)(co, n)
        return nh.lerp(c, PERI_DARK, 0.25 * nh.smoothstep(0.1, 0.0, co.z))

    for sx in (-1, 1):
        bm, top, axis = cup(sx)
        mb.add(bm, peri)
        Y = Vector((0, 1, 0))
        n1 = Y.cross(axis).normalized()
        # polyp oral disc and mouth just below the rim
        mb.add(nh.ellipsoid(top - axis * 0.006, (0.016, 0.016, 0.004), subdivisions=2,
                            rotation=Vector((0, 0, 1)).rotation_difference(axis).to_matrix()), POLYP)
        mb.add(nh.ellipsoid(top - axis * 0.003, (0.003, 0.003, 0.003), subdivisions=1), MOUTH)
        # ~20 short, thick, curling tentacles round the rim
        nt = 20
        for k in range(nt):
            th = (k + 0.5 * (sx > 0)) / nt * math.tau
            out = n1 * math.cos(th) + Y * math.sin(th)
            root = top - axis * 0.004 + out * radius(1.0) * 0.72
            dirn = axis * 1.0 + out * 0.55
            ln = 0.026 + 0.006 * math.sin(k * 2.3 + sx)
            tip = root + dirn.normalized() * ln * 0.6 + out * ln * 0.45 - axis * ln * 0.15
            mid = root + dirn.normalized() * ln * 0.55
            curl = tip + out * ln * 0.12 - axis * ln * 0.22
            tube = nh.tube([root, mid, tip, curl], [0.0038, 0.0034, 0.0026, 0.0014], sides=6)
            mb.add(tube, lambda co, n, root=root: nh.lerp(TENT, TENT_TIP, nh.smoothstep(0.01, 0.03, (co - root).length)))
    return ec.ground(mb.to_object("Auroralumina", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Auroralumina", fixed=True)
