"""
Procedural Siphusauctum gregarium (Burgess Shale "tulip animal", up to 20 cm).

A long, slender, slightly bending stalk rising from a small rounded holdfast, crowned by a
tulip-shaped calyx with six faint longitudinal lobes (marking the six comb-like filter
plates inside) and a small raised opening at the top. Pale greenish cream calyx with
darker lobe lines and a ringed stalk. Fixed style: pivot on the seabed (z = 0).

Usage:
  blender --background --python tools/blender/siphusauctum_gregarium.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Siphusauctum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

CALYX = (0.80, 0.80, 0.62)
LOBE = (0.52, 0.54, 0.38)
STALK = (0.66, 0.64, 0.48)
STALK_DARK = (0.48, 0.46, 0.34)
HOLD = (0.50, 0.44, 0.34)
APEX = (0.36, 0.28, 0.20)


def calyx_profile(t):
    """Calyx radius at t (0 = base on the stalk, 1 = apex): a bulbous tulip, widest ~2/3 up."""
    if t < 0.66:
        r = 0.15 * math.sin(math.pi * t / 0.66 * 0.5) ** 1.1
    else:
        r = 0.15 * math.sqrt(max(0.0, 1 - ((t - 0.66) / 0.34) ** 2)) ** 0.85
    return max(0.04 * (1 - t) ** 2, r) + 0.01


def build():
    mb = nh.MeshBuilder()
    # stalk ~1.2x the calyx length (O'Brien & Caron 2012 holotype; ROM reconstruction), curving gently
    H_STALK, L_CAL = 0.56, 0.46
    stalk = kit.curve((0, 0, 0.02), (0.07, 0.02, H_STALK * 0.5), (0.03, -0.01, H_STALK), 12)
    radii = [0.036 - 0.008 * k / 12 for k in range(13)]
    radii[-2], radii[-1] = 0.034, 0.045
    mb.add(nh.tube(stalk, radii, sides=10), kit.ringed(STALK, STALK_DARK, period=0.045, sharp=0.2))
    # holdfast: a flattened, irregularly lobed disc
    hold = nh.uv_ellipsoid((0, 0, 0.018), (0.075, 0.07, 0.03), segments=18, rings=8)
    for v in hold.verts:
        a = math.atan2(v.co.y, v.co.x)
        k = 1.0 + 0.22 * math.sin(3 * a + 0.7) + 0.1 * math.sin(5 * a)
        v.co.x *= k
        v.co.y *= k
    mb.add(hold, HOLD)
    c = Vector(stalk[-1])
    axis = (Vector(stalk[-1]) - Vector(stalk[-3])).normalized()
    axis = (axis + Vector((0, 0, 2))).normalized()

    # calyx: lathe of the tulip profile with six rounded lobes (the six filter combs inside)
    bm = bmesh.new()
    rings, segs = 22, 36
    grid = []
    for i in range(1, rings):
        t = i / rings
        r = calyx_profile(t)
        ring = []
        for k in range(segs):
            a = k / segs * math.tau
            lobe = 1.0 + 0.09 * math.cos(6 * a) * math.sin(math.pi * t) ** 0.7
            ring.append(bm.verts.new((math.cos(a) * r * lobe, math.sin(a) * r * lobe * 0.94, t * L_CAL)))
        grid.append(ring)
    bot = bm.verts.new((0, 0, 0.0))
    top = bm.verts.new((0, 0, L_CAL * 0.995))
    for a_, b_ in zip(grid, grid[1:]):
        for k in range(segs):
            kk = (k + 1) % segs
            bm.faces.new([a_[k], a_[kk], b_[kk], b_[k]])
    for k in range(segs):
        kk = (k + 1) % segs
        bm.faces.new([bot, grid[0][kk], grid[0][k]])
        bm.faces.new([top, grid[-1][k], grid[-1][kk]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    rot = Vector((0, 0, 1)).rotation_difference(axis).to_matrix().to_4x4()
    nh.transform(bm, Matrix.Translation(c - axis * 0.01) @ rot)

    def col(co, n):
        rel = co - c
        h = rel.dot(axis) / L_CAL
        a = math.atan2(rel.y, rel.x)
        seam = nh.smoothstep(0.75, 1.0, -math.cos(6 * a))              # grooves between lobes
        comb = 0.5 + 0.5 * math.sin(h * 70.0)                          # comb rows seen through the wall
        cc = nh.lerp(CALYX, LOBE, seam * 0.75)
        cc = nh.lerp(cc, LOBE, comb * 0.18 * math.sin(math.pi * min(max(h, 0.0), 1.0)))
        return nh.lerp(STALK, cc, nh.smoothstep(0.0, 0.12, h))
    mb.add(bm, col)
    # anal opening: a small raised cone at the apex
    ap = c + axis * (L_CAL - 0.045)
    mb.add(nh.tube([ap, ap + axis * 0.065], [0.026, 0.013], sides=10), APEX)
    return ec.ground(mb.to_object("Siphusauctum", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Siphusauctum", fixed=True)
