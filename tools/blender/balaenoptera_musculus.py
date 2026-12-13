"""
Procedural blue whale (Balaenoptera musculus, Pleistocene to today, all oceans)
for map colonies.

The largest animal that has ever lived, up to about 30 m long and 150-190
tonnes, a rorqual that lunges through swarms of krill with its throat pleats
ballooning, taking up to 4 tonnes of krill a day. A long, slender, streamlined
body, a broad, flat, U-shaped head with a central ridge leading to the
blowholes, a tiny dorsal fin far back, slim flippers and wide flukes. Mottled
blue-grey skin, paler below, with dozens of long throat grooves.

Reuses the cetacean loft from delphinus_delphis.py with rorqual proportions,
fins and colours. Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/balaenoptera_musculus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BalaenopteraMusculus.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import delphinus_delphis as dd  # noqa: E402

BLUE = (0.36, 0.45, 0.56)
DARK = (0.22, 0.29, 0.38)
PALE = (0.62, 0.68, 0.74)
GROOVE = (0.20, 0.24, 0.30)

# long slender body; the head broad and flat on top, the throat deep
# top view: a broad, flat U-shaped rostrum (nearly parallel-sided back to the blowholes), the
# body widest at the flippers, a long narrow tail stock
dd.HALF_W = [(-1.0, 0.045), (-0.985, 0.072), (-0.95, 0.092), (-0.88, 0.106), (-0.78, 0.116), (-0.62, 0.126),
             (-0.45, 0.13), (-0.15, 0.124), (0.10, 0.103), (0.35, 0.072), (0.55, 0.042), (0.70, 0.026), (0.80, 0.022)]
dd.HALF_H_TOP = [(-1.0, 0.012), (-0.97, 0.025), (-0.90, 0.040), (-0.78, 0.060), (-0.62, 0.085), (-0.40, 0.11),
                 (-0.15, 0.115), (0.10, 0.105), (0.35, 0.08), (0.55, 0.06), (0.70, 0.04), (0.80, 0.026)]
dd.HALF_H_BOT = [(-1.0, 0.015), (-0.97, 0.035), (-0.90, 0.06), (-0.78, 0.09), (-0.62, 0.115), (-0.40, 0.12),
                 (-0.15, 0.11), (0.10, 0.09), (0.35, 0.065), (0.55, 0.045), (0.70, 0.032), (0.80, 0.025)]
dd.CENTER_Z = [(-1.0, -0.01), (-0.80, 0.0), (0.8, 0.0)]
dd.Y_MELON = -2.0


def dorsal():
    """Tiny, slightly hooked dorsal fin three-quarters of the way back."""
    base_z = lambda y: dd.zc(y) + dd.ht(y) - 0.015  # noqa: E731
    front, back = (0.38, base_z(0.38)), (0.50, base_z(0.50))
    apex = (0.50, dd.ht(0.47) + 0.05)
    notch = (0.49, base_z(0.49) + 0.015)
    pts = [front] + dd.curve(front, apex, 0.06, 6) + dd.curve(apex, notch, -0.1, 4) + [notch, back]
    pts += dd.curve(back, front, 0.0, 3)[1:]
    th = [0.035 for _p in pts]
    return dd.fin_slab(pts, th, lambda u, v: (Vector((0.0, u, v)), Vector((1.0, 0.0, 0.0))))


def flipper(sign):
    """Slim, pointed pectoral flipper."""
    droop, sweep = math.radians(30), 1.1
    def frame(u, v):
        x = sign * (dd.w(u) * 0.75 + v * math.cos(droop))
        z = dd.zc(u) - dd.hb(u) * 0.5 - v * math.sin(droop)
        return Vector((x, u + v * sweep, z)), Vector((sign * math.sin(droop), 0.0, math.cos(droop)))
    a, b = (-0.62, 0.0), (-0.56, 0.0)
    tip = (-0.60, 0.20)
    pts = [a] + dd.curve(a, tip, 0.08, 7) + dd.curve(tip, b, 0.06, 6) + [b]
    th = [0.03 - 0.015 * min(1.0, v / 0.2) for _u, v in pts]
    return dd.fin_slab(pts, th, frame)


def flukes():
    half = [(0.0, 0.76), (0.03, 0.79)] + dd.curve((0.03, 0.79), (0.26, 0.98), -0.08, 9) \
        + dd.curve((0.26, 0.98), (0.02, 0.95), -0.04, 8) + [(0.02, 0.95), (0.0, 0.93)]
    pts = half + [(-x, y) for x, y in reversed(half[1:-1])]
    th = [0.04 - 0.02 * min(1.0, abs(x) / 0.26) for x, _y in pts]
    return dd.fin_slab(pts, th, lambda u, v: (Vector((u, v, dd.zc(dd.Y_PED))), Vector((0.0, 0.0, 1.0))))


def body_color(p, n):
    y = p.y
    mott = noise.noise(p * 42.0)
    base = nh.lerp(BLUE, PALE, 0.5 * nh.smoothstep(0.2, 0.7, mott))
    base = nh.lerp(base, DARK, 0.4 * nh.smoothstep(0.0, -0.6, noise.noise(p * 15.0 + Vector((3, 1, 2)))))
    if dd.outside(p) > 0.008 or y > dd.Y_PED + 0.02:
        return nh.lerp(base, PALE, 0.5) if n.z < -0.3 else DARK
    r = dd.rel_z(p)
    col = nh.lerp(base, PALE, 0.6 * nh.smoothstep(-0.2, -0.8, r))
    # throat grooves: many long pale-dark furrows from the chin back to the navel
    if y < -0.10 and r < -0.30:
        xx = p.x / max(dd.w(y), 1e-3)
        g = 0.5 + 0.5 * math.cos(xx * 34.0)
        col = nh.lerp(col, GROOVE, 0.55 * nh.smoothstep(0.75, 0.95, g) * nh.smoothstep(-0.10, -0.25, y))
    # dark lip line
    col = nh.lerp(col, (0.10, 0.12, 0.16), 1.0 - nh.smoothstep(0.02, 0.07, abs(r + 0.25 + 0.0 * y)) if y < -0.64 else 0.0)
    return col


def sculpt(bm):
    """Geometry that shows at map size: the ventral throat pleats from the chin to the navel,
    the median rostral ridge from the snout tip to the splash guard in front of the
    blowholes, and a faint ripple on the flanks."""
    bm.normal_update()
    offs = []
    for v in bm.verts:
        p, n = v.co, v.normal
        d = noise.noise(p * 30.0) * 0.0008
        y = max(min(p.y, dd.Y_PED), dd.Y_TIP)
        r = dd.rel_z(p)
        if -0.98 < p.y < -0.12 and r < -0.28 and dd.outside(p) < 0.01:
            xx = p.x / max(dd.w(y), 1e-3)
            g = 0.5 + 0.5 * math.cos(xx * 34.0)
            fade = nh.smoothstep(-0.98, -0.9, p.y) * nh.smoothstep(-0.12, -0.25, p.y) * nh.smoothstep(-0.28, -0.45, r)
            d -= 0.0032 * nh.smoothstep(0.72, 0.95, g) * fade
        if -0.985 < p.y < -0.70 and r > 0.6:
            ridge = 1.0 - nh.smoothstep(0.004, 0.012, abs(p.x))
            d += 0.0035 * ridge * nh.smoothstep(-0.985, -0.95, p.y)
        if -0.76 < p.y < -0.70 and r > 0.6:   # the raised splash guard round the front of the blowholes
            d += 0.006 * (1.0 - nh.smoothstep(0.0, 0.03, abs(p.x))) * (1.0 - nh.smoothstep(0.0, 0.03, abs(p.y + 0.735)))
        offs.append((v, n * d))
    for v, o in offs:
        v.co += o
    bm.normal_update()


def details(mb, tree):
    # paired blowholes: dark slits sunk behind the splash guard
    for sx in (-1, 1):
        y = -0.705
        mb.add(nh.ellipsoid((sx * 0.011, y, dd.zc(y) + dd.ht(y) - 0.0015), (0.006, 0.016, 0.0035), subdivisions=1),
               (0.05, 0.06, 0.08))
    # small eyes just above and behind the corner of the mouth, set in a socket
    for sx in (-1, 1):
        y = -0.625
        z = dd.zc(y) - dd.hb(y) * 0.18
        at = Vector((sx * dd.w(y) * 1.2, y, z))
        out = Vector((sx, 0.0, 0.1)).normalized()
        hit = tree.ray_cast(at + out * 0.05, -out, 0.3)
        if hit[0] is not None:
            at = hit[0]
        nh.eye(mb, at, out, 0.0075, DARK, iris=(0.12, 0.08, 0.05), forward=(0, -1, 0))
dd.dorsal, dd.flipper, dd.flukes, dd.body_color = dorsal, flipper, flukes, body_color


def build():
    import nh_cre_core as cc
    from mathutils.bvhtree import BVHTree
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)   # repainted after fusing
    parts.add(dd.loft(dd.Y_TIP, dd.Y_PED + 0.02, 170, 56, dd.section), grey)
    parts.add(dd.dorsal(), grey)
    parts.add(dd.flukes(), grey)
    for sg in (-1, 1):
        parts.add(dd.flipper(sg), grey)
    fused = parts.fuse(voxel=0.007, smooth=6, smooth_factor=0.5)
    sculpt(fused)
    fused = cc.decimate(fused, 16000)
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused.copy(), body_color)
    details(mb, tree)
    fused.free()
    return mb.to_object("BalaenopteraMusculus", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "BalaenopteraMusculus", background=(0.05, 0.18, 0.24), views=((35, 25), (-90, 4), (180, -40)))
