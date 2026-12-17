"""
Procedural Shantungosaurus giganteus (Late Cretaceous saurolophine hadrosaur, Shandong, China).

The biggest duck-billed dinosaur, about 15 metres long: a long, low, crestless head with a
broad duck-bill, a deep heavy body walking on all fours (hind legs much bigger), a tall
neural-spine ridge over the hips and a deep, flattened tail. Grey-blue back with darker
stripes, pale belly, dark bill.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/shantungosaurus_giganteus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Shantungosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_cre_dino as dn  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402

BACK = (0.30, 0.34, 0.38)
FLANK = (0.50, 0.52, 0.52)
BELLY = (0.86, 0.84, 0.78)
STRIPE = (0.18, 0.20, 0.24)
BILL = (0.22, 0.20, 0.18)


def make():
    s = dn.DinoSpec(
        name="Shantungosaurus",
        paint=dn.make_paint(BACK, FLANK, BELLY, stripe=STRIPE, freq=16.0, stripe_amt=0.55, y_range=(-0.5, 1.2)),
        hip_y=0.20, hip_z=0.73, body_len=0.66, torso_w=0.19, torso_h=0.20, belly=0.05, chest_dz=-0.17,
        tail_len=1.08, tail_r=0.80, tail_droop=-0.06, tail_flat=0.62,
        neck_len=0.27, neck_rise=0.19, neck_r=0.085, neck_s=0.05,
        head_len=0.25, head_h=0.075, head_w=0.050, snout_h=0.45, snout_w=1.05, snout_drop=0.064,
        # skull 1.63 m on ~15 m (0.11 of length): long, low, crestless, deep at the back (jaw
        # muscles and quadrate), narrowing behind the bill, then the broad flat duck-bill
        head_rows=[(0.00, 0.0, 0.050, 0.074), (-0.045, -0.004, 0.050, 0.074), (-0.095, -0.020, 0.040, 0.056),
                   (-0.150, -0.036, 0.032, 0.040), (-0.205, -0.050, 0.046, 0.027), (-0.238, -0.057, 0.046, 0.020),
                   (-0.25, -0.060, 0.0, 0.0)],
        leg_r=0.14, knee_fwd=0.10, toes=3, toe_len=0.08, toe_r=0.036, claw=0.01, stride=0.05,
        fore="leg", fore_type="bent", arm_r=0.050, fore_toes=3, shoulder_dy=0.06,
        eye_r=0.012, eye_col=(0.75, 0.5, 0.15), scales=0.0006, voxel=0.009, max_tris=15000,
    )
    # tall neural spines over the hips: one smooth midline ridge (back highest at the hips,
    # sloping to the shoulders and down the tail), not separate lumps
    hy, hz, th = s.hip_y, s.hip_z, s.torso_h
    s.blobs.append(((0, hy - 0.02, hz - 0.01), (0.14, 0.52, 0.21), False))
    s.blobs.append(((0, hy + 0.32, hz - 0.02), (0.10, 0.34, 0.15), False))
    hb = s.head_base

    def crisp(mb, s):
        mb.add(nh.ellipsoid((0, hb.y - 0.226, hb.z - 0.057), (0.052, 0.028, 0.019), subdivisions=3), BILL)
    s.crisp = crisp
    return s


def legs(s, spec):
    """Hadrosaur limbs instead of the builder's generic ones: a massive thigh that merges into the
    flank down to belly level, the knee forward, a shorter shin, a sloping digitigrade metatarsus and
    three broad hoofed toes; slender, nearly straight forelimbs on three hoofed fingers."""
    x, hy, hz = s.torso_w * 0.52, s.hip_y, s.hip_z
    hip = (x, hy - 0.02, hz)
    knee = (x + 0.012, hy - 0.11, hz * 0.50)
    ankle = (x + 0.010, hy + 0.03, hz * 0.17)
    ball = (x + 0.012, hy - 0.035, 0.040)
    hind = tp.Limb([(x * 0.6, hy, hz + 0.06), hip, knee, ankle, ball],
                   [0.10, 0.115, 0.080, 0.050, 0.046], toes=3, toe_len=0.085, toe_r=0.034,
                   claw=0.012, stride=0.05, spread=0.42)
    fx = s.torso_w * 0.58
    sy, sz = s.chest_y + 0.06, s.chest_z - s.torso_h * 0.15
    fore = tp.Limb([(fx * 0.5, sy, sz + 0.03), (fx, sy, sz), (fx + 0.006, sy + 0.035, sz * 0.52),
                    (fx + 0.008, sy - 0.005, sz * 0.14), (fx + 0.008, sy - 0.02, 0.030)],
                   [0.07, 0.058, 0.040, 0.030, 0.030], toes=3, toe_len=0.045, toe_r=0.022,
                   claw=0.008, stride=-0.05, spread=0.30)
    spec.limbs = [hind, fore]
    # the builder's thigh blob stuck out sideways (ears from above); replace it with a laterally
    # flat, tall thigh muscle (iliofemoralis/caudofemoralis mass) blending into the flank
    spec.blobs = [b for b in spec.blobs if not b[2]] + [
        ((s.torso_w * 0.55, hy - 0.05, hz - 0.13), (0.058, 0.15, 0.19), True),
        ((s.torso_w * 0.44, hy + 0.10, hz - 0.07), (0.05, 0.13, 0.12), True),   # caudofemoralis into the tail
    ]
    return spec


def build():
    s = make()
    return tp.build(legs(s, dn.to_spec(s)))


if __name__ == "__main__":
    nh.run(build, "Shantungosaurus", **tp.GROUND_VIEWS)
