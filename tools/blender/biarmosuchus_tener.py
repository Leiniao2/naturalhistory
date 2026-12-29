"""
Procedural Biarmosuchus tener (Middle Permian biarmosuchian therapsid, ~1.5 m) for map colonies.

One of the most primitive therapsids, from the Ural foothills of Russia: a lightly built,
dog-sized hunter with a long, fairly narrow skull, big eyes, long upper canines, and
slender legs held more under the body than in the pelycosaurs, with a medium tail.
Tawny with darker stripes over the back. Built with nh_per_tetra. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/biarmosuchus_tener.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Biarmosuchus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_per_tetra as pt  # noqa: E402

SPEC = pt.Spec(
    name="Biarmosuchus",
    torso=[
        (-0.44, 0.405, 0.048, 0.058),
        (-0.36, 0.380, 0.078, 0.090),
        (-0.18, 0.355, 0.115, 0.12),
        (0.00, 0.355, 0.11, 0.115),
        (0.16, 0.35, 0.086, 0.092),
        (0.26, 0.335, 0.058, 0.060),
        # the tail sags toward the ground in a relaxed arc and swings a little to one side
        (0.45, 0.278, 0.030, 0.031, 0.010),
        (0.64, 0.175, 0.016, 0.016, 0.035),
        (0.705, 0.135, 0.0, 0.0, 0.055),
    ],
    # skull ~0.15-0.17 of length (15-21 cm): tall and fairly narrow, a big orbit high at the back
    # third, a deep snout with a rounded tip; upper canines just overlapping the lower jaw
    head=[
        (-0.40, 0.435, 0.058, 0.068),
        (-0.46, 0.440, 0.056, 0.070),
        (-0.52, 0.430, 0.045, 0.062),
        (-0.58, 0.415, 0.036, 0.055),
        (-0.625, 0.402, 0.030, 0.048),
        (-0.645, 0.395, 0.020, 0.036),
        (-0.655, 0.390, 0.0, 0.0),
    ],
    jaw=[
        (-0.42, 0.360, 0.045, 0.022),
        (-0.56, 0.348, 0.030, 0.016),
        (-0.645, 0.352, 0.0, 0.0),
    ],
    teeth=[(-0.645, -0.62, 2, 0.012, 0.0035, True), (-0.575, -0.46, 5, 0.009, 0.003, True)],
    fangs=[(0.026, -0.60, 0.37, 0.038, 0.0065, 0.003)],
    fore=pt.Limb(y=-0.26, z=0.30, x=0.085, upper=0.14, lower=0.16, sprawl=0.4, r=0.035,
                 foot=(0.028, 0.040, 0.012), toe_len=0.032, toe_r=0.007),
    hind=pt.Limb(y=0.14, z=0.30, x=0.085, upper=0.15, lower=0.16, sprawl=0.3, r=0.042,
                 foot=(0.030, 0.046, 0.012), toe_len=0.036, toe_r=0.0075),
    eye=(0.047, -0.47, 0.462, 0.019), nostril=(0.015, -0.643, 0.408), brow=0.4,
    back=(0.50, 0.36, 0.20), flank=(0.70, 0.54, 0.32), belly=(0.88, 0.80, 0.64), mark=(0.24, 0.15, 0.08),
    pattern="bands", pattern_freq=40.0, pattern_amount=0.7,
    voxel=0.006, max_tris=9000, drop=0.02,
)

if __name__ == "__main__":
    pt.main(SPEC)
