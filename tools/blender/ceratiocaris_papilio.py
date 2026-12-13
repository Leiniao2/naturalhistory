"""
Procedural Ceratiocaris papilio (Silurian phyllocarid crustacean of Lesmahagow, Scotland,
up to about 20 cm long with its tail spines) for map colonies (Swim style).

A shrimp-like crustacean: a large, smooth, bivalved carapace (two oval side valves
hinged along the back, with fine ridges running parallel to the lower edge and a small
pointed rostral plate in front) covering the head and thorax, leaf-like thoracic limbs
underneath, a long, muscular abdomen of seven ringed segments sticking out behind, and
a long, dagger-like telson flanked by two shorter spines (furcal rami): a three-pronged
tail that it flicked to dart backwards away from danger. Amber-brown with darker
segment margins. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/ceratiocaris_papilio.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CeratiocarisPapilio.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402

NAME = "CeratiocarisPapilio"
SHELL = (0.70, 0.50, 0.26)
SHELL_DARK = (0.40, 0.25, 0.11)
SHELL_LIGHT = (0.86, 0.70, 0.46)
SEG = (0.64, 0.44, 0.24)
SEG_DARK = (0.34, 0.20, 0.10)
SPINE = (0.30, 0.18, 0.08)
LIMB = (0.84, 0.66, 0.46)
EYE = (0.10, 0.07, 0.05)

LENGTH_M = 0.20          # sizeCm 20, rostrum to telson tip
# carapace (bivalved, laterally compressed): straight hinge line on top, convex ventral margin
C_Y0, C_Y1 = -0.50, -0.04    # front, back
C_TOP = 0.10
C_H = 0.20                   # depth at mid-length (H/L 0.43, Woodward's figure)
C_W = 0.068                  # half-width (width ~0.65 of depth)
CH = C_H / 2


def carapace_col(co, n):
    # fine ridges parallel to the lower margin, a dark hinge line along the top
    z = (co.z - (C_TOP - CH)) / CH
    c = nh.lerp(SHELL, SHELL_LIGHT, 0.25 * (0.5 + 0.5 * math.sin(z * 34.0)) * nh.smoothstep(0.4, -0.8, z))
    c = nh.lerp(c, SHELL_DARK, 0.7 * nh.smoothstep(0.010, 0.0, abs(co.x)) * nh.smoothstep(0.85, 0.97, z))
    c = nh.lerp(c, SHELL_DARK, 0.5 * nh.smoothstep(-0.85, -1.0, z))
    return c


def _env(t):
    """Carapace side-outline envelope: round front, bluntly truncated back."""
    if t < 0.5:
        return math.sin(math.pi * t) ** 0.55
    return math.sin(math.pi * t) ** 0.28


def carapace(mb, nu=28, na=24):
    bm = bmesh.new()
    rings = []
    for i in range(nu + 1):
        t = i / nu
        e = max(_env(t), 0.0)
        y = C_Y0 + (C_Y1 - C_Y0) * t
        top = C_TOP - 0.025 * (1 - e) + 0.006 * math.sin(math.pi * t)
        bot = C_TOP - C_H * e - 0.01 * (1 - e)
        h = max((top - bot) / 2, 0.002)
        zc = (top + bot) / 2
        w = max(C_W * e ** 0.8, 0.002)
        ring = []
        for j in range(na):
            a = math.tau * j / na          # 0 = top hinge
            ca, sa = math.cos(a), math.sin(a)
            # valve section: keeled at the hinge, fullest below the middle, gaping slightly below
            keel = 0.45 + 0.55 * nh.smoothstep(0.95, 0.3, ca)
            x = w * sa * keel * (1.0 - 0.25 * nh.smoothstep(-0.6, -1.0, ca))
            z = zc + h * ca
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for i in range(nu):
        for j in range(na):
            bm.faces.new((rings[i][j], rings[i][(j + 1) % na], rings[i + 1][(j + 1) % na], rings[i + 1][j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mb.add(bm, carapace_col)


def build():
    mb = nh.MeshBuilder()
    carapace(mb)
    # phyllopod limb tips peeking out between the valves
    for k in range(8):
        y = -0.42 + k * 0.045
        bz = C_TOP - C_H * _env((y - C_Y0) / (C_Y1 - C_Y0))
        for sx in (-1, 1):
            p = Vector((sx * 0.025, y, bz + 0.02))
            mb.add(nh.tube([p, p + Vector((sx * 0.008, 0.014, -0.026))], [0.008, 0.002], sides=5,
                           scale_xy=(0.4, 1.0)), LIMB)
    # small rostral plate at the front of the hinge
    mb.add(nh.tube([(0, C_Y0 + 0.03, C_TOP - 0.02), (0, C_Y0 - 0.025, C_TOP - 0.025), (0, C_Y0 - 0.05, C_TOP - 0.04)],
                   [0.022, 0.012, 0.0], sides=6, scale_xy=(1.0, 0.45)), SHELL)
    # small eyes under the rostrum and short antennules
    for sx in (-1, 1):
        mb.add(nh.ellipsoid((sx * 0.016, C_Y0 + 0.010, C_TOP - 0.055), (0.010, 0.012, 0.010), 2), EYE)
        p = Vector((sx * 0.015, C_Y0 + 0.01, C_TOP - 0.08))
        mb.add(nh.tube([p, p + Vector((sx * 0.02, -0.05, -0.01)), p + Vector((sx * 0.035, -0.09, -0.02))],
                       [0.005, 0.003, 0.0], sides=4), LIMB)
    # abdomen: seven slender rings tapering back, curving gently down
    y = C_Y1 - 0.03
    r = 0.040
    z0 = C_TOP - 0.06
    for i in range(7):
        L = 0.052 - i * 0.001
        r1 = r * 0.94
        dz = -0.004 * (1 + i * 0.4)
        pts = [(0, y - 0.006, z0), (0, y + L * 0.6, z0 + dz * 0.6), (0, y + L, z0 + dz)]
        mb.add(nh.tube(pts, [r, r * 0.98, r1], sides=14, scale_xy=(0.80, 1.0)),
               lambda co, n, y=y, L=L: nh.lerp(SEG, SEG_DARK, nh.smoothstep(y + L * 0.7, y + L, co.y)))
        y += L
        z0 += dz
        r = r1
    # long dagger-like telson and two shorter furcal spines (styli)
    base = Vector((0, y - 0.006, z0))
    mb.add(nh.tube([base, base + Vector((0, 0.11, -0.012)), base + Vector((0, 0.22, -0.02))], [0.016, 0.009, 0.0],
                   sides=7), SPINE)
    for sx in (-1, 1):
        mb.add(nh.tube([base + Vector((sx * 0.014, 0, 0)), base + Vector((sx * 0.035, 0.08, -0.008)),
                        base + Vector((sx * 0.05, 0.16, -0.012))], [0.010, 0.006, 0.0], sides=6), SPINE)
    obj = mb.to_object(NAME, roughness=0.4)
    vs = obj.data.vertices
    ys, zs = [v.co.y for v in vs], [v.co.z for v in vs]
    off = Vector((0, -(min(ys) + max(ys)) / 2, -(min(zs) + max(zs)) / 2))
    k = LENGTH_M / (max(ys) - min(ys))
    for v in vs:
        v.co = (v.co + off) * k
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.05, 0.20, 0.24), views=((30, 30), (0, 85), (-90, 10)))
