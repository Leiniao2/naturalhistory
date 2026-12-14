"""
Procedural Dendropupa vetusta (Late Carboniferous of Joggins, Nova Scotia; the oldest known
land snail, shell about 1 cm tall) for the map (Ground style).

A tiny, tall, cylindrical (pupiform) land snail shell, up to 12 mm high and 2.2-3.3 mm wide
(Solem & Yochelson 1979), of up to nine rounded whorls: an abruptly conical apex, then a
near-cylindrical spire, a broadly flared simple lip, crossed by fine, close-set radial ribs; found in the hollow stumps of
fallen club-moss trees in the coal-swamp forests. Shown crawling on its foot with two pairs of
tentacles, the upper pair carrying the eyes, as in living land snails (soft parts conjectural).
Pale horn-brown shell (colour conjectural). Built with nh_b3_gastropods_shell (orient, snail_body) and a local pupa_coil().
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dendropupa_vetusta.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DendropupaVetusta.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_gastropods_shell as gs  # noqa: E402
from mathutils import Vector  # noqa: E402

SHELL = (0.55, 0.40, 0.25)
RIB = (0.80, 0.68, 0.50)
SUTURE = (0.30, 0.21, 0.13)
LIP = (0.82, 0.74, 0.60)
FOOT = (0.52, 0.48, 0.44)
FOOT_DARK = (0.32, 0.29, 0.26)

TURNS = 9.0
RIBS = 26.0          # fine radial ribs per whorl


def R_of(t):
    """coil radius vs. turns from the apex: an abruptly conical apex (2.5 whorls), then a
    near-cylindrical spire, the last whorl a little narrower (Dawson; Solem & Yochelson 1979)."""
    a = min(1.0, 0.22 + 0.78 * (t / 2.6) ** 0.8)
    a *= 1.0 - 0.05 * max(0.0, t - (TURNS - 1.0))
    return a


def pupa_coil(r_end=0.13, S=0.80, flat=1.32, sides=16, steps=34):
    """Dextral pupiform shell coiled around +Z, apex up (local: nh_b3_gastropods_shell.coil is
    logarithmic, so a cylindrical spire needs its own radius law)."""
    import bmesh
    n = int(TURNS * steps)
    bm = bmesh.new()
    cl = bm.loops.layers.color.new("Col")
    rings, cols, ctrs = [], [], []
    z = 0.0
    for i in range(n + 1):
        t = i / steps
        th = t * math.tau
        R = r_end * R_of(t)
        rt = R * S
        if i:
            z -= 2.0 * rt * flat * 0.70 / steps     # each whorl overlapping the last (shallow sutures)
        c = Vector((R * math.cos(th), R * math.sin(th), z))
        ctrs.append(c)
        out = Vector((math.cos(th), math.sin(th), 0))
        up = Vector((0, 0, 1))
        u = i / n
        lip = 1.0 + 0.22 * nh.smoothstep(0.985, 1.0, u)             # broadly flared lip
        ring, rc = [], []
        rib = max(0.0, math.cos(t * RIBS * math.tau)) ** 6
        for j in range(sides):
            a = j / sides * math.tau
            m = lip * (1.0 + 0.025 * rib * max(0.0, math.cos(a)))
            p = c + (out * math.cos(a) + up * math.sin(a) * flat) * rt * m
            ring.append(bm.verts.new(p))
            k = nh.lerp(SHELL, RIB, 0.9 * rib)
            k = nh.lerp(k, SUTURE, 0.75 * nh.smoothstep(2.2, 2.9, abs(math.atan2(math.sin(a), math.cos(a)))))
            if u > 0.985:
                k = nh.lerp(k, LIP, 0.8)
            rc.append(k)
        rings.append(ring)
        cols.append(rc)
    for i in range(n):
        for j in range(sides):
            jj = (j + 1) % sides
            f = bm.faces.new([rings[i][j], rings[i][jj], rings[i + 1][jj], rings[i + 1][j]])
            for l, (ii, kk) in zip(f.loops, [(i, j), (i, jj), (i + 1, jj), (i + 1, j)]):
                l[cl] = (*cols[ii][kk], 1.0)
    # aperture: recessed dark cap
    ring = rings[-1]
    ctr = sum((v.co for v in ring), Vector()) / len(ring)
    tan = (ctrs[-1] - ctrs[-2]).normalized()
    cv = bm.verts.new(ctr - tan * r_end * S * 0.4)
    for j in range(sides):
        f = bm.faces.new([rings[-1][(j + 1) % sides], rings[-1][j], cv])
        for l in f.loops:
            l[cl] = (0.22, 0.16, 0.11, 1.0)
    # apex cap
    av = bm.verts.new(ctrs[0] + Vector((0, 0, r_end * R_of(0) * S * 0.6)))
    for j in range(sides):
        f = bm.faces.new([rings[0][j], rings[0][(j + 1) % sides], av])
        for l in f.loops:
            l[cl] = (*cols[0][j], 1.0)
    # solid columella so the axis doesn't read hollow from below
    col_r = r_end * (1.0 - S) + r_end * 0.10
    colm = nh.tube([Vector((0, 0, ctrs[int(2.5 * steps)].z)), Vector((0, 0, z - r_end * S * 0.7))],
                   [col_r, col_r], sides=10)
    bm2 = colm
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm, bm2, dict(centre=ctr, tangent=tan, radius=r_end * S)


def build():
    mb = nh.MeshBuilder()
    bm, colm, info = pupa_coil()
    m = gs.orient(bm, info, at=(0.0, 0.0, 0.11), down=(0.0, 0.6, -1.0), axis=(0.0, 1.0, 0.42))
    nh.transform(colm, m)
    mb.add(bm)
    mb.add(colm, SHELL)
    gs.snail_body(mb, length=0.62, width=0.17, y0=0.18, col=gs.mottle(FOOT, FOOT_DARK, 30, 0.7),
                  tentacles=4, tent_len=0.16, head_r=0.05, tent_col=FOOT_DARK)
    obj = mb.to_object("DendropupaVetusta", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "DendropupaVetusta", ground=(0.30, 0.26, 0.18), background=(0.10, 0.16, 0.12),
           views=((35, 30), (-90, 8), (90, 10), (0, 85)))
