"""
Procedural Hoplitomeryx matthei (Late Miocene island of Gargano, Italy) for map
colonies: the "prongdeer", a small island ruminant.

A roe-deer-sized ruminant with five horns - one long horn up the middle of the
nose and a pair of horns above each eye - and long sabre-like upper canines
like a musk deer. Russet brown coat, pale belly.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hoplitomeryx_matthei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HoplitomeryxMatthei.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402
from mathutils import Vector  # noqa: E402


def big_ears(b, L):
    """Broad leaf-shaped ears set behind the horns and angled out and back, as in duikers and
    musk deer (the builder's upright "point" ears hid inside the orbital horns)."""
    s = L.s
    e = 0.15
    hr, HL = s.head_r, s.head_len
    for sx in (-1, 1):
        base = Vector(L.h(0.06, sx * hr[0] / HL * 0.85, hr[1] / HL * 0.55))
        d = Vector((sx * 0.75, 0.40, 0.75)).normalized()
        rot = Vector((0, 0, 1)).rotation_difference(d).to_matrix()
        ear = nh.ellipsoid(tuple(base + d * e * 0.5), (e * 0.24, e * 0.08, e * 0.68), subdivisions=3, rotation=rot,
                           deform=lambda n: 1.0 - 0.6 * max(0.0, n.z))
        b.add(ear, s.coat)


def body_shape(b, L):
    """Arch the loins and round the rump off (the builder's trunk is a level tube with a blunt
    end that read as a box from above), and deepen the brisket ahead of a tucked flank."""
    big_ears(b, L)
    s = L.s
    gy, gz = s.girth
    yl = L.yh * 0.45
    b.add(nh.ellipsoid((0, yl, L.axis_z(yl) + gz * 0.12), (gy * 0.92, s.length * 0.48, gz * 0.85), subdivisions=3),
          s.coat)
    b.add(nh.ellipsoid((0, L.yh + gy * 0.12, L.zh - gz * 0.15), (gy * 0.85, gy * 0.80, gz * 0.90), subdivisions=3),
          s.coat)
    b.add(nh.ellipsoid((0, L.ys - gy * 0.05, L.zf - gz * 0.35), (gy * 0.80, gy * 1.0, gz * 0.80), subdivisions=3),
          s.coat)

SPEC = q.Spec(
    name="HoplitomeryxMatthei",
    # roe-deer-sized but robust island ruminant (~30-44 kg): deep compact trunk, legs a bit
    # shorter and stouter than a roe deer's ("low gear" island limbs), duiker-like short head
    leg_f=0.37, leg_h=0.44, length=0.50, girth=(0.13, 0.17), belly=1.0,
    leg_r=(0.035, 0.037), leg_taper=0.52, foot="hoof", foot_r=0.9, stride=0.10,
    neck_len=0.20, neck_angle=42, neck_r=(0.105, 0.072),
    head_len=0.24, head_r=(0.064, 0.070), snout_r=(0.028, 0.035), head_pitch=40,
    eye_t=0.36, eye_u=0.30, eye_r=0.017,
    ears="none", extra=body_shape,
    tail_len=0.07, tail_r=0.022, tail_droop=0.85,
    # five horns (Leinders 1984; Antón and Simeonovski restorations): one tall unpaired horn on
    # the back of the nasals just in front of the eyes, a long pair above the orbits swept up and
    # back, and a short pair on the lateral orbital rims pointing outward
    horns=[dict(material="bone", t=0.44, s=0, u=0.25, len=0.21, r=0.018, dir=(0, 0.25, 1), bend=(0, 0.35, 0),
                tip=0.004, color=(0.40, 0.36, 0.32))]
          + [dict(material="bone", t=0.30, s=sx * 0.17, u=0.22, len=0.22, r=0.017, dir=(sx * 0.30, 0.55, 1),
                  bend=(0, 0.3, 0), tip=0.004, color=(0.40, 0.36, 0.32)) for sx in (-1, 1)]
          + [dict(material="bone", t=0.34, s=sx * 0.27, u=0.06, len=0.08, r=0.012, dir=(sx * 1.0, 0.35, 0.6),
                  tip=0.003, color=(0.40, 0.36, 0.32)) for sx in (-1, 1)],
    # sabre-like upper canines, just showing below the lip as in the musk deer
    tusks=[dict(t=0.70, s=sx * 0.06, u=-0.10, dir=(sx * 0.1, 0.15, -1), len=0.045, r=0.006, tip=0.0015,
                bend=(0, 0.35, 0)) for sx in (-1, 1)],
    # coat colour inferred (grey-brown like duikers / musk deer; restorations vary)
    coat=(0.50, 0.39, 0.26), dark=(0.30, 0.23, 0.15), pale=(0.84, 0.78, 0.66), leg_col=(0.36, 0.28, 0.19),
    shag=0.0015, voxel=0.011, max_tris=3400,
)

if __name__ == "__main__":
    q.main(SPEC)
