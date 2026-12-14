"""
Procedural Cacops aspidephorus (Early Permian dissorophid temnospondyl, ~40 cm) for map
colonies.

A stocky, armoured land amphibian from the Texas and Oklahoma red beds: a large, broad,
box-like head with big eyes and a large ear notch at the back of the skull, a short, sturdy
body with a double row of interlocking bony plates (osteoderms) running down the spine like
a dorsal shield, sturdy legs and a short tail. Reddish-brown with a darker plated back and
a paler, yellowish underside.
Built with nh_per_tetra. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/cacops_aspidephorus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Cacops.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_per_tetra as pt  # noqa: E402

import math  # noqa: E402

PLATE = (0.24, 0.15, 0.10)
TYMPANUM = (0.52, 0.24, 0.16)
TORSO = [
    (-0.40, 0.235, 0.105, 0.085),
    (-0.30, 0.235, 0.15, 0.11),
    (-0.12, 0.235, 0.17, 0.12),
    (0.06, 0.235, 0.16, 0.115),
    (0.20, 0.22, 0.12, 0.095),
    (0.32, 0.19, 0.065, 0.06),
    (0.48, 0.14, 0.032, 0.03),
    (0.60, 0.11, 0.0, 0.0),
]
DROP = 0.085
EAR = (0.125, -0.405, 0.30 - DROP)    # otic notch: a big round hollow at the back of the cheek


def fused(b, spec):
    # one median row of broad, overlapping osteoderms over the presacral spine (neck to hips),
    # each a low subrectangular plate wider than long, narrowing towards the hips
    n = 14
    for i in range(n):
        t = i / (n - 1)
        y = -0.37 + t * 0.56
        z, hw, hh, _x = pt.rows_at(spec.torso, y)
        w = 0.058 - 0.022 * t
        b.add(pt.oriented((0.0, y, z + hh + 0.004), (w, 0.024, 0.019), pitch=-22,
                          deform=lambda u: 1.0 / max(0.72, (u.x ** 4 + u.y ** 4 + u.z ** 4) ** 0.25)), PLATE)


def sculpt(co, n):
    # the otic notch: a deep, smooth hollow behind the orbit
    dx = abs(co.x) - EAR[0]
    d2 = (dx / 0.045) ** 2 + ((co.y - EAR[1]) / 0.042) ** 2 + ((co.z - EAR[2]) / 0.045) ** 2
    return -0.04 * math.exp(-d2 * 1.4) if d2 < 3.0 else 0.0


def paint(co, n, c):
    dx = abs(co.x) - EAR[0] + 0.012
    d2 = (dx / 0.045) ** 2 + ((co.y - EAR[1]) / 0.04) ** 2 + ((co.z - EAR[2]) / 0.04) ** 2
    if d2 < 1.0 and abs(co.x) > 0.09:
        k = 1.0 - d2
        return tuple(a + (b2 - a) * k for a, b2 in zip(c, TYMPANUM))
    return c


SPEC = pt.Spec(
    name="Cacops",
    torso=TORSO,
    head=[
        (-0.33, 0.26, 0.125, 0.095),
        (-0.40, 0.272, 0.135, 0.108),
        (-0.48, 0.272, 0.13, 0.104),
        (-0.56, 0.258, 0.112, 0.088),
        (-0.64, 0.242, 0.072, 0.060),
        (-0.69, 0.232, 0.042, 0.038),
        (-0.705, 0.230, 0.0, 0.0),
    ],
    head_power=2.9,
    jaw=[
        (-0.38, 0.19, 0.122, 0.03),
        (-0.56, 0.19, 0.10, 0.025),
        (-0.68, 0.21, 0.05, 0.018),
        (-0.70, 0.21, 0.0, 0.0),
    ],
    teeth=[(-0.69, -0.45, 12, 0.010, 0.004, True)],
    fore=pt.Limb(y=-0.24, z=0.19, x=0.14, upper=0.11, lower=0.12, sprawl=0.88, r=0.042, toes=4,
                 foot=(0.04, 0.045, 0.014), toe_len=0.035, toe_r=0.010, toe_fan=70, claw=0.4),
    hind=pt.Limb(y=0.20, z=0.19, x=0.12, upper=0.12, lower=0.12, sprawl=0.85, r=0.048,
                 foot=(0.042, 0.05, 0.014), toe_len=0.04, toe_r=0.010, claw=0.4),
    # big orbits on the sides of the box-like skull, about midway along it, under a bony rim;
    # bronze iris with a horizontal pupil, as in living frogs and salamanders
    eye=(0.10, -0.50, 0.30, 0.044), eye_col=(0.55, 0.40, 0.14), pupil="bar", brow=0.0, eye_sink=0.72,
    nostril=(0.03, -0.682, 0.25),
    back=(0.40, 0.22, 0.14), flank=(0.56, 0.32, 0.20), belly=(0.82, 0.68, 0.40), mark=(0.22, 0.12, 0.08),
    pattern="spots", pattern_freq=14.0, pattern_amount=0.4,
    fused=fused, sculpt=sculpt, paint=paint, voxel=0.006, max_tris=9000, scale_bumps=1.3, drop=DROP,
)

if __name__ == "__main__":
    pt.main(SPEC)
