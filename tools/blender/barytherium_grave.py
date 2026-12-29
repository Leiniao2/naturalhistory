"""
Procedural Barytherium grave (late Eocene - early Oligocene, ~37-33 Ma, Libya / Egypt / Oman)
for map colonies.

A heavy, ~2 t early proboscidean (shoulder 1.8-2.0 m), semi-aquatic and hippo-like in build:
a long, deep barrel body on short, thick, pillar legs with five-toed, hoofed-nailed feet;
a long, low head carried low (the top of the head below the withers) with a raised nasal
region carrying a short, mobile, tapir-like proboscis (no long trunk); eight short tusks -
the upper incisors pointing straight down from the snout tip, the lower ones projecting
forward and flat from the chin, a shearing pair like a hippo's. Small rounded ears, small
eyes set well forward on the long face. Skin grey-brown, nearly hairless, hippo/tapir-like
(inferred).
Built with the proboscidean kit in elephas_maximus.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/barytherium_grave.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BarytheriumGrave.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import elephas_maximus as kit  # noqa: E402

# units: shoulder height = 1 (~1.9 m); body chest-rump ~1.45 H (Tamura and Bogdanov restorations)
BODY = [
    (-0.62, 0.14, 0.86, 0.52, 0.50),
    (-0.53, 0.25, 0.97, 0.38, 0.50),
    (-0.38, 0.31, 1.00, 0.31, 0.46),
    (-0.18, 0.34, 0.99, 0.28, 0.42),
    (0.04, 0.355, 0.99, 0.27, 0.40),
    (0.26, 0.35, 1.01, 0.28, 0.42),
    (0.44, 0.32, 1.02, 0.31, 0.46),
    (0.58, 0.27, 0.98, 0.36, 0.50),
    (0.69, 0.19, 0.89, 0.42, 0.50),
    (0.76, 0.11, 0.77, 0.49, 0.50),
    (0.80, 0.04, 0.66, 0.55, 0.50),
]

LEGS = {"lf": (-0.20, -0.40, -0.08), "rf": (0.20, -0.40, 0.05),
        "lh": (-0.20, 0.55, 0.05), "rh": (0.20, 0.55, -0.08)}

# short tapir-like proboscis off the raised nasal region
TRUNK = [(0, -1.04, 0.64), (0, -1.10, 0.615), (0, -1.15, 0.575), (0, -1.175, 0.52), (0, -1.18, 0.48)]
TRUNK_R = [0.08, 0.07, 0.06, 0.05, 0.042]


def head(b, P):
    O = kit.oriented
    # a long, low wedge (tapir-like): the top line runs nearly straight from the poll to the
    # raised nasal region; deep cheeks taper into a narrow muzzle; the jaw follows below
    b.add(kit.smooth_tube([(0, -0.60, 0.77), (0, -0.74, 0.74), (0, -0.88, 0.69), (0, -1.00, 0.645), (0, -1.07, 0.615)],
                          [0.21, 0.19, 0.16, 0.12, 0.09], steps=3, sides=22, scale_xy=(0.8, 1.0)))
    b.add(O((0, -0.72, 0.79), (0.15, 0.16, 0.13), pitch=-12, segments=26, rings=18))         # braincase / poll
    b.add(kit.smooth_tube([(0, -0.70, 0.62), (0, -0.86, 0.585), (0, -1.00, 0.54), (0, -1.05, 0.505)],
                          [0.125, 0.105, 0.08, 0.055], steps=3, sides=18, scale_xy=(1.1, 0.8)))  # lower jaw
    b.add(O((0, -1.06, 0.525), (0.065, 0.045, 0.045)))                                      # upper lip
    b.add(kit.smooth_tube([(0, -0.48, 0.80), (0, -0.64, 0.76)], [0.25, 0.20], steps=1, sides=18,
                          scale_xy=(0.9, 1.0)))                                               # short thick neck


SPEC = dict(
    name="BarytheriumGrave",
    body=BODY, legs=LEGS,
    blades=((0.19, -0.40, 0.68), (0.11, 0.17, 0.2)), haunch=((0.19, 0.53, 0.68), (0.11, 0.17, 0.22)),
    leg_top=(0.62, 0.64), knee=(0.27, 0.29), leg_r=((0.13, 0.10, 0.105), (0.135, 0.095, 0.102)),
    knee_back=(0.0, -0.02), pad=1.05, toes=(5, 5), nail=0.024,
    head=head, trunk=TRUNK, trunk_r=TRUNK_R, trunk_rings=4.0,
    eye=(0.10, -0.90, 0.74), eye_size=1.1, hollow=None,
    mouth=None,
    ears=dict(outline=[(0.0, 0.0), (0.05, 0.08), (0.12, 0.12), (0.18, 0.09), (0.2, 0.02), (0.17, -0.06),
                       (0.1, -0.1), (0.03, -0.08)],
              scale=0.62, at=(0.125, -0.66, 0.85), yaw=75, pitch=0, roll=-10, thick=0.02, cup=0.025, curl=0.0,
              inner=(0.52, 0.42, 0.40), outer=(0.42, 0.36, 0.31)),
    tusks=[([(0.035, -1.07, 0.50), (0.037, -1.085, 0.45), (0.038, -1.09, 0.41)], [0.022, 0.019, 0.0]),     # upper, down
           ([(0.03, -1.04, 0.475), (0.034, -1.11, 0.47), (0.037, -1.17, 0.475)], [0.022, 0.019, 0.0])],    # lower, forward
    tail=[(0, 0.79, 0.76), (0, 0.83, 0.68), (0, 0.85, 0.58), (0, 0.86, 0.50)],
    tail_r=(0.03, 0.02, 0.014, 0.01), tuft=5, tuft_len=0.04,
    skin=(0.42, 0.36, 0.31), dark=(0.24, 0.20, 0.17), dust=(0.50, 0.42, 0.34),
    folds=True, leg_rings=9.0, crack=0.10, wrinkle_depth=0.005,
    tris=10000,
)


def build():
    return kit.build_proboscid(SPEC)


if __name__ == "__main__":
    nh.run(build, "BarytheriumGrave", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
