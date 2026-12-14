"""
Procedural Cyamodus hildegardis (Middle Triassic armoured placodont, ~1.3 m) for map
colonies (Swim style).

A turtle-like shell-crusher from the Muschelkalk sea of Switzerland and northern Italy,
about 240 million years ago. Its broad, flattened trunk was roofed by a heart-shaped
carapace of fused polygonal bony plates studded with knobs, and a second, smaller
shield covered the hips and base of the tail. The broad, triangular skull held a few
huge, flat crushing tooth plates for cracking clams and brachiopods. Built with the
shared Triassic tetrapod recipe (nh_tri_tetrapod.py) plus two crisp dome shells (like
henodus_chelyops.py) and rows of knobs. Painted olive-brown with pale plate seams
(speculative). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/cyamodus_hildegardis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Cyamodus.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SHELL = (0.36, 0.30, 0.18)
SHELL_DARK = (0.20, 0.17, 0.10)
SEAM = (0.70, 0.62, 0.44)
KNOB = (0.50, 0.42, 0.28)
# Proportions from Tamura's dorsal restoration, the Cyamodus slab skeleton (dorsal), the
# C. hildegardis skull (dorsal; heart-shaped, about as wide as long) and the Placodus/Cyamodus
# plate: skull ~0.12 L, triangular and broadest at the back; carapace ~0.38 L, about as
# wide as long, rimmed with small pointed marginal osteoderms; a separate pelvic shield
# ~0.6 the carapace width behind it; thin spiky tail ~0.35 L; short limbs with clawed toes.
SC = Vector((0.0, -0.24, 0.02))       # main carapace
RX, RY = 0.40, 0.37
PC = Vector((0.0, 0.29, 0.00))        # pelvic shield
PRX, PRY = 0.24, 0.13

AXIS = [
    (-1.00, 0.000, 0.034, 0.020),
    (-0.965, 0.002, 0.066, 0.032),
    (-0.91, 0.006, 0.112, 0.042),
    (-0.85, 0.008, 0.150, 0.050),
    (-0.80, 0.008, 0.178, 0.052),
    (-0.765, 0.008, 0.120, 0.050),
    (-0.70, 0.008, 0.100, 0.050),
    (-0.60, 0.008, 0.150, 0.056),
    (-0.22, 0.010, 0.300, 0.070),
    (0.13, 0.006, 0.170, 0.046),
    (0.32, 0.004, 0.090, 0.044),
    (0.55, 0.000, 0.040, 0.030),
    (0.78, -0.004, 0.018, 0.016),
    (0.95, -0.006, 0.003, 0.003),
]

FORE = tt.Limb(pts=[(0.24, -0.46, -0.02), (0.36, -0.49, -0.035), (0.42, -0.50, -0.045), (0.43, -0.51, -0.048)],
               radii=[0.036, 0.029, 0.024, 0.020], toes=5, toe_len=0.045, toe_r=0.009, toe_spread=70,
               toe_yaw=55, toe_drop=0.003, claw_len=0.011, sole=(0.036, 0.030, 0.008))
HIND = tt.Limb(pts=[(0.16, 0.18, -0.02), (0.28, 0.22, -0.035), (0.33, 0.26, -0.045), (0.34, 0.27, -0.048)],
               radii=[0.036, 0.029, 0.024, 0.020], toes=5, toe_len=0.05, toe_r=0.009, toe_spread=70,
               toe_yaw=80, toe_drop=0.003, claw_len=0.011, sole=(0.036, 0.032, 0.008))

rng = random.Random(11)
CENTRES = [(rng.uniform(-RX, RX), rng.uniform(SC.y - RY, SC.y + RY)) for _ in range(90)]
CENTRES += [(rng.uniform(-PRX, PRX), rng.uniform(PC.y - PRY, PC.y + PRY)) for _ in range(16)]


def shell_col(co, n):
    c = nh.lerp(SHELL, SHELL_DARK, nh.smoothstep(-0.2, 0.6, noise.noise(co * 5.0)))
    if n.z < -0.2:
        c = nh.lerp(c, (0.76, 0.70, 0.54), 0.6)
    return nh.lerp(c, SEAM, 0.65 * tt.voronoi_edge(co, CENTRES, 0.018))


def heart(x, y):
    """Extra height: a low median keel."""
    return 0.010 * max(0.0, 1.0 - abs(x) / 0.08)


def shells(mb, surf, spec):
    mb.add(tt.dome(SC, RX, RY, 0.090, 0.040, power=2.6, segments=72, rings=28, ridge=heart), shell_col)
    mb.add(tt.dome(PC, PRX, PRY, 0.080, 0.030, power=2.4, segments=40, rings=16), shell_col)
    # knobs on the plate centres (top only)
    for cx, cy in CENTRES[::2]:
        if (cx / RX) ** 2 + ((cy - SC.y) / RY) ** 2 < 0.8:
            z0 = SC.z + 0.090 * math.sqrt(max(0.0, 1.0 - abs(cx / RX) ** 2.6 - abs((cy - SC.y) / RY) ** 2.6))
            mb.add(nh.ellipsoid((cx, cy, z0 + heart(cx, cy) - 0.002), (0.014, 0.014, 0.010), subdivisions=1), KNOB)
    # pointed marginal osteoderms around both shields (not over the neck)
    for c, rx, ry, zt, n_sp, sz in ((SC, RX, RY, 0.090, 34, 0.050), (PC, PRX, PRY, 0.080, 14, 0.040)):
        for k in range(n_sp):
            a = k / n_sp * math.tau
            ca, sa = math.cos(a), math.sin(a)
            kk = (abs(ca) ** 2.6 + abs(sa) ** 2.6) ** (-1.0 / 2.6)
            x, y = ca * kk * rx, sa * kk * ry
            if abs(x) < 0.14 and y < c.y:
                continue
            if c is PC and abs(x) < 0.10:
                continue
            out = Vector((ca * 1.4 * kk / max(rx, 1e-6) * rx, sa * kk, 0.25)).normalized()
            base = c + Vector((x * 0.96, y * 0.96, 0.010))
            mb.add(tt.cone(base, base + out * sz, sz * 0.36, sides=6), SEAM, smooth=False)


SPEC = tt.TetrapodSpec(
    name="Cyamodus",
    axis=AXIS, power=2.8,
    limbs=[FORE, HIND],
    voxel=0.010, max_tris=8000,
    pivot="centre",
    mouth=(-1.0, -0.82, -0.006, 0.000, 0.004), mouth_min_x=0.0,
    eyes=(-0.885, 0.040, 0.015, (0.75, 0.58, 0.20), 0.080),
    back=(0.32, 0.28, 0.20), flank=(0.48, 0.44, 0.34), belly=(0.80, 0.76, 0.62),
    pattern=("spots", (0.22, 0.19, 0.13), 20.0, 0.5),
    post=shells,
)

if __name__ == "__main__":
    tt.run(SPEC)
