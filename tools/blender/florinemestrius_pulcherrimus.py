"""
Procedural Florinemestrius pulcherrimus (Early Cretaceous tangle-veined fly, Liaoning, China)
hovering, for map swarms. A stout, bee-like fly: broad head with big eyes, a long, straight,
needle-thin proboscis held forward and down for sipping from deep flowers and cones, a hairy
thorax, a short banded abdomen and long, narrow glassy wings with the slanting 'tangled' veins
of its family, and the halteres behind them. Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/florinemestrius_pulcherrimus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Florinemestrius.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

THORAX = (0.30, 0.20, 0.10)
BAND_D = (0.20, 0.13, 0.07)
BAND_L = (0.66, 0.52, 0.32)       # tan, dark-banded (living nemestrinids)
EYE = (0.40, 0.14, 0.08)
LEG = (0.30, 0.20, 0.10)
WING = (0.76, 0.75, 0.68)        # glassy, faintly smoky: see-through (nh_model.WING_ALPHA)
VEIN = (0.22, 0.16, 0.10)
A0, A1 = 0.04, 0.50                # long conical abdomen, ~0.55 of the body


def abd_col(co, n):
    t = (co.y - A0) / (A1 - A0)
    c = BAND_L if (t * 6) % 1.0 < 0.72 and t < 0.9 else BAND_D
    c = nh.lerp(c, ik.darker(c, 0.55), max(0.0, -n.z) * 0.4)
    return nh.lerp(c, (1, 1, 0.9), max(0.0, n.dot(ik.LIGHT_DIR)) ** 10 * 0.3)


def build():
    mb = nh.MeshBuilder()
    fur = ik.shade(THORAX, 0.25, mottle=0.25, mscale=60)
    mb.add(nh.uv_ellipsoid((0, -0.07, 0.01), (0.10, 0.13, 0.095), 16, 10), fur)
    mb.add(ik.body([(0, A0, 0.0, 0.0, 0.0), (0, A0 + 0.01, 0.0, 0.085, 0.07), (0, 0.12, -0.01, 0.105, 0.075),
                    (0, 0.24, -0.02, 0.095, 0.068), (0, 0.36, -0.03, 0.07, 0.055), (0, 0.45, -0.035, 0.035, 0.03),
                    (0, A1, -0.04, 0.0, 0.0)], sides=20, steps=8), abd_col)
    # broad head with large eyes
    mb.add(nh.uv_ellipsoid((0, -0.22, 0.0), (0.085, 0.05, 0.075), 14, 8), ik.shade(THORAX, 0.3))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.05, -0.238, 0.012), (0.05, 0.045, 0.072), EYE)   # big eyes nearly meeting on top
        ik.antenna(mb, [(s * 0.015, -0.27, 0.04), (s * 0.025, -0.30, 0.06)], 0.006, 0.004, LEG, segs=3)
    # the long proboscis, forward and down
    mb.add(kit.limb([(0, -0.26, -0.04), (0, -0.40, -0.09), (0, -0.58, -0.15)], [0.012, 0.008, 0.004], sides=6),
           ik.shade((0.12, 0.07, 0.04), 0.5))
    for s in (-1, 1):
        for y, d in ((-0.12, -0.04), (-0.07, 0.03), (-0.02, 0.10)):
            h = Vector((s * 0.04, y, -0.07))
            k = h + Vector((s * 0.06, d, -0.04))
            a = k + Vector((s * 0.01, 0.07, -0.05))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.04, -0.01))], [0.010, 0.009, 0.006, 0.004], LEG, tarsi=3, claw=False)
    # long narrow clear wing: a fly's few veins, and over them the slanting diagonal veins of
    # nemestrinids (the branches of the hind veins bent round to run obliquely back to the
    # margin side by side), each a little bent and unevenly spaced
    import random
    rnd = random.Random(7)
    diag, u = [], 0.30
    while u < 0.80:
        top, run = 0.30 + rnd.uniform(-0.03, 0.03), 0.11 + rnd.uniform(-0.02, 0.025)
        bow = rnd.uniform(0.01, 0.025)
        diag.append([(u + run * t + bow * (t - t * t), top + (0.93 - top) * t) for t in (0.0, 0.25, 0.5, 0.75, 1.0)])
        u += rnd.uniform(0.07, 0.12)
    ik.place_wing(mb, lambda: ik.wing(0.56, ik.ellipse_chord(0.13, offset=0.25, tip_round=0.3, root=0.3, skew=0.2), WING,
                                      nu=16, nv=5, veins=diag, vein_col=VEIN, vein_w=0.0022, clear=True,
                                      venation=dict(preset="sparse", n_long=5, cross=0.2, samples=40), seed=9),
                  hinge=(0.08, -0.10, 0.06), sweep=40, lift=10)   # held back at ~45 deg (photos)
    for s in (-1, 1):  # halteres: the hindwings, small knobbed stalks behind the wings
        base = Vector((s * 0.07, 0.03, 0.03))
        tip = base + Vector((s * 0.03, 0.025, -0.01))
        mb.add(nh.tube([base, tip], [0.006, 0.004], sides=4), LEG)
        mb.add(nh.uv_ellipsoid(tip, (0.011, 0.011, 0.010), 6, 4), LEG)
    return ik.flier_finish(mb, "Florinemestrius", roughness=0.5)


if __name__ == "__main__":
    nh.run(build, "Florinemestrius", **ik.FLIER_VIEWS)
