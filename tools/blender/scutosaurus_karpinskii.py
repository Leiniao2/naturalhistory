"""
Procedural Scutosaurus karpinskii (Late Permian pareiasaur, ~2.5 m) for map colonies.

A massive, armoured plant-eater from the Russian Permian: a broad, deep, barrel body
covered with rows of bony knobs (osteoderms) along the back, short stout limbs held
semi-erect, a stub of a tail and a wide, flat-topped head ringed with bony bosses and
blunt spikes on the cheeks and lower jaw. Earthy grey-brown with paler bony knobs.
Built with nh_per_tetra. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/scutosaurus_karpinskii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Scutosaurus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_per_tetra as pt  # noqa: E402
from mathutils import Vector as V  # noqa: E402

BONE = (0.47, 0.43, 0.35)       # knobs a little paler than the skin, not white
# (y, z centre, half width, half height): a broad, deep barrel, widest just behind mid-body,
# belly low (clearance ~0.25 of back height), a short conical tail (~0.2 of the length)
TORSO = [
    (-0.40, 0.41, 0.12, 0.12),
    (-0.32, 0.41, 0.23, 0.19),
    (-0.16, 0.42, 0.305, 0.24),
    (0.06, 0.425, 0.325, 0.245),
    (0.28, 0.41, 0.30, 0.22),
    (0.46, 0.37, 0.19, 0.14),
    (0.58, 0.31, 0.095, 0.075),
    (0.70, 0.26, 0.042, 0.036),
    (0.80, 0.23, 0.0, 0.0),
]
# short, broad, flat-topped skull carried low, nearly as wide as long, blunt snout
HEAD = [
    (-0.36, 0.42, 0.15, 0.13),
    (-0.44, 0.41, 0.172, 0.13),
    (-0.51, 0.40, 0.162, 0.12),
    (-0.58, 0.39, 0.135, 0.10),
    (-0.635, 0.38, 0.105, 0.082),
    (-0.665, 0.375, 0.065, 0.055),
    (-0.678, 0.372, 0.0, 0.0),
]


def fused(b, spec):
    dz = spec.head[0][1] - HEAD[0][1]      # follow spec.drop

    def _spike(b, root, mid, tip, r):
        sh = V((0, 0, dz))
        b.add(pt.nh.tube([V(root) + sh, V(mid) + sh, V(tip) + sh], [r, r * 0.6, 0.0], sides=10), BONE)

    def _o(c, r, **kw):
        return pt.oriented((c[0], c[1], c[2] + dz), r, **kw)
    for sx in (1, -1):
        # flaring cheek flange: a thick plate sweeping out and down behind and below the eye,
        # ending in a long pointed boss aimed down, out and back (Wikipedia; restoration views)
        b.add(_o((sx * 0.175, -0.47, 0.36), (0.055, 0.085, 0.075), roll=sx * 30), BONE)
        b.add(_o((sx * 0.215, -0.445, 0.300), (0.045, 0.065, 0.055), roll=sx * 35), BONE)
        _spike(b, (sx * 0.22, -0.44, 0.29), (sx * 0.262, -0.425, 0.240), (sx * 0.285, -0.405, 0.205), 0.040)
        # boss in front of it on the cheek and one under the eye
        b.add(_o((sx * 0.170, -0.545, 0.375), (0.040, 0.045, 0.040)), BONE)
        _spike(b, (sx * 0.170, -0.55, 0.36), (sx * 0.200, -0.56, 0.335), (sx * 0.215, -0.565, 0.320), 0.024)
        # lower-jaw (angular) boss jutting down below the cheek
        b.add(_o((sx * 0.12, -0.50, 0.290), (0.040, 0.050, 0.040)), BONE)
        _spike(b, (sx * 0.125, -0.50, 0.28), (sx * 0.145, -0.495, 0.235), (sx * 0.152, -0.49, 0.212), 0.030)
        # small bosses on the skull roof, over the eye and on the snout
        for x, y, z, r in ((0.12, -0.44, 0.540, 0.030), (0.07, -0.40, 0.548, 0.026),
                           (0.135, -0.515, 0.510, 0.026), (0.06, -0.60, 0.488, 0.022),
                           (0.045, -0.645, 0.452, 0.018)):
            b.add(_o((sx * x, y, z), (r, r, r * 0.7)), BONE)
    # osteoderms: a dense staggered field of low bony knobs over the back and upper flanks,
    # the larger ones along the spine and over the shoulders and hips with a blunt central spine
    for i in range(19):
        y = -0.34 + i * 0.05
        z, hw, hh, _x = pt.rows_at(spec.torso, y)
        if hw < 0.06:
            continue
        nt = 9
        for k in range(nt):
            t = -0.8 + 1.6 * k / (nt - 1) + (0.09 if i % 2 else 0.0)
            if abs(t) > 0.86:
                continue
            ang = t * 1.45                       # around the cross-section, up to ~65 deg down the flank
            x = hw * math.sin(ang)
            zz = z + hh * math.cos(ang) - 0.004
            nrm = V((math.sin(ang) / max(hw, 1e-3), 0, math.cos(ang) / max(hh, 1e-3))).normalized()
            big = abs(t) < 0.25 or (abs(t) < 0.5 and (y < -0.15 or 0.16 < y < 0.38))
            r = (0.032 if big else 0.025) * (0.75 + 0.25 * min(1.0, hw / 0.25))
            c = V((x, y, zz))
            b.add(pt.oriented(c, (r, r, r * 0.75), roll=-math.degrees(math.atan2(nrm.x, nrm.z))), BONE)
            if big:
                b.add(pt.cone(c + nrm * r * 0.4, c + nrm * r * 1.5, r * 0.45, sides=8), BONE)
    # a few knobs on the tail
    for y in (0.52, 0.58, 0.64, 0.70):
        z, hw, hh, _x = pt.rows_at(spec.torso, y)
        b.add(pt.oriented((0, y, z + hh - 0.003), (0.02, 0.022, 0.016)), BONE)


def paint(co, n, c):
    return c


SPEC = pt.Spec(
    name="Scutosaurus",
    torso=TORSO, head=HEAD, head_power=2.8,
    fore=pt.Limb(y=-0.20, z=0.31, x=0.25, upper=0.15, lower=0.20, sprawl=0.68, r=0.085, muscle=1.25,
                 foot=(0.070, 0.070, 0.026), toe_len=0.030, toe_r=0.017, claw=0.6, toe_yaw=18),
    hind=pt.Limb(y=0.30, z=0.31, x=0.22, upper=0.16, lower=0.21, sprawl=0.5, r=0.095, muscle=1.3,
                 foot=(0.072, 0.080, 0.026), toe_len=0.032, toe_r=0.018, claw=0.6, toe_yaw=14),
    eye=(0.150, -0.535, 0.462, 0.019), brow=1.1, eye_sink=0.6, nostril=(0.035, -0.668, 0.405),
    back=(0.23, 0.23, 0.21), flank=(0.37, 0.35, 0.27), belly=(0.62, 0.57, 0.40), mark=(0.17, 0.16, 0.14),
    pattern="mottle", pattern_freq=6.0, pattern_amount=0.3,
    fused=fused, voxel=0.008, max_tris=16000, scale_bumps=1.5, drop=0.06,
)

if __name__ == "__main__":
    pt.main(SPEC)
