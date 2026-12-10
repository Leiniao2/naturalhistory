"""
Procedural Vespa mandarinia (northern giant hornet, the world's largest hornet) in flight,
for map swarms.

Queens reach about 5 cm, workers about 3.5-4 cm. A large, broad orange-yellow head with
dark eyes, three ocelli and strong toothed mandibles; a dark brown-black thorax; a
pinched waist and a long abdomen banded orange-yellow and dark brown; two pairs of smoky
amber wings, the forewings longer, and orange-brown legs. A 6 mm sting.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/vespa_mandarinia.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GiantHornet.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

ORANGE = (0.95, 0.62, 0.10)
BROWN = (0.16, 0.08, 0.04)
THORAX = (0.10, 0.06, 0.04)
LEG = (0.62, 0.36, 0.12)
WING = (0.66, 0.52, 0.32)        # smoky amber-brown, see-through (nh_model.WING_ALPHA)
VEIN = (0.26, 0.15, 0.07)
EYE = (0.08, 0.05, 0.03)
ABD0, ABD1 = 0.02, 0.50


def abd_col(co, n):
    t = (co.y - ABD0) / (ABD1 - ABD0)
    seg = int(t * 6)
    ph = (t * 6) % 1.0
    if seg == 0:
        c = BROWN if ph < 0.6 else ORANGE
    elif seg >= 5:
        c = ORANGE
    else:
        c = ORANGE if ph < 0.55 else BROWN
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.4)
    return nh.lerp(c, (1, 1, 0.9), max(0.0, n.dot(ik.LIGHT_DIR)) ** 10 * 0.35)


def build():
    mb = nh.MeshBuilder()
    head = ik.shade(ORANGE, 0.4)
    mb.add(nh.uv_ellipsoid((0, -0.33, 0.0), (0.12, 0.07, 0.10), 18, 12), head)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.085, -0.335, 0.025), (0.035, 0.05, 0.07), EYE)
        # mandibles
        mb.add(kit.limb([(s * 0.04, -0.38, -0.06), (s * 0.03, -0.42, -0.08), (s * 0.0, -0.43, -0.085)], [0.018, 0.014, 0.004], sides=6),
               ik.shade((0.35, 0.16, 0.05), 0.4))
        ik.antenna(mb, [(s * 0.025, -0.39, 0.03), (s * 0.05, -0.44, 0.10), (s * 0.09, -0.52, 0.08)], 0.009, 0.007, BROWN, segs=11)
    for x, y in ((0, -0.31), (-0.025, -0.29), (0.025, -0.29)):
        mb.add(nh.uv_ellipsoid((x, y, 0.098), (0.01, 0.01, 0.008), 6, 4), (0.3, 0.2, 0.1))
    # thorax and petiole
    mb.add(nh.uv_ellipsoid((0, -0.16, 0.02), (0.10, 0.13, 0.10), 18, 12), ik.shade(THORAX, 0.5))
    mb.add(nh.uv_ellipsoid((0, -0.07, 0.07), (0.07, 0.04, 0.03), 10, 6), ik.shade((0.7, 0.42, 0.1), 0.4))  # scutellum
    mb.add(nh.tube([(0, -0.04, 0.0), (0, 0.03, -0.01)], [0.03, 0.035], sides=8), ik.shade(BROWN, 0.4))
    # abdomen
    rows = [(0, ABD0, -0.01, 0.04, 0.04), (0, 0.06, -0.01, 0.10, 0.09), (0, 0.18, -0.02, 0.135, 0.12),
            (0, 0.32, -0.04, 0.12, 0.11), (0, 0.44, -0.06, 0.07, 0.065), (0, ABD1, -0.07, 0.0, 0.0)]
    mb.add(ik.body(rows, sides=18), abd_col)
    mb.add(kit.cone((0, 0.49, -0.07), (0, 0.55, -0.08), 0.008, sides=4), BROWN, smooth=False)
    for s in (-1, 1):
        for y, d in ((-0.22, -0.06), (-0.15, 0.04), (-0.09, 0.12)):
            h = Vector((s * 0.05, y, -0.07))
            k = h + Vector((s * 0.07, d, -0.04))
            a = k + Vector((s * 0.01, 0.07, -0.06))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.05, -0.01))], [0.014, 0.012, 0.009, 0.005], LEG, tarsi=3)
    # a wasp's few veins: a strong front margin, the long veins closing a handful of big cells
    fore_veins = dict(preset="sparse", samples=40)
    hind_veins = dict(preset="sparse", n_long=4, cross=0.22, samples=32)
    ik.place_wing(mb, lambda: ik.wing(0.58, ik.ellipse_chord(0.16, offset=0.25, tip_round=0.3, root=0.35), WING,
                                      nu=12, nv=5, vein_col=VEIN, vein_w=0.0022, clear=True, venation=fore_veins, seed=101),
                  hinge=(0.07, -0.20, 0.09), sweep=22, lift=22)
    ik.place_wing(mb, lambda: ik.wing(0.40, ik.ellipse_chord(0.12, offset=0.25, tip_round=0.3, root=0.4), WING,
                                      nu=10, nv=4, vein_col=VEIN, vein_w=0.0020, clear=True, venation=hind_veins, seed=102),
                  hinge=(0.07, -0.12, 0.08), sweep=34, lift=18)
    return ik.flier_finish(mb, "GiantHornet", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "GiantHornet", **ik.FLIER_VIEWS)
