"""
Procedural Dasypus novemcinctus (living, the Americas) for map colonies: the
nine-banded armadillo, about 75 cm long including its tail - the most
widespread armadillo, an insect-eating digger.

A low, long, lightly domed carapace of nine flexible middle bands over a
longer body than most small armadillos, a long tapering ringed tail, short
digging legs, and unusually large, rabbit-like upright ears (a real field
mark that sets Dasypus apart from other armadillos). Built with
nh_sa_armadillo.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dasypus_novemcinctus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DasypusNovemcinctus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sa_armadillo as arm  # noqa: E402

SPEC = arm.ArmadilloSpec(
    name="DasypusNovemcinctus",
    y0=-0.52, y1=0.48, rows=15, movable=(3, 11),
    top=((0.0, 0.34), (0.18, 0.40), (0.55, 0.42), (0.85, 0.40), (1.0, 0.33)),
    half_w=((0.0, 0.135), (0.22, 0.185), (0.55, 0.20), (0.85, 0.185), (1.0, 0.145)),
    skirt=((0.0, 0.19), (0.12, 0.155), (0.5, 0.135), (0.85, 0.15), (1.0, 0.185)),
    body_len=0.48, leg_len=0.22, foot_spread=0.135,
    tail_len=0.62, tail_r0=0.055, tail_droop=0.55,
    head_len=0.28, ear_size=1.65, ear_round=True,
    shell=(0.48, 0.42, 0.33), shell_pale=(0.63, 0.56, 0.44), seam=(0.22, 0.18, 0.14),
    skin=(0.52, 0.42, 0.33), hair=(0.38, 0.31, 0.24), foot=(0.26, 0.21, 0.17),
    band_period=(20.0, 15.0),
    voxel=0.0075, max_tris=8500,
)

if __name__ == "__main__":
    arm.main(SPEC)
