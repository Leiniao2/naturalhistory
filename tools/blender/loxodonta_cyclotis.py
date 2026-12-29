"""
Procedural Loxodonta cyclotis (African forest elephant) for map colonies.

A bull mid-stride: smaller and more compact than the bush elephant (shoulder ~2.4 m), the
back nearly straight from the withers (only a slight dip), the shoulders the highest point;
a long, lower-carried head with a single rounded forehead (no twin domes) sloping into a
broad trunk root; rounded, oval ears (the "cyclotis", round-eared) with the lower lobe
rounded, laid back against the neck; long, slender, straight tusks pointing down and a
little forward and in; small deep-set eyes; darker grey-brown skin, often stained by mud;
5 front and 4 hind toenails.
Built with the proboscidean kit in elephas_maximus.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/loxodonta_cyclotis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LoxodontaCyclotis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import elephas_maximus as kit  # noqa: E402

# units: shoulder height = 1 (bull ~2.4 m); measured on side photos (refs_cyclotis_inat/02, 06)
BODY = [
    (-0.52, 0.10, 0.86, 0.68, 0.50),
    (-0.45, 0.19, 0.98, 0.54, 0.50),
    (-0.33, 0.225, 1.00, 0.48, 0.48),
    (-0.18, 0.245, 0.985, 0.45, 0.45),
    (-0.02, 0.255, 0.965, 0.43, 0.38),
    (0.14, 0.26, 0.965, 0.43, 0.38),
    (0.29, 0.245, 0.965, 0.45, 0.42),
    (0.41, 0.22, 0.935, 0.48, 0.46),
    (0.50, 0.18, 0.87, 0.51, 0.50),
    (0.57, 0.12, 0.77, 0.55, 0.50),
    (0.61, 0.04, 0.66, 0.58, 0.50),
]

LEGS = {"lf": (-0.15, -0.29, -0.07), "rf": (0.15, -0.29, 0.045),
        "lh": (-0.145, 0.40, 0.04), "rh": (0.145, 0.40, -0.07)}

TRUNK = [(0, -0.64, 0.86), (0, -0.70, 0.74), (0, -0.745, 0.59), (0, -0.77, 0.45), (0, -0.785, 0.32),
         (0, -0.80, 0.20), (0, -0.82, 0.11), (0, -0.86, 0.06), (0, -0.90, 0.07)]
TRUNK_R = [0.072, 0.082, 0.072, 0.062, 0.054, 0.048, 0.043, 0.038, 0.032]


def head(b, P):
    O = kit.oriented
    # long, rounded cranium, the forehead sloping into the trunk root (no twin domes)
    b.add(O((0, -0.53, 0.885), (0.17, 0.19, 0.135), pitch=-18, segments=28, rings=20))
    b.add(O((0, -0.60, 0.88), (0.12, 0.08, 0.12), pitch=-30, segments=22, rings=14))           # forehead
    for s in (-1, 1):
        b.add(O((s * 0.06, -0.60, 0.95), (0.06, 0.05, 0.05), pitch=-30))                      # bosses over the trunk root
        b.add(O((s * 0.095, -0.615, 0.79), (0.06, 0.065, 0.09), pitch=-15))                   # face sides
        b.add(kit.smooth_tube([(s * 0.08, -0.63, 0.75), (s * 0.088, -0.66, 0.67), (s * 0.09, -0.675, 0.63)],
                              [0.033, 0.032, 0.028], steps=2, sides=14))                      # tusk sheaths
    b.add(O((0, -0.66, 0.635), (0.032, 0.045, 0.026), pitch=25))                               # lower lip
    b.add(O((0, -0.61, 0.68), (0.07, 0.065, 0.045), pitch=10))                                  # jaw
    b.add(kit.smooth_tube([(0, -0.38, 0.84), (0, -0.50, 0.87)], [0.175, 0.15], steps=1, sides=18,
                          scale_xy=(0.85, 1.0)))                                               # neck


SPEC = dict(
    name="LoxodontaCyclotis",
    body=BODY, legs=LEGS,
    blades=((0.145, -0.29, 0.71), (0.09, 0.14, 0.19)), haunch=((0.14, 0.39, 0.66), (0.085, 0.14, 0.2)),
    leg_top=(0.68, 0.66), knee=(0.34, 0.35), leg_r=((0.094, 0.076, 0.086), (0.098, 0.072, 0.08)),
    toes=(5, 4),
    head=head, trunk=TRUNK, trunk_r=TRUNK_R,
    eye=(0.12, -0.62, 0.80), hollow=((0.125, -0.55, 0.87), 0.045, 0.016),
    mouth=((0.08, -0.65, 0.655), (0.09, -0.61, 0.665)),
    ears=dict(outline=[(0.0, 0.12), (0.10, 0.22), (0.24, 0.27), (0.38, 0.24), (0.48, 0.12), (0.52, -0.04),
                       (0.48, -0.20), (0.38, -0.33), (0.25, -0.41), (0.12, -0.42), (0.04, -0.34), (0.0, -0.18),
                       (-0.02, -0.02)],
              scale=0.70, at=(0.165, -0.47, 0.83), yaw=34, roll=6, thick=0.028, cup=0.024, curl=0.014,
              inner=(0.42, 0.36, 0.34), outer=(0.40, 0.37, 0.34),
              root=((0.135, -0.48, 0.81), (0.033, 0.04, 0.09))),
    # long, slender, nearly straight tusks pointing down and slightly forward and in
    tusks=[([(0.09, -0.675, 0.635), (0.092, -0.71, 0.55), (0.09, -0.75, 0.45), (0.084, -0.79, 0.36),
             (0.078, -0.815, 0.30)], [0.024, 0.023, 0.02, 0.014, 0.0])],
    tail=[(0, 0.60, 0.74), (0, 0.64, 0.64), (0, 0.67, 0.51), (0.01, 0.69, 0.41)],
    skin=(0.36, 0.33, 0.30), dark=(0.20, 0.18, 0.16), dust=(0.48, 0.40, 0.32),
    trunk_rings=34.0, wrinkle_depth=0.0048, tris=11500,
)


def build():
    return kit.build_proboscid(SPEC)


if __name__ == "__main__":
    nh.run(build, "LoxodontaCyclotis", ground=(0.40, 0.45, 0.28), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
