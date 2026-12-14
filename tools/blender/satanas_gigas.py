"""
Procedural Satanas gigas (giant robber fly, Central Asia and the Caucasus) in flight, for map
swarms. One of the largest robber flies, 3-5 cm long: a humped, bristly thorax, a big
head with widely separated bulging eyes and a dense moustache of bristles over a short, stout
stabbing beak, strong spiny legs held forward like a basket for snatching prey in the air, a
long, nearly cylindrical abdomen and clear wings, with halteres behind them. The whole body is
grey-dusted (pollinose) over black, with black and white hairs; dark legs with black bristles.
The wing follows the robber-fly vein plan, laid by hand like the honey bee's (apis_mellifera).
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/satanas_gigas.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GiantRobberFly.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import apis_mellifera as bee  # noqa: E402
from mathutils import Vector  # noqa: E402

BLACK = (0.07, 0.06, 0.06)
GREY = (0.52, 0.51, 0.47)        # the grey dusting (pollinosity) that covers the whole body
GREY_DARK = (0.30, 0.29, 0.27)
LEG = (0.40, 0.39, 0.36)        # grey-dusted legs; the bristles stay black
EYE = (0.20, 0.16, 0.10)
WING = (0.62, 0.60, 0.55)        # clear, faintly smoky, see-through (nh_model.WING_ALPHA)
VEIN = (0.15, 0.10, 0.06)
VEIN_FINE = (0.22, 0.16, 0.10)

# Robber-fly wing (Asilidae), in wing lengths as apis_mellifera's: a fly's single pair, its veins
# running out to the margin, the costa carried right round it. The subcosta and R1 end on the
# front margin; R2+3 just before the tip; R4 and R5 fork off and end either side of the tip,
# enclosing it; the r-m crossvein joins R4+5 to M over the long closed discal cell (dm), from whose
# end M1, M2 and M3 run to the margin; behind it CuA1, and the cubital cell (cup) closed by CuA2
# meeting the anal vein at the margin.
OUTLINE = [
    (0.0, 0.040), (0.10, 0.020), (0.30, 0.008), (0.55, 0.0), (0.75, 0.004), (0.88, 0.020), (0.96, 0.050),
    (0.995, 0.090), (0.985, 0.130), (0.94, 0.170), (0.85, 0.208), (0.72, 0.238), (0.56, 0.255),
    (0.42, 0.250), (0.30, 0.230), (0.20, 0.200), (0.12, 0.165), (0.06, 0.128), (0.02, 0.095), (0.0, 0.065),
]
VEINS = [
    ([(0.0, 0.042), (0.30, 0.011), (0.55, 0.003), (0.75, 0.007), (0.88, 0.023), (0.955, 0.052),
      (0.988, 0.090), (0.978, 0.128)], 1.2),                                         # costa, round the tip
    ([(0.978, 0.128), (0.935, 0.166), (0.85, 0.203), (0.72, 0.233), (0.56, 0.250), (0.42, 0.245),
      (0.30, 0.225), (0.20, 0.196)], 0.45),                                          # ... and the hind margin
    ([(0.01, 0.050), (0.15, 0.035), (0.30, 0.018), (0.42, 0.007)], 0.9),             # Sc
    ([(0.01, 0.055), (0.12, 0.050), (0.22, 0.042)], 1.1),                            # R
    ([(0.22, 0.042), (0.40, 0.026), (0.55, 0.012), (0.64, 0.004)], 0.9),             # R1
    ([(0.22, 0.042), (0.32, 0.050), (0.40, 0.054)], 0.85),                           # Rs
    ([(0.40, 0.054), (0.60, 0.040), (0.78, 0.022), (0.86, 0.017)], 0.8),             # R2+3
    ([(0.40, 0.054), (0.55, 0.068), (0.68, 0.074)], 0.8),                            # R4+5
    ([(0.68, 0.074), (0.80, 0.064), (0.90, 0.050), (0.955, 0.052)], 0.75),           # R4
    ([(0.68, 0.074), (0.82, 0.090), (0.93, 0.108), (0.985, 0.112)], 0.75),           # R5
    ([(0.02, 0.075), (0.15, 0.092), (0.30, 0.103), (0.45, 0.108), (0.62, 0.110)], 0.85),  # M (front of dm)
    ([(0.47, 0.061), (0.47, 0.085), (0.47, 0.108)], 0.6),                            # r-m
    ([(0.62, 0.110), (0.80, 0.130), (0.93, 0.158)], 0.7),                            # M1
    ([(0.62, 0.110), (0.61, 0.130), (0.60, 0.150)], 0.6),                            # dm-m, closing the discal cell
    ([(0.61, 0.130), (0.75, 0.165), (0.86, 0.204)], 0.65),                           # M2
    ([(0.60, 0.150), (0.68, 0.192), (0.73, 0.234)], 0.65),                           # M3
    ([(0.03, 0.085), (0.15, 0.120), (0.32, 0.150)], 0.85),                           # Cu
    ([(0.32, 0.104), (0.32, 0.127), (0.32, 0.150)], 0.6),                            # bm-cu, base of the discal cell
    ([(0.32, 0.150), (0.46, 0.152), (0.60, 0.150)], 0.7),                            # back of the discal cell
    ([(0.48, 0.152), (0.52, 0.200), (0.56, 0.248)], 0.65),                           # CuA1
    ([(0.32, 0.150), (0.38, 0.185), (0.43, 0.215), (0.455, 0.243)], 0.65),           # CuA2
    ([(0.04, 0.100), (0.20, 0.160), (0.36, 0.212), (0.455, 0.243)], 0.6),            # A1, closing cup at the margin
]


def wing(seed):
    """The right wing (apis_mellifera.build_wing), smoky, with the vein plan above."""
    return bee.build_wing(0.55, OUTLINE, VEINS, seed, membrane=WING, vein=VEIN, vein_fine=VEIN_FINE, vein_w=0.0042,
                          amp=(0.008, 0.006))
A0, A1 = -0.03, 0.60


def abd_col(co, n):
    t = (co.y - A0) / (A1 - A0)
    c = GREY_DARK if (t * 8) % 1.0 < 0.22 and n.z > -0.3 else GREY
    c = nh.lerp(c, BLACK, nh.smoothstep(0.78, 0.9, t))          # the shiny black tip (genitalia)
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.4)
    return nh.lerp(c, (0.9, 0.9, 0.85), max(0.0, n.dot(ik.LIGHT_DIR)) ** 10 * 0.35)


def build():
    mb = nh.MeshBuilder()
    blk = ik.shade(BLACK, 0.4)
    # humped thorax, grey-dusted, with a dark median stripe
    gry = ik.shade(GREY, 0.3)
    mb.add(nh.uv_ellipsoid((0, -0.10, 0.02), (0.075, 0.12, 0.085), 16, 10),
           lambda co, n: ik.shade(GREY_DARK, 0.3)(co, n) if n.z > 0.6 and abs(co.x) < 0.012 else gry(co, n))
    for k in range(6):  # thorax bristles
        for s in (-1, 1):
            b = Vector((s * 0.05, -0.16 + 0.03 * k, 0.07))
            mb.add(kit.cone(b, b + Vector((s * 0.02, 0.03, 0.04)), 0.005, sides=4), BLACK, smooth=False)
    # long tapering abdomen
    # broadly joined to the thorax (no wasp waist), long and nearly cylindrical
    mb.add(ik.body([(0, A0, 0.005, 0.0, 0.0), (0, A0 + 0.02, 0.005, 0.05, 0.052), (0, 0.08, -0.01, 0.052, 0.05),
                    (0, 0.25, -0.02, 0.044, 0.042), (0, 0.42, -0.03, 0.036, 0.034), (0, 0.53, -0.035, 0.026, 0.024),
                    (0, A1, -0.04, 0.0, 0.0)], sides=14), abd_col)
    # head with bulging eyes, bearded face, short stout beak
    mb.add(nh.uv_ellipsoid((0, -0.25, 0.0), (0.07, 0.04, 0.06), 12, 8), gry)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.055, -0.26, 0.015), (0.035, 0.035, 0.05), EYE)
        ik.antenna(mb, [(s * 0.008, -0.285, 0.055), (s * 0.015, -0.32, 0.08)], 0.006, 0.004, BLACK, segs=3)
    for k in range(9):  # moustache
        x = -0.03 + 0.0075 * k
        b = Vector((x, -0.285, -0.01 - 0.01 * abs(x) * 10))
        mb.add(kit.cone(b, b + Vector((x * 0.6, -0.04, -0.01)), 0.006, sides=4), (0.80, 0.70, 0.45), smooth=False)
    mb.add(kit.cone((0, -0.28, -0.035), (0, -0.33, -0.06), 0.013, sides=6), BLACK)
    # strong spiny legs, the front ones reaching forward
    for s in (-1, 1):
        for y, d, fwd in ((-0.16, -0.08, -0.06), (-0.10, 0.0, 0.0), (-0.04, 0.08, 0.06)):
            h = Vector((s * 0.045, y, -0.05))
            k = h + Vector((s * 0.085, d * 1.3, -0.035))          # long, strong legs, held down in a basket
            a = k + Vector((s * 0.015, fwd * 1.3, -0.11))
            ik.leg(mb, [h, k, a, a + Vector((0, fwd * 0.8 - 0.015, 0.03))], [0.015, 0.013, 0.01, 0.0045], LEG, tarsi=5,
                   claw=True, spines=5, spine_col=BLACK)
    for mirror in (False, True):
        bee.place(wing(91 + mirror), mb, mirror, hinge=(0.06, -0.12, 0.06), sweep_deg=22, lift_deg=12)
    for s in (-1, 1):  # halteres: the hindwings, small knobbed stalks behind the wings
        base = Vector((s * 0.055, -0.04, 0.04))
        tip = base + Vector((s * 0.035, 0.025, -0.01))
        mb.add(nh.tube([base, tip], [0.006, 0.004], sides=4), GREY)
        mb.add(nh.uv_ellipsoid(tip, (0.011, 0.011, 0.010), 6, 4), GREY)
    return ik.flier_finish(mb, "GiantRobberFly", roughness=0.5)


if __name__ == "__main__":
    nh.run(build, "GiantRobberFly", **ik.FLIER_VIEWS)
