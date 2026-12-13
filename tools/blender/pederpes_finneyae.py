"""
Procedural Pederpes finneyae (Early Carboniferous of Scotland, about 348 million years old, an early tetrapod about 1 m long) for map colonies (Ground style).

A stout, low early tetrapod with a broad, flat, triangular head, a thick trunk on short,
sturdy sprawling legs whose feet point forward, and a moderately long, slightly deepened tail;
muddy brown with dark crossbands.
Built with nh_car_tetrapod. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pederpes_finneyae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Pederpes.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402

import nh_car_tetrapod as tp  # noqa: E402


class Spine(tp.Spine):
    """Local whatcheeriid shape: a large, deep, triangular skull (plan widening steadily to the
    cheeks, side profile rising from a blunt snout to a high skull table), a deep stout trunk
    with an egg cross-section fullest at mid-length, and a tail that deepens into a low fin."""

    def __init__(self, sp):
        super().__init__(sp)
        for i, s in enumerate(self.s):      # head carried a little raised, neck curving up
            if s < sp.head_len + sp.neck_len * 2:
                u = 1.0 - s / (sp.head_len + sp.neck_len * 2)
                self.pts[i].z += 0.02 * (u * u * (3 - 2 * u))

    def rx(self, s):
        p = self.sp
        if s < p.head_len:
            u = min(s / (p.head_len * 0.92), 1.0)
            w = p.head_w * (p.snout + (1.0 - p.snout) * u ** 0.8)    # triangular in plan
            tip = min(s / (p.head_len * 0.12), 1.0)
            return w * math.sqrt(1.0 - (1.0 - tip) ** 2)
        if s < self.s_neck:
            u = (s - p.head_len) / p.neck_len
            return p.head_w + (p.neck_r - p.head_w) * u * u * (3 - 2 * u)
        if s < self.s_trunk:
            u = (s - self.s_neck) / p.trunk_len
            r = p.trunk_r * (0.84 + 0.2 * math.sin(math.pi * min(max(u * 0.9 + 0.05, 0.0), 1.0)))
            if u < 0.12:
                r = p.neck_r + (r - p.neck_r) * (u / 0.12) ** 0.7
            if u > 0.85:
                r0 = p.trunk_r * (0.84 + 0.2 * math.sin(math.pi * 0.815))
                k = (u - 0.85) / 0.15
                r = r0 + (p.tail_r - r0) * k * k * (3 - 2 * k)
            return r
        u = min((s - self.s_trunk) / p.tail_len, 1.0)
        return max(0.0015, p.tail_r * (1.0 - u) ** 0.9)

    def rz(self, s):
        p = self.sp
        if s < p.head_len:
            u = s / p.head_len
            tip = min(s / (p.head_len * 0.12), 1.0)
            return p.head_h * (0.36 + 0.64 * math.sqrt(u)) * (0.75 + 0.25 * math.sqrt(1.0 - (1.0 - tip) ** 2))
        s1 = self.s_neck + p.trunk_len * 0.2
        if s < s1:
            u = (s - p.head_len) / (s1 - p.head_len)
            return p.head_h + (self.rx(s1) * p.trunk_h - p.head_h) * u * u * (3 - 2 * u)
        if s < self.s_trunk:
            return self.rx(s) * p.trunk_h
        u = min((s - self.s_trunk) / p.tail_len, 1.0)
        return self.rx(s) * (p.trunk_h + (p.tail_fin - p.trunk_h) * min(u * 2.5, 1.0))


tp.Spine = Spine

SPEC = tp.Spec(
    name="Pederpes",
    # skull ~0.2 of total length, deep (depth ~0.45 of length at the back), triangular in plan
    head_len=0.2, head_w=0.076, head_h=0.05, snout=0.42,
    neck_len=0.03, neck_r=0.064,
    trunk_len=0.40, trunk_r=0.082, trunk_h=0.88,
    tail_len=0.46, tail_r=0.052, tail_fin=1.8, tail_curve=0.1,
    leg_r=0.022, front=(0.075, 0.085), hind=(0.085, 0.09), foot=0.05,
    back=(0.30, 0.25, 0.16), flank=(0.44, 0.37, 0.24), belly=(0.74, 0.66, 0.48),
    pattern="bands", pattern_col=(0.17, 0.14, 0.09), pattern_scale=1.3,
    head_col=(0.32, 0.27, 0.17), eye_r=0.014, eye_at=0.55, eye_up=0.6, teeth=12, tooth_len=0.0025,
    voxel=0.0055, max_tris=9000,
)

if __name__ == "__main__":
    tp.run(SPEC)
