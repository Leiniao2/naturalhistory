"""
Procedural Rugosodon eurasiaticus (Middle-Late Jurassic multituberculate, Liaoning, China) for map colonies.

A rat-sized early mammal about 17 cm long including the tail, from the multituberculates, the
"rodents of the Mesozoic": a short, blunt snout with chisel-like front incisors and
many-cusped grinding cheek teeth for an omnivorous diet, small round ears, whiskers, very
flexible ankles that could swivel for climbing and digging, and a long tail. Painted
grey-brown fur with a pale belly (colour unknown). Built with nh_car_tetrapod. Faces -Y,
pivot on the ground.

Usage:
  blender --background --python tools/blender/rugosodon_eurasiaticus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Rugosodon.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402
import nh_b2_jurassic_small as sm  # noqa: E402
import nh_face_post as fp  # noqa: E402


class Spine(tp.Spine):
    """Egg-shaped, rounded trunk: fullest just ahead of the hips, narrowing to the shoulders and
    the tail root, with an arched back (no parallel-sided tube, no flat top)."""

    def rx(self, s):
        p = self.sp
        if self.s_neck <= s < self.s_trunk:
            u = (s - self.s_neck) / p.trunk_len
            bulge = math.sin(math.pi * min(max(u * 0.85 + 0.1, 0.0), 1.0)) ** 0.8
            r = p.trunk_r * (0.62 + 0.38 * bulge)
            if u < 0.15:
                r = p.neck_r + (r - p.neck_r) * (u / 0.15) ** 0.8
            if u > 0.88:
                k = (u - 0.88) / 0.12
                r = r + (p.tail_r * 1.6 - r) * k * k * (3 - 2 * k)
            return r
        return super().rx(s)

    def rz(self, s):
        p = self.sp
        if self.s_neck <= s < self.s_trunk:
            return self.rx(s) * p.trunk_h
        return super().rz(s)


tp.Spine = Spine

SPEC = tp.Spec(
    name="Rugosodon",
    head_len=0.17, head_w=0.072, head_h=0.06, snout=0.4,   # skull ~0.25 of the 17 cm head-body
    neck_len=0.04, neck_r=0.065,
    trunk_len=0.42, trunk_r=0.095, trunk_h=0.92, body_z=0.108,  # belly clear of the ground
    tail_len=0.5, tail_r=0.022, tail_fin=1.0, tail_curve=0.12,
    leg_r=0.022, front=(0.07, 0.085), hind=(0.08, 0.095), foot=0.04, toes=5,
    back=(0.34, 0.31, 0.27), flank=(0.48, 0.44, 0.38), belly=(0.84, 0.80, 0.72),
    pattern="none", head_col=(0.36, 0.32, 0.28), iris=(0.04, 0.03, 0.03), eye_r=0.013, eye_at=0.5, eye_up=0.5,
    teeth=0, voxel=0.006, max_tris=6000,
    extra=[sm.incisors(0.014, 0.0035, color=(0.92, 0.85, 0.70))],   # ears, eyes, nose, whiskers: FACE
)

# Face (2026-12 face rework, nh_face_post), model units after the build (snout tip y -0.506).
# Multituberculate restorations are rat-like (the brown rat is the closest look-alike): a short
# blunt muzzle with a small pinkish nose pad and side nostrils, a cleft upper lip over the
# gnawing incisors, full whisker pads with long whiskers, dark eyes set in the side under a soft
# brow, and small rounded cupped ears.
FACE = dict(
    drop=[((0.049, -0.422, 0.136), 0.022)],
    eye=dict(at=(0.05, -0.42, 0.14), out=(1, -0.25, 0.4), r=0.011, sink=0.45, lid=0.18, brow=0.3, bulge=0.2,
             iris=(0.04, 0.03, 0.03), skin=(0.36, 0.32, 0.28)),
    sculpt=[((0.0, -0.5, 0.122), (0.015, 0.012, 0.012), 0.003),
            ((0.03, -0.48, 0.112), (0.018, 0.025, 0.018), 0.004, (1, 0, 0))],   # whisker pads
    nostrils=dict(at=(0.006, -0.506, 0.124), out=(0.6, -1, 0.2), r=0.0032, depth=0.8),
    lip=dict(path=[(-0.507, 0.108), (-0.49, 0.104), (-0.46, 0.096), (-0.43, 0.09)], width=0.0025, depth=0.002,
             x_min=0.003, col=(0.20, 0.15, 0.13)),
    paint=[((0.0, -0.503, 0.122), (0.016, 0.01, 0.012), (0.45, 0.33, 0.32)),
           ((0.0, -0.47, 0.095), (0.04, 0.04, 0.012), (0.80, 0.76, 0.68), 0.8)],
    whiskers=[dict(at=(0.028, -0.48, 0.115), n=5, length=0.07, r=0.0008, col=(0.12, 0.10, 0.08), fan=0.8, droop=0.12)],
    ears=[dict(base=(0.05, -0.355, 0.16), up=(0.5, 0.4, 1), open=(1, -0.5, 0.1), length=0.04, width=0.02,
               cup=0.55, shape="round", coat=(0.40, 0.34, 0.30), inner=(0.75, 0.55, 0.50))],
)
fp.hook(FACE)

if __name__ == "__main__":
    tp.run(SPEC)
