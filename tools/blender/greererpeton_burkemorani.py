"""
Procedural Greererpeton burkemorani (Early Carboniferous of West Virginia, a colosteid stem tetrapod about 1.5 m long) for map colonies (Swim style).

A long, eel-like aquatic tetrapod with about 40 trunk vertebrae: a flat, broad head with
lateral-line grooves, a very long low body, tiny limbs folded against the flanks and a deep,
finned swimming tail; olive-grey back, a pale lateral line and a yellowish belly.
Built with nh_car_tetrapod (+ nh_b2_carboniferous_tetra for head lateral-line grooves).
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/greererpeton_burkemorani.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Greererpeton.fbx
"""

import math

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402
import nh_b2_carboniferous_tetra as ct  # noqa: E402
import nh_model as nh  # noqa: E402


class Spine(tp.Spine):
    """Local colosteid shape: a broad, flat, round-snouted head; a long trunk fullest at
    mid-length (not a straight tube) and a gentle swimming S-wave along body and tail."""

    WAVE = 0.035

    def __init__(self, sp):
        super().__init__(sp)
        for i, s in enumerate(self.s):
            if s > sp.head_len:
                u = (s - sp.head_len) / (self.s_end - sp.head_len)
                self.pts[i].x += self.WAVE * math.sin(u * 2.2 * math.pi - 0.3) * min(u * 4.0, 1.0) * (0.5 + 0.8 * u)

    def rx(self, s):
        p = self.sp
        if s < p.head_len:
            u = min(s / (p.head_len * 0.9), 1.0)
            return p.head_w * (0.18 + 0.82 * math.sqrt(1.0 - (1.0 - u) ** 2.2))
        if s < self.s_neck:
            u = (s - p.head_len) / p.neck_len
            return p.head_w + (p.neck_r - p.head_w) * u * u * (3 - 2 * u)
        if s < self.s_trunk:
            u = (s - self.s_neck) / p.trunk_len
            k = 0.86 + 0.18 * math.sin(math.pi * min(max(u * 0.85 + 0.1, 0.0), 1.0))
            r = p.trunk_r * k
            if u < 0.08:
                r = p.neck_r + (r - p.neck_r) * nh.smoothstep(0.0, 0.08, u)
            return r
        u = min((s - self.s_trunk) / p.tail_len, 1.0)
        r0 = p.trunk_r * (0.86 + 0.18 * math.sin(math.pi * 0.95))
        return max(0.002, (r0 + (p.tail_r - r0) * nh.smoothstep(0.0, 0.15, u)) * (1 - u) ** 0.9)

    def rz(self, s):
        p = self.sp
        if s < p.head_len:
            u = min(s / (p.head_len * 0.9), 1.0)
            return p.head_h * (0.45 + 0.55 * u ** 0.8)
        s1 = self.s_neck + p.trunk_len * 0.15     # neck blends smoothly from the flat skull
        if s < s1:
            u = (s - p.head_len) / (s1 - p.head_len)
            return p.head_h + (super().rz(s1) - p.head_h) * u * u * (3 - 2 * u)
        return super().rz(s)


tp.Spine = Spine

SPEC = tp.Spec(
    name="Greererpeton",
    head_len=0.20, head_w=0.064, head_h=0.028, snout=0.6,
    neck_len=0.03, neck_r=0.056,
    trunk_len=0.77, trunk_r=0.066, trunk_h=0.82,
    tail_len=0.58, tail_r=0.042, tail_fin=1.35, tail_curve=0.12,
    leg_r=0.011, front=(0.042, 0.036), hind=(0.046, 0.04), foot=0.026, toes=5, swim=True,
    back=(0.27, 0.29, 0.22), flank=(0.42, 0.43, 0.32), belly=(0.86, 0.76, 0.40),
    pattern="none", pattern_col=(0.18, 0.19, 0.14),
    head_col=(0.29, 0.30, 0.23), eye_r=0.011, eye_at=0.45, eye_up=0.85, teeth=10, tooth_len=0.005,
    lateral_line=True, voxel=0.0055, max_tris=9000,
)


def head_grooves(base, sp, spine):
    """Dark lateral-line canal grooves on the skull roof (an arc from snout past each eye)."""
    def paint(co, n):
        c = base(co, n)
        s, p, _d = spine.nearest(co)
        if s < sp.head_len * 1.05:
            u = s / sp.head_len
            side = (co.x - p.x) / max(spine.rx(s), 1e-3)
            up = (co.z - p.z) / max(spine.rz(s), 1e-3)
            if up > 0.2:
                for target in (0.35 + 0.25 * u, 0.75):
                    if abs(abs(side) - target) < 0.04:
                        c = nh.lerp(c, (0.12, 0.12, 0.09), 0.8)
        # thin dark segment lines across the long body (vertebral myomeres hint)
        if spine.s_neck < s < spine.s_trunk and n.z > -0.2:
            ph = ((s - spine.s_neck) / (sp.trunk_len / 40)) % 1.0
            if ph < 0.12:
                c = tuple(x * 0.85 for x in c)
        return c
    return paint


if __name__ == "__main__":
    ct.run(SPEC, fused=[ct.tail_fin(0.04, below=0.7, start=0.08, end=0.99, peak=0.5)], paint=[head_grooves])
