"""
Procedural Daubentonia madagascariensis (aye-aye) (eastern Madagascar, living) for map colonies. Built with nh_primate.py (nh_pal_quad).

The aye-aye: ~2.5 kg, dark shaggy fur, huge bat-like ears, a bushy tail longer than its body,
continuously growing rodent-like incisors and a hugely elongated thin middle finger for
tapping wood and hooking grubs out of it.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/daubentonia_madagascariensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DaubentoniaMadagascariensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402
import nh_model as nh  # noqa: E402

SPEC = P.make(
    "Strep", "DaubentoniaMadagascariensis", 0.85,
    eye=0.15,
    iris=(0.75, 0.6, 0.1),
    ear=0.75,
    ear_angle=28,
    snout=0.28,
    snout_r=(0.26, 0.16),
    tail_len=0.9,
    tail_r=0.055,
    tail_bush=0.9,
    coat=(0.22, 0.18, 0.15),
    back=(0.15, 0.12, 0.1),
    pale=(0.5, 0.45, 0.4),
    pale_amt=0.3,
    muzzle_col=(0.45, 0.3, 0.28),
    nose_col=(0.4, 0.25, 0.25),
)


def finger(b, L):
    """The hugely elongated thin middle finger, held out ahead of each forepaw."""
    s = L.s
    for sign in (-1, 1):
        x = sign * s.width * 0.78
        y0 = L.sh.y - abs(s.stride) - s.foot_r * 0.9
        z0 = s.foot_r * 0.9
        pts = [(x, y0, z0), (x * 1.1, y0 - 0.1, z0 + 0.05), (x * 1.3, y0 - 0.22, z0 + 0.12)]
        b.add(nh.tube(pts, [0.011, 0.009, 0.009], sides=8), (0.16, 0.13, 0.11))


if __name__ == "__main__":
    P.run(SPEC, extra=finger)
