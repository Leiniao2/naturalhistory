"""
Procedural harp sponge (Chondrocladia lyra) for the map, Fixed style.

A carnivorous deep-sea sponge: a harp- or lyre-shaped fan of vertical branches rising from a
horizontal stolon, each branch tip swollen with a small cluster of reproductive balls. Pale
grey-lilac, almost translucent. Built on the shared Vauxia branch/hollow-tube plan
(nh_vauxia.py), with extra ball-shaped swellings added at each branch tip.
Pivot at the base (z = 0).

Usage:
  blender --background --python tools/blender/chondrocladia_lyra.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HarpSponge.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_vauxia as vx  # noqa: E402

PALETTE = dict(
    body=(0.74, 0.70, 0.78),
    shade=(0.56, 0.52, 0.62),
    fibre=(0.86, 0.82, 0.90),
    pore=(0.46, 0.42, 0.52),
    rim=(0.82, 0.78, 0.86),
    vent=(0.34, 0.30, 0.40),
    holdfast=(0.50, 0.46, 0.52),
)

N_BRANCHES = 5
BRANCHES = [
    vx.Branch(parent=-1, t=0.0, azim=0.0, tilt=tilt, length=0.55 + 0.1 * abs(i - N_BRANCHES // 2),
              r0=0.020, r1=0.014, upturn=0.55, start=(i * 0.11 - 0.22, 0.0), depth=0.15)
    for i, tilt in enumerate([-28, -12, 2, 16, 30])
]

HOLDFAST = [((i * 0.11 - 0.22, 0.0, 0.0), (0.045, 0.02, 0.012)) for i in range(N_BRANCHES)]
HOLDFAST.append(((0.0, 0.0, 0.0), (0.28, 0.025, 0.012)))


def build():
    obj = vx.build("HarpSponge", BRANCHES, HOLDFAST, PALETTE,
                    wall=0.006, voxel=0.009, max_tris=5000, net_freq=30.0, seed=12, mud=None)
    # ball-like reproductive swellings at each branch tip
    import bmesh
    from mathutils import Vector
    mesh = obj.data
    bm2 = bmesh.new()
    bm2.from_mesh(mesh)
    col2 = bm2.loops.layers.color.get("Col")
    mb = nh.MeshBuilder()
    vmap = {v: mb.bm.verts.new(v.co) for v in bm2.verts}
    for f in bm2.faces:
        nf = mb.bm.faces.new([vmap[v] for v in f.verts])
        nf.smooth = True
        for loop, sl in zip(nf.loops, f.loops):
            loop[mb.col] = sl[col2]
    bm2.free()
    tip_z = [0.55 - 0.1 * abs(i - N_BRANCHES // 2) for i in range(N_BRANCHES)]
    for i, (tilt, tz) in enumerate(zip([-28, -12, 2, 16, 30], tip_z)):
        import math
        x0 = i * 0.11 - 0.22
        rad = math.radians(tilt)
        tip = Vector((x0 + math.sin(rad) * tz, 0.0, math.cos(rad) * tz))
        for k in range(3):
            off = Vector((0.0, (k - 1) * 0.012, k * 0.006))
            mb.add(nh.ellipsoid(tuple(tip + off), (0.016, 0.016, 0.016), subdivisions=1), PALETTE["rim"])
    obj2 = mb.to_object("HarpSponge", roughness=0.75)
    nh.ground_to_zero(obj2)
    return obj2


if __name__ == "__main__":
    nh.run(build, "HarpSponge", ground=(0.18, 0.18, 0.22), background=(0.01, 0.03, 0.07),
           views=((0, 10), (90, 10), (-90, 15)))
