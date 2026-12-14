"""
Procedural Bombus terrestris (buff-tailed bumblebee, Europe) in flight, for map swarms. A big,
round, furry bee (workers 1.5-2 cm, queens up to 2.7 cm): black with a dark-yellow collar at the
front of the thorax and a second yellow band across the abdomen, and a buff-white tail; short
smoky wings, short elbowed antennae, pollen baskets on the hind legs.
The wings follow the real Bombus vein plan, laid by hand like the honey bee's (apis_mellifera):
the plan of the bees (Apidae), with a shorter marginal cell than Apis, ending rounded well
short of the tip, and the outer third of the wing bare.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/bombus_terrestris.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BuffTailedBumblebee.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import apis_mellifera as bee  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

BLACK = (0.06, 0.05, 0.05)
YELLOW = (0.88, 0.66, 0.12)
BUFF = (0.92, 0.86, 0.70)
LEG = (0.07, 0.06, 0.05)
POLLEN = (0.95, 0.60, 0.10)
WING = (0.46, 0.40, 0.32)        # smoky brown, see-through (nh_model.WING_ALPHA)
VEIN = (0.17, 0.12, 0.08)
VEIN_FINE = (0.26, 0.20, 0.14)
STIGMA = (0.13, 0.09, 0.06)

# Bumblebee forewing venation (Bombus), in wing lengths as apis_mellifera's: x from the root (0)
# to the tip (1), y back from the leading edge. The bee plan: costa and subcosta+radius to a small
# pterostigma; past it the marginal cell, shorter than in Apis and rounded at its end, clear of the
# margin; three submarginal cells under it (the second the smallest, the third oblique), the first
# recurrent vein (1m-cu) meeting the second and the second (2m-cu) the third; the medial and
# cubital cells at the base. M and Cu fade out short of the margin: the outer third is bare.
BOMBUS_FORE = [
    ([(0.0, 0.035), (0.15, 0.017), (0.30, 0.008), (0.42, 0.004)], 1.5),             # costa
    ([(0.01, 0.050), (0.15, 0.036), (0.30, 0.025), (0.40, 0.016), (0.43, 0.008)], 1.2),  # Sc + R
    ([(0.475, 0.004), (0.60, 0.003), (0.72, 0.008), (0.80, 0.020), (0.83, 0.036)], 0.8),  # R1 (marginal cell, front)
    ([(0.46, 0.021), (0.54, 0.050), (0.63, 0.064), (0.73, 0.064), (0.80, 0.054), (0.83, 0.036)], 0.8),  # Rs
    ([(0.015, 0.075), (0.12, 0.110), (0.24, 0.150)], 1.1),                           # M + Cu
    ([(0.24, 0.150), (0.27, 0.115), (0.30, 0.085)], 0.9),                            # basal vein
    ([(0.30, 0.085), (0.32, 0.050), (0.335, 0.024)], 0.8),                           # Rs, 1st part
    ([(0.30, 0.085), (0.42, 0.107), (0.52, 0.122)], 0.8),                            # Rs + M
    ([(0.52, 0.122), (0.60, 0.140), (0.72, 0.165)], 0.75),                           # M
    ([(0.72, 0.165), (0.82, 0.192)], 0.3),                                           # M fading out
    ([(0.54, 0.050), (0.53, 0.088), (0.52, 0.122)], 0.6),                            # 1rs-m
    ([(0.595, 0.059), (0.598, 0.100), (0.60, 0.140)], 0.6),                          # 2rs-m
    ([(0.75, 0.061), (0.722, 0.100), (0.712, 0.135), (0.72, 0.165)], 0.6),           # 3rs-m (curved)
    ([(0.24, 0.150), (0.33, 0.200), (0.44, 0.226), (0.56, 0.248), (0.64, 0.260)], 0.75),  # Cu
    ([(0.64, 0.260), (0.72, 0.272)], 0.3),                                           # Cu fading out
    ([(0.57, 0.133), (0.56, 0.190), (0.55, 0.246)], 0.55),                           # 1m-cu (1st recurrent)
    ([(0.66, 0.152), (0.65, 0.205), (0.64, 0.260)], 0.55),                           # 2m-cu (2nd recurrent)
    ([(0.03, 0.095), (0.15, 0.150), (0.275, 0.216)], 0.7),                           # anal vein
    ([(0.29, 0.177), (0.275, 0.216)], 0.6),                                          # cu-a
    ([(0.275, 0.216), (0.39, 0.255), (0.49, 0.282)], 0.3),                           # Cu2 + A fading out
]
BOMBUS_STIGMA = [(0.400, 0.007), (0.440, 0.002), (0.472, 0.003), (0.476, 0.012), (0.452, 0.022), (0.418, 0.019)]


def wing(length, hind, seed):
    """One right wing (apis_mellifera.build_wing): the forewing above, or the hindwing, whose few
    veins and row of hamuli are the honey bee's."""
    if hind:
        return bee.build_wing(length, bee.APIS_HIND_OUTLINE, bee.APIS_HIND, seed, hamuli=bee.APIS_HAMULI,
                              membrane=WING, vein=VEIN, vein_fine=VEIN_FINE, vein_w=0.0055)
    return bee.build_wing(length, bee.APIS_FORE_OUTLINE, BOMBUS_FORE, seed, stigma=BOMBUS_STIGMA,
                          membrane=WING, vein=VEIN, vein_fine=VEIN_FINE, stigma_col=STIGMA, vein_w=0.0055)


def fur(c, co, n):
    """Soft fur: no gloss, a little noise, light fringe at grazing angles."""
    c = ik.darker(c, 1.0 + 0.25 * noise.noise(Vector(co) * 70))
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.35)
    rim = 1.0 - abs(n.z)
    return nh.lerp(c, nh.lerp(c, (1, 1, 1), 0.3), rim ** 4 * 0.5)


def thorax_col(co, n):
    return fur(YELLOW if co.y < -0.155 else BLACK, co, n)   # the collar: front ~30% of the thorax


def abd_col(co, n):
    t = (co.y - 0.0) / 0.40
    if 0.18 < t < 0.36:
        c = YELLOW
    elif t > 0.68:
        c = BUFF
    else:
        c = BLACK
    return fur(c, co, n)


def build():
    mb = nh.MeshBuilder()
    mb.add(nh.uv_ellipsoid((0, -0.10, 0.02), (0.13, 0.12, 0.12), 18, 12), thorax_col)
    mb.add(ik.body([(0, 0.0, 0.0, 0.0, 0.0), (0, 0.02, 0.0, 0.11, 0.10), (0, 0.12, -0.01, 0.16, 0.14),
                    (0, 0.26, -0.03, 0.15, 0.13), (0, 0.36, -0.05, 0.09, 0.08), (0, 0.41, -0.06, 0.0, 0.0)], sides=18), abd_col)
    mb.add(nh.uv_ellipsoid((0, -0.25, -0.01), (0.08, 0.05, 0.08), 12, 8), lambda co, n: fur(BLACK, co, n))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.06, -0.26, 0.0), (0.025, 0.035, 0.06), (0.04, 0.03, 0.03))
        a0 = Vector((s * 0.02, -0.29, 0.03))
        el = a0 + Vector((s * 0.02, -0.04, 0.05))
        ik.antenna(mb, [a0, el], 0.008, 0.008, BLACK, segs=2)
        ik.antenna(mb, [el, el + Vector((s * 0.04, -0.05, 0.0)), el + Vector((s * 0.07, -0.08, -0.03))], 0.008, 0.007, BLACK, segs=8)
        for y, d, ln in ((-0.16, -0.05, 0.07), (-0.10, 0.04, 0.08), (-0.04, 0.12, 0.11)):
            h = Vector((s * 0.06, y, -0.08))
            k = h + Vector((s * 0.07, d, -0.04))
            a = k + Vector((s * 0.01, ln, -0.05))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.05, -0.01))], [0.016, 0.014, 0.010, 0.005], LEG, tarsi=3, claw=False)
            if ln > 0.1:  # pollen basket on the hind leg
                mb.add(nh.uv_ellipsoid(k.lerp(a, 0.55), (0.028, 0.04, 0.03), 8, 6), ik.shade(POLLEN, 0.3))
    # clear smoky membranes with the bee's few veins, a handful of closed cells
    for mirror in (False, True):
        bee.place(wing(0.42, False, 3 + mirror), mb, mirror, hinge=(0.09, -0.13, 0.10), sweep_deg=24, lift_deg=22)
        bee.place(wing(0.30, True, 5 + mirror), mb, mirror, hinge=(0.09, -0.06, 0.09), sweep_deg=36, lift_deg=18)
    return ik.flier_finish(mb, "BuffTailedBumblebee", roughness=0.8)


if __name__ == "__main__":
    nh.run(build, "BuffTailedBumblebee", **ik.FLIER_VIEWS)
