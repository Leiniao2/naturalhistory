"""
Procedural Platyhystrix rugosus (Early Permian dissorophid temnospondyl, ~1 m) for map colonies.

A sturdy land-going amphibian with a broad, flat-topped head, short strong legs and a short
tail, crowned by a tall sail of neural spines along the back - each spine rough with bumps
and side knobs, covered in skin in life. Ochre-brown with dark blotches and a paler sail.
Built with nh_per_tetra (+ nh_b2_permian_tetra sail). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/platyhystrix_rugosus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Platyhystrix.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_per_tetra as pt  # noqa: E402
import nh_b2_permian_tetra as bt  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector as V  # noqa: E402

SAIL_Y0, SAIL_Y1, SAIL_H, SAIL_PEAK, SAIL_LEAN = -0.26, 0.30, 0.32, 0.4, 0.04
BLADE_COL, KNOB_COL = (0.52, 0.36, 0.20), (0.62, 0.44, 0.24)


def _sail_h(y):
    t = (y - SAIL_Y0) / (SAIL_Y1 - SAIL_Y0)
    if t <= 0 or t >= 1:
        return 0.0
    u = t / SAIL_PEAK if t < SAIL_PEAK else (1 - t) / (1 - SAIL_PEAK)
    return SAIL_H * math.sin(math.pi * 0.5 * u) ** 0.8   # same dome as the shared membrane


_membrane = bt.sail(SAIL_Y0, SAIL_Y1, SAIL_H, n=0, sail_col=(0.78, 0.55, 0.30), top_col=(0.88, 0.70, 0.40),
                    lean=SAIL_LEAN, peak=SAIL_PEAK)


def sail(mb, spec):
    """Skin sail (shared membrane) on 13 laterally compressed, distally expanded spine blades,
    rough with tubercles (Platyhystrix: 11-15 blades, 'rugosus' = rough; Vaughn 1971, Berman
    et al. 1981)."""
    _membrane(mb, spec)
    n = 13
    for i in range(n):
        y = SAIL_Y0 + 0.02 + (SAIL_Y1 - SAIL_Y0 - 0.04) * i / (n - 1)
        h = _sail_h(y)
        if h < 0.02:
            continue
        z0 = bt.back_z(spec, y) - 0.03
        base = V((0, y, z0))
        tip = V((0, y + SAIL_LEAN * h, z0 + h + 0.04))
        pts = [base, base.lerp(tip, 0.45), base.lerp(tip, 0.85), tip]
        mb.add(nh.tube(pts, [0.010, 0.011, 0.017, 0.006], sides=10, scale_xy=(0.45, 1.0)), BLADE_COL)
        for k in range(4):                      # tubercles on both faces
            q = base.lerp(tip, 0.35 + 0.15 * k)
            for sx in (1, -1):
                mb.add(nh.ellipsoid(q + V((sx * 0.006, 0.003 * (k % 2), 0)), (0.0045, 0.006, 0.006),
                                    subdivisions=1), KNOB_COL)

SPEC = pt.Spec(
    name="Platyhystrix",
    torso=[
        # trunk an egg in section, about as deep as wide (was a flat salamander slab)
        (-0.36, 0.205, 0.068, 0.058),
        (-0.28, 0.21, 0.115, 0.10),
        (-0.10, 0.22, 0.135, 0.12),
        (0.10, 0.22, 0.13, 0.115),
        (0.22, 0.21, 0.10, 0.09),
        (0.34, 0.18, 0.06, 0.05),
        (0.55, 0.12, 0.03, 0.03),
        (0.70, 0.09, 0.0, 0.0),
    ],
    head=[
        # dissorophid skull: ~0.2 of length, narrow and long in dorsal outline (Berman et al.
        # 1981), not a broad frog head
        (-0.33, 0.235, 0.080, 0.064),
        (-0.43, 0.238, 0.084, 0.062),
        (-0.53, 0.222, 0.058, 0.050),
        (-0.60, 0.205, 0.036, 0.036),
        (-0.63, 0.200, 0.0, 0.0),
    ],
    head_power=2.8,
    jaw=[
        (-0.35, 0.175, 0.076, 0.026),
        (-0.53, 0.170, 0.052, 0.020),
        (-0.62, 0.172, 0.0, 0.0),
    ],
    teeth=[(-0.61, -0.42, 11, 0.008, 0.003, True)],
    fore=pt.Limb(y=-0.22, z=0.17, x=0.11, upper=0.10, lower=0.11, sprawl=0.75, r=0.038, toes=4,
                 foot=(0.035, 0.04, 0.013), toe_len=0.032, toe_r=0.009, toe_fan=70, claw=0.4),
    hind=pt.Limb(y=0.18, z=0.17, x=0.10, upper=0.11, lower=0.11, sprawl=0.7, r=0.044,
                 foot=(0.038, 0.045, 0.013), toe_len=0.036, toe_r=0.009, claw=0.4),
    eye=(0.066, -0.47, 0.268, 0.016), eye_col=(0.36, 0.26, 0.10), nostril=(0.03, -0.61, 0.217),
    back=(0.45, 0.30, 0.15), flank=(0.60, 0.42, 0.22), belly=(0.85, 0.74, 0.46), mark=(0.20, 0.12, 0.07),
    pattern="spots", pattern_freq=13.0, pattern_amount=0.55,
    crisp=sail,
    voxel=0.006, max_tris=9000, scale_bumps=1.3, drop=0.04,
)

if __name__ == "__main__":
    pt.main(SPEC)
