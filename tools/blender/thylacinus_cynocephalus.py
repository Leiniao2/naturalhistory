"""
Procedural thylacine or Tasmanian tiger (Thylacinus cynocephalus, Pleistocene
to 1936; Australia, New Guinea and Tasmania) for map colonies.

The largest recent marsupial predator, about 1-1.3 m long plus a 50 cm tail: a
dog-like head that could gape very wide, rounded upright ears, a long body on
fairly short legs and a stiff, thick-based tail tapering like a kangaroo's.
Short sandy-brown fur with 13-21 dark stripes across the back and rump.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/thylacinus_cynocephalus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ThylacinusCynocephalus.fbx
"""

import math  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


def nose(mb, L, surf, size=0.022, col=(0.05, 0.04, 0.04)):
    """Dark nose pad at the tip of the muzzle."""
    p, _n = surf.hit(L.h(0.8, 0, 0.02), L.F)
    mb.add(nh.ellipsoid(tuple(p), (size, size * 0.72, size * 0.72), subdivisions=2), col)


def stripes(color, n_bands=11):
    """Thylacine bands: 11 dark-brown stripes (real animals 13-19; fewer and wider so the
    voxel mesh (0.014) can hold them without aliasing into blotches) from mid-back over the rump to the tail
    base, each running from the spine down to mid-flank, the front ones shorter and fainter."""
    def f(co, nrm, c, s):
        L = q.Layout(s)
        y0 = L.ys + (L.yh - L.ys) * 0.35
        y1 = L.yh + s.girth[0] * 1.6
        if not (y0 <= co.y <= y1) or nrm.z < -0.3:
            return c
        u = (co.y - y0) / (y1 - y0)                     # 0 front .. 1 tail base
        ph = (u * n_bands) % 1.0
        band = 1.0 - nh.smoothstep(0.16, 0.26, abs(ph - 0.5))
        top = max(co.z, L.axis_z(co.y) + s.girth[1] * 0.2)
        reach = s.girth[1] * (0.7 + 0.7 * u)            # how far down the flank the band runs
        down = 1.0 - nh.smoothstep(reach * 0.75, reach, top - co.z)
        fade = 0.55 + 0.45 * nh.smoothstep(0.0, 0.3, u)
        return nh.lerp(c, color, band * down * fade)
    return f


SPEC = q.Spec(
    name="ThylacinusCynocephalus",
    leg_f=0.38, leg_h=0.40, length=0.78, girth=(0.13, 0.17), belly=0.85,
    leg_r=(0.045, 0.055), leg_taper=0.6, foot="paw", stride=0.13,
    neck_len=0.20, neck_angle=22, neck_r=(0.12, 0.11),
    head_len=0.28, head_r=(0.105, 0.095), snout_r=(0.042, 0.046), head_pitch=10, cranium=1.15, jaw=1.1,
    eye_t=0.40, eye_u=0.40,
    ears="point", ear_size=0.085,   # short erect ears, rounded tips
    tail_len=0.55, tail_r=0.065, tail_droop=0.5,   # stiff, thick-based, held low
    # sandy grey-brown (linear values), creamy belly
    coat=(0.54, 0.42, 0.26), dark=(0.40, 0.30, 0.18), pale=(0.74, 0.66, 0.50),
    # 15-20 narrow dark-brown bands from mid-back over the rump onto the tail base
    pattern=stripes((0.06, 0.04, 0.022)),
    extra_details=nose,
    shag=0.004, voxel=0.014,
)

if __name__ == "__main__":
    q.main(SPEC)
