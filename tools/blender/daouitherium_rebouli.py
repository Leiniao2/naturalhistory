"""
Procedural Daouitherium rebouli (early Eocene, Ypresian, ~55 Ma, Ouled Abdoun, Morocco) for
map colonies.

A pig-to-tapir-sized early proboscidean (Numidotheriidae), ~80-200 kg, known only from jaws
and teeth (bilophodont molars). Reconstructed after its relatives Numidotherium and
Phosphatherium: a stocky, tapir-like quadruped (shoulder ~0.8 m) with a deep barrel body on
fairly slender columnar legs with small hoof-like nails, a short tail; a deep, short-faced,
tapir-like head with a mobile, slightly drooping upper lip and snout (no true trunk), small
enlarged incisors (a short pair pointing down from the upper jaw, a procumbent lower pair),
small eyes and small rounded ears. Skin grey-brown with sparse hair (inferred).
Built with the proboscidean kit in elephas_maximus.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/daouitherium_rebouli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DaouitheriumRebouli.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import elephas_maximus as kit  # noqa: E402

# units: shoulder height = 1 (~0.8 m); body chest-rump ~1.3 H (tapir / Numidotherium-like)
BODY = [
    (-0.58, 0.12, 0.86, 0.58, 0.50),
    (-0.50, 0.22, 0.97, 0.46, 0.50),
    (-0.36, 0.27, 1.00, 0.40, 0.46),
    (-0.18, 0.29, 0.995, 0.37, 0.42),
    (0.02, 0.30, 1.0, 0.36, 0.40),
    (0.22, 0.295, 1.02, 0.37, 0.42),
    (0.40, 0.27, 1.03, 0.40, 0.46),
    (0.53, 0.23, 1.0, 0.44, 0.50),
    (0.63, 0.17, 0.92, 0.49, 0.50),
    (0.70, 0.10, 0.80, 0.55, 0.50),
    (0.73, 0.03, 0.70, 0.60, 0.50),
]

LEGS = {"lf": (-0.17, -0.38, -0.08), "rf": (0.17, -0.38, 0.05),
        "lh": (-0.17, 0.50, 0.05), "rh": (0.17, 0.50, -0.08)}

# mobile, slightly drooping snout / upper lip
TRUNK = [(0, -0.98, 0.72), (0, -1.04, 0.70), (0, -1.08, 0.66), (0, -1.10, 0.61)]
TRUNK_R = [0.075, 0.068, 0.058, 0.048]


def head(b, P):
    O = kit.oriented
    # deep, fairly short tapir-like head held a little below the withers
    b.add(kit.smooth_tube([(0, -0.58, 0.86), (0, -0.70, 0.84), (0, -0.83, 0.79), (0, -0.94, 0.74), (0, -1.00, 0.71)],
                          [0.19, 0.18, 0.15, 0.11, 0.085], steps=3, sides=22, scale_xy=(0.82, 1.0)))
    b.add(O((0, -0.68, 0.88), (0.15, 0.15, 0.13), pitch=-12, segments=26, rings=18))          # braincase
    b.add(kit.smooth_tube([(0, -0.66, 0.70), (0, -0.80, 0.67), (0, -0.93, 0.63), (0, -0.99, 0.60)],
                          [0.12, 0.10, 0.075, 0.05], steps=3, sides=18, scale_xy=(1.1, 0.8)))    # deep lower jaw
    b.add(O((0, -0.99, 0.635), (0.06, 0.04, 0.04)))                                         # lower lip
    b.add(kit.smooth_tube([(0, -0.46, 0.87), (0, -0.62, 0.86)], [0.24, 0.20], steps=1, sides=18,
                          scale_xy=(0.9, 1.0)))                                               # neck


SPEC = dict(
    name="DaouitheriumRebouli",
    body=BODY, legs=LEGS,
    blades=((0.17, -0.38, 0.70), (0.10, 0.16, 0.2)), haunch=((0.17, 0.48, 0.70), (0.10, 0.16, 0.22)),
    leg_top=(0.66, 0.68), knee=(0.33, 0.35), leg_r=((0.10, 0.075, 0.075), (0.11, 0.072, 0.072)),
    knee_back=(0.0, -0.03), pad=1.0, toes=(4, 3), nail=0.022, nail_col=(0.24, 0.20, 0.17),
    head=head, trunk=TRUNK, trunk_r=TRUNK_R, trunk_rings=3.0,
    eye=(0.10, -0.86, 0.83), eye_size=1.2, hollow=None, mouth=None,
    ears=dict(outline=[(0.0, 0.0), (0.04, 0.09), (0.11, 0.14), (0.17, 0.11), (0.19, 0.03), (0.16, -0.05),
                       (0.09, -0.08), (0.03, -0.06)],
              scale=0.8, at=(0.12, -0.66, 0.97), yaw=70, pitch=0, roll=-15, thick=0.018, cup=0.022, curl=0.0,
              inner=(0.50, 0.40, 0.38), outer=(0.38, 0.32, 0.28)),
    tusks=[([(0.03, -1.0, 0.62), (0.032, -1.01, 0.58), (0.033, -1.012, 0.55)], [0.016, 0.014, 0.0]),     # upper incisors
           ([(0.025, -0.99, 0.60), (0.028, -1.04, 0.595), (0.03, -1.075, 0.60)], [0.014, 0.012, 0.0])],  # lower, procumbent
    tail=[(0, 0.72, 0.80), (0, 0.76, 0.72), (0, 0.78, 0.64), (0, 0.79, 0.58)],
    tail_r=(0.03, 0.022, 0.016, 0.011), tuft=0,
    skin=(0.38, 0.33, 0.29), dark=(0.22, 0.18, 0.16), dust=(0.46, 0.38, 0.30),
    hair=dict(len=0.008, col=(0.34, 0.29, 0.25), tip=(0.42, 0.36, 0.30)),
    folds=False, leg_rings=6.0, crack=0.06, wrinkle_depth=0.004,
    tris=9500,
)


def build():
    return kit.build_proboscid(SPEC)


if __name__ == "__main__":
    nh.run(build, "DaouitheriumRebouli", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
