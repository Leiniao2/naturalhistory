"""
Procedural Megarhyssa macrurus (long-tailed giant ichneumon wasp, female, eastern North America)
in flight, for map swarms. A slender wasp about 4-5 cm long, reddish-brown with yellow bands and
spots, long amber-tinted wings, long antennae, a thin waist, a long narrow abdomen and, trailing
behind it, the hair-thin egg-laying drill (with its two sheaths) up to 10 cm long, used to bore
through wood to horntail larvae. Faces -Y, pivot at the body centre (flier).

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
from mathutils import Vector  # noqa: E402

RUST = (0.55, 0.22, 0.07)
DARK = (0.12, 0.06, 0.03)
YELLOW = (0.95, 0.78, 0.22)
LEG = (0.80, 0.55, 0.18)
WING = (0.74, 0.60, 0.36)        # amber-tinted, see-through (nh_model.WING_ALPHA)
VEIN = (0.30, 0.17, 0.07)
A0, A1 = -0.02, 0.34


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
    mb.add(ik.body([(0, A0, -0.01, 0.0, 0.0), (0, A0 + 0.01, -0.01, 0.018, 0.02), (0, 0.06, -0.01, 0.03, 0.035),
                    (0, 0.16, -0.015, 0.035, 0.04), (0, 0.26, -0.02, 0.03, 0.035), (0, A1, -0.03, 0.0, 0.0)], sides=12), abd_col)
    # ovipositor and its two sheaths, trailing far behind
    for dx, r in ((0.0, 0.004), (0.008, 0.003), (-0.008, 0.003)):
        mb.add(kit.limb([(dx, 0.30, -0.035), (dx * 1.3, 0.55, -0.05), (dx * 1.6, 0.80, -0.06), (dx * 1.6, 1.0, -0.06)],
                        [r, r, r, r * 0.6], sides=4), DARK if dx else (0.30, 0.15, 0.06))
    for s in (-1, 1):
        for y, d in ((-0.20, -0.05), (-0.14, 0.04), (-0.09, 0.12)):
            h = Vector((s * 0.025, y, -0.03))
            k = h + Vector((s * 0.06, d, -0.03))
            a = k + Vector((s * 0.01, 0.09, -0.04))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.05, -0.01))], [0.008, 0.007, 0.005, 0.003], LEG, tarsi=4, claw=False)
    def stigma(u, v):
        return 0.64 < u < 0.72 and v < 0.15           # on the membrane grid's faces and corners

    def wcol(u, v):
        if stigma(u, v):
            return DARK                               # wing spot (pterostigma), opaque
        return WING
    ik.place_wing(mb, lambda: ik.wing(0.48, ik.ellipse_chord(0.11, offset=0.25, tip_round=0.3, root=0.3), wcol,
                                      nu=20, nv=7, vein_col=VEIN, vein_w=0.0019, clear=True, solid=stigma,
                                      venation=dict(preset="sparse", n_long=6, cross=0.14, samples=40), seed=51),
                  hinge=(0.035, -0.17, 0.04), sweep=16, lift=14)
    ik.place_wing(mb, lambda: ik.wing(0.34, ik.ellipse_chord(0.08, offset=0.25, tip_round=0.3, root=0.35), WING,
                                      nu=10, nv=4, vein_col=VEIN, vein_w=0.0018, clear=True,
                                      venation=dict(preset="sparse", n_long=4, cross=0.2, samples=32), seed=52),
                  hinge=(0.035, -0.11, 0.035), sweep=30, lift=10)
    return ik.flier_finish(mb, "GiantIchneumon", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "GiantIchneumon", **ik.FLIER_VIEWS)
