"""
Procedural Bombus terrestris (buff-tailed bumblebee, Europe) in flight, for map swarms. A big,
round, furry bee (workers 1.5-2 cm, queens up to 2.7 cm): black with a dark-yellow collar at the
front of the thorax and a second yellow band across the abdomen, and a buff-white tail; short
smoky wings, short elbowed antennae, pollen baskets on the hind legs.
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
from mathutils import Vector, noise  # noqa: E402

BLACK = (0.06, 0.05, 0.05)
YELLOW = (0.88, 0.66, 0.12)
BUFF = (0.92, 0.86, 0.70)
LEG = (0.07, 0.06, 0.05)
POLLEN = (0.95, 0.60, 0.10)
WING = (0.46, 0.40, 0.32)        # smoky brown, see-through (nh_model.WING_ALPHA)
VEIN = (0.17, 0.12, 0.08)


def fur(c, co, n):
    """Soft fur: no gloss, a little noise, light fringe at grazing angles."""
    c = ik.darker(c, 1.0 + 0.25 * noise.noise(Vector(co) * 70))
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.35)
    rim = 1.0 - abs(n.z)
    return nh.lerp(c, nh.lerp(c, (1, 1, 1), 0.3), rim ** 4 * 0.5)


def thorax_col(co, n):
    return fur(YELLOW if co.y < -0.13 else BLACK, co, n)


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
    # clear membranes with the few veins of a bee: a strong front margin, a handful of closed cells
    fore_veins = dict(preset="sparse", samples=40)
    hind_veins = dict(preset="sparse", n_long=4, cross=0.22, samples=32)
    ik.place_wing(mb, lambda: ik.wing(0.42, ik.ellipse_chord(0.13, offset=0.25, tip_round=0.3, root=0.35), WING,
                                      nu=12, nv=5, vein_col=VEIN, vein_w=0.0024, clear=True, venation=fore_veins, seed=3),
                  hinge=(0.09, -0.13, 0.10), sweep=24, lift=22)
    ik.place_wing(mb, lambda: ik.wing(0.30, ik.ellipse_chord(0.09, offset=0.25, tip_round=0.3, root=0.4), WING,
                                      nu=10, nv=4, vein_col=VEIN, vein_w=0.0022, clear=True, venation=hind_veins, seed=4),
                  hinge=(0.09, -0.06, 0.09), sweep=36, lift=18)
    return ik.flier_finish(mb, "BuffTailedBumblebee", roughness=0.8)


if __name__ == "__main__":
    nh.run(build, "BuffTailedBumblebee", **ik.FLIER_VIEWS)
