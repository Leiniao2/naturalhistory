"""
Procedural Mesosaurus tenuidens (Early Permian mesosaur, ~1 m) for map colonies, swimming.

One of the first reptiles to return to the water: a slender body, a very long, narrow
snout bristling with long needle-like teeth (for straining or snapping up small
crustaceans), a long, deep, side-flattened tail for sculling, and broad webbed hind feet
used as paddles, the smaller forelimbs tucked back along the body. Dark grey-brown above,
pale below. Built with nh_per_tetra. Faces -Y, pivot at the body centre (swimmer).

Usage:
  blender --background --python tools/blender/mesosaurus_tenuidens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Mesosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_per_tetra as pt  # noqa: E402

SPEC = pt.Spec(
    name="Mesosaurus",
    # skull ~0.15 of total length (long needle-toothed snout ~2/3 of it), a distinct slender neck
    # ~0.12, slim trunk, tail ~0.45 (Mesosaurus skeleton drawing, Dual_Mesosaurus, MCN slabs)
    torso=[
        (-0.60, 0.004, 0.030, 0.029),
        (-0.48, 0.002, 0.032, 0.031),
        (-0.36, 0.0, 0.048, 0.046),
        (-0.26, 0.0, 0.068, 0.062),
        (-0.10, 0.0, 0.078, 0.070),
        (0.10, 0.0, 0.072, 0.066),
        (0.22, 0.0, 0.052, 0.060),
        # deep, laterally flattened swimming tail (tall neural spines and chevrons)
        (0.45, 0.0, 0.026, 0.064),
        (0.75, 0.0, 0.013, 0.050),
        (0.95, 0.0, 0.005, 0.024),
        (1.00, 0.0, 0.0, 0.0),
    ],
    head=[
        (-0.57, 0.008, 0.034, 0.030),
        (-0.62, 0.010, 0.034, 0.031),
        (-0.67, 0.004, 0.022, 0.019),
        (-0.77, -0.002, 0.012, 0.011),
        (-0.86, -0.006, 0.006, 0.006),
        (-0.88, -0.006, 0.0, 0.0),
    ],
    teeth=[(-0.855, -0.64, 26, 0.018, 0.0016, True)],
    fore=pt.Limb(y=-0.24, z=-0.02, x=0.05, upper=0.06, lower=0.06, sprawl=1.0, r=0.016, grounded=False,
                 foot=(0.015, 0.02, 0.006), toe_len=0.02, toe_r=0.004, claw=0.0),
    hind=pt.Limb(y=0.18, z=-0.02, x=0.045, upper=0.08, lower=0.08, sprawl=1.0, r=0.022, grounded=False,
                 foot=(0.030, 0.062, 0.006), paddle=True, claw=0.0),
    eye=(0.024, -0.615, 0.026, 0.0085), nostril=(0.008, -0.665, 0.020),
    back=(0.22, 0.22, 0.20), flank=(0.36, 0.35, 0.31), belly=(0.80, 0.78, 0.70), mark=(0.14, 0.14, 0.12),
    pattern="none", pivot="centre", voxel=0.005, max_tris=6000,
)

if __name__ == "__main__":
    pt.main(SPEC)
