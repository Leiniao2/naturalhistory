"""
Procedural Grauvogelia arzvilleriana, one of the oldest true flies known, in flight,
for map swarms.

Known only from thousands of isolated wings in the 247-million-year-old Gres a
Voltzia rock of the Vosges, France, laid down in rivers and damp floodplains: a
plain, generalised, gnat-sized two-winged fly with none of the specialised features
later flies evolved, so this model gives it the simple, unremarkable body of its
nearest living kin, non-biting midges, in muted grey-brown, with a single pair of
clear wings and the small knobbed halteres of a true dipteran behind them. Little
more than its wing shape is actually known; the rest is a reasoned reconstruction.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/grauvogelia_arzvilleriana.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GrauvogeliaFly.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

GREY = (0.40, 0.36, 0.32)
GREY_DARK = (0.22, 0.19, 0.16)
LEG = (0.30, 0.27, 0.23)
EYE = (0.10, 0.08, 0.06)
WING = (0.70, 0.68, 0.62)
VEIN = (0.22, 0.19, 0.15)

A0, A1 = -0.02, 0.26


def abd_col(co, n):
    t = (co.y - A0) / (A1 - A0)
    c = GREY_DARK if (t * 6) % 1.0 < 0.18 and n.z > -0.3 else GREY
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.4)
    return nh.lerp(c, (0.85, 0.85, 0.8), max(0.0, n.dot(ik.LIGHT_DIR)) ** 10 * 0.3)


def wing_col(u, v):
    return WING


def build():
    mb = nh.MeshBuilder()
    grey = ik.shade(GREY, 0.3)
    # small, plain, unspecialised thorax
    mb.add(nh.uv_ellipsoid((0, -0.055, 0.0), (0.038, 0.055, 0.044), 14, 9), grey)
    # short, simple abdomen
    mb.add(ik.body([(0, A0, -0.004, 0.0, 0.0), (0, A0 + 0.01, -0.004, 0.024, 0.026), (0, 0.06, -0.01, 0.026, 0.024),
                    (0, 0.14, -0.015, 0.020, 0.018), (0, 0.21, -0.018, 0.013, 0.012), (0, A1, -0.02, 0.0, 0.0)],
                   sides=12), abd_col)
    # head with large eyes
    mb.add(nh.uv_ellipsoid((0, -0.115, 0.004), (0.032, 0.024, 0.028), 12, 8), grey)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.024, -0.118, 0.012), (0.017, 0.017, 0.020), EYE)
        ik.antenna(mb, [(s * 0.006, -0.135, 0.018), (s * 0.010, -0.155, 0.015)], 0.004, 0.0025, GREY_DARK, segs=3)
        for y, d, L in ((-0.07, -0.01, 0.75), (-0.045, 0.015, 0.85), (-0.015, 0.045, 0.95)):
            h = Vector((s * 0.022, y, -0.015))
            k = h + Vector((s * 0.04, d * L, -0.05 * L))
            a = k + Vector((s * 0.01, 0.06 * L, -0.06 * L))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.04 * L, -0.012))], [0.005, 0.0042, 0.0035, 0.0018], LEG, tarsi=4,
                   claw=True)
    ik.place_wing(mb, lambda: ik.wing(0.42, ik.ellipse_chord(0.082, offset=0.3, tip_round=0.3, root=0.35), wing_col,
                                      nu=26, nv=7, thickness=0.0035, clear=True, vein_col=VEIN, vein_w=0.0018,
                                      venation=dict(n_long=5, forks=0.25, cross=0.06, open_cells=3.0, wobble=0.008,
                                                    samples=28), seed=47),
                  hinge=(0.03, -0.05, 0.03), sweep=24, lift=10)
    for s in (-1, 1):  # halteres: small knobbed stalks, the hindwings of a true fly
        base = Vector((s * 0.03, -0.01, -0.01))
        tip = base + Vector((s * 0.018, 0.016, -0.012))
        mb.add(nh.tube([base, tip], [0.004, 0.003], sides=4), GREY)
        mb.add(nh.uv_ellipsoid(tip, (0.007, 0.007, 0.0065), 6, 4), GREY)
    return ik.flier_finish(mb, "GrauvogeliaFly", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "GrauvogeliaFly", **ik.FLIER_VIEWS)
