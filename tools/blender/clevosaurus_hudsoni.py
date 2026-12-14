"""
Procedural Clevosaurus hudsoni (Late Triassic rhynchocephalian, ~30 cm).

A tuatara relative from the limestone fissure fills of south-west England: a lizard-like
body, a deep, short-snouted head whose teeth are fused to the jaw bones and worn into
cutting blades, a low crest of soft spines down the neck and back, and sprawling legs.
Built with nh_tri_tetrapod; painted olive-green with pale speckles. Faces -Y, pivot on the
ground.

Output: Assets/Resources/Models/Species/Clevosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.0) / 1.0)
    return 0.12 * s * s


AXIS = [
    # broad, short-snouted triangular skull (~16% of total length, ~0.7 as wide as long),
    # stout tuatara-like trunk, tail about half the length
    (-1.00, 0.150, 0.020, 0.022),
    (-0.97, 0.155, 0.045, 0.040),
    (-0.90, 0.165, 0.075, 0.056),
    (-0.80, 0.174, 0.098, 0.064),
    (-0.71, 0.177, 0.110, 0.063),
    (-0.64, 0.176, 0.086, 0.064),
    (-0.54, 0.180, 0.104, 0.082),
    (-0.36, 0.184, 0.128, 0.094),
    (-0.14, 0.180, 0.124, 0.090),
    (0.02, 0.166, 0.086, 0.068),
    (0.20, 0.140, 0.056, 0.050, sway(0.20)),
    (0.46, 0.105, 0.032, 0.032, sway(0.46)),
    (0.74, 0.070, 0.015, 0.015, sway(0.74)),
    (1.00, 0.045, 0.002, 0.002, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.09, -0.50, 0.16), (0.20, -0.50, 0.13), (0.22, -0.53, 0.03), (0.22, -0.55, 0.009)],
               radii=[0.034, 0.026, 0.019, 0.015], toes=5, toe_len=0.05, toe_r=0.008, toe_spread=75,
               toe_yaw=20, stride=14, claw_len=0.014)
HIND = tt.Limb(pts=[(0.08, -0.02, 0.15), (0.21, -0.03, 0.12), (0.23, 0.02, 0.03), (0.23, 0.00, 0.009)],
               radii=[0.042, 0.031, 0.021, 0.016], toes=5, toe_len=0.06, toe_r=0.009, toe_spread=70,
               toe_yaw=25, stride=-14, claw_len=0.015)

SPEC = tt.TetrapodSpec(
    name="Clevosaurus",
    axis=AXIS,
    blobs=[((0.06, -0.74, 0.150), (0.05, 0.05, 0.035))],
    limbs=[FORE, HIND],
    voxel=0.0065, max_tris=9000,
    scale_bump=0.0022, scale_freq=70.0,
    mouth=(-0.995, -0.72, 0.142, 0.158, 0.004),
    eyes=(-0.83, 0.200, 0.021, (0.20, 0.18, 0.10)),
    nostrils=(-0.98, 0.16),
    plates=[dict(xs=(0.0,), y0=-0.66, y1=0.70, step=0.024, size=0.012, kind="spike", height=2.0, taper=0.7,
                 follow=sway, col=(0.30, 0.34, 0.20), keel_col=(0.70, 0.66, 0.44))],
    back=(0.22, 0.25, 0.17), flank=(0.36, 0.39, 0.27), belly=(0.80, 0.80, 0.60),
    pattern=("spots", (0.62, 0.62, 0.44), 40.0, 0.35),
)

if __name__ == "__main__":
    tt.run(SPEC)
