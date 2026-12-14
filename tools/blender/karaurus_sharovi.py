"""
Procedural Karaurus sharovi (Late Jurassic stem salamander, Kazakhstan) for map colonies.

One of the oldest known salamanders, about 19 cm long, preserved complete in lake-bed shales:
a broad, flat head with a rounded snout and small eyes, its skull roof roughened with
bony sculpture, a long body, four short legs and a fairly short, slightly flattened tail.
It probably lived along the shores and hunted insects and worms. Painted dark olive-brown
with blotches and a yellowish belly (colour unknown). Built with nh_car_tetrapod. Faces -Y,
pivot on the ground.

Usage:
  blender --background --python tools/blender/karaurus_sharovi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Karaurus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402


class Spine(tp.Spine):
    """Broad, flat, rounded skull (wider than long, a semicircular snout in plan) whose low
    roof runs smoothly into the neck and back: no hump behind the head."""

    def rx(self, s):
        p = self.sp
        if s < p.head_len:
            u = min(s / (p.head_len * 0.8), 1.0)
            w = p.head_w * (p.snout + (1.0 - p.snout) * u ** 0.6)
            tip = min(s / (p.head_len * 0.25), 1.0)
            return w * math.sqrt(1.0 - (1.0 - tip) ** 2)
        if s < self.s_neck:
            u = (s - p.head_len) / p.neck_len
            return p.head_w + (p.neck_r - p.head_w) * u * u * (3 - 2 * u)
        return super().rx(s)

    def rz(self, s):
        p = self.sp
        if s < p.head_len:
            u = s / p.head_len
            tip = min(s / (p.head_len * 0.16), 1.0)
            return p.head_h * (0.6 + 0.4 * u ** 0.8) * (0.75 + 0.25 * math.sqrt(1.0 - (1.0 - tip) ** 2))
        s1 = self.s_neck + p.trunk_len * 0.2
        if s < s1:
            u = (s - p.head_len) / (s1 - p.head_len)
            return p.head_h + (self.rx(s1) * p.trunk_h - p.head_h) * u * u * (3 - 2 * u)
        return super().rz(s)


tp.Spine = Spine

SPEC = tp.Spec(
    name="Karaurus",
    head_len=0.155, head_w=0.125, head_h=0.038, snout=0.45,  # skull wider than long (holotype)
    neck_len=0.04, neck_r=0.06,
    trunk_len=0.48, trunk_r=0.06, trunk_h=0.75,
    tail_len=0.42, tail_r=0.045, tail_fin=1.5, tail_curve=0.12,
    leg_r=0.016, front=(0.05, 0.055), hind=(0.055, 0.06), foot=0.035, toes=4,
    back=(0.22, 0.22, 0.14), flank=(0.32, 0.31, 0.18), belly=(0.82, 0.72, 0.36),
    pattern="blotches", pattern_col=(0.10, 0.10, 0.06), pattern_scale=0.9,
    head_col=(0.25, 0.24, 0.15), iris=(0.80, 0.66, 0.25), eye_r=0.012, eye_at=0.55, eye_up=0.8, teeth=0,
    voxel=0.005, max_tris=5000,
)

if __name__ == "__main__":
    tp.run(SPEC)
