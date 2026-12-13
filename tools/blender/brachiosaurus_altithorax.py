"""
Procedural Brachiosaurus altithorax (Late Jurassic, Kimmeridgian-Tithonian, Morrison
Formation) for map colonies.

The giraffe-like sauropod, 18-22 m long and ~28-47 t (up to 56-58 t, Benson et al.). The
forelimb is longer than the hind limb (humerus ~2.16 m, femur 2.03 m), so the back slopes
down from the high withers (~6 m) to the hips; a ~9.5 m neck rises steeply (about 65 degrees
here, an S-curve flattening toward the head) and carries a ~0.7-0.8 m head with a broad
snout and the arched nasal crest in front of the eyes, the nostrils at its top. The tail is
relatively long for a brachiosaurid (20-25 % longer than in Giraffatitan) and held clear of
the ground. Pillar legs: a thumb claw on the hands, three outward claws on the feet.
Grey-green with a darker mottled back, faint bands, a pale belly and throat and a warm flush
on the crest (colour unknown).
Built with nh_sauropod (dossier: tools/dossiers/animals/brachiosaurus.md).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/brachiosaurus_altithorax.py -- [--render out.png]
  (also renders out_head.png, a close-up of the head)

Output: Assets/Resources/Models/Species/Brachiosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sauropod as sp  # noqa: E402

CREST = (0.55, 0.38, 0.26)      # warm flush on the nasal crest

# (y, z, half width, half height above, half height below), metres / 10, tail tip -> skull
SPINE = [
    (1.23, 0.17, 0.0, 0.0, 0.0),
    (1.14, 0.21, 0.010, 0.010, 0.010),
    (1.00, 0.28, 0.022, 0.024, 0.024),
    (0.86, 0.34, 0.036, 0.040, 0.040),
    (0.72, 0.39, 0.052, 0.058, 0.060),
    (0.58, 0.42, 0.072, 0.076, 0.082),
    (0.46, 0.425, 0.105, 0.090, 0.100),  # tail base
    (0.33, 0.415, 0.170, 0.088, 0.120),   # hips
    (0.24, 0.45, 0.175, 0.100, 0.165),
    (0.14, 0.49, 0.185, 0.110, 0.185),   # the back rising to the withers
    (0.04, 0.53, 0.180, 0.115, 0.190),   # shoulders, deep chest
    (-0.08, 0.555, 0.155, 0.110, 0.170),
    (-0.18, 0.60, 0.130, 0.100, 0.150),  # neck base
    (-0.26, 0.66, 0.105, 0.088, 0.120),
    (-0.33, 0.78, 0.088, 0.076, 0.100),
    (-0.39, 0.91, 0.075, 0.066, 0.085),
    (-0.44, 1.04, 0.065, 0.058, 0.072),
    (-0.49, 1.16, 0.057, 0.051, 0.062),
    (-0.54, 1.27, 0.050, 0.045, 0.054),
    (-0.59, 1.35, 0.044, 0.040, 0.047),
    (-0.64, 1.40, 0.036, 0.035, 0.040),
    (-0.68, 1.42, 0.030, 0.032, 0.034),  # back of the skull
]

# brachiosaur skull: deep at the orbits, a long broad snout lower than the crest
HEAD = [
    (0.0, 0.0, 0.027, 0.030, 0.030),
    (-0.015, 0.004, 0.030, 0.034, 0.030),
    (-0.032, 0.004, 0.026, 0.026, 0.028),
    (-0.050, -0.006, 0.024, 0.016, 0.022),
    (-0.066, -0.010, 0.023, 0.012, 0.017),
    (-0.074, -0.011, 0.017, 0.008, 0.012),
    (-0.077, -0.011, 0.0, 0.0, 0.0),
]


def make():
    s = sp.Spec(
        name="Brachiosaurus", spine=SPINE, head=HEAD, head_pitch=25,
        head_extras=[(-0.028, 0.030, 0.016, 0.015, 0.024, -25)],   # the arched nasal crest
        hind=sp.Leg(0.12, 0.33, [(0.0, 0.46, 0.092), (-0.02, 0.36, 0.078), (-0.035, 0.25, 0.062), (-0.02, 0.15, 0.050),
                                 (0.0, 0.07, 0.047), (-0.02, 0.022, 0.054)],
                    muscle=(-0.02, 0.0, 0.40, 0.055, 0.11, 0.11)),
        fore=sp.Leg(0.12, 0.02, [(0.0, 0.56, 0.085), (0.01, 0.44, 0.070), (0.02, 0.33, 0.057), (0.01, 0.20, 0.048),
                                 (0.0, 0.09, 0.044), (-0.005, 0.022, 0.049)],
                    front=True, muscle=(-0.02, 0.0, 0.50, 0.05, 0.10, 0.12)),
        stride=0.045, thumb_claw=True, claw_len=0.05,
        eye=(0.27, 0.86, 0.25, 0.0058), nostril=(0.33, 0.35, 1.55, 0.006),
        neck_base_y=-0.18, tubercle=0.0015,
        back=(0.30, 0.34, 0.26), flank=(0.45, 0.47, 0.36), belly=(0.78, 0.74, 0.60), band=(0.21, 0.24, 0.18),
        band_freq=16.0, band_amt=0.4, mottle=0.35,
        voxel=0.0045, max_tris=20000,
    )
    crest = sp.Ctx(s).head_pt(0, -0.03, 0.05)

    def paint(co, n, c):
        r = (co - crest).length
        return nh.lerp(c, CREST, 0.7 * nh.smoothstep(0.03, 0.008, r)) if r < 0.03 else c
    s.paint = paint
    return s


if __name__ == "__main__":
    sp.run(make, "Brachiosaurus")
