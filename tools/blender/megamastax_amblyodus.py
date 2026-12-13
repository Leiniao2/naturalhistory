"""
Procedural Megamastax amblyodus (late Silurian bony fish from the Kuanti Formation of
Qujing, Yunnan, China, about 423 million years old, estimated about 1 m long) for map
colonies (Swim style).

Megamastax ("big mouth") is known only from large lower jaws and a jaw bone carrying
blunt, crushing teeth, so its body is reconstructed after its close relative Guiyu:
this script reuses guiyu_oneiros.py (median dorsal plates and spines, rhombic scales,
heterocercal tail) with a larger, deeper and broader head and a darker, greenish-grey
colouring, to read as a heavier predator.

Usage:
  blender --background --python tools/blender/megamastax_amblyodus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegamastaxAmblyodus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_early_fish as ef  # noqa: E402
import guiyu_oneiros as gy  # noqa: E402

gy.NAME = "MegamastaxAmblyodus"
gy.BACK = (0.17, 0.20, 0.17)
gy.FLANK = (0.36, 0.40, 0.34)
gy.BELLY = (0.72, 0.72, 0.62)
gy.BLOTCH = (0.10, 0.12, 0.10)
gy.BONE = (0.40, 0.40, 0.33)
gy.BONE_DARK = (0.22, 0.23, 0.19)
gy.FIN = (0.30, 0.32, 0.27)
gy.FIN_EDGE = (0.50, 0.52, 0.45)
# Guiyu-like fusiform body, but a longer, tapering snout and a long gape (Megamastax = "big
# mouth": the dentary is long and the gape runs back well behind the eye). Deepest at the
# first dorsal, not at the skull; head no wider than the trunk.
gy.PROF = ef.Profile([
    (-0.80, 0.010, 0.010, 0.012, -0.012),
    (-0.775, 0.042, 0.046, 0.046, -0.004),
    (-0.72, 0.078, 0.088, 0.084, 0.004),
    (-0.62, 0.106, 0.120, 0.114, 0.010),
    (-0.48, 0.124, 0.146, 0.134, 0.016),
    (-0.30, 0.128, 0.160, 0.140, 0.020),
    (-0.10, 0.120, 0.150, 0.130, 0.022),
    (0.10, 0.100, 0.130, 0.112, 0.030),
    (0.30, 0.070, 0.092, 0.080, 0.046),
    (0.42, 0.052, 0.068, 0.058, 0.066),
    (0.60, 0.028, 0.036, 0.030, 0.124),
    (0.80, 0.004, 0.006, 0.005, 0.215),
], power=lambda y: 2.2)
gy.EYE_Y = -0.675
MOUTH_END = -0.545


def mouth_z(y):
    # gape slopes slightly down toward the jaw joint
    t = max(0.0, min(1.0, (y + 0.79) / 0.25))
    return gy.PROF.CZ(y) - gy.PROF.HB(y) * (0.12 + 0.22 * t)


gy.mouth_z = mouth_z


def fins(mb):
    """guiyu_oneiros.fins with a deeper, forked heterocercal tail (upper lobe along the
    upturned axis, larger hypochordal lobe below), as in Zhu et al. 2009's Guiyu."""
    import math
    from mathutils import Vector
    P = gy.PROF
    rays = lambda n: ef.ray_color(gy.FIN, gy.RAY, gy.FIN_EDGE, n)  # noqa: E731
    ef.median_fin(mb, P, -0.27, -0.10, lambda u: 0.15 * (1 - u) ** 0.8 + 0.01, rays(5), sweep=0.7, cols=ef.ray_cols(5), rows=2)
    ef.median_fin(mb, P, 0.18, 0.36, lambda u: 0.12 * math.sin(math.pi * (0.25 + 0.75 * u)) ** 0.7 + 0.008,
                  rays(5), sweep=0.8, cols=ef.ray_cols(5), rows=2)
    ef.median_fin(mb, P, 0.20, 0.36, lambda u: 0.10 * math.sin(math.pi * (0.25 + 0.75 * u)) ** 0.7 + 0.008,
                  rays(4), sign=-1, sweep=0.8, cols=ef.ray_cols(4), rows=2)
    axis, edge, axis_t, edge_t = [], [], [], []
    n = ef.ray_cols(9)
    for i in range(n):
        u = i / (n - 1)
        y = 0.40 + 0.40 * u
        axis.append((0.0, y, P.bot(y) + 0.006))
        L = 0.27 * math.sin(math.pi * min(1.0, u * 1.15) ** 0.7) ** 1.1 * (1 - 0.25 * u) + 0.004
        edge.append((0.0, y + 0.65 * L, P.bot(y) - L))
        axis_t.append((0.0, y, P.top(y) - 0.004))
        Lt = 0.075 * math.sin(math.pi * min(1.0, u * 1.05) ** 0.8) + 0.004
        edge_t.append((0.0, y + 0.5 * Lt, P.top(y) + Lt))
    ef.caudal_web(mb, axis, edge, rays(9), rows=3)
    ef.caudal_web(mb, axis_t[::2], edge_t[::2], rays(5), rows=2)
    for s in (1, -1):
        root = Vector((s * P.W(-0.42) * 0.85, -0.42, P.CZ(-0.42) - P.HB(-0.42) * 0.55))
        tip = root + Vector((s * 0.15, 0.17, -0.08))
        ef.lobe(mb, root, root.lerp(tip, 0.5), 0.03, lambda t, co: nh.lerp(gy.FLANK, gy.BLOTCH, 0.3 * t), sides=8)
        ef.lobe_fringe(mb, root, tip, (-s * 0.5, 1.0, -0.2),
                       lambda t: 0.02 * math.sin(math.pi * t) + 0.005,
                       lambda t: 0.07 * math.sin(math.pi * min(1.0, t * 1.1)) ** 0.7 + 0.005, rays(4), cols=ef.ray_cols(4))
        ef.spine(mb, root + Vector((0.0, -0.02, 0.01)), root + Vector((s * 0.16, 0.12, -0.09)), 0.013,
                 gy.SPINE, gy.SPINE_RIDGE, bend=(s * 0.005, 0.0, 0.01))
        ef.paired_fin(mb, P, s, 0.02, 0.10, -1.05, lambda u: 0.09 * (1 - u) ** 0.6 + 0.01,
                      0.6, 0.6, 0.9, ef.ray_color(gy.FIN, gy.RAY, gy.FIN_EDGE, 1, rays=False), cols=5, rows=2)
        pr = P.point(0.01, -1.1)
        pr.x *= s
        ef.spine(mb, pr, pr + Vector((s * 0.05, 0.12, -0.06)), 0.009, gy.SPINE, gy.SPINE_RIDGE)


def build():
    from mathutils import Vector
    P = gy.PROF
    mb = nh.MeshBuilder()
    ef.head_shell(mb, P, gy.Y_HEAD, gy.head_color, ny=15, na=26, grow=0.005)
    ef.scale_shell(mb, P, gy.Y_HEAD - 0.02, 0.80, 38, 19, gy.scale_color, lift=0.004, fade_y=(0.55, 0.78))
    gy.dorsal_armour(mb)
    fins(mb)
    ef.mouth_line(mb, P, -0.792, MOUTH_END, mouth_z, gy.MOUTH, r=0.011, steps=12, grow=0.005)
    ef.surface_eye(mb, P, gy.EYE_Y, 0.40, 0.030, (0.92, -0.25, 0.25), iris=(0.62, 0.50, 0.22))
    for s in (1, -1):
        p = P.point(-0.762, 0.55)
        p.x *= s
        mb.add(nh.uv_ellipsoid(tuple(p), (0.006, 0.008, 0.006), 5, 3), gy.MOUTH)
    obj = mb.to_object(gy.NAME, roughness=0.45)
    vs = obj.data.vertices
    ys, zs = [v.co.y for v in vs], [v.co.z for v in vs]
    off = Vector((0, -(min(ys) + max(ys)) / 2, -(min(zs) + max(zs)) / 2))
    for v in vs:
        v.co += off
    return obj


if __name__ == "__main__":
    nh.run(build, gy.NAME, **ef.PREVIEW)
