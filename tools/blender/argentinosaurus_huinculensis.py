"""
Procedural Argentinosaurus huinculensis (mid-Cretaceous titanosaur, Huincul Formation,
Neuquen, Argentina).

One of the heaviest land animals known: 30 m (Bonaparte & Coria 1994, Carpenter 2006) to
35 m or more (Paul 2019), 65-80 t (Paul 2019; Paul & Larramendi 2023). Known from a few
enormous dorsal and sacral vertebrae (a dorsal 1.59 m tall), ribs, a fibula (1.55 m) and a
femur shaft; the rest is restored after other lognkosaurian titanosaurs (Patagotitan,
Futalognkosaurus). A short, very deep and broad trunk, the shoulders a little higher than
the hips, a long neck raised at about 45 degrees, a small broad-snouted head, wide-gauge
pillar legs with a clawless column manus and three outward hind claws, and a long tail
tapering to a thin end. Grey with darker spots and a paler belly (colour unknown).
Built with nh_sauropod (dossier: tools/dossiers/animals/argentinosaurus_huinculensis.md).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/argentinosaurus_huinculensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Argentinosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sauropod as sp  # noqa: E402

# (y, z, half width, half height above, half height below), metres / 10, tail tip -> skull
SPINE = [
    (1.72, 0.17, 0.0, 0.0, 0.0),
    (1.64, 0.21, 0.008, 0.008, 0.008),
    (1.46, 0.31, 0.022, 0.024, 0.024),
    (1.24, 0.40, 0.040, 0.044, 0.044),
    (1.02, 0.465, 0.062, 0.066, 0.068),
    (0.83, 0.50, 0.088, 0.088, 0.094),
    (0.66, 0.515, 0.118, 0.108, 0.118),  # tail base
    (0.51, 0.525, 0.160, 0.115, 0.145),
    (0.38, 0.52, 0.250, 0.115, 0.180),   # hips, very wide
    (0.24, 0.51, 0.265, 0.130, 0.235),   # immensely deep, broad barrel
    (0.10, 0.515, 0.260, 0.150, 0.255),
    (0.00, 0.535, 0.245, 0.160, 0.240),  # shoulders, a little higher than the hips
    (-0.13, 0.58, 0.180, 0.140, 0.180),
    (-0.24, 0.66, 0.140, 0.120, 0.155),  # neck base
    (-0.35, 0.78, 0.106, 0.098, 0.118),
    (-0.47, 0.91, 0.088, 0.081, 0.096),
    (-0.59, 1.03, 0.073, 0.068, 0.079),
    (-0.71, 1.15, 0.061, 0.057, 0.065),
    (-0.82, 1.26, 0.052, 0.049, 0.056),
    (-0.92, 1.35, 0.042, 0.042, 0.048),
    (-0.99, 1.40, 0.032, 0.034, 0.038),  # back of the skull
]

HEAD = [
    (0.000, 0.000, 0.040, 0.042, 0.042),
    (-0.023, 0.003, 0.042, 0.047, 0.040),
    (-0.052, 0.005, 0.038, 0.042, 0.035),
    (-0.081, -0.005, 0.034, 0.029, 0.031),
    (-0.103, -0.009, 0.033, 0.022, 0.026),
    (-0.117, -0.011, 0.026, 0.015, 0.019),
    (-0.124, -0.011, 0.000, 0.000, 0.000),
]


# wide-gauge stance (Wilson & Carrano 1999: titanosaur femora angled outward with bevelled knee
# condyles, the humeri flared; trackways put the feet well out from the midline): outward offset
# of each leg joint, top -> sole, scaled from saltasaurus_loricatus.py segment by segment to this
# leg's joint heights. Femur/humerus ~12 deg out, shin/forearm ~5 deg.
HIND_SPLAY = [0.0, 0.024, 0.052, 0.064, 0.07, 0.073]
FORE_SPLAY = [0.0, 0.025, 0.047, 0.063, 0.072, 0.075]


def make():
    return sp.Spec(
        name="Argentinosaurus", spine=SPINE, head=HEAD, head_pitch=40,
        hind=sp.Leg(0.17, 0.39, [(0.0, 0.55, 0.14), (-0.02, 0.43, 0.118), (-0.04, 0.30, 0.092), (-0.02, 0.185, 0.075),
                                (0.0, 0.088, 0.067), (-0.02, 0.026, 0.073)],
                    muscle=(-0.03, 0.0, 0.45, 0.09, 0.17, 0.18),
                    splay=HIND_SPLAY),
        fore=sp.Leg(0.165, 0.0, [(0.0, 0.50, 0.12), (0.02, 0.39, 0.10), (0.03, 0.29, 0.081), (0.01, 0.175, 0.065),
                                (0.0, 0.088, 0.059), (-0.005, 0.021, 0.063)],
                    front=True, muscle=(-0.02, 0.0, 0.47, 0.08, 0.16, 0.17),
                    splay=FORE_SPLAY),
        head_extras=[(-0.032, 0.027, 0.027, 0.019, 0.010, 0), (-0.06, 0.031, 0.021, 0.025, 0.012, -10),
                     (-0.015, -0.031, 0.031, 0.031, 0.019, 0)],   # brow, raised nasal arch, jaw angle
        stride=0.05, thumb_claw=False, claw_len=0.062,
        eye=(0.30, 0.86, 0.30, 0.0092), nostril=(0.6, 0.38, 0.75, 0.009),
        neck_base_y=-0.24, tubercle=0.0018,
        back=(0.38, 0.35, 0.32), flank=(0.52, 0.48, 0.42), belly=(0.74, 0.70, 0.62), band=(0.28, 0.25, 0.22),
        spot_scale=6.0, mottle=0.25,
        voxel=0.0055, max_tris=20000,
    )


if __name__ == "__main__":
    sp.run(make, "Argentinosaurus")
