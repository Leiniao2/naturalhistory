"""
Procedural Megachirella wachtleri for map colonies: a small, strong-legged lizard-like
lepidosaur (holotype under 15 cm as preserved, tail incomplete; ~20 cm with the full tail)
from the Middle Triassic (Anisian, ~240 Ma) Dont Formation of the Dolomites, northern Italy.
Simoes et al. 2018 placed it as the oldest stem-squamate; later analyses (Ford et al. 2021,
Marke et al. 2025) recover it as a lepidosaur of uncertain position or a basal
lepidosauromorph.

Rebuilt 2026-12-13 on nh_tri_tetrapod (as clevosaurus_hudsoni.py), following the holotype,
the dorsal skull restoration (Commons "Megachirella dorsal.png": broad, short-snouted skull,
wide across the temporal region, big orbits) and the life restoration (Commons "Megachirella
Life Reconstruction.png"): head ~11% of the total length, snout-vent ~40%, tail ~60% and
curved to one side; a moderately broad, egg-sectioned trunk; sprawling, robust limbs with
large five-fingered hands (its name: "big hand") and long hind toes. No crest. Olive-yellow
with dark brown cross-bands on the back and tail and a cream belly (pattern after the
restoration; colours inferred). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/megachirella_wachtleri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Megachirella.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    """Tail curling to the right, as in the life restoration."""
    s = max(0.0, (y + 0.10) / 1.10)
    return 0.30 * s * s


AXIS = [
    # (y, z centre, half width, half height[, x])  snout (-1) -> tail tip (+1), total 2.0
    (-1.00, 0.112, 0.020, 0.016),
    (-0.975, 0.114, 0.044, 0.030),
    (-0.93, 0.120, 0.066, 0.042),
    (-0.86, 0.126, 0.086, 0.050),
    (-0.80, 0.128, 0.094, 0.052),   # broad across the temporal region
    (-0.745, 0.126, 0.072, 0.050),  # neck
    (-0.67, 0.124, 0.088, 0.058),
    (-0.52, 0.122, 0.106, 0.066),
    (-0.36, 0.118, 0.104, 0.064),
    (-0.23, 0.112, 0.084, 0.056),
    (-0.10, 0.100, 0.062, 0.048, sway(-0.10)),
    (0.15, 0.080, 0.040, 0.034, sway(0.15)),
    (0.45, 0.056, 0.024, 0.022, sway(0.45)),
    (0.75, 0.036, 0.012, 0.011, sway(0.75)),
    (1.00, 0.022, 0.002, 0.002, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.08, -0.64, 0.125), (0.23, -0.645, 0.110), (0.26, -0.68, 0.03), (0.26, -0.70, 0.009)],
               radii=[0.034, 0.026, 0.019, 0.017], toes=5, toe_len=0.095, toe_r=0.009, toe_spread=110,
               toe_yaw=25, stride=12, claw_len=0.018)    # large hands ("big hand")
HIND = tt.Limb(pts=[(0.07, -0.25, 0.12), (0.25, -0.26, 0.105), (0.28, -0.20, 0.03), (0.28, -0.22, 0.009)],
               radii=[0.042, 0.031, 0.021, 0.017], toes=5, toe_len=0.10, toe_r=0.009, toe_spread=95,
               toe_yaw=40, stride=-14, claw_len=0.018)

SPEC = tt.TetrapodSpec(
    name="Megachirella",
    axis=AXIS,
    limbs=[FORE, HIND],
    voxel=0.0065, max_tris=9000,
    scale_bump=0.0018, scale_freq=80.0,
    mouth=(-0.995, -0.80, 0.106, 0.114, 0.004),
    eyes=(-0.875, 0.145, 0.022, (0.70, 0.52, 0.20)),
    nostrils=(-0.982, 0.120),
    back=(0.46, 0.44, 0.24), flank=(0.62, 0.60, 0.38), belly=(0.86, 0.82, 0.64),
    head=((0.56, 0.54, 0.34), -0.76, 0.5),
    pattern=("bands", (0.22, 0.17, 0.10), 46.0, 0.85, -0.74, 1.0),
)

if __name__ == "__main__":
    tt.run(SPEC)
