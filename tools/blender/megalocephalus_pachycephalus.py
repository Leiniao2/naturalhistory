"""
Procedural Megalocephalus pachycephalus (Late Carboniferous of England, a baphetid early tetrapod
about 1.5-2 m long) for map colonies (Ground style): an enormous, broad, flat, crocodile-like
skull with big fangs and the baphetid keyhole-shaped orbits, a heavy low trunk on short
sprawling legs and a moderately long tail; grey-brown with dark spots and a yellowish belly.
Pivot on the ground. Built with nh_car_tetrapod (head swapped locally). Faces -Y.

Proportions (tools/dossiers/animals/megalocephalus_pachycephalus.md): skull ~30 cm on a
~1.5-1.8 m animal (~0.2 L); from above a long parabolic triangle, width at the back ~0.75 of its
length (Megalocephalus.jpg skull drawing), flat (depth at the back ~0.3 of the length); orbits
dorsolateral at ~0.55 of the skull, each drawn forward into a keyhole-shaped antorbital notch.

Usage:
  blender --background --python tools/blender/megalocephalus_pachycephalus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Megalocephalus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_tetrapod as tp  # noqa: E402
from mathutils import Vector  # noqa: E402


class Spine(tp.Spine):
    """Local head: a flat parabolic wedge (crocodile-like from above) stepping in to the neck."""

    def rx(self, s):
        p = self.sp
        if s < p.head_len:
            u = min(s / (p.head_len * 0.93), 1.0)
            return p.head_w * (0.22 + 0.78 * u ** 0.75)
        if s < p.head_len + p.neck_len:
            u = (s - p.head_len) / p.neck_len
            return p.head_w + (p.neck_r - p.head_w) * u * u * (3 - 2 * u)
        if s < self.s_trunk:  # trunk fullest at mid-length, not a straight tube
            u = (s - self.s_neck) / p.trunk_len
            return super().rx(s) * (0.92 + 0.12 * math.sin(math.pi * min(max(u, 0.0), 1.0)))
        return super().rx(s)

    def rz(self, s):
        p = self.sp
        if s < p.head_len:
            u = min(s / (p.head_len * 0.93), 1.0)
            return p.head_h * (0.45 + 0.55 * u ** 1.1)
        return super().rz(s)


tp.Spine = Spine

SOCKET = (0.09, 0.08, 0.06)


def keyholes(sp, spine):
    """The baphetid keyhole orbit: a dark, narrowing notch running forward from each eye."""
    from mathutils.bvhtree import BVHTree  # noqa: F401
    out = []
    s_eye = sp.head_len * sp.eye_at
    for sx in (-1, 1):
        pts, radii = [], []
        for k in range(7):
            t = k / 6
            s = s_eye - sp.head_len * 0.16 * t
            q = spine.at(s)
            rz, rx = spine.rz(s), spine.rx(s)
            ang = math.radians(52 + 6 * t)        # dorsolateral, on the skull roof edge
            p = Vector((q.x + sx * rx * math.cos(ang) * 1.07, q.y, q.z + rz * math.sin(ang) * 1.07))
            pts.append(p)
            radii.append(sp.eye_r * (0.85 - 0.6 * t))
        radii[-1] = 0.0015
        out.append((nh.tube(pts, radii, sides=6, scale_xy=(1.0, 0.45)), SOCKET))
    return out


SPEC = tp.Spec(
    name="Megalocephalus",
    head_len=0.25, head_w=0.095, head_h=0.042, snout=0.3,
    neck_len=0.06, neck_r=0.082,
    trunk_len=0.50, trunk_r=0.076, trunk_h=0.84,
    tail_len=0.47, tail_r=0.042, tail_fin=1.35, tail_curve=0.12,
    leg_r=0.018, front=(0.06, 0.055), hind=(0.07, 0.06), foot=0.045,
    back=(0.30, 0.29, 0.24), flank=(0.44, 0.42, 0.34), belly=(0.80, 0.74, 0.50),
    pattern="spots", pattern_col=(0.12, 0.11, 0.09), pattern_scale=1.4,
    head_col=(0.34, 0.32, 0.26), iris=(0.80, 0.70, 0.20), eye_r=0.014, eye_at=0.56, eye_up=0.78,
    teeth=14, tooth_len=0.010,
    voxel=0.0055, max_tris=10000,
    extra=[keyholes],
)

if __name__ == "__main__":
    tp.run(SPEC)
