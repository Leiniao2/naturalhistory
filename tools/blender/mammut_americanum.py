"""
Procedural Mammut americanum (American mastodon, Pleistocene North America) for map colonies.

A bull: shoulder 2.5-2.9 m, stockier and longer-bodied than an elephant, on shorter, massive
legs; a long, low body with the back nearly straight from the withers and only a gentle
slope to the rump (no hump, no saddle); a long, low, flat-topped skull (no high dome), the
forehead running back from the trunk root; small ears; long upper tusks that leave the
face pointing forward and down, then sweep out and up in a wide, gentle curve (less twisted
than a mammoth's); a long trunk; and a shaggy coat of coarse brown hair (inferred from
hair found with remains and the cold range), longest on the flanks, throat and legs.
Built with the proboscidean kit in elephas_maximus.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/mammut_americanum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MammutAmericanum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import elephas_maximus as kit  # noqa: E402

HAIR = (0.30, 0.20, 0.12)
HAIR_TIP = (0.42, 0.30, 0.18)

# units: shoulder height = 1 (~2.7 m); from the Warren mastodon mount (side) and the AMNH
# mounts (front): body chest-rump ~1.35 H, belly ~0.42 H, back straight, sloping 0.08 H to the hips
BODY = [
    (-0.60, 0.11, 0.86, 0.66, 0.50),
    (-0.52, 0.21, 0.98, 0.52, 0.50),
    (-0.38, 0.26, 1.00, 0.45, 0.48),
    (-0.20, 0.285, 0.985, 0.42, 0.44),
    (0.0, 0.295, 0.965, 0.415, 0.40),
    (0.20, 0.29, 0.945, 0.42, 0.40),
    (0.38, 0.27, 0.925, 0.44, 0.44),
    (0.52, 0.235, 0.89, 0.47, 0.48),
    (0.62, 0.19, 0.83, 0.50, 0.50),
    (0.69, 0.12, 0.74, 0.54, 0.50),
    (0.73, 0.04, 0.64, 0.58, 0.50),
]

LEGS = {"lf": (-0.17, -0.36, -0.07), "rf": (0.17, -0.36, 0.045),
        "lh": (-0.165, 0.50, 0.04), "rh": (0.165, 0.50, -0.07)}

TRUNK = [(0, -0.70, 0.75), (0, -0.76, 0.63), (0, -0.80, 0.50), (0, -0.82, 0.38), (0, -0.835, 0.27),
         (0, -0.85, 0.17), (0, -0.87, 0.10), (0, -0.91, 0.06), (0, -0.95, 0.08)]
TRUNK_R = [0.085, 0.09, 0.078, 0.066, 0.058, 0.05, 0.045, 0.04, 0.034]


def head(b, P):
    O = kit.oriented
    # long, low, flat-topped skull; the forehead slopes back from the trunk root
    b.add(O((0, -0.58, 0.85), (0.19, 0.22, 0.14), pitch=-14, segments=28, rings=20))
    b.add(O((0, -0.68, 0.77), (0.14, 0.09, 0.13), pitch=-30, segments=22, rings=14))        # forehead into the trunk root
    for s in (-1, 1):
        b.add(O((s * 0.11, -0.66, 0.68), (0.075, 0.08, 0.10), pitch=-12))                  # face sides
        b.add(kit.smooth_tube([(s * 0.09, -0.68, 0.65), (s * 0.10, -0.71, 0.58)], [0.05, 0.045],
                              steps=2, sides=14))                                           # tusk sheaths
    b.add(O((0, -0.70, 0.55), (0.035, 0.045, 0.028), pitch=25))                             # lower lip
    b.add(O((0, -0.63, 0.58), (0.10, 0.09, 0.06), pitch=10))                                # jaw
    b.add(kit.smooth_tube([(0, -0.42, 0.77), (0, -0.56, 0.81)], [0.20, 0.18], steps=1, sides=18,
                          scale_xy=(0.9, 1.0)))                                             # neck


SPEC = dict(
    name="MammutAmericanum",
    body=BODY, legs=LEGS,
    blades=((0.16, -0.36, 0.70), (0.10, 0.15, 0.2)), haunch=((0.16, 0.49, 0.65), (0.10, 0.15, 0.21)),
    leg_top=(0.66, 0.64), knee=(0.31, 0.32), leg_r=((0.11, 0.09, 0.098), (0.115, 0.085, 0.092)),
    toes=(5, 4),
    head=head, trunk=TRUNK, trunk_r=TRUNK_R,
    eye=(0.135, -0.66, 0.75), hollow=((0.14, -0.58, 0.82), 0.05, 0.015),
    mouth=((0.08, -0.70, 0.57), (0.10, -0.65, 0.58)),
    ears=dict(outline=[(0.0, 0.06), (0.08, 0.12), (0.2, 0.12), (0.28, 0.04), (0.28, -0.08), (0.2, -0.16),
                       (0.09, -0.18), (0.02, -0.1)],
              scale=0.7, at=(0.17, -0.52, 0.82), yaw=20, roll=4, thick=0.03, cup=0.02, curl=0.01,
              inner=(0.30, 0.22, 0.17), outer=HAIR,
              root=((0.15, -0.52, 0.8), (0.04, 0.045, 0.08))),
    # tusks: forward and down from the face, then out and up in a wide gentle curve
    tusks=[([(0.10, -0.71, 0.58), (0.14, -0.82, 0.5), (0.21, -0.96, 0.47), (0.28, -1.09, 0.53),
             (0.32, -1.19, 0.65), (0.31, -1.24, 0.78), (0.28, -1.26, 0.91)], [0.055, 0.053, 0.048, 0.04, 0.03, 0.018, 0.0])],
    tail=[(0, 0.72, 0.72), (0, 0.76, 0.62), (0, 0.78, 0.50), (0.01, 0.80, 0.42)],
    skin=(0.28, 0.22, 0.17), dark=(0.15, 0.11, 0.08), dust=(0.40, 0.30, 0.20),
    hair=dict(len=0.05, col=HAIR, tip=HAIR_TIP),
    folds=False, leg_rings=0.0, crack=0.0, trunk_rings=22.0, wrinkle_depth=0.004,
    tris=13000,
)


def build():
    return kit.build_proboscid(SPEC)


if __name__ == "__main__":
    nh.run(build, "MammutAmericanum", ground=(0.50, 0.50, 0.40), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
