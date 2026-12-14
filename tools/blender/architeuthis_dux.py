"""
Procedural giant squid (Architeuthis dux, Pleistocene to today, deep oceans
worldwide) for map colonies.

One of the largest invertebrates, females up to about 12-13 m long including the
two long feeding tentacles (the mantle alone about 2 m): a long, muscular,
torpedo-shaped mantle with a pair of small, rounded fins at the rear, a head
with the largest eyes in the animal kingdom (up to 27 cm across), eight thick
sucker-lined arms and two whip-like tentacles ending in toothed sucker clubs.
It hunts in the dark at 300-1,000 m and is the favourite prey of sperm whales.
Deep reddish-purple chromatophores over a paler body.

Reuses the squid mantle, head and arm helpers of wyoteuthis.py. Pivot at the
body centre, arms forward (-Y), back up (+Z).

Usage:
  blender --background --python tools/blender/architeuthis_dux.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArchiteuthisDux.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import wyoteuthis as wy  # noqa: E402

wy.PALE = (0.86, 0.62, 0.56)
wy.DORSAL = (0.58, 0.16, 0.16)
wy.SPOT = (0.40, 0.08, 0.10)
wy.FIN = (0.78, 0.40, 0.36)
wy.FIN_EDGE = (0.55, 0.18, 0.18)
wy.ARM = (0.72, 0.32, 0.28)
wy.HOOK = (0.95, 0.88, 0.82)

# Mantle (collar y=-0.36 to tail tip y=0.985, ML ~1.35 units): a long muscular cylinder,
# widest a little behind the collar (width ~0.22 ML), parallel-sided for the front half and
# tapering only over the rear third into the pointed tail between the fins (Ranheim 1954,
# NHM F 74346 / F 88555 specimens).
wy.MANTLE_R = [(-0.38, 0.128), (-0.30, 0.140), (-0.10, 0.148), (0.15, 0.146), (0.35, 0.138),
               (0.52, 0.120), (0.66, 0.094), (0.78, 0.068), (0.88, 0.044), (0.95, 0.022), (0.985, 0.004)]

FIN_Y0, FIN_Y1 = 0.55, 0.965   # fins ~31% of ML (Roper & Young 1972: ~34% ML)
FIN_W = 0.13                   # span beyond the mantle wall at the broadest point
ARM_LEN = 1.12                 # arms ~0.83 ML
TENT_TIP_Y = -5.70             # whole animal ~5 ML: tentacles ~3.7 ML


def fin(sign):
    """Small ovoid fin, broadest in its rear half with a broadly rounded end: a lens-section
    aerofoil (thick at the root, thin rounded edge), not a flat panel."""
    bm = bmesh.new()
    nv, nu = 16, 7
    top, bot = [], []
    for i in range(nv):
        v = i / (nv - 1)
        y = FIN_Y0 + (FIN_Y1 - FIN_Y0) * v
        # ovoid outline: narrower in front, broadest at v~0.55, broadly rounded behind
        w = FIN_W * (math.sin(math.pi * min(1.0, v / 0.55) * 0.5) ** 0.7 if v < 0.55
                     else math.cos(math.pi * 0.5 * (v - 0.55) / 0.45) ** 0.6)
        w = max(w, 0.004)
        root = wy.mr(y) * 0.80
        tr, rr = [], []
        for j in range(nu):
            u = j / (nu - 1)
            x = sign * (root + u * (w + wy.mr(y) * 0.2))
            th = 0.022 * (1.0 - u * u) ** 0.8 * (0.35 + 0.65 * math.sin(math.pi * v) ** 0.5) + 0.0015
            # fins sit level with the mantle axis, tips curling very slightly up
            z = 0.012 * u * u
            tr.append(bm.verts.new((x, y, z + th)))
            rr.append(tr[-1] if j == nu - 1 else bm.verts.new((x, y, z - th)))
        top.append(tr)
        bot.append(rr)
    for i in range(nv - 1):
        for j in range(nu - 1):
            bm.faces.new([top[i][j], top[i][j + 1], top[i + 1][j + 1], top[i + 1][j]])
            bm.faces.new([bot[i][j], bot[i + 1][j], bot[i + 1][j + 1], bot[i][j + 1]])
    # close the root and the front and rear ends
    for i in (0, nv - 1):
        bm.faces.new(top[i] + bot[i][-2::-1])
    for i in range(nv - 1):
        bm.faces.new([top[i][0], top[i + 1][0], bot[i + 1][0], bot[i][0]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def fin_color(co, n):
    u = abs(co.x) - wy.mr(co.y) * 0.8
    col = nh.lerp(wy.FIN, wy.FIN_EDGE, nh.smoothstep(0.05, 0.14, u))
    sp = noise.noise(co * 30.0)
    return nh.lerp(col, wy.SPOT, nh.smoothstep(0.35, 0.55, sp) * 0.5)


def arm_path(k, n_arms=8):
    """Eight thick, muscular arms gathered forward in a loose cone (as in the 2012 Ogasawara
    footage), each tapering from a stout base to a fine tip with a slight outward curl."""
    a = k / n_arms * math.tau + math.pi / n_arms
    ring = 0.072
    length = ARM_LEN * (1.0 + 0.06 * math.cos(a * 2.0))
    pts, radii = [], []
    n = 20
    for i in range(n):
        t = i / (n - 1)
        spread = ring * (1.0 + 1.3 * math.sin(t * math.pi * 0.75)) * (1.0 - 0.15 * t)
        curl = 0.06 * t * t
        x = math.cos(a) * spread + curl * math.cos(a + 1.2)
        z = math.sin(a) * spread * 0.9 + curl * math.sin(a + 1.2)
        pts.append((x, wy.ARM_BASE_Y + 0.06 - length * t, z))
        radii.append(0.042 * (1.0 - t) ** 0.9 + 0.003)
    radii[-1] = 0.0
    return pts, radii, a


def tentacle(sx):
    """Long, thin feeding tentacle (stalk ~2-3 cm thick in a 2 m-ML animal) ending in an
    expanded club about 1/6 of its length, lined with large toothed suckers."""
    pts, radii = [], []
    n = 64
    y0 = wy.ARM_BASE_Y + 0.02
    for i in range(n):
        t = i / (n - 1)
        # the two tentacles leave the arm crown together and drift apart, gently waving
        x = sx * (0.035 + 0.20 * t ** 1.4 + 0.035 * math.sin(t * math.pi * 3.0) * t)
        z = -0.03 + 0.06 * math.sin(t * math.pi * 2.2 + sx * 0.7) * t
        pts.append((x, y0 + (TENT_TIP_Y - y0) * t, z))
        club = nh.smoothstep(0.80, 0.85, t) * (1.0 - nh.smoothstep(0.94, 1.0, t))
        radii.append(0.022 * (1.0 - 0.3 * t) + 0.030 * club)
    radii[-1] = 0.0
    return pts, radii


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)
    parts.add(wy.mantle(), grey)
    # short head, as wide as the mantle opening, with the huge eyes set in its sides
    parts.add(nh.ellipsoid(center=(0, -0.47, 0.0), radii=(0.135, 0.15, 0.118), subdivisions=3), grey)
    for s in (-1, 1):
        parts.add(nh.ellipsoid(center=(s * 0.090, -0.47, 0.012), radii=(0.075, 0.10, 0.09), subdivisions=3), grey)
    parts.add(nh.ellipsoid(center=(0, -0.385, 0.0), radii=(0.13, 0.06, 0.115), subdivisions=3), grey)
    parts.add(nh.tube([(0, -0.30, -0.10), (0, -0.42, -0.12), (0, -0.50, -0.105)], [0.04, 0.032, 0.02], sides=10), grey)
    parts.add(nh.ellipsoid(center=(0, -0.60, 0.0), radii=(0.10, 0.08, 0.09), subdivisions=3), grey)
    fused = parts.fuse(voxel=0.022, smooth=4, smooth_factor=0.5)

    mb = nh.MeshBuilder()
    mb.add(fused, color=wy.body_color)
    for s in (-1, 1):
        mb.add(fin(s), color=fin_color)
        # the giant eye (to 27 cm in a ~2 m mantle = ~0.13 ML): dark pupil ~1/3 of the eye
        # in a pale silvery iris, set flush into the head side
        c = Vector((s * 0.150, -0.47, 0.012))
        mb.add(nh.ellipsoid(center=c, radii=(0.042, 0.088, 0.084), subdivisions=4),
               color=lambda co, n, s=s: (0.02, 0.02, 0.04) if n.x * s > 0.93
               else ((0.62, 0.66, 0.72) if n.x * s > 0.55 else wy.body_color(co, n)))
    for k in range(8):
        pts, radii, a = arm_path(k)
        mb.add(nh.tube(pts, radii, sides=8, cap_start=False), color=wy.arm_color(a))
    for sx in (-1, 1):
        pts, radii = tentacle(sx)
        mb.add(nh.tube(pts, radii, sides=7, cap_start=False), color=wy.arm_color(math.pi / 2 * sx))
    return mb.to_object("ArchiteuthisDux", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "ArchiteuthisDux", background=(0.05, 0.16, 0.22), views=((35, 25), (-90, 8), (0, 90)))
