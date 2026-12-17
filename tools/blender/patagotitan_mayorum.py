"""
Procedural Patagotitan mayorum (late Albian titanosaur, Cerro Barcino Formation, Patagonia).

One of the largest land animals: 31 m (Paul 2019) to 37 m (Carballido et al. 2017) long,
50-69 t. A deep, broad barrel trunk on a wide-gauge stance of massive pillar legs, the
forelimbs about as long as the hind (humerus 70 % of the femur, long metacarpals), a long
thick neck raised at about 40 degrees, a small titanosaur head with a broad rounded snout,
and a moderately long tail that tapers to the ground. The manus is a hoof-like column with no
claws (titanosaurs lost the finger bones); the hind foot has three big outward claws.
Skin colour is inferred: slate grey with a warm brown back, faint darker bands and a paler
belly and throat. Built with nh_sauropod (dossier: tools/dossiers/animals/patagotitan_mayorum.md).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/patagotitan_mayorum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Patagotitan.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sauropod as sp  # noqa: E402

# (y, z, half width, half height above, half height below), metres / 10, tail tip -> skull
SPINE = [
    (1.61, 0.200, 0.0, 0.0, 0.0),
    (1.53, 0.245, 0.012, 0.012, 0.012),
    (1.36, 0.330, 0.026, 0.028, 0.028),
    (1.16, 0.410, 0.042, 0.046, 0.046),
    (0.96, 0.470, 0.062, 0.066, 0.068),
    (0.79, 0.505, 0.086, 0.086, 0.092),
    (0.63, 0.510, 0.112, 0.104, 0.112),   # tail base
    (0.49, 0.520, 0.150, 0.110, 0.135),
    (0.37, 0.515, 0.235, 0.110, 0.165),  # hips, the ilia flaring wide
    (0.23, 0.500, 0.245, 0.120, 0.215),   # deep, broad barrel
    (0.10, 0.495, 0.240, 0.140, 0.240),
    (0.00, 0.510, 0.230, 0.150, 0.225),   # shoulders, deep chest
    (-0.14, 0.550, 0.170, 0.130, 0.170),
    (-0.25, 0.630, 0.135, 0.115, 0.150),  # neck base
    (-0.38, 0.750, 0.102, 0.094, 0.115),
    (-0.52, 0.870, 0.084, 0.078, 0.092),
    (-0.66, 0.980, 0.070, 0.065, 0.076),
    (-0.80, 1.090, 0.058, 0.054, 0.062),
    (-0.93, 1.190, 0.050, 0.047, 0.054),
    (-1.04, 1.260, 0.040, 0.040, 0.046),
    (-1.12, 1.310, 0.030, 0.032, 0.036),  # back of the skull
]

# titanosaur skull: deep at the back, the nasal region raised, a short broad rounded snout
HEAD = [
    (0.000, 0.000, 0.039, 0.041, 0.041),
    (-0.023, 0.003, 0.041, 0.046, 0.039),
    (-0.052, 0.005, 0.037, 0.041, 0.034),
    (-0.081, -0.005, 0.033, 0.028, 0.030),
    (-0.103, -0.009, 0.032, 0.021, 0.025),
    (-0.117, -0.011, 0.025, 0.014, 0.018),
    (-0.124, -0.011, 0.000, 0.000, 0.000),
]


# wide-gauge stance (Wilson & Carrano 1999: titanosaur femora angled outward with bevelled knee
# condyles, the humeri flared; trackways put the feet well out from the midline): outward offset
# of each leg joint, top -> sole, scaled from saltasaurus_loricatus.py segment by segment to this
# leg's joint heights. Femur/humerus ~12 deg out, shin/forearm ~5 deg.
HIND_SPLAY = [0.0, 0.024, 0.052, 0.063, 0.069, 0.072]
FORE_SPLAY = [0.0, 0.022, 0.042, 0.058, 0.066, 0.07]


def make():
    return sp.Spec(
        name="Patagotitan", spine=SPINE, head=HEAD, head_pitch=22,
        hind=sp.Leg(0.16, 0.38, [(0.0, 0.54, 0.13), (-0.02, 0.42, 0.112), (-0.04, 0.29, 0.088), (-0.02, 0.18, 0.072),
                                (0.0, 0.085, 0.064), (-0.02, 0.025, 0.07)],
                    muscle=(-0.03, 0.0, 0.44, 0.085, 0.16, 0.17),
                    splay=HIND_SPLAY),
        fore=sp.Leg(0.155, 0.0, [(0.0, 0.47, 0.11), (0.02, 0.37, 0.094), (0.03, 0.28, 0.077), (0.01, 0.17, 0.062),
                                (0.0, 0.085, 0.056), (-0.005, 0.02, 0.06)],
                    front=True, muscle=(-0.02, 0.0, 0.45, 0.075, 0.15, 0.16),
                    splay=FORE_SPLAY),
        head_extras=[(-0.032, 0.026, 0.026, 0.018, 0.010, 0), (-0.06, 0.03, 0.020, 0.024, 0.012, -10),
                     (-0.015, -0.03, 0.03, 0.03, 0.018, 0)],   # brow over the orbit, raised nasal arch, jaw angle
        stride=0.05, thumb_claw=False, claw_len=0.06,
        eye=(0.30, 0.86, 0.30, 0.0095), nostril=(0.6, 0.38, 0.75, 0.009),
        osteoderms=0, neck_base_y=-0.25, tubercle=0.0018,
        back=(0.36, 0.30, 0.26), flank=(0.46, 0.45, 0.44), belly=(0.72, 0.70, 0.66), band=(0.26, 0.24, 0.22),
        band_freq=10.0, band_amt=0.35, mottle=0.25,
        voxel=0.0055, max_tris=20000,
    )


if __name__ == "__main__":
    sp.run(make, "Patagotitan")
