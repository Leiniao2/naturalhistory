"""
Procedural Carbonemys cofrinii (Cerrejon, Colombia, middle-late Paleocene, ~60-58 Ma) for map
colonies: a giant side-necked freshwater turtle (Podocnemididae) with a shell about 1.7 m
long, living alongside Titanoboa in a hot tropical swamp forest.

Shown swimming: a broad, smooth, rounded carapace without horns, a very large,
broad head with powerful, heavy jaws (big enough to tackle crocodile-sized prey),
a neck that folds sideways (pleurodire), webbed paddle-like limbs and a short tail.
Dark olive-brown shell with paler rims, olive-grey skin.
Faces -Y, pivot at the body centre (swimmer).

Usage:
  blender --background --python tools/blender/carbonemys_cofrinii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CarbonemysCofrinii.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SHELL = (0.26, 0.22, 0.15)
SHELL_RIM = (0.42, 0.36, 0.24)
SEAM = (0.10, 0.11, 0.07)
SKIN = (0.38, 0.35, 0.27)
BELLY = (0.66, 0.62, 0.48)
JAW = (0.50, 0.48, 0.38)
EYE = (0.10, 0.08, 0.04)


def build():
    b = nh.MeshBuilder()
    # domed carapace, widest behind the middle (podocnemidid), shallow rim
    def dome(v):
        k = 1.0 + 0.10 * max(0.0, v.z) ** 2 - 0.35 * max(0.0, -v.z) ** 2
        return k * (1.0 + 0.06 * v.y)
    b.add(nh.ellipsoid((0, 0, 0.0), (0.50, 0.58, 0.25), subdivisions=5, deform=dome), SHELL)
    b.add(nh.ellipsoid((0, 0, -0.07), (0.40, 0.50, 0.09), subdivisions=4), BELLY)       # plastron
    # thick neck, held forward and a little to one side; big broad flat-topped head
    b.add(nh.tube([(0, -0.40, -0.01), (0.02, -0.56, 0.0), (0.04, -0.66, 0.01)], [0.115, 0.10, 0.09], sides=14,
                  scale_xy=(1.0, 0.8)), SKIN)
    b.add(nh.ellipsoid((0.045, -0.75, 0.015), (0.105, 0.12, 0.062), subdivisions=4,
                       deform=lambda v: 1.0 - 0.18 * max(0.0, -v.y) * abs(v.x)), SKIN)     # broad, triangular skull
    b.add(nh.ellipsoid((0.045, -0.80, -0.035), (0.092, 0.095, 0.035), subdivisions=3), JAW)  # heavy lower jaw
    b.add(nh.ellipsoid((0.045, -0.86, 0.005), (0.06, 0.05, 0.045), subdivisions=3), SKIN)    # blunt snout
    for sx in (-1, 1):
        # front limb: stout arm sweeping back into a broad webbed hand
        b.add(nh.tube([(sx * 0.36, -0.30, -0.04), (sx * 0.52, -0.30, -0.06), (sx * 0.62, -0.24, -0.07)],
                      [0.07, 0.06, 0.05], sides=10, scale_xy=(1.0, 0.55)), SKIN)
        b.add(nh.tube([(sx * 0.60, -0.25, -0.07), (sx * 0.70, -0.19, -0.075), (sx * 0.77, -0.10, -0.08),
                       (sx * 0.80, -0.02, -0.08)], [0.05, 0.085, 0.07, 0.025], sides=10, scale_xy=(1.0, 0.22)), SKIN)
        # hind limb: thick thigh and a wide webbed foot
        b.add(nh.tube([(sx * 0.32, 0.38, -0.05), (sx * 0.44, 0.50, -0.07), (sx * 0.50, 0.58, -0.08)],
                      [0.08, 0.065, 0.05], sides=10, scale_xy=(1.0, 0.55)), SKIN)
        b.add(nh.tube([(sx * 0.49, 0.57, -0.08), (sx * 0.55, 0.65, -0.085), (sx * 0.60, 0.74, -0.09),
                       (sx * 0.62, 0.80, -0.09)], [0.05, 0.085, 0.07, 0.025], sides=10, scale_xy=(1.0, 0.22)), SKIN)
    b.add(nh.tube([(0, 0.52, -0.04), (0, 0.66, -0.06)], [0.05, 0.0], sides=8), SKIN)
    fused = b.fuse(voxel=0.012, smooth=3, smooth_factor=0.5, max_tris=12000)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            c = l[col]
            c = (c[0], c[1], c[2])
            p = l.vert.co
            e = (p.x / 0.5) ** 2 + (p.y / 0.58) ** 2
            if l.vert.normal.z > 0.2 and e < 1.05:
                dist, _ = noise.voronoi(Vector((p.x * 4.5, p.y * 4.5, 0)), distance_metric="DISTANCE")
                c = nh.lerp(SEAM, SHELL, nh.smoothstep(0.02, 0.1, dist[1] - dist[0]))
                c = nh.lerp(c, SHELL_RIM, nh.smoothstep(0.82, 1.0, e))
                c = nh.lerp(c, SEAM, 0.25 * max(0.0, noise.noise(p * 12)))
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    mb.add(fused)
    for sx in (-1, 1):
        mb.add(nh.ellipsoid((0.045 + sx * 0.072, -0.81, 0.04), (0.016,) * 3, subdivisions=2), EYE)
    obj = mb.to_object("CarbonemysCofrinii")
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "CarbonemysCofrinii", background=(0.04, 0.10, 0.13), views=((35, 35), (-90, 5), (0, 80)))
