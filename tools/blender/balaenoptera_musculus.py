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
dd.HALF_H_TOP = [(-1.0, 0.012), (-0.988, 0.021), (-0.97, 0.027), (-0.90, 0.040), (-0.78, 0.060), (-0.62, 0.085), (-0.40, 0.11),
                 (-0.15, 0.115), (0.10, 0.105), (0.35, 0.08), (0.55, 0.06), (0.70, 0.04), (0.80, 0.026)]
dd.HALF_H_BOT = [(-1.0, 0.015), (-0.988, 0.028), (-0.97, 0.038), (-0.90, 0.06), (-0.78, 0.09), (-0.62, 0.115), (-0.40, 0.12),
                 (-0.15, 0.11), (0.10, 0.09), (0.35, 0.065), (0.55, 0.045), (0.70, 0.032), (0.80, 0.025)]
dd.CENTER_Z = [(-1.0, -0.01), (-0.80, 0.0), (0.8, 0.0)]
dd.Y_MELON = -2.0

# the gape (mouth line) as rel_z along the head, from the side photos (Colla/Oceanlight 27314,
# 27317): low and nearly straight from the blunt snout tip, sagging a little mid-jaw, then
# sweeping up at the back to the corner just below and in front of the eye
GAPE = [(-1.0, -0.10), (-0.92, -0.22), (-0.80, -0.30), (-0.71, -0.31), (-0.665, -0.24), (-0.645, -0.14)]
Y_CORNER = -0.645
EYE_Y, EYE_R = -0.628, -0.04


def gape(y):
    return dd._interp(GAPE, y)


def head_section(y, a):
    """The loft section with a whale's face: a flatter, broad U-topped rostrum, and the bowed
    lower jaws flaring slightly wider than the upper jaw just below the gape (the 'lip' ledge
    that shows from the side and head-on)."""
    f = nh.smoothstep(-0.56, -0.66, y)
    if f <= 0.0:
        return dd.section(y, a)
    s = math.sin(a)
    n = 2.25 + 0.9 * f * max(s, 0.0)        # flatter top of the rostrum
    p = dd.section(y, a, n)
    hz = dd.ht(y) if p.z >= dd.zc(y) else dd.hb(y)
    r = (p.z - dd.zc(y)) / max(hz, 1e-4)
    g = gape(min(y, Y_CORNER))
    corner = nh.smoothstep(Y_CORNER + 0.03, Y_CORNER - 0.01, y)  # the lip ends at the mouth corner
    below = r - g
    if below < 0.0:   # lower jaw: bowed out just under the lip, rounding into the deep throat
        k = 1.0 + 0.04 * corner * nh.smoothstep(0.0, -0.14, below) * nh.smoothstep(-0.80, -0.30, below)
    else:             # upper jaw: tucked in a little above the gape
        k = 1.0 - 0.02 * corner * nh.smoothstep(0.0, 0.10, below) * (1.0 - nh.smoothstep(0.10, 0.40, below))
    k = 1.0 + (k - 1.0) * f
    return Vector((p.x * k, p.y, p.z))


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
    head = y < -0.64 or (y < -0.56 and dd.rel_z(p) > -0.35)   # face swellings, not fins
    if (dd.outside(p) > 0.008 and not head) or y > dd.Y_PED + 0.02:
        return nh.lerp(base, PALE, 0.5) if n.z < -0.3 else DARK
    r = dd.rel_z(p)
    col = nh.lerp(base, PALE, 0.6 * nh.smoothstep(-0.2, -0.8, r))
    # throat grooves: many long pale-dark furrows from the chin back to the navel
    if y < -0.10 and r < min(-0.30, gape(y) - 0.18):
        xx = p.x / max(dd.w(y), 1e-3)
        g = 0.5 + 0.5 * math.cos(xx * 34.0)
        col = nh.lerp(col, GROOVE, 0.65 * nh.smoothstep(0.72, 0.95, g) * nh.smoothstep(-0.10, -0.25, y))
    # dark lip line
    if y < Y_CORNER + 0.004:
        col = nh.lerp(col, (0.10, 0.12, 0.16), (1.0 - nh.smoothstep(0.02, 0.06, abs(r - gape(y)))) * nh.smoothstep(-0.985, -0.95, y))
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
        if -0.98 < p.y < -0.12 and r < min(-0.28, gape(p.y) - 0.18) and dd.outside(p) < 0.01:
            xx = p.x / max(dd.w(y), 1e-3)
            g = 0.5 + 0.5 * math.cos(xx * 34.0)
            fade = nh.smoothstep(-0.98, -0.9, p.y) * nh.smoothstep(-0.12, -0.25, p.y) * nh.smoothstep(-0.28, -0.45, r)
            d -= 0.0045 * nh.smoothstep(0.70, 0.95, g) * fade
        if -0.985 < p.y < -0.70 and r > 0.6:
            ridge = 1.0 - nh.smoothstep(0.004, 0.012, abs(p.x))
            d += 0.0035 * ridge * nh.smoothstep(-0.985, -0.95, p.y)
        if -0.76 < p.y < -0.70 and r > 0.6:   # the raised splash guard round the front of the blowholes
            d += 0.012 * (1.0 - nh.smoothstep(0.0, 0.034, abs(p.x))) * (1.0 - nh.smoothstep(0.0, 0.032, abs(p.y + 0.735)))
        if p.y < Y_CORNER + 0.004 and dd.outside(p) < 0.01:   # the gape: a sunk lip line to the mouth corner
            gd = abs(r - gape(p.y)) * max(dd.hb(y), 1e-3)
            d -= 0.0035 * (1.0 - nh.smoothstep(0.003, 0.011, gd)) * nh.smoothstep(-0.985, -0.95, p.y) \
                * nh.smoothstep(Y_CORNER + 0.004, Y_CORNER - 0.006, p.y)
        if -0.68 < p.y < -0.58 and p.z > dd.zc(y) - dd.hb(y) * 0.4:   # the swelling round the eye, a soft brow above
            ez = dd.zc(EYE_Y) + EYE_R * dd.ht(EYE_Y)
            de = math.hypot((p.y - EYE_Y) / 0.028, (p.z - ez) / 0.022)
            d += 0.0022 * (1.0 - nh.smoothstep(0.3, 1.0, de)) * nh.smoothstep(0.02, 0.06, abs(p.x))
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
        y = EYE_Y
        z = dd.zc(y) + EYE_R * dd.ht(y)
        at = Vector((sx * dd.w(y) * 1.2, y, z))
        out = Vector((sx, 0.0, 0.1)).normalized()
        hit = tree.ray_cast(at + out * 0.05, -out, 0.3)
        if hit[0] is not None:
            at = hit[0]
        nh.eye(mb, at - out * 0.002, out, 0.0062, DARK, iris=(0.12, 0.08, 0.05), forward=(0, -1, 0))
dd.dorsal, dd.flipper, dd.flukes, dd.body_color = dorsal, flipper, flukes, body_color


def build():
    import nh_cre_core as cc
    from mathutils.bvhtree import BVHTree
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)   # repainted after fusing
    parts.add(dd.loft(dd.Y_TIP, dd.Y_PED + 0.02, 170, 80, head_section), grey)
    parts.add(dd.dorsal(), grey)
    parts.add(dd.flukes(), grey)
    for sg in (-1, 1):
        parts.add(dd.flipper(sg), grey)
    fused = parts.fuse(voxel=0.006, smooth=6, smooth_factor=0.5)
    sculpt(fused)
    fused = cc.decimate(fused, 18000)
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused.copy(), body_color)
    details(mb, tree)
    fused.free()
    return mb.to_object("BalaenopteraMusculus", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "BalaenopteraMusculus", background=(0.05, 0.18, 0.24), views=((35, 25), (-90, 4), (180, -40)))
