"""
Spinoloricus cinziae, a loriciferan from the oxygen-free brine at the bottom of the
Mediterranean's L'Atalante basin: a microscopic animal whose rear body sits in a vase-shaped
'lorica' (a corset of lengthwise cuticular plates with a frilled rim), from which a neck and a
domed head (introvert) emerge, the head ringed with several crowns of long, fine spines
(scalids) fanning out forward and sideways around a protruding mouth cone. Pale amber cuticle.
Drift style: pivot at the centre, faces -Y (head forward).

Output: Assets/Resources/Models/Species/Spinoloricus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

LORICA = (0.86, 0.70, 0.42)
PLATE_EDGE = (0.62, 0.46, 0.24)
SOFT = (0.95, 0.86, 0.70)
SPINE = (0.70, 0.52, 0.28)
CONE = (0.90, 0.78, 0.58)
PLATES = 10


def build():
    mb = nh.MeshBuilder()
    # lorica: a cone along +Y, widest at the front rim and tapering to a blunt rear (Danovaro et al. 2010)
    prof = [(0.00, 0.20), (0.15, 0.205), (0.30, 0.195), (0.45, 0.17), (0.60, 0.13), (0.72, 0.085), (0.80, 0.035)]
    pts, radii = [], []
    for (y0, r0), (y1, r1) in zip(prof, prof[1:]):
        for k in range(4):
            u = k / 4
            pts.append(Vector((0, y0 + (y1 - y0) * u, 0)))
            radii.append(r0 + (r1 - r0) * u)
    pts.append(Vector((0, 0.82, 0)))
    radii.append(0.0)
    bm = nh.tube(pts, radii, sides=PLATES * 4)
    # flute the surface into lengthwise plates
    for v in bm.verts:
        a = math.atan2(v.co.z, v.co.x)
        f = 1.0 - 0.06 * abs(math.sin(a * PLATES / 2))
        v.co.x *= f
        v.co.z *= f

    def lcol(co, n):
        a = math.atan2(co.z, co.x)
        return PLATE_EDGE if abs(math.sin(a * PLATES / 2)) > 0.93 else LORICA
    mb.add(bm, lcol)
    # frilled rim: short spikes around the front edge
    for k in range(PLATES * 2):
        a = k / (PLATES * 2) * math.tau
        o = Vector((math.cos(a), 0, math.sin(a)))
        mb.add(nh.tube([o * 0.20 + Vector((0, 0.02, 0)), o * 0.235 + Vector((0, -0.06, 0))], [0.012, 0.0], sides=3),
               PLATE_EDGE, smooth=False)
    # neck and introvert (head)
    mb.add(nh.tube([Vector((0, 0.05, 0)), Vector((0, -0.12, 0)), Vector((0, -0.20, 0))], [0.16, 0.15, 0.17],
                   sides=16), SOFT)
    mb.add(nh.uv_ellipsoid((0, -0.30, 0), (0.19, 0.16, 0.19), segments=18, rings=10), SOFT)
    # crowns of long, fine scalids fanning out forward and sideways from the everted introvert
    for ring, (y, n, ln, el) in enumerate(((-0.41, 14, 0.32, 72), (-0.36, 20, 0.40, 58), (-0.30, 26, 0.44, 44),
                                           (-0.24, 26, 0.42, 30), (-0.18, 22, 0.32, 16))):
        for k in range(n):
            a = k / n * math.tau + ring * 0.37
            o = Vector((math.cos(a), 0, math.sin(a)))
            r = 0.19 * math.sqrt(max(0.05, 1.0 - ((y + 0.30) / 0.16) ** 2))
            base = Vector((0, y, 0)) + o * r
            e = math.radians(el + 6 * math.sin(k * 2.3))
            d = o * math.cos(e) + Vector((0, -math.sin(e), 0))
            l = ln * (0.85 + 0.15 * math.sin(k * 1.7 + ring))
            mid = base + d * l * 0.5 + Vector((0, 0.03 * l, 0))   # a slight backward curl
            tip = base + d * l + Vector((0, 0.10 * l, 0))
            mb.add(nh.tube([base, mid, tip], [0.0065, 0.004, 0.0], sides=3), SPINE, smooth=False)
    # mouth cone
    mb.add(nh.tube([Vector((0, -0.42, 0)), Vector((0, -0.52, 0)), Vector((0, -0.58, 0))], [0.07, 0.045, 0.02],
                   sides=10), CONE)
    return ec.centre(mb.to_object("Spinoloricus", roughness=0.35))


if __name__ == "__main__":
    nh.run(build, "Spinoloricus", background=(0.05, 0.10, 0.14), views=((35, 25), (90, 5), (-35, 20)))
