"""
Procedural Proterogyrinus scheelei (Serpukhovian, mid-Carboniferous, ~331-323 Ma, Greer, West
Virginia; an early embolomere about 1-2.5 m long, 1.5 m used) for map colonies (Ground style).

A long-bodied, crocodile-like semi-aquatic hunter (tools/dossiers/animals/proterogyrinus_scheelei.md):
a moderately long, deep, wedge-shaped skull (triangular from above, rear width ~0.6 of its length,
narrow rounded snout, large orbits high on the sides a little behind mid-skull), sharp teeth, a
thick neck, a long trunk fullest at mid-length on strong sprawling legs that lift the belly, and
a long, tall, laterally flattened swimming tail; olive-brown with dark blotches and a pale belly.
Built with nh_car_tetrapod (Spine swapped locally). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/proterogyrinus_scheelei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Proterogyrinus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402


class Spine(tp.Spine):
    """Local embolomere shape: deep wedge skull, thick neck, trunk fullest mid-length."""

    def rx(self, s):
        p = self.sp
        if s < p.head_len:
            u = s / p.head_len
            w = p.head_w * (p.snout + (1.0 - p.snout) * min(u / 0.92, 1.0) ** 1.1)
            tip = min(s / (p.head_len * 0.08), 1.0)
            return w * math.sqrt(1.0 - (1.0 - tip) ** 2)
        if s < self.s_neck:
            u = (s - p.head_len) / p.neck_len
            return p.head_w + (p.neck_r - p.head_w) * u * u * (3 - 2 * u)
        if s < self.s_trunk:
            u = (s - self.s_neck) / p.trunk_len
            r = p.trunk_r * (0.8 + 0.24 * math.sin(math.pi * min(max(u * 0.9 + 0.05, 0.0), 1.0)))
            if u < 0.12:
                r = p.neck_r + (r - p.neck_r) * tp.nh.smoothstep(0.0, 0.12, u)
            return r
        return super().rx(s)

    def rz(self, s):
        p = self.sp
        if s < p.head_len:
            u = s / p.head_len
            tip = min(s / (p.head_len * 0.1), 1.0)
            return p.head_h * (0.42 + 0.58 * u ** 0.9) * (0.75 + 0.25 * math.sqrt(1.0 - (1.0 - tip) ** 2))
        s1 = self.s_neck + p.trunk_len * 0.12
        if s < s1:
            u = (s - p.head_len) / (s1 - p.head_len)
            return p.head_h + (super().rz(s1) - p.head_h) * u * u * (3 - 2 * u)
        return super().rz(s)


tp.Spine = Spine

SPEC = tp.Spec(
    name="Proterogyrinus",
    # skull ~0.15 of total length, rear width ~0.6 and depth ~0.45 of its length
    head_len=0.2, head_w=0.066, head_h=0.044, snout=0.28,
    neck_len=0.035, neck_r=0.052,
    trunk_len=0.48, trunk_r=0.062, trunk_h=0.95,
    tail_len=0.6, tail_r=0.04, tail_fin=1.9, tail_curve=0.12,
    leg_r=0.018, front=(0.07, 0.09), hind=(0.085, 0.095), foot=0.045,
    back=(0.25, 0.25, 0.15), flank=(0.40, 0.38, 0.24), belly=(0.76, 0.70, 0.52),
    pattern="blotches", pattern_col=(0.13, 0.12, 0.07),
    head_col=(0.28, 0.27, 0.17), eye_r=0.013, eye_at=0.6, eye_up=0.72, teeth=14, tooth_len=0.007,
    lateral_line=True, voxel=0.0055, max_tris=10000,
)

if __name__ == "__main__":
    tp.run(SPEC)
