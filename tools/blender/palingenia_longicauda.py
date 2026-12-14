"""
Procedural Palingenia longicauda (long-tailed or Tisza mayfly, Europe's largest mayfly) in
flight, for map swarms.

The adult body is 3-4 cm long, with two tail filaments that can take it to about 12 cm. A
slender, yellowish-brown body, darker on the thorax; big triangular, smoky brownish forewings
with dense veins, the hindwings small and rounded; long thin front legs held forward. After
three years as a burrowing larva in the river bed, the adults emerge together in early summer
in huge swarms over the river (the "blooming of the Tisza"), mate and die within hours.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/palingenia_longicauda.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TiszaMayfly.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

YELLOW = (0.72, 0.56, 0.28)
BROWN = (0.36, 0.24, 0.12)
WING = (0.58, 0.53, 0.44)        # smoky brownish, see-through (nh_model.WING_ALPHA)
VEIN = (0.26, 0.20, 0.13)


def body_col(co, n):
    c = nh.lerp(YELLOW, BROWN, 0.55) if co.y < -0.02 else YELLOW
    if co.y > 0.0 and (co.y * 18) % 1.0 < 0.15:
        c = nh.lerp(c, BROWN, 0.6)
    c = nh.lerp(c, ik.darker(c, 0.6), max(0.0, -n.z) * 0.4)
    return nh.lerp(c, (1, 1, 0.9), max(0.0, n.dot(ik.LIGHT_DIR)) ** 10 * 0.3)


def fore_chord(u):
    w = 0.30 * (0.55 + 0.45 * nh.smoothstep(0.0, 0.25, u)) * (1.0 - 0.75 * nh.smoothstep(0.35, 1.0, u) ** 1.3)
    return (-0.04, -0.04 + w)


def build():
    mb = nh.MeshBuilder()
    # a stout thorax and a thick, slowly tapering abdomen (photos: abdomen ~0.15 of the body length wide)
    mb.add(ik.body([(0, -0.25, 0.0, 0.0, 0.0), (0, -0.24, 0.0, 0.042, 0.040), (0, -0.20, 0.005, 0.058, 0.062),
                    (0, -0.10, 0.012, 0.068, 0.074), (0, -0.01, 0.006, 0.056, 0.058), (0, 0.12, -0.004, 0.050, 0.050),
                    (0, 0.26, 0.0, 0.040, 0.040), (0, 0.36, 0.006, 0.026, 0.026), (0, 0.40, 0.01, 0.0, 0.0)],
                   sides=16), body_col)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.042, -0.228, 0.022), (0.024, 0.026, 0.026), (0.08, 0.06, 0.05))
        # two very long tail filaments
        # (about twice the body length: body 3-4 cm, ~12 cm head to filament tips)
        mb.add(nh.tube([(s * 0.01, 0.38, 0.01), (s * 0.05, 0.70, 0.04), (s * 0.11, 1.05, 0.07), (s * 0.18, 1.40, 0.09)],
                       [0.007, 0.0045, 0.003, 0.0012], sides=5), YELLOW)
        # long forelegs held forward, other legs short
        h = Vector((s * 0.03, -0.17, -0.03))
        ik.leg(mb, [h, h + Vector((s * 0.05, -0.08, -0.01)), h + Vector((s * 0.07, -0.22, 0.01)), h + Vector((s * 0.08, -0.30, 0.02))],
               [0.007, 0.006, 0.005, 0.003], BROWN, tarsi=2, claw=False)
        for y in (-0.10, -0.04):
            h = Vector((s * 0.03, y, -0.03))
            k = h + Vector((s * 0.05, 0.02, -0.03))
            a = k + Vector((s * 0.01, 0.05, -0.03))
            ik.leg(mb, [h, k, a, a + Vector((0, 0.03, 0.0))], [0.006, 0.005, 0.004, 0.003], YELLOW, tarsi=2, claw=False)
    # a mayfly's dense veins: many long veins fanning to the margin with intercalaries between
    # them and many crossveins
    fore_veins = dict(preset="net", n_long=9, forks=0.9, samples=44)
    ik.place_wing(mb, lambda: ik.wing(0.55, fore_chord, WING, nu=14, nv=6, vein_col=VEIN, vein_w=0.0017, clear=True,
                                      venation=fore_veins, seed=61),
                  hinge=(0.035, -0.15, 0.06), sweep=10, lift=58)
    ik.place_wing(mb, lambda: ik.wing(0.18, ik.ellipse_chord(0.10, offset=0.2, tip_round=0.5, root=0.6), WING,
                                      nu=6, nv=4, vein_col=VEIN, vein_w=0.0015, clear=True,
                                      venation=dict(preset="net", n_long=5, cross=0.05, samples=28), seed=62),
                  hinge=(0.035, -0.04, 0.05), sweep=30, lift=50)
    return ik.flier_finish(mb, "TiszaMayfly", roughness=0.5)


if __name__ == "__main__":
    nh.run(build, "TiszaMayfly", **ik.FLIER_VIEWS)
