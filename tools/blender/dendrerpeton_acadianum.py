"""
Procedural Dendrerpeton acadianum (Late Carboniferous of Joggins, Nova Scotia, a temnospondyl amphibian about 1 m long, found inside fossil tree stumps) for map colonies (Ground style).

A salamander / small-crocodile-like temnospondyl: a broad, flat, parabolic skull with big eyes
set well back and a dark otic notch at each rear corner of the skull, a stout trunk, sturdy
sprawling legs and a medium tail; brown-olive with darker blotches and a pale belly.
Built with nh_car_tetrapod (+ nh_b2_carboniferous_tetra for the skull table and otic notch).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dendrerpeton_acadianum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Dendrerpeton.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402

import nh_car_tetrapod as tp  # noqa: E402
import nh_b2_carboniferous_tetra as ct  # noqa: E402


class Spine(tp.Spine):
    """Local dendrerpetid shape: a broad parabolic skull with a rounded snout (plan width
    ~0.85 of skull length, Holmes et al. 1998), a low flat skull roof, a short broad neck,
    a stout trunk fullest at mid-length (egg cross-section, not a tube) and a tail that is
    round at the root and only gently compressed towards the tip."""

    WAVE = 0.022

    def __init__(self, sp):
        super().__init__(sp)
        for i, s in enumerate(self.s):     # a gentle walking S-bend of trunk and tail
            if s > sp.head_len + sp.neck_len:
                u = (s - sp.head_len - sp.neck_len) / (self.s_end - sp.head_len - sp.neck_len)
                self.pts[i].x += self.WAVE * math.sin(u * 1.6 * math.pi) * min(u * 5.0, 1.0)

    def rx(self, s):
        p = self.sp
        if s < p.head_len:
            u = min(s / (p.head_len * 0.9), 1.0)
            w = p.head_w * (p.snout + (1.0 - p.snout) * u ** 0.6)   # parabolic plan, widest at the back
            tip = min(s / (p.head_len * 0.1), 1.0)            # round nose in plan view
            return w * math.sqrt(1.0 - (1.0 - tip) ** 2)
        if s < self.s_neck:
            u = (s - p.head_len) / p.neck_len
            return p.head_w + (p.neck_r - p.head_w) * u * u * (3 - 2 * u)
        if s < self.s_trunk:
            u = (s - self.s_neck) / p.trunk_len
            r = p.trunk_r * (0.82 + 0.22 * math.sin(math.pi * min(max(u * 0.9 + 0.05, 0.0), 1.0)))
            if u < 0.12:
                r = p.neck_r + (r - p.neck_r) * (u / 0.12) ** 0.7
            if u > 0.85:
                r0 = p.trunk_r * (0.82 + 0.22 * math.sin(math.pi * 0.815))
                k = (u - 0.85) / 0.15
                r = r0 + (p.tail_r * 1.15 - r0) * k * k * (3 - 2 * k)
            return r
        u = min((s - self.s_trunk) / p.tail_len, 1.0)
        return max(0.0015, p.tail_r * 1.15 * (1.0 - u) ** 1.1)

    def rz(self, s):
        p = self.sp
        if s < p.head_len:
            u = s / p.head_len
            tip = min(s / (p.head_len * 0.1), 1.0)
            return p.head_h * (0.7 + 0.3 * u ** 0.9) * (0.8 + 0.2 * math.sqrt(1.0 - (1.0 - tip) ** 2))
        s1 = self.s_neck + p.trunk_len * 0.2
        if s < s1:
            u = (s - p.head_len) / (s1 - p.head_len)
            return p.head_h + (self.rx(s1) * p.trunk_h - p.head_h) * u * u * (3 - 2 * u)
        if s < self.s_trunk:
            return self.rx(s) * p.trunk_h
        u = min((s - self.s_trunk) / p.tail_len, 1.0)
        return self.rx(s) * (p.trunk_h + (p.tail_fin - p.trunk_h) * min(u * 2.0, 1.0))


tp.Spine = Spine
_details = tp.details


def _details_four_fingers(sp, spine, tree):
    """Temnospondyl hands have four fingers (feet five): drop the outermost front toe."""
    out = _details(sp, spine, tree)
    n = sp.toes
    drop = set()
    for leg in (0, 1):                      # legs() yields the two front legs first
        k = (n - 1) if leg == 1 else 0      # the outer toe on each side
        i = (leg * n + k) * 2
        drop.update((i, i + 1))
    return [x for j, x in enumerate(out) if j not in drop]


tp.details = _details_four_fingers

SPEC = tp.Spec(
    name="Dendrerpeton",
    # skull ~0.19 of total length; width ~0.85 of skull length; low skull (depth ~0.3 of length)
    head_len=0.2, head_w=0.095, head_h=0.033, snout=0.42,
    neck_len=0.03, neck_r=0.056,
    trunk_len=0.37, trunk_r=0.08, trunk_h=0.74,
    tail_len=0.40, tail_r=0.042, tail_fin=1.15, tail_curve=0.1,
    leg_r=0.022, front=(0.085, 0.085), hind=(0.095, 0.09), foot=0.048, toes=5,
    back=(0.30, 0.26, 0.14), flank=(0.46, 0.40, 0.22), belly=(0.84, 0.78, 0.58),
    pattern="blotches", pattern_col=(0.11, 0.09, 0.04), pattern_scale=0.8,
    head_col=(0.33, 0.29, 0.16), eye_r=0.014, eye_at=0.55, eye_up=0.55, teeth=14, tooth_len=0.0032,
    voxel=0.005, max_tris=9000,
)

FUSED = []
PAINT = [ct.otic_notch(col=(0.08, 0.06, 0.03), at=0.92, width=0.3, out=0.6)]

if __name__ == "__main__":
    ct.run(SPEC, fused=FUSED, paint=PAINT)
