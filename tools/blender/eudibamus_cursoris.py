"""
Procedural Eudibamus cursoris (Early Permian bolosaurid, ~25 cm) running, for map colonies.

The oldest known two-legged runner, from the Bromacker quarry of Germany: a small, slender
plant-eating reptile with a short, deep head, long hind legs (far longer than the arms) and
long feet that ran upright on its toes, short forelimbs held clear of the ground and a very
long, whip-like tail as a counterbalance. Shown sprinting on its hind legs.
Light sandy-brown with a darker stripe along the back and a pale belly.
Built with nh_per_tetra. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/eudibamus_cursoris.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Eudibamus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_per_tetra as pt  # noqa: E402


def paint(co, n, c):
    return nh.lerp(c, (0.30, 0.20, 0.12), 0.7 * nh.smoothstep(0.03, 0.015, abs(co.x)) * nh.smoothstep(0.4, 0.8, n.z))


# Proportions (Berman et al. 2000, Science 290: 969; holotype MNG 8852; Wikipedia restoration):
# total ~25-26 cm, tail ~63% of the vertebral column, a short deep bolosaurid skull ~0.12 of the
# length with big orbits, slender parasagittal hind legs (femur ~ tibia, long metatarsus, digitigrade)
# much longer than the slim forelimbs. Body pitched up toward the shoulders.
SPEC = pt.Spec(
    name="Eudibamus",
    torso=[   # body pitched up toward the shoulders, the long whip tail held out behind
        (-0.33, 0.485, 0.024, 0.027),
        (-0.29, 0.465, 0.03, 0.034),
        (-0.24, 0.44, 0.05, 0.055),
        (-0.15, 0.40, 0.068, 0.068),
        (-0.03, 0.37, 0.07, 0.068),
        (0.07, 0.345, 0.058, 0.056),
        (0.16, 0.33, 0.036, 0.036),
        (0.32, 0.31, 0.022, 0.022),
        (0.60, 0.28, 0.013, 0.013),
        (0.90, 0.25, 0.006, 0.006),
        (1.08, 0.235, 0.0, 0.0),
    ],
    head=[   # short, deep skull, wide at the cheeks, blunt snout
        (-0.315, 0.50, 0.028, 0.032),
        (-0.345, 0.508, 0.038, 0.040),
        (-0.385, 0.507, 0.036, 0.038),
        (-0.425, 0.495, 0.027, 0.031),
        (-0.455, 0.482, 0.016, 0.022),
        (-0.468, 0.476, 0.0, 0.0),
    ],
    fore=pt.Limb(y=-0.21, z=0.385, x=0.045, upper=0.07, lower=0.065, sprawl=0.3, r=0.012, grounded=False,
                 foot=(0.010, 0.014, 0.005), toe_len=0.02, toe_r=0.0032, claw=0.6),
    # hind legs are rebuilt by _hind_limb (digitigrade, knee forward); toe/foot sizes used there
    hind=pt.Limb(y=0.06, z=0.33, x=0.05, upper=0.15, lower=0.15, sprawl=0.1, r=0.024,
                 muscle=1.2, foot=(0.014, 0.05, 0.008), toe_len=0.05, toe_r=0.0045, toe_fan=40, toe_yaw=0),
    eye=(0.032, -0.39, 0.518, 0.0145), brow=0.35, nostril=(0.010, -0.462, 0.49),
    back=(0.56, 0.42, 0.26), flank=(0.70, 0.56, 0.36), belly=(0.90, 0.84, 0.70), mark=(0.30, 0.20, 0.12),
    pattern="none", paint=paint, voxel=0.0035, max_tris=9000,
    preview=dict(views=((35, 22), (-90, 6), (25, 65))),
)

_orig_limb = pt.limb


def _hind_limb(b, L, s, col):
    """A bipedal runner's leg (local): hip -> knee forward and down -> ankle back -> a long
    metatarsus to the ball of the foot (digitigrade) -> five slender toes, IV longest."""
    if L is not SPEC.hind:
        return _orig_limb(b, L, s, col)
    from mathutils import Vector as V
    r = L.r
    hip = V((s * L.x, L.y, L.z))
    knee = hip + V((s * 0.012, -0.085, -0.122))
    ankle = knee + V((s * 0.004, 0.088, -0.120))
    ball = V((s * (L.x + 0.012), ankle.y - 0.050, 0.012))
    b.add(pt.oriented(hip.lerp(knee, 0.3) + V((0, 0.004, 0)), (r * 1.25 * L.muscle, r * 1.6 * L.muscle, r * 1.7 * L.muscle),
                      pitch=-35), col)                                                     # thigh
    b.add(nh.tube([hip, hip.lerp(knee, 0.5), knee], [r, r * 0.8, r * 0.6], sides=12), col)
    b.add(nh.tube([knee, knee.lerp(ankle, 0.35) + V((0, 0.004, 0)), ankle], [r * 0.62, r * 0.5, r * 0.32], sides=10), col)
    b.add(nh.tube([ankle, ankle.lerp(ball, 0.5), ball], [r * 0.34, r * 0.3, r * 0.3], sides=8), col)
    tips = []
    lens = (0.45, 0.65, 0.85, 1.0, 0.6)
    for k in range(5):
        a = math.radians(-20 + 10 * k)     # digit I turned in, V out
        d = V((s * math.sin(a), -math.cos(a), 0.0))
        ln = L.toe_len * lens[k]
        base = ball
        tip = base + d * ln
        tip.z = L.toe_r * 0.6
        b.add(nh.tube([base, base.lerp(tip, 0.5) + V((0, 0, L.toe_r * 0.4)), tip],
                      [L.toe_r * 1.1, L.toe_r * 0.85, L.toe_r * 0.65], sides=6), col)
        tips.append((tip, d, L.toe_r * 0.8 * L.claw))
    return tips


if __name__ == "__main__":
    pt.limb = _hind_limb
    pt.main(SPEC)
