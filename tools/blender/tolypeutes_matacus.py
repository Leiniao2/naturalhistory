"""
Procedural Tolypeutes matacus (living, dry chaco of Bolivia, Paraguay and
Argentina) for map colonies: the southern three-banded armadillo, only about
25 cm long - small, short and strongly domed, built so that it (and its
Brazilian cousin) can roll completely into an armoured ball, head and tail
sealing the shell shut.

Nearly all the carapace's bands are deep, movable rings (unlike most other
armadillos) over a short, high, rounded dome; a short stub tail and a blunt,
plated head that tucks in to close the ball. Big dark eyes. Built with
nh_sa_armadillo.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/tolypeutes_matacus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TolypeutesMatacus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sa_armadillo as arm  # noqa: E402

SPEC = arm.ArmadilloSpec(
    name="TolypeutesMatacus",
    y0=-0.34, y1=0.30, rows=9, movable=(0, 8),
    top=((0.0, 0.46), (0.20, 0.56), (0.5, 0.585), (0.80, 0.56), (1.0, 0.44)),
    half_w=((0.0, 0.13), (0.22, 0.205), (0.5, 0.225), (0.80, 0.205), (1.0, 0.14)),
    skirt=((0.0, 0.24), (0.15, 0.18), (0.5, 0.155), (0.85, 0.18), (1.0, 0.23)),
    body_len=0.30, leg_len=0.18, foot_spread=0.125,
    tail_len=0.14, tail_r0=0.045, tail_droop=0.3,
    head_len=0.20, ear_size=0.75, ear_round=False,
    shell=(0.58, 0.46, 0.30), shell_pale=(0.74, 0.62, 0.44), seam=(0.26, 0.20, 0.14),
    skin=(0.42, 0.33, 0.25), hair=(0.40, 0.32, 0.23), foot=(0.27, 0.21, 0.16),
    band_period=(16.0, 16.0),
    voxel=0.0055, max_tris=7500,
)

if __name__ == "__main__":
    arm.main(SPEC)
