"""
Procedural Desmatodon hesperis (Late Carboniferous, Kasimovian ~307-304 Ma, Sangre de Cristo
Formation of Colorado; the oldest known diadectid, among the first plant-eating land vertebrates)
for map colonies (Ground style).

Known mostly from skulls, jaws and teeth; the body follows its later relative Diadectes
(tools/dossiers/animals/desmatodon_hesperis.md, diadectes_sideropelicus.py): a short, broad,
deep skull with a blunt, near-vertical snout, small eyes set high on the sides under a bony rim,
a deep lower jaw and small peg-like front teeth (the broad cheek teeth sit out of sight); a neck
as thick as the skull; a low, wide barrel of a trunk, fullest at mid-length and highest over the
hips; short, stout, sprawling legs on broad feet with short blunt-clawed toes; and a thick tail
~0.38 of the length, tapering to a point. Tough, pebbly skin in muted olive-brown with darker
mottling and a dull buff belly (colour inferred).
Built with nh_per_tetra, like Diadectes. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/desmatodon_hesperis.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/Desmatodon.fbx (--quality: also _LOD1, _LOD2 and _N.png)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_per_tetra as pt  # noqa: E402


def mouth_line(co, n, c):
    """A dark lip line along the side of the skull, so the blunt head reads as a skull with a jaw."""
    if co.y > -0.40:
        return c
    z, hw, hh, _x = pt.rows_at(SPEC.head, co.y)
    zm = z - hh * 0.62
    k = (1.0 - nh.smoothstep(0.003, 0.008, abs(co.z - zm))) * nh.smoothstep(0.35, 0.6, abs(co.x) / max(hw, 1e-3))
    k *= nh.smoothstep(-0.40, -0.43, co.y)
    return nh.lerp(c, (0.12, 0.10, 0.07), 0.8 * k)

SPEC = pt.Spec(
    name="Desmatodon",
    # (y, z, half width, half height), neck to tail tip. ~1.5 units long; the trunk wider than
    # deep (ribs spread sideways), back ~0.21 of the length off the ground, tail ~0.38.
    torso=[
        (-0.40, 0.222, 0.108, 0.092),
        (-0.32, 0.218, 0.145, 0.106),
        (-0.20, 0.210, 0.188, 0.118),
        (-0.02, 0.210, 0.208, 0.124),
        (0.15, 0.216, 0.192, 0.122),
        (0.29, 0.205, 0.135, 0.100),
        (0.42, 0.172, 0.090, 0.074),
        (0.60, 0.125, 0.054, 0.046),
        (0.78, 0.080, 0.028, 0.025),
        (0.92, 0.052, 0.0, 0.0),
    ],
    # short (~0.15 of the length), broad and deep skull; the front nearly vertical, not a bill
    head=[
        (-0.37, 0.236, 0.110, 0.090),
        (-0.44, 0.238, 0.106, 0.088),
        (-0.51, 0.230, 0.094, 0.080),
        (-0.56, 0.216, 0.076, 0.066),
        (-0.585, 0.206, 0.052, 0.046),
        (-0.597, 0.200, 0.0, 0.0),
    ],
    # deep lower jaw, its ridge filling the cheek below the skull
    jaw=[
        (-0.39, 0.178, 0.092, 0.042),
        (-0.52, 0.168, 0.070, 0.032),
        (-0.578, 0.172, 0.0, 0.0),
    ],
    teeth=[(-0.594, -0.574, 2, 0.0055, 0.0045, True)],  # small, blunt peg-like front teeth only
    fore=pt.Limb(y=-0.25, z=0.175, x=0.150, upper=0.135, lower=0.125, sprawl=0.86, swing=-0.01,
                 r=0.058, foot=(0.050, 0.044, 0.017), toe_len=0.040, toe_r=0.0115, toe_fan=105.0,
                 toe_yaw=14.0, muscle=1.1, claw=0.45),
    hind=pt.Limb(y=0.19, z=0.180, x=0.150, upper=0.145, lower=0.130, sprawl=0.84, swing=0.015,
                 r=0.064, foot=(0.054, 0.050, 0.017), toe_len=0.044, toe_r=0.0125, toe_fan=105.0,
                 toe_yaw=20.0, muscle=1.2, claw=0.45),
    # small eye high on the side of the skull, half hidden under a bony rim
    eye=(0.086, -0.475, 0.284, 0.0155), eye_col=(0.48, 0.38, 0.20), brow=0.55, eye_sink=0.55,
    nostril=(0.034, -0.592, 0.236),
    back=(0.30, 0.26, 0.16), flank=(0.45, 0.39, 0.25), belly=(0.66, 0.59, 0.42),
    leg=(0.37, 0.32, 0.21), mark=(0.18, 0.15, 0.10), tooth_col=(0.80, 0.74, 0.58),
    pattern="mottle", pattern_freq=9.0, pattern_amount=0.6,
    paint=mouth_line, scale_bumps=1.4, roughness=0.75,
    voxel=0.008, max_tris=10000, drop=0.03,
)

if __name__ == "__main__":
    pt.main(SPEC)
