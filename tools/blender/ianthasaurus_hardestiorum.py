"""
Procedural Ianthasaurus hardestiorum (Late Carboniferous of Garnett, Kansas, a small edaphosaurid synapsid about 70 cm long) for map colonies (Ground style).

A small, lizard-like sail-backed synapsid: a small, short head, a low-slung body on sprawling
legs and a long tail, carrying a tall dorsal sail of elongated neural spines, each studded with
short knobby crossbars; the sail web is a translucent-looking reddish ochre between dark spines,
the body brown.
Built with nh_car_tetrapod (+ nh_b2_carboniferous_tetra for the sail).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ianthasaurus_hardestiorum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Ianthasaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402
import nh_b2_carboniferous_tetra as ct  # noqa: E402
import math  # noqa: E402


class Spine(tp.Spine):
    """Local early-edaphosaurid shape (not salamander-like): a short, deep, lizard-like skull
    (depth ~0.5 of skull length at the back, Kenomagnathus fig. 4 skull drawings) with a
    rounded snout and a visible neck; a light barrel trunk fullest at mid-length (egg section)
    and a long, round, evenly tapering tail."""

    def __init__(self, sp):
        super().__init__(sp)
        for i, s in enumerate(self.s):      # head held up on a short rising neck
            if s < sp.head_len + sp.neck_len * 2:
                u = 1.0 - s / (sp.head_len + sp.neck_len * 2)
                self.pts[i].z += 0.025 * (u * u * (3 - 2 * u))

    def rx(self, s):
        p = self.sp
        if s < p.head_len:
            u = min(s / (p.head_len * 0.85), 1.0)
            w = p.head_w * (p.snout + (1.0 - p.snout) * u ** 0.7)
            tip = min(s / (p.head_len * 0.12), 1.0)
            return w * math.sqrt(1.0 - (1.0 - tip) ** 2)
        if s < self.s_neck:
            u = (s - p.head_len) / p.neck_len
            return p.head_w + (p.neck_r - p.head_w) * u * u * (3 - 2 * u)
        if s < self.s_trunk:
            u = (s - self.s_neck) / p.trunk_len
            r = p.trunk_r * (0.8 + 0.24 * math.sin(math.pi * min(max(u * 0.9 + 0.05, 0.0), 1.0)))
            if u < 0.15:
                r = p.neck_r + (r - p.neck_r) * (u / 0.15) ** 0.7
            if u > 0.85:
                r0 = p.trunk_r * (0.8 + 0.24 * math.sin(math.pi * 0.815))
                k = (u - 0.85) / 0.15
                r = r0 + (p.tail_r - r0) * k * k * (3 - 2 * k)
            return r
        u = min((s - self.s_trunk) / p.tail_len, 1.0)
        return max(0.0012, p.tail_r * (1.0 - u) ** 1.1)

    def rz(self, s):
        p = self.sp
        if s < p.head_len:
            u = s / p.head_len
            tip = min(s / (p.head_len * 0.12), 1.0)
            return p.head_h * (0.5 + 0.5 * math.sqrt(u)) * (0.75 + 0.25 * math.sqrt(1.0 - (1.0 - tip) ** 2))
        if s < self.s_neck:
            u = (s - p.head_len) / p.neck_len
            return p.head_h + (p.neck_r * 1.05 - p.head_h) * u * u * (3 - 2 * u)
        if s < self.s_trunk:
            u = (s - self.s_neck) / p.trunk_len
            k = p.trunk_h if u > 0.15 else 1.05 + (p.trunk_h - 1.05) * (u / 0.15)
            return self.rx(s) * k
        return self.rx(s) * p.tail_fin


tp.Spine = Spine

SPEC = tp.Spec(
    name="Ianthasaurus",
    head_len=0.115, head_w=0.038, head_h=0.047, snout=0.45,
    neck_len=0.05, neck_r=0.03,
    trunk_len=0.38, trunk_r=0.056, trunk_h=1.05,
    tail_len=0.62, tail_r=0.032, tail_fin=1.1, tail_curve=0.14,
    leg_r=0.0125, front=(0.075, 0.08), hind=(0.085, 0.085), foot=0.042, toes=5,
    back=(0.30, 0.21, 0.13), flank=(0.44, 0.32, 0.20), belly=(0.76, 0.64, 0.46),
    pattern="spots", pattern_col=(0.20, 0.13, 0.08), pattern_scale=1.0,
    head_col=(0.34, 0.24, 0.15), eye_r=0.011, eye_at=0.6, eye_up=0.45, teeth=6, tooth_len=0.0025,
    voxel=0.0045, max_tris=8000,
)

SPEC.extra.append(ct.dorsal_sail(-0.05, 1.0, 0.22, n=20, spine_r=0.0042,
                                 spine_col=(0.16, 0.10, 0.06), sail_col=(0.80, 0.40, 0.17),
                                 edge_col=(0.62, 0.26, 0.12), crossbars=3, bar_col=(0.20, 0.12, 0.07)))

if __name__ == "__main__":
    ct.run(SPEC)
