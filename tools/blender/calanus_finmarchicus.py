"""
Procedural Calanus finmarchicus (a copepod, 2-4 mm): a comma-shaped, translucent body with a
big rounded head-and-chest, a slim jointed tail section ending in two feathery tail prongs,
very long curved first antennae reaching back along the body, rows of paddling legs, a single
red eye spot and a bright orange-red oil sac of stored fat inside.
Usage: blender --background --python tools/blender/calanus_finmarchicus.py -- [--render out.png]
Output: Assets/Resources/Models/Species/CalanusFinmarchicus.fbx
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_barnacle as nb  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.82, 0.88, 0.86)
OIL = (0.95, 0.30, 0.10)
LEG = (0.75, 0.82, 0.80)


def build():
    mb = nh.MeshBuilder()
    rows = [(0, -0.50, 0.0, 0.0, 0.0), (0, -0.46, 0.0, 0.07, 0.07), (0, -0.34, 0.0, 0.12, 0.12),
            (0, -0.14, 0.0, 0.14, 0.14), (0, 0.04, 0.0, 0.11, 0.11), (0, 0.14, 0.0, 0.07, 0.07),
            (0, 0.20, 0.0, 0.05, 0.05), (0, 0.30, 0.0, 0.04, 0.04), (0, 0.40, 0.0, 0.035, 0.035),
            (0, 0.48, 0.0, 0.03, 0.03), (0, 0.50, 0.0, 0.0, 0.0)]
    body = kit.Spine(rows).mesh(sides=14, power=2.0)

    def bcol(co, n):
        seg = 0.5 + 0.5 * math.sin(co.y * 60) if co.y > 0.12 else 0.0
        c = nh.lerp(BODY, (0.55, 0.65, 0.62), 0.5 * seg)
        if -0.36 < co.y < 0.02 and abs(co.x) < 0.07 and n.z > 0.15:   # the orange oil sac showing through
            c = nh.lerp(c, OIL, 0.9)
        return c
    mb.add(body, bcol)
    # red eye spot and rostral filaments
    mb.add(nh.ellipsoid((0, -0.47, 0.03), (0.025, 0.02, 0.02), subdivisions=1), (0.8, 0.1, 0.1))
    # very long first antennae, sweeping out and back
    for sx in (1, -1):
        mb.add(kit.limb([(sx * 0.03, -0.46, 0.03), (sx * 0.22, -0.52, 0.06), (sx * 0.46, -0.30, 0.04),
                         (sx * 0.58, 0.05, 0.02), (sx * 0.52, 0.32, 0.0)],
                        [0.012, 0.010, 0.008, 0.005, 0.002], sides=5, steps=4), LEG)
        for k in range(10):                     # tiny setae along the antennae
            t = 0.2 + 0.07 * k
            mb.add(nh.tube([(sx * (0.2 + 0.38 * t), -0.5 + 0.8 * t, 0.05), (sx * (0.24 + 0.38 * t), -0.5 + 0.8 * t, 0.10)],
                           [0.003, 0.0], sides=3), LEG)
        # swimming legs on the chest, second antennae and mouthparts
        for k in range(4):
            y = -0.22 + k * 0.1
            mb.add(kit.limb([(sx * 0.07, y, -0.09), (sx * 0.14, y + 0.03, -0.18), (sx * 0.17, y + 0.08, -0.24)],
                            [0.015, 0.011, 0.004], sides=5), LEG)
        mb.add(kit.limb([(sx * 0.04, -0.44, -0.05), (sx * 0.10, -0.52, -0.12)], [0.012, 0.004], sides=4), LEG)
    # tail prongs (caudal rami) with a fan of feathery setae
    for sx in (1, -1):
        for k in range(5):
            a = (k - 2) * 0.22
            mb.add(nh.tube([(sx * 0.02, 0.48, 0.0), (sx * 0.02 + math.sin(a) * 0.14, 0.62, 0.0)],
                           [0.007, 0.0015], sides=4), (0.9, 0.92, 0.88))
    return nb.finish(mb, "CalanusFinmarchicus", pivot="center", roughness=0.4)


if __name__ == "__main__":
    nh.run(build, "CalanusFinmarchicus", background=(0.02, 0.07, 0.13), views=((35, 35), (-90, 5), (0, 89)))
