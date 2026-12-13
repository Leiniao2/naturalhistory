"""
Procedural Desmatodon hesperis (Late Carboniferous, Kasimovian ~307-304 Ma, Sangre de Cristo
Formation of Colorado; the oldest known diadectid, among the first plant-eating land vertebrates)
for map colonies (Ground style).

Known mostly from skulls, jaws and teeth; the body follows its later relative Diadectes
(tools/dossiers/animals/desmatodon_hesperis.md): a short, deep, blunt head (as deep as it is wide,
large orbits high on the side, deep lower jaw), a neck as thick as the skull, a broad barrel-shaped
trunk fullest at mid-length and highest over the hips, short massive sprawling legs and a thick
tail ~0.38 of the length. Olive-brown with darker spots and a pale belly (colour inferred).
Built with nh_car_tetrapod (Spine swapped locally). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/desmatodon_hesperis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Desmatodon.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402


class Spine(tp.Spine):
    """Local diadectid shape: a deep blunt box-free head, thick neck, barrel trunk."""

    def rx(self, s):
        p = self.sp
        if s < p.head_len:
            u = s / p.head_len
            w = p.head_w * (p.snout + (1.0 - p.snout) * min(u / 0.8, 1.0) ** 0.8)
            tip = min(s / (p.head_len * 0.16), 1.0)          # blunt, rounded muzzle
            return w * math.sqrt(1.0 - (1.0 - tip) ** 2)
        if s < self.s_neck:
            u = (s - p.head_len) / p.neck_len
            return p.head_w + (p.neck_r - p.head_w) * u
        if s < self.s_trunk:   # barrel: fullest at mid-trunk
            u = (s - self.s_neck) / p.trunk_len
            k = 0.62 + 0.38 * math.sin(math.pi * min(max(u * 0.9 + 0.08, 0.0), 1.0)) ** 0.7
            r0 = p.neck_r + (p.trunk_r * k - p.neck_r) * min(u / 0.18, 1.0) if u < 0.18 else p.trunk_r * k
            return r0
        u = (s - self.s_trunk) / p.tail_len    # thick tail root, tapering evenly to a point
        r_end = p.trunk_r * (0.62 + 0.38 * math.sin(math.pi * 0.98) ** 0.7)
        r = r_end + (p.tail_r - r_end) * nh_s(u, 0.0, 0.2)
        return max(0.002, r * (1 - u) ** 1.1)

    def rz(self, s):
        p = self.sp
        if s < p.head_len:
            u = s / p.head_len
            tip = min(s / (p.head_len * 0.2), 1.0)
            return p.head_h * (0.72 + 0.28 * u) * (0.7 + 0.3 * math.sqrt(1.0 - (1.0 - tip) ** 2))
        if s < self.s_neck:
            u = (s - p.head_len) / p.neck_len
            return p.head_h + (p.neck_r * 0.95 - p.head_h) * u
        if s < self.s_trunk:
            u = (s - self.s_neck) / p.trunk_len
            return self.rx(s) * p.trunk_h * (0.92 + 0.12 * u)   # back highest over the hips
        return self.rx(s) * p.tail_fin


def nh_s(x, a, b):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


tp.Spine = Spine

SPEC = tp.Spec(
    name="Desmatodon",
    # skull ~0.15 of length, width ~0.75 and depth ~0.6 of its length; tail ~0.38
    head_len=0.14, head_w=0.068, head_h=0.064, snout=0.7,
    neck_len=0.045, neck_r=0.072,
    trunk_len=0.47, trunk_r=0.118, trunk_h=0.82,
    tail_len=0.41, tail_r=0.07, tail_fin=1.05, tail_curve=0.08,
    leg_r=0.035, front=(0.08, 0.10), hind=(0.09, 0.105), foot=0.05, body_z=0.12,
    back=(0.34, 0.27, 0.18), flank=(0.50, 0.41, 0.28), belly=(0.80, 0.72, 0.56),
    pattern="spots", pattern_col=(0.20, 0.15, 0.10), pattern_scale=1.2,
    head_col=(0.38, 0.30, 0.20), iris=(0.72, 0.50, 0.18), eye_r=0.014, eye_at=0.56, eye_up=0.45,
    teeth=0,
    voxel=0.006, max_tris=10000,
)

if __name__ == "__main__":
    tp.run(SPEC)
