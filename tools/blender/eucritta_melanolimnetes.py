"""
Procedural Eucritta melanolimnetes (Early Carboniferous of East Kirkton, Scotland, a small baphetoid stem tetrapod about 25-30 cm long, the "creature from the black lagoon") for map colonies (Ground style).

A small, slender stem tetrapod mixing fish-like and amphibian features: a short, blunt head
with very large eyes set far forward (its huge keyhole-shaped orbits), a small body, thin
sprawling legs and a long tapering tail; dark grey-green and mottled with a paler belly.
Built with nh_car_tetrapod. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/eucritta_melanolimnetes.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Eucritta.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_tetrapod as tp  # noqa: E402
import nh_b2_carboniferous_tetra as ct  # noqa: E402
from mathutils import Vector  # noqa: E402

# Proportions (tools/dossiers/animals/eucritta_melanolimnetes.md): skull broad and short with a
# rounded snout (width ~0.85 of its length, Commons "Eucritta skull diagram"), ~0.17 of the total
# length; large orbits close together, dorsolateral at mid-skull, with a short anterior notch
# (baphetid-like keyhole); short squat trunk; femur 0.45 of the skull, so fairly long limbs.


class Spine(tp.Spine):
    """Local head: broad, flat, round-snouted (parabolic from above), then a short neck."""

    def rx(self, s):
        p = self.sp
        if s < p.head_len:
            u = min(s / (p.head_len * 0.9), 1.0)
            return p.head_w * (0.50 + 0.50 * math.sin(0.5 * math.pi * u) ** 0.8)
        if s < p.head_len + p.neck_len:
            u = (s - p.head_len) / p.neck_len
            return p.head_w + (p.neck_r - p.head_w) * u * u * (3 - 2 * u)
        if s < self.s_trunk:  # trunk fullest at mid-length
            u = (s - self.s_neck) / p.trunk_len
            return super().rx(s) * (0.92 + 0.14 * math.sin(math.pi * min(max(u, 0.0), 1.0)))
        return super().rx(s)

    def rz(self, s):
        p = self.sp
        if s < p.head_len:
            u = min(s / (p.head_len * 0.9), 1.0)
            return p.head_h * (0.45 + 0.55 * u ** 0.8)
        return super().rz(s)


SOCKET = (0.08, 0.08, 0.06)


def keyholes(sp, spine):
    """Short dark anterior notch in front of each orbit (baphetid-like keyhole)."""
    out = []
    s_eye = sp.head_len * sp.eye_at
    for sx in (-1, 1):
        pts, radii = [], []
        for k in range(5):
            t = k / 4
            s = s_eye - sp.head_len * 0.10 * t
            q = spine.at(s)
            rz, rx = spine.rz(s), spine.rx(s)
            ang = math.radians(50 + 6 * t)
            pts.append(Vector((q.x + sx * rx * math.cos(ang) * 1.05, q.y, q.z + rz * math.sin(ang) * 1.05)))
            radii.append(sp.eye_r * (0.8 - 0.6 * t))
        radii[-1] = 0.0015
        out.append((nh.tube(pts, radii, sides=6, scale_xy=(1.0, 0.45)), SOCKET))
    return out


SPEC = tp.Spec(
    name="Eucritta",
    head_len=0.145, head_w=0.080, head_h=0.040, snout=0.55,
    neck_len=0.03, neck_r=0.070,
    trunk_len=0.27, trunk_r=0.062, trunk_h=0.75,
    tail_len=0.46, tail_r=0.040, tail_fin=1.4, tail_curve=0.14,
    leg_r=0.016, front=(0.065, 0.06), hind=(0.077, 0.07), foot=0.045, toes=5,
    back=(0.30, 0.31, 0.20), flank=(0.44, 0.45, 0.28), belly=(0.74, 0.72, 0.52),
    pattern="blotches", pattern_col=(0.12, 0.12, 0.08), pattern_scale=0.8,
    head_col=(0.30, 0.31, 0.21), iris=(0.80, 0.70, 0.25), eye_r=0.018, eye_at=0.50, eye_up=0.75, teeth=8,
    tooth_len=0.003, voxel=0.0045, max_tris=8000,
    extra=[keyholes],
)

if __name__ == "__main__":
    tp.Spine = Spine  # local head, only while this script runs
    ct.run(SPEC)
