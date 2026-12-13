"""
Procedural Riojasaurus incertus (Late Triassic sauropodomorph dinosaur, ~6.5 m).

A heavy, early long-necked dinosaur from La Rioja, Argentina: a small head with leaf-shaped
teeth on a long neck, a bulky, deep body, a long tail and four stout, pillar-like legs (it
walked on all fours, unlike its two-legged relative Plateosaurus), with a big thumb claw.
Built with nh_tri_tetrapod; painted grey-brown with pale flanks and dark bands.
Faces -Y, pivot on the ground.

Output: Assets/Resources/Models/Species/Riojasaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.1) / 0.9)
    return 0.07 * s * s


# Proportions from the Commons size chart (Riojasaurus_Scale) and Tamura's restoration:
# head + neck ~0.22 of the length, trunk 0.21, tail 0.56; back top over the hips ~0.27 of
# the length, hip joint ~0.18, trunk depth ~0.125; small head on a long neck. Fore and hind
# limbs nearly equal (Wikipedia), so it stands on all fours with a level back.
AXIS = [
    (-1.00, 0.655, 0.007, 0.009),
    (-0.975, 0.660, 0.016, 0.019),
    (-0.945, 0.668, 0.022, 0.026),
    (-0.915, 0.672, 0.025, 0.029),
    (-0.89, 0.664, 0.022, 0.026),
    (-0.84, 0.640, 0.025, 0.031),
    (-0.77, 0.600, 0.032, 0.039),
    (-0.70, 0.555, 0.041, 0.050),
    (-0.63, 0.505, 0.058, 0.070),
    (-0.56, 0.455, 0.088, 0.105),
    (-0.46, 0.420, 0.118, 0.128),
    (-0.34, 0.405, 0.132, 0.136),
    (-0.22, 0.410, 0.128, 0.128),
    (-0.12, 0.425, 0.105, 0.110),
    (0.02, 0.420, 0.080, 0.088),
    (0.20, 0.385, 0.056, 0.064, sway(0.20)),
    (0.40, 0.335, 0.038, 0.044, sway(0.40)),
    (0.60, 0.285, 0.024, 0.028, sway(0.60)),
    (0.80, 0.240, 0.012, 0.014, sway(0.80)),
    (1.00, 0.205, 0.003, 0.003, sway(1.00)),
]

LEGS = tt.Limb(pts=[(0.10, -0.12, 0.37), (0.12, -0.21, 0.22), (0.118, -0.13, 0.09), (0.118, -0.16, 0.022)],
               radii=[0.085, 0.058, 0.040, 0.033], toes=4, toe_len=0.055, toe_r=0.019, toe_spread=50,
               stride=8, claw_len=0.020, sole=(0.045, 0.055, 0.022))
ARMS = tt.Limb(pts=[(0.10, -0.47, 0.36), (0.12, -0.43, 0.22), (0.118, -0.48, 0.08), (0.118, -0.50, 0.022)],
               radii=[0.060, 0.045, 0.034, 0.030], toes=5, toe_len=0.04, toe_r=0.015, toe_spread=60,
               claw_len=0.016, stride=-8, sole=(0.035, 0.045, 0.02))


def thumb_claws(mb, surf, spec):
    for sx in (1, -1):
        hand = tt.limb_chain(ARMS, sx)[-1]
        base = hand + tt.Vector((sx * -0.03, -0.03, 0.03))
        mb.add(tt.curved_spike(base, (sx * -0.5, -1.0, 0.3), 0.05, 0.011, bend=(0, 0, -0.6)), tt.CLAW)


SPEC = tt.TetrapodSpec(
    name="Riojasaurus",
    axis=AXIS,
    blobs=[((0.095, -0.11, 0.35), (0.08, 0.14, 0.13), 25)],
    limbs=[LEGS, ARMS],
    voxel=0.0095, max_tris=12000,
    mouth=(-1.0, -0.93, 0.651, 0.657, 0.004),
    teeth=(6, 0.007, 0.003, -0.99, -0.94),
    eyes=(-0.915, 0.680, 0.010, (0.70, 0.50, 0.20)),
    nostrils=(-0.978, 0.668),
    back=(0.34, 0.28, 0.20), flank=(0.62, 0.52, 0.38), belly=(0.88, 0.82, 0.68),
    pattern=("bands", (0.20, 0.16, 0.12), 14.0, 0.8, -0.56, 1.0),
    post=thumb_claws,
)

if __name__ == "__main__":
    tt.run(SPEC)
