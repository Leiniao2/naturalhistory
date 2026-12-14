"""
Procedural Cistecephalus microrhinus (Late Permian burrowing dicynodont, ~30 cm) for map
colonies.

A small, mole-like dicynodont of the Karoo: a flat, broad, wedge-shaped head (wider than long
at the back) with a short horny beak and tiny eyes, a compact, sausage-shaped body with no
neck to speak of, very short, massively built forelimbs with broad, clawed hands for
digging, smaller hind limbs and a stubby tail. Earthy grey-brown with a dark beak.
Built with nh_per_tetra. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/cistecephalus_microrhinus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Cistecephalus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_per_tetra as pt  # noqa: E402

BEAK = (0.12, 0.10, 0.08)


def paint(co, n, c):
    return nh.lerp(c, BEAK, nh.smoothstep(-0.525, -0.545, co.y) * nh.smoothstep(0.17, 0.15, co.z))


# Skull (Cistecephalus1DB; Broom/Williston osteology fig. D; Iziko skulls): short and flat,
# about as wide across the squamosals as it is long, so from above a broad triangle/shield
# narrowing fast to a small beak; orbits far forward, facing up and forward. Head ~1/5 of the
# total length, carried low, its flat top below the shoulders (mole-like).
def squamosals(b, spec):
    """Flaring squamosal corners at the back of the skull: the broad end of the head 'shield'."""
    for sx in (-1, 1):
        b.add(pt.oriented((sx * 0.165, -0.345, 0.135), (0.042, 0.050, 0.045), yaw=sx * 20), spec.flank)


SPEC = pt.Spec(
    name="Cistecephalus",
    torso=[
        (-0.36, 0.17, 0.140, 0.10),
        (-0.31, 0.17, 0.150, 0.12),
        (-0.26, 0.17, 0.175, 0.14),
        (-0.08, 0.17, 0.175, 0.15),
        (0.10, 0.165, 0.165, 0.14),
        (0.24, 0.16, 0.12, 0.10),
        (0.32, 0.15, 0.06, 0.055),
        (0.40, 0.13, 0.024, 0.022),
        (0.44, 0.12, 0.0, 0.0),
    ],
    head=[
        (-0.33, 0.165, 0.175, 0.085),
        (-0.37, 0.162, 0.190, 0.080),
        (-0.43, 0.155, 0.160, 0.068),
        (-0.47, 0.150, 0.130, 0.060),
        (-0.50, 0.142, 0.105, 0.052),
        (-0.535, 0.130, 0.062, 0.038),
        (-0.555, 0.124, 0.032, 0.022),
        (-0.562, 0.122, 0.0, 0.0),
    ],
    head_power=2.6,
    fore=pt.Limb(y=-0.24, z=0.13, x=0.14, upper=0.08, lower=0.065, sprawl=1.0, r=0.056, muscle=1.7,
                 foot=(0.062, 0.05, 0.014), toe_len=0.042, toe_r=0.012, toe_fan=85, claw=2.0),
    hind=pt.Limb(y=0.22, z=0.12, x=0.11, upper=0.07, lower=0.07, sprawl=0.7, r=0.038,
                 foot=(0.035, 0.04, 0.012), toe_len=0.025, toe_r=0.008, claw=1.0),
    eye=(0.085, -0.465, 0.205, 0.015), brow=0.5, eye_sink=0.5, nostril=(0.022, -0.548, 0.140),
    back=(0.40, 0.34, 0.27), flank=(0.52, 0.45, 0.36), belly=(0.74, 0.66, 0.54), mark=(0.26, 0.21, 0.16),
    claw_col=(0.36, 0.31, 0.25), fused=squamosals,
    pattern="mottle", pattern_freq=10.0, pattern_amount=0.3, paint=paint,
    voxel=0.006, max_tris=8000,
)

if __name__ == "__main__":
    pt.main(SPEC)
