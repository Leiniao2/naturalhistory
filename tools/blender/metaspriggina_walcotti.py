"""
Procedural low-poly Metaspriggina walcotti (Burgess Shale early vertebrate).

A small, laterally compressed, deep lanceolate (leaf-shaped) early vertebrate
(Conway Morris & Caron 2014): blunt snout with a pair of small camera eyes at
the tip, deepest about 40% back (height ~0.22 of length), dorsal outline
arching more than the near-straight belly, tapering to a pointed tail with a
thin marginal fin fold; seven gill pouches low on the front flank; ">"
chevron myomeres along the flanks. Olive back, pale belly (colour inferred).
Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Metaspriggina.fbx
"""

import math
import sys

import bmesh
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

BACK = (0.48, 0.52, 0.40)
BELLY = (0.88, 0.86, 0.78)
CHEVRON = (0.30, 0.32, 0.24)
GILL = (0.70, 0.36, 0.34)
EYE = (0.04, 0.04, 0.05)
EYE_RIM = (0.82, 0.80, 0.66)
FIN = (0.66, 0.68, 0.56)


L_SECT = 90      # stations along the body
N_SIDE = 24      # vertices around a cross-section


def depth(t):
    """Half-height of the body (t = 0 snout .. 1 tail tip): deep lanceolate leaf,
    deepest ~40% back (Conway Morris & Caron 2014 reconstruction; height/length ~0.22)."""
    return 0.112 * math.sin(math.pi * min(1.0, t ** 0.76)) ** 0.85 + 0.018 * (1 - t) ** 6


def centre_z(t):
    """Dorsal outline arches more than the near-straight belly."""
    return 0.32 * depth(t) - 0.01 * t


def half_width(t):
    """Laterally compressed: width ~0.38 of depth on the trunk, rounder head."""
    return depth(t) * (0.38 + 0.25 * (1 - t) ** 5)


def keel(t):
    """Pinch of the dorsal / ventral margins into a thin fin fold, growing to the rear."""
    return 0.35 + 1.6 * nh.smoothstep(0.35, 0.95, t)


def loft():
    bm = bmesh.new()
    rings = []
    for i in range(1, L_SECT):
        t = (i / L_SECT) ** 1.05
        y = -0.5 + t
        h, w, zc, k = depth(t), half_width(t), centre_z(t), keel(t)
        ring = []
        for j in range(N_SIDE):
            a = j / N_SIDE * math.tau
            sa, ca = math.sin(a), math.cos(a)
            x = w * sa * abs(sa) ** (k * 0.5) * (1 - 0.12 * ca)       # egg section, thin margins
            z = zc + h * ca
            ring.append(bm.verts.new((x + 0.012 * math.sin(t * 4.0) * t, y, z)))
        rings.append(ring)
    nose = bm.verts.new((0, -0.5, centre_z(0) - 0.004))
    tail = bm.verts.new((0.012 * math.sin(4.0), 0.5, centre_z(1)))
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(N_SIDE):
            bm.faces.new((r0[j], r0[(j + 1) % N_SIDE], r1[(j + 1) % N_SIDE], r1[j]))
    for j in range(N_SIDE):
        bm.faces.new((nose, rings[0][(j + 1) % N_SIDE], rings[0][j]))
        bm.faces.new((tail, rings[-1][j], rings[-1][(j + 1) % N_SIDE]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build():
    mb = nh.MeshBuilder()

    def col(co, nrm):
        t = co.y + 0.5
        rel = (co.z - centre_z(t)) / max(depth(t), 1e-3)
        c = nh.lerp(BELLY, BACK, nh.smoothstep(-0.45, 0.25, rel))
        if 0.12 < t < 0.97:
            # myomeres: ">" chevrons pointing forward, >= 40 blocks (Wikipedia, Conway Morris & Caron 2014)
            ph = (co.y + abs(co.z - centre_z(t)) * 0.9) / 0.021
            band = nh.smoothstep(0.8, 1.0, 0.5 + 0.5 * math.cos(ph * math.tau))
            c = nh.lerp(c, CHEVRON, 0.45 * band)
        if 0.06 < t < 0.3 and abs(rel + 0.35) < 0.14:
            # seven gill pouches: a row of dark spots low on the front flank
            ph = (t - 0.075) / 0.033
            if ph < 6.6:
                c = nh.lerp(c, GILL, 0.9 * nh.smoothstep(0.55, 0.9, 0.5 + 0.5 * math.cos(ph * math.tau)))
        if 0.92 < t or abs(rel) > 0.93:
            c = nh.lerp(c, FIN, 0.6)
        return c

    mb.add(loft(), col)
    # small paired camera eyes at the snout tip, slightly protruding
    for s in (-1, 1):
        t = 0.03
        p = Vector((s * half_width(t) * 0.75, -0.5 + t, centre_z(t) + depth(t) * 0.25))
        mb.add(nh.uv_ellipsoid(p, (0.014, 0.015, 0.014), segments=12, rings=8),
               lambda co, n, s=s: EYE if n.x * s > 0.35 or n.y < -0.6 else EYE_RIM)
    return ec.centre(mb.to_object("Metaspriggina", roughness=0.35))


if __name__ == "__main__":
    ec.export(build, "Metaspriggina")
