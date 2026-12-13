"""
Procedural Cochleosaurus bohemicus (Late Carboniferous, Moscovian, ~310 Ma, Nýřany, Czech Republic;
an edopoid temnospondyl about 1.2-1.6 m long) for map colonies (Ground style).

A crocodile-like temnospondyl with a "spoon" skull: from above long and flat, widest at the
cheeks and narrowing only gently to a broad, rounded snout (length ~1.9x the rear width), small
dorsal orbits a little behind mid-skull, and a pair of short tabular horns at the rear corners of
the skull table pointing straight back past the occiput. Robust, slightly depressed trunk on
short sprawling legs that just lift the belly, and a tail ~0.4 of the length.
Dark olive-brown above with blotches, lighter flanks, pale belly.
Built with nh_car_tetrapod (Spine swapped locally) + nh_b2_carboniferous_tetra (horns).
Proportions and sources: tools/dossiers/animals/cochleosaurus_bohemicus.md.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/cochleosaurus_bohemicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Cochleosaurus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402
import nh_b2_carboniferous_tetra as ct  # noqa: E402


class Spine(tp.Spine):
    """Local spoon-shaped skull: broad rounded snout, near-parallel sides, flat; a broad neck."""

    def rx(self, s):
        p = self.sp
        if s < p.head_len:
            u = s / p.head_len
            w = p.head_w * (p.snout + (1.0 - p.snout) * min(u / 0.9, 1.0) ** 1.4)
            tip = min(s / (p.head_len * 0.09), 1.0)          # round nose in plan view
            return w * math.sqrt(1.0 - (1.0 - tip) ** 2)
        if s < self.s_neck:
            u = (s - p.head_len) / p.neck_len
            return p.head_w + (p.neck_r - p.head_w) * u * u * (3 - 2 * u)
        if s < self.s_trunk:   # trunk fullest at mid-length, not a straight tube
            u = (s - self.s_neck) / p.trunk_len
            return super().rx(s) * (0.92 + 0.12 * math.sin(math.pi * min(max(u, 0.0), 1.0)))
        return super().rx(s)

    def rz(self, s):
        p = self.sp
        if s < p.head_len:
            u = s / p.head_len
            tip = min(s / (p.head_len * 0.09), 1.0)
            return p.head_h * (0.6 + 0.4 * u ** 1.2) * (0.7 + 0.3 * math.sqrt(1.0 - (1.0 - tip) ** 2))
        if s < self.s_neck:
            u = (s - p.head_len) / p.neck_len
            return p.head_h * (1.0 - 0.12 * math.sin(math.pi * u)) + (super().rz(self.s_neck) - p.head_h) * u ** 3
        return super().rz(s)


tp.Spine = Spine

SPEC = tp.Spec(
    name="Cochleosaurus",
    # skull ~0.16 of total length, rear width ~0.53 of skull length, depth at the back ~0.24
    head_len=0.21, head_w=0.07, head_h=0.03, snout=0.45,
    neck_len=0.045, neck_r=0.046,
    trunk_len=0.50, trunk_r=0.066, trunk_h=0.76,
    tail_len=0.55, tail_r=0.044, tail_fin=1.35, tail_curve=0.1,
    leg_r=0.019, front=(0.06, 0.065), hind=(0.07, 0.07), foot=0.045, toes=5,
    back=(0.24, 0.22, 0.16), flank=(0.46, 0.44, 0.32), belly=(0.76, 0.72, 0.58),
    pattern="blotches", pattern_col=(0.15, 0.14, 0.10), pattern_scale=1.4,
    head_col=(0.26, 0.25, 0.18), iris=(0.62, 0.50, 0.20), eye_r=0.009, eye_at=0.62, eye_up=0.92, teeth=16, tooth_len=0.005,
    voxel=0.0055, max_tris=10000,
)

# tabular horns: short, at the rear corners of the skull table, pointing straight back
FUSED = [ct.tabular_horns(0.04, 0.010, at=0.9, out=0.55, up=0.95, spread=0.08)]
PAINT = [ct.far_colour((0.40, 0.37, 0.28), dist=1.2, s_range=(0.0, 0.2))]

if __name__ == "__main__":
    ct.run(SPEC, fused=FUSED, paint=PAINT)
