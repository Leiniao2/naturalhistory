"""
Procedural Zhongjianichthys rostratus (early Cambrian jawless vertebrate, Chengjiang, ~3 cm).

A tiny, slender, eel-like fish (Shu 2003; fossils and Commons restoration): body depth ~0.1 of
length, deepest about a third back, laterally compressed with ">" myomeres, tapering gradually
to a pointed tail ringed by a thin fin fold that runs forward along the back; a narrow head
with a short, rounded projecting snout (rostrum) in front of a pair of relatively large
eyes; a row of small gill openings behind the head. One continuous lofted body (no separate
fin panels), gently sinuous.
Olive-grey back, silvery belly, reddish gills. Swim style: pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/zhongjianichthys_rostratus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Zhongjianichthys.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

BACK = (0.40, 0.46, 0.34)
BELLY = (0.88, 0.88, 0.80)
MYO = (0.26, 0.30, 0.22)
FIN = (0.70, 0.72, 0.60)
GILL = (0.62, 0.30, 0.28)
EYE = (0.03, 0.03, 0.04)
EYE_RIM = (0.80, 0.80, 0.66)

L_SECT = 110
N_SIDE = 22


def depth(t):
    """Half-height (t = 0 snout tip .. 1 tail tip): eel-like, deepest ~0.33, long tapering tail,
    fin fold adds depth on the rear back and round the tail."""
    body = 0.048 * math.sin(math.pi * min(1.0, t ** 0.62)) ** 0.7
    fold = 0.016 * nh.smoothstep(0.45, 0.7, t) * (1 - nh.smoothstep(0.96, 1.0, t))
    return max(0.004, body + fold) + 0.006 * (1 - t) ** 8


def half_width(t):
    """Laterally compressed trunk (width ~0.5 of depth), rounder head, thin rear."""
    return 0.048 * math.sin(math.pi * min(1.0, t ** 0.62)) ** 0.7 * (0.5 + 0.35 * (1 - t) ** 6) + 0.002


def keel(t):
    return 0.3 + 2.2 * nh.smoothstep(0.4, 0.95, t)


def wig(t):
    """Gentle sideways S-bend (eel-like), stronger towards the tail."""
    return 0.03 * math.sin(t * 6.0 - 0.6) * (0.3 + t)


def centre_z(t):
    return 0.25 * depth(t)


def loft():
    bm = bmesh.new()
    rings = []
    for i in range(1, L_SECT):
        t = i / L_SECT
        y = -0.5 + t
        h, w, zc, k = depth(t), half_width(t), centre_z(t), keel(t)
        # rostrum: the snout narrows and lies a little low
        if t < 0.085:
            f = t / 0.085
            h *= 0.5 + 0.5 * f ** 0.7
            w *= 0.75 + 0.25 * f
            zc -= 0.006 * (1 - f)
        ring = []
        for j in range(N_SIDE):
            a = j / N_SIDE * math.tau
            sa, ca = math.sin(a), math.cos(a)
            x = w * sa * abs(sa) ** (k * 0.5) * (1 - 0.1 * ca)
            ring.append(bm.verts.new((x + wig(t), y, zc + h * ca)))
        rings.append(ring)
    nose = bm.verts.new((wig(0), -0.5, centre_z(0) - 0.006))
    tail = bm.verts.new((wig(1), 0.5, centre_z(1)))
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
        if 0.14 < t < 0.95:
            ph = (co.y + abs(co.z - centre_z(t)) * 0.9) / 0.016
            band = nh.smoothstep(0.8, 1.0, 0.5 + 0.5 * math.cos(ph * math.tau))
            c = nh.lerp(c, MYO, 0.45 * band)
        if 0.12 < t < 0.22 and abs(rel + 0.15) < 0.25:
            ph = (t - 0.125) / 0.016
            if ph < 5.6:
                c = nh.lerp(c, GILL, 0.85 * nh.smoothstep(0.6, 0.92, 0.5 + 0.5 * math.cos(ph * math.tau)))
        c = nh.lerp(c, FIN, 0.7 * nh.smoothstep(0.45, 0.7, t) * nh.smoothstep(0.68, 0.9, abs(rel)))
        return c

    mb.add(loft(), col)
    for s in (-1, 1):
        t = 0.09
        p = Vector((wig(t) + s * half_width(t) * 0.78, -0.5 + t, centre_z(t) + depth(t) * 0.3))
        mb.add(nh.uv_ellipsoid(p, (0.012, 0.016, 0.015), segments=12, rings=8),
               lambda co, n, s=s: EYE if n.x * s > 0.35 else EYE_RIM)
    return ec.centre(mb.to_object("Zhongjianichthys", roughness=0.35))


if __name__ == "__main__":
    ec.export(build, "Zhongjianichthys")
