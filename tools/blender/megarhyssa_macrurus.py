"""
Procedural Megarhyssa macrurus (long-tailed giant ichneumon wasp, female, eastern North America)
in flight, for map swarms. A slender wasp about 4-5 cm long, reddish-brown with yellow bands and
spots, long amber-tinted wings, long antennae, a thin waist, a long narrow abdomen and, trailing
behind it, the hair-thin egg-laying drill (with its two sheaths) up to 10 cm long, used to bore
through wood to horntail larvae. The wings follow the ichneumonid vein plan, laid by hand like
the honey bee's (apis_mellifera). Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/megarhyssa_macrurus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GiantIchneumon.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import apis_mellifera as bee  # noqa: E402
from mathutils import Vector  # noqa: E402

RUST = (0.55, 0.22, 0.07)
DARK = (0.12, 0.06, 0.03)
YELLOW = (0.95, 0.78, 0.22)
LEG = (0.80, 0.55, 0.18)
WING = (0.74, 0.60, 0.36)        # amber-tinted, see-through (nh_model.WING_ALPHA)
VEIN = (0.30, 0.17, 0.07)
VEIN_FINE = (0.42, 0.28, 0.12)

# Ichneumonid forewing (Ichneumonidae), in wing lengths as apis_mellifera's: a long wing with a
# large dark pterostigma; the marginal cell beyond it long and narrow, closed near the tip. The
# crossvein between the first submarginal and first discal cells is lost, so the two make one big
# "discosubmarginal" cell, with a short stub (the ramulus) on its outer edge; past it the small
# rhombic areolet under the marginal cell, the second recurrent vein (2m-cu) dropping from just
# below it; M and Cu run on, fading, to near the margin.
FORE_OUTLINE = [
    (0.0, 0.035), (0.10, 0.020), (0.30, 0.008), (0.50, 0.0), (0.70, 0.0), (0.85, 0.010), (0.94, 0.030),
    (0.985, 0.058), (0.997, 0.090), (0.97, 0.128), (0.92, 0.163), (0.84, 0.196), (0.74, 0.222),
    (0.62, 0.238), (0.50, 0.240), (0.39, 0.226), (0.28, 0.198), (0.19, 0.164), (0.11, 0.130),
    (0.05, 0.101), (0.015, 0.079), (0.0, 0.060),
]
FORE = [
    ([(0.0, 0.035), (0.20, 0.016), (0.40, 0.006), (0.46, 0.004)], 1.4),             # costa
    ([(0.01, 0.050), (0.15, 0.038), (0.30, 0.026), (0.42, 0.014), (0.47, 0.008)], 1.2),  # Sc + R
    ([(0.60, 0.004), (0.72, 0.006), (0.82, 0.014), (0.885, 0.028)], 0.8),            # R1 (marginal cell, front)
    ([(0.53, 0.022), (0.57, 0.040), (0.60, 0.055), (0.665, 0.058), (0.76, 0.056), (0.84, 0.043),
      (0.885, 0.028)], 0.8),                                                         # Rs, over the areolet
    ([(0.015, 0.075), (0.12, 0.105), (0.22, 0.135)], 1.0),                           # M + Cu
    ([(0.22, 0.135), (0.26, 0.095), (0.30, 0.055)], 0.85),                           # basal vein
    ([(0.30, 0.055), (0.315, 0.040), (0.33, 0.025)], 0.8),                           # Rs + M, to the radius
    ([(0.30, 0.055), (0.45, 0.088), (0.61, 0.099)], 0.75),                           # M, under the big cell
    ([(0.61, 0.099), (0.655, 0.100), (0.78, 0.124)], 0.7),                           # M, under the areolet and on
    ([(0.78, 0.124), (0.91, 0.142)], 0.3),                                           # M fading out
    ([(0.60, 0.055), (0.605, 0.077), (0.61, 0.099)], 0.55),                          # 2rs-m (areolet, inner)
    ([(0.665, 0.058), (0.66, 0.079), (0.655, 0.100)], 0.55),                         # 3rs-m (areolet, outer)
    ([(0.46, 0.090), (0.47, 0.074)], 0.35),                                          # ramulus
    ([(0.22, 0.135), (0.33, 0.175), (0.46, 0.198), (0.58, 0.210)], 0.75),            # Cu
    ([(0.58, 0.210), (0.72, 0.222)], 0.3),                                           # Cu fading out
    ([(0.42, 0.081), (0.425, 0.137), (0.43, 0.193)], 0.55),                          # 1m-cu
    ([(0.64, 0.100), (0.635, 0.157), (0.63, 0.214)], 0.55),                          # 2m-cu (2nd recurrent)
    ([(0.03, 0.090), (0.14, 0.140), (0.25, 0.185)], 0.7),                            # anal vein
    ([(0.235, 0.140), (0.25, 0.185)], 0.6),                                          # cu-a
    ([(0.25, 0.185), (0.40, 0.222)], 0.3),                                           # A fading out
]
STIGMA = [(0.440, 0.007), (0.480, 0.001), (0.600, 0.003), (0.600, 0.010), (0.550, 0.024), (0.470, 0.020)]
HIND = [  # hindwing: the closed basal cells, Rs, M and Cu running out, and the nervellus (cu-a)
    ([(0.0, 0.034), (0.20, 0.024), (0.40, 0.012), (0.55, 0.004)], 1.0),              # C + Sc + R
    ([(0.34, 0.017), (0.52, 0.046), (0.72, 0.058), (0.90, 0.064)], 0.55),            # Rs
    ([(0.012, 0.068), (0.15, 0.098), (0.30, 0.128)], 0.85),                          # M + Cu
    ([(0.30, 0.128), (0.32, 0.075), (0.34, 0.017)], 0.6),                            # basal vein
    ([(0.30, 0.128), (0.50, 0.150), (0.72, 0.172)], 0.5),                            # M
    ([(0.72, 0.172), (0.84, 0.186)], 0.25),                                          # M fading out
    ([(0.30, 0.128), (0.40, 0.176), (0.52, 0.210)], 0.5),                            # Cu
    ([(0.03, 0.090), (0.13, 0.150), (0.22, 0.188)], 0.5),                            # anal vein
    ([(0.235, 0.140), (0.22, 0.188)], 0.45),                                         # nervellus (cu-a)
]


def wing(length, hind, seed):
    """One right wing (apis_mellifera.build_wing) with the ichneumonid venation above."""
    if hind:
        return bee.build_wing(length, bee.APIS_HIND_OUTLINE, HIND, seed, hamuli=(0.47, 0.60, 10), membrane=WING,
                              vein=VEIN, vein_fine=VEIN_FINE, vein_w=0.0050)
    return bee.build_wing(length, FORE_OUTLINE, FORE, seed, stigma=STIGMA, membrane=WING, vein=VEIN,
                          vein_fine=VEIN_FINE, stigma_col=DARK, vein_w=0.0045)
A0, A1 = -0.02, 0.44  # abdomen ~2/3 of the body, as in photos


def abd_col(co, n):
    t = (co.y - A0) / (A1 - A0)
    ph = (t * 7) % 1.0
    if ph < 0.18:
        c = DARK
    elif abs(n.x) > 0.55 and 0.25 < ph < 0.6:
        c = YELLOW                                   # yellow side spots
    else:
        c = RUST
    c = nh.lerp(c, ik.darker(c, 0.55), max(0.0, -n.z) * 0.4)
    return nh.lerp(c, (1, 0.95, 0.85), max(0.0, n.dot(ik.LIGHT_DIR)) ** 10 * 0.35)


def build():
    mb = nh.MeshBuilder()
    rust = ik.shade(RUST, 0.45)
    # head
    mb.add(nh.uv_ellipsoid((0, -0.25, 0.01), (0.04, 0.03, 0.035), 12, 8), ik.shade(YELLOW, 0.35))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.032, -0.25, 0.015), (0.015, 0.022, 0.03), DARK)
        ik.antenna(mb, [(s * 0.012, -0.27, 0.035), (s * 0.05, -0.36, 0.08), (s * 0.11, -0.46, 0.07), (s * 0.15, -0.52, 0.03)],
                   0.004, 0.003, DARK, segs=20)
    # thorax with yellow marks
    mb.add(nh.uv_ellipsoid((0, -0.15, 0.01), (0.045, 0.085, 0.05), 14, 10),
           lambda co, n: YELLOW if (n.z > 0.75 and abs(co.y + 0.12) < 0.015) or (abs(n.x) > 0.8 and co.y < -0.18) else rust(co, n))
    mb.add(nh.tube([(0, -0.07, 0.0), (0, -0.04, -0.005), (0, A0, -0.01)], [0.014, 0.01, 0.014], sides=6), ik.shade(DARK, 0.3))
    # long slender abdomen, slightly arched
    # long, slender, laterally compressed abdomen (deeper than wide), slightly arched
    mb.add(ik.body([(0, A0, -0.01, 0.0, 0.0), (0, A0 + 0.01, -0.01, 0.014, 0.018), (0, 0.06, -0.012, 0.024, 0.032),
                    (0, 0.18, -0.016, 0.028, 0.040), (0, 0.32, -0.022, 0.026, 0.038), (0, 0.40, -0.03, 0.018, 0.028),
                    (0, A1, -0.036, 0.0, 0.0)], sides=14), abd_col)
    # ovipositor and its two sheaths, trailing far behind
    # ~1.8x the body length (body to 5 cm, ovipositor 7.5-10 cm), trailing and curving down a little
    for dx, r in ((0.0, 0.004), (0.008, 0.003), (-0.008, 0.003)):
        mb.add(kit.limb([(dx, 0.40, -0.04), (dx * 1.3, 0.70, -0.07), (dx * 1.6, 1.00, -0.095), (dx * 1.8, 1.25, -0.11),
                         (dx * 2.0, 1.48, -0.115)], [r, r, r, r * 0.9, r * 0.6], sides=4), DARK if dx else (0.30, 0.15, 0.06))
    for s in (-1, 1):
        for y, d in ((-0.20, -0.05), (-0.14, 0.04), (-0.09, 0.12)):
            h = Vector((s * 0.025, y, -0.03))
            k = h + Vector((s * 0.06, d, -0.03))
            a = k + Vector((s * 0.01, 0.09, -0.04))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.05, -0.01))], [0.008, 0.007, 0.005, 0.003], LEG, tarsi=4, claw=False)
    for mirror in (False, True):
        bee.place(wing(0.48, False, 51 + mirror), mb, mirror, hinge=(0.035, -0.17, 0.04), sweep_deg=16, lift_deg=14)
        bee.place(wing(0.34, True, 53 + mirror), mb, mirror, hinge=(0.035, -0.11, 0.035), sweep_deg=30, lift_deg=10)
    return ik.flier_finish(mb, "GiantIchneumon", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "GiantIchneumon", **ik.FLIER_VIEWS)
