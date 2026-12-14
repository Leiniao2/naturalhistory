"""
Procedural Captorhinus aguti (Early Permian captorhinid reptile, ~25 cm) for map colonies.

A small, lizard-like early reptile from the Texas and Oklahoma red beds: a broad, triangular
head with a slightly hooked snout and several rows of teeth for crushing insects and tough
plants, a stout body on sprawling legs and a long tail - one of the earliest animals known
to shed its tail to escape predators, along breakage planes in the tail bones, and regrow it.
The regrown tail tip is shown plainer and paler than the banded original part.
Grey-brown with dark cross-bands and a cream belly.
Built with nh_per_tetra. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/captorhinus_aguti.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Captorhinus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_per_tetra as pt  # noqa: E402


def paint(co, n, c):
    return nh.lerp(c, (0.66, 0.60, 0.48), nh.smoothstep(0.62, 0.70, co.y))   # regrown tail tip


SPEC = pt.Spec(
    name="Captorhinus",
    torso=[
        (-0.36, 0.135, 0.078, 0.05),
        (-0.29, 0.14, 0.092, 0.068),
        (-0.12, 0.145, 0.105, 0.08),
        (0.06, 0.145, 0.10, 0.076),
        (0.18, 0.135, 0.08, 0.06),
        (0.28, 0.115, 0.055, 0.043),
        (0.55, 0.075, 0.03, 0.025),
        (0.85, 0.045, 0.013, 0.011),
        (1.00, 0.035, 0.0, 0.0),
    ],
    # broad, flat, triangular skull (width ~0.85 of its length, Wikipedia/FMNH dorsal mounts) with
    # the premaxilla hooked down at the tip
    head=[
        (-0.33, 0.148, 0.106, 0.050),
        (-0.375, 0.152, 0.110, 0.050),
        (-0.425, 0.150, 0.094, 0.047),
        (-0.475, 0.144, 0.074, 0.042),
        (-0.525, 0.134, 0.052, 0.036),
        (-0.562, 0.120, 0.032, 0.029),
        (-0.586, 0.104, 0.015, 0.020),
        (-0.596, 0.094, 0.0, 0.0),
    ],
    head_power=2.5,
    teeth=[(-0.57, -0.40, 12, 0.007, 0.0026, True)],
    fore=pt.Limb(y=-0.22, z=0.10, x=0.10, upper=0.11, lower=0.085, sprawl=1.0, r=0.025,
                 foot=(0.022, 0.026, 0.008), toe_len=0.042, toe_r=0.005),
    hind=pt.Limb(y=0.17, z=0.10, x=0.09, upper=0.12, lower=0.095, sprawl=0.95, r=0.029,
                 foot=(0.025, 0.03, 0.008), toe_len=0.052, toe_r=0.0055),
    eye=(0.072, -0.45, 0.178, 0.014), brow=0.5, nostril=(0.012, -0.585, 0.118),
    back=(0.36, 0.32, 0.26), flank=(0.50, 0.45, 0.36), belly=(0.86, 0.80, 0.66), mark=(0.16, 0.13, 0.10),
    pattern="bands", pattern_freq=30.0, pattern_amount=0.75, paint=paint,
    drop=0.02, voxel=0.0042, max_tris=8500,
)

if __name__ == "__main__":
    pt.main(SPEC)
