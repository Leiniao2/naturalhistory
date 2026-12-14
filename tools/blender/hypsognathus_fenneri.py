"""
Procedural Hypsognathus fenneri (Late Triassic procolophonid, ~33 cm) for map colonies.

A squat, lizard-like parareptile from New Jersey and Connecticut: a broad, flat body on
short sprawling legs, a short tail and a wide, triangular head fringed at the back of the
cheeks with long bony spikes pointing out to the sides. Built with nh_tri_tetrapod;
painted earthy brown with pale spikes. Faces -Y, pivot on the ground.

Output: Assets/Resources/Models/Species/Hypsognathus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402


SPIKE = (0.80, 0.74, 0.58)


def sway(y):
    s = max(0.0, (y - 0.3) / 0.7)
    return 0.06 * s * s


AXIS = [
    # broad, blunt, deep "high-jawed" head: triangular from above, widest across the
    # spiked cheeks at the back (skull about as wide as long, AMNH 1676), short snout
    (-1.00, 0.170, 0.070, 0.035),
    (-0.975, 0.176, 0.100, 0.060),
    (-0.92, 0.180, 0.130, 0.082),
    (-0.84, 0.182, 0.180, 0.094),
    (-0.76, 0.184, 0.235, 0.096),
    (-0.69, 0.188, 0.262, 0.088),
    (-0.63, 0.200, 0.170, 0.072),
    (-0.55, 0.205, 0.185, 0.090),
    (-0.38, 0.210, 0.230, 0.108),
    (-0.12, 0.210, 0.235, 0.105),
    (0.10, 0.200, 0.180, 0.090),
    (0.26, 0.180, 0.090, 0.058),
    (0.44, 0.150, 0.045, 0.036, sway(0.44)),
    (0.62, 0.120, 0.020, 0.018, sway(0.62)),
    (0.76, 0.100, 0.003, 0.003, sway(0.76)),
]

FORE = tt.Limb(pts=[(0.15, -0.44, 0.18), (0.27, -0.44, 0.15), (0.29, -0.47, 0.04), (0.29, -0.49, 0.012)],
               radii=[0.045, 0.036, 0.028, 0.024], toes=5, toe_len=0.045, toe_r=0.011, toe_spread=70,
               toe_yaw=20, stride=10, claw_len=0.02)
HIND = tt.Limb(pts=[(0.14, 0.08, 0.18), (0.27, 0.06, 0.15), (0.29, 0.11, 0.04), (0.29, 0.09, 0.012)],
               radii=[0.050, 0.040, 0.030, 0.025], toes=5, toe_len=0.05, toe_r=0.012, toe_spread=70,
               toe_yaw=25, stride=-10, claw_len=0.022)


def spikes(mb, surf, spec):
    # 3 bony spikes per side off the rear cheek (quadratojugal), pointing out, back and a
    # little down; the middle one longest
    for sx in (1, -1):
        for k, (y, z, ln, d) in enumerate(((-0.75, 0.200, 0.12, (1.0, -0.10, -0.12)),
                                            (-0.70, 0.195, 0.18, (1.0, 0.25, -0.15)),
                                            (-0.655, 0.195, 0.13, (0.8, 0.60, -0.12)))):
            base = tt.Vector((sx * (0.215 + 0.02 * (k == 1)), y, z))
            mb.add(tt.curved_spike(base, (sx * d[0], d[1], d[2]), ln, 0.026, bend=(0, 0.3, 0)), SPIKE)


SPEC = tt.TetrapodSpec(
    name="Hypsognathus",
    axis=AXIS,
    limbs=[FORE, HIND],
    voxel=0.010, max_tris=9000,
    mouth=(-0.995, -0.72, 0.160, 0.150, 0.005),
    eyes=(-0.83, 0.262, 0.024, (0.80, 0.55, 0.15), 0.135),
    nostrils=(-0.97, 0.20),
    back=(0.34, 0.25, 0.17), flank=(0.56, 0.44, 0.30), belly=(0.84, 0.76, 0.60),
    pattern=("spots", (0.20, 0.14, 0.09), 14.0, 0.5),
    post=spikes,
)

if __name__ == "__main__":
    tt.run(SPEC)
