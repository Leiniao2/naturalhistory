"""
Procedural Vespa mandarinia (northern giant hornet, the world's largest hornet) in flight,
for map swarms.

Queens reach about 5 cm, workers about 3.5-4 cm. A large, broad orange-yellow head with
dark eyes, three ocelli and strong toothed mandibles; a dark brown-black thorax; a
pinched waist and a long abdomen banded orange-yellow and dark brown; two pairs of smoky
amber wings, the forewings longer, and orange-brown legs. A 6 mm sting.
The wings follow the real vespid vein plan, laid by hand like the honey bee's (apis_mellifera;
palaeovespa_florissantia uses it too).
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
import apis_mellifera as bee  # noqa: E402
from mathutils import Vector  # noqa: E402

ORANGE = (0.95, 0.62, 0.10)
BROWN = (0.16, 0.08, 0.04)
THORAX = (0.10, 0.06, 0.04)
LEG = (0.62, 0.36, 0.12)
WING = (0.66, 0.52, 0.32)        # smoky amber-brown, see-through (nh_model.WING_ALPHA)
VEIN = (0.26, 0.15, 0.07)
VEIN_FINE = (0.36, 0.24, 0.12)
STIGMA = (0.30, 0.16, 0.06)

# Hornet / paper wasp forewing venation (Vespidae), in wing lengths as apis_mellifera's: x from the
# root (0) to the tip (1), y back from the leading edge. A long, narrow wing; the subcosta+radius
# runs to a narrow, elongate pterostigma; past it the marginal cell, long and narrow, runs almost
# to the tip, ending in a point near the margin. Three submarginal cells under it: the first long,
# the second small and narrowed towards the marginal cell and taking both recurrent veins (1m-cu,
# 2m-cu), the third large, reaching far out. The first discal cell is very long (the basal vein
# sits close to the root). M and Cu run on past the cells and fade out short of the margin.
VESPID_FORE_OUTLINE = [
    (0.0, 0.035), (0.10, 0.020), (0.30, 0.008), (0.50, 0.0), (0.70, 0.0), (0.85, 0.010), (0.94, 0.030),
    (0.985, 0.060), (0.997, 0.095), (0.97, 0.135), (0.92, 0.172), (0.84, 0.208), (0.74, 0.236),
    (0.62, 0.252), (0.50, 0.252), (0.39, 0.237), (0.28, 0.206), (0.19, 0.170), (0.11, 0.134),
    (0.05, 0.103), (0.015, 0.080), (0.0, 0.060),
]
VESPID_FORE = [
    ([(0.0, 0.035), (0.15, 0.017), (0.30, 0.008), (0.40, 0.004)], 1.5),             # costa
    ([(0.01, 0.050), (0.15, 0.036), (0.28, 0.024), (0.38, 0.014), (0.41, 0.007)], 1.2),  # Sc + R
    ([(0.50, 0.003), (0.65, 0.003), (0.78, 0.008), (0.87, 0.018), (0.925, 0.034)], 0.8),  # R1 (marginal cell, front)
    ([(0.44, 0.019), (0.50, 0.040), (0.58, 0.052), (0.70, 0.056), (0.82, 0.052), (0.925, 0.034)], 0.8),  # Rs
    ([(0.015, 0.072), (0.10, 0.100), (0.20, 0.130)], 1.1),                           # M + Cu
    ([(0.20, 0.130), (0.225, 0.103), (0.25, 0.080)], 0.9),                           # basal vein
    ([(0.25, 0.080), (0.26, 0.050), (0.27, 0.023)], 0.8),                            # Rs, 1st part
    ([(0.25, 0.080), (0.38, 0.096), (0.52, 0.112)], 0.8),                            # Rs + M
    ([(0.52, 0.112), (0.62, 0.128), (0.76, 0.150)], 0.75),                           # M
    ([(0.76, 0.150), (0.88, 0.170)], 0.3),                                           # M fading out
    ([(0.50, 0.040), (0.51, 0.078), (0.52, 0.112)], 0.6),                            # 1rs-m
    ([(0.583, 0.052), (0.600, 0.090), (0.62, 0.128)], 0.6),                          # 2rs-m
    ([(0.80, 0.053), (0.775, 0.100), (0.76, 0.150)], 0.6),                           # 3rs-m
    ([(0.20, 0.130), (0.32, 0.172), (0.45, 0.198), (0.58, 0.215), (0.66, 0.222)], 0.75),  # Cu
    ([(0.66, 0.222), (0.78, 0.232)], 0.3),                                           # Cu fading out
    ([(0.555, 0.118), (0.55, 0.165), (0.545, 0.210)], 0.55),                         # 1m-cu (1st recurrent)
    ([(0.608, 0.126), (0.618, 0.175), (0.63, 0.219)], 0.55),                         # 2m-cu (2nd recurrent)
    ([(0.03, 0.090), (0.14, 0.140), (0.26, 0.190)], 0.7),                            # anal vein
    ([(0.255, 0.149), (0.26, 0.190)], 0.6),                                          # cu-a
    ([(0.26, 0.190), (0.38, 0.225), (0.48, 0.244)], 0.3),                            # Cu2 + A fading out
]
VESPID_STIGMA = [(0.390, 0.006), (0.430, 0.001), (0.500, 0.001), (0.502, 0.009), (0.460, 0.019), (0.410, 0.016)]
# hindwing: much as the bee's (closed basal cells, Rs, M and Cu running out and fading, hamuli),
# its veins reaching a little further out
VESPID_HIND = [
    ([(0.0, 0.034), (0.20, 0.024), (0.40, 0.012), (0.55, 0.004)], 1.0),              # C + Sc + R
    ([(0.34, 0.017), (0.50, 0.046), (0.68, 0.058), (0.80, 0.060)], 0.6),             # Rs
    ([(0.80, 0.060), (0.90, 0.066)], 0.3),                                           # Rs fading out
    ([(0.012, 0.068), (0.15, 0.098), (0.30, 0.128)], 0.85),                          # M + Cu
    ([(0.30, 0.128), (0.32, 0.075), (0.34, 0.017)], 0.6),                            # basal vein
    ([(0.30, 0.128), (0.47, 0.150), (0.64, 0.170)], 0.55),                           # M
    ([(0.64, 0.170), (0.76, 0.188)], 0.3),                                           # M fading out
    ([(0.47, 0.150), (0.485, 0.100), (0.50, 0.046)], 0.5),                           # rs-m
    ([(0.30, 0.128), (0.40, 0.176), (0.52, 0.206)], 0.55),                           # Cu
    ([(0.52, 0.206), (0.62, 0.230)], 0.3),                                           # Cu fading out
    ([(0.03, 0.090), (0.13, 0.150), (0.22, 0.188)], 0.5),                            # anal vein
    ([(0.235, 0.140), (0.22, 0.188)], 0.4),                                          # cu-a
]


def wing(length, hind, seed, membrane=WING, vein=VEIN, vein_fine=VEIN_FINE, stigma=STIGMA):
    """One right wing (apis_mellifera.build_wing) with the vespid venation above."""
    if hind:
        return bee.build_wing(length, bee.APIS_HIND_OUTLINE, VESPID_HIND, seed, hamuli=bee.APIS_HAMULI,
                              membrane=membrane, vein=vein, vein_fine=vein_fine, vein_w=0.0055)
    return bee.build_wing(length, VESPID_FORE_OUTLINE, VESPID_FORE, seed, stigma=VESPID_STIGMA, membrane=membrane,
                          vein=vein, vein_fine=vein_fine, stigma_col=stigma, vein_w=0.0050)
EYE = (0.08, 0.05, 0.03)
ABD0, ABD1 = 0.02, 0.50


def abd_col(co, n):
    t = (co.y - ABD0) / (ABD1 - ABD0)
    seg = int(t * 6)
    ph = (t * 6) % 1.0
    # each tergite dark brown at the base, orange-yellow at the rear edge, the bands about equal
    # (photos); the first mostly dark, the last orange
    if seg == 0:
        c = BROWN if ph < 0.8 else ORANGE
    elif seg >= 5:
        c = ORANGE
    else:
        c = BROWN if ph < 0.62 else ORANGE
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
    rows = [(0, ABD0, -0.01, 0.04, 0.04), (0, 0.06, -0.01, 0.088, 0.08), (0, 0.18, -0.02, 0.112, 0.10),
            (0, 0.32, -0.04, 0.10, 0.092), (0, 0.44, -0.06, 0.06, 0.056), (0, ABD1, -0.07, 0.0, 0.0)]
    mb.add(ik.body(rows, sides=22, steps=12), abd_col)   # fine rings: clean band edges
    mb.add(kit.cone((0, 0.49, -0.07), (0, 0.55, -0.08), 0.008, sides=4), BROWN, smooth=False)
    for s in (-1, 1):
        for y, d in ((-0.22, -0.06), (-0.15, 0.04), (-0.09, 0.12)):
            h = Vector((s * 0.05, y, -0.07))
            k = h + Vector((s * 0.07, d, -0.04))
            a = k + Vector((s * 0.01, 0.07, -0.06))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.05, -0.01))], [0.014, 0.012, 0.009, 0.005], LEG, tarsi=3)
    # smoky amber membranes with a wasp's few veins, a handful of closed cells
    for mirror in (False, True):
        bee.place(wing(0.58, False, 101 + mirror), mb, mirror, hinge=(0.07, -0.20, 0.09), sweep_deg=22, lift_deg=22)
        bee.place(wing(0.40, True, 103 + mirror), mb, mirror, hinge=(0.07, -0.12, 0.08), sweep_deg=34, lift_deg=18)
    return ik.flier_finish(mb, "GiantHornet", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "GiantHornet", **ik.FLIER_VIEWS)
