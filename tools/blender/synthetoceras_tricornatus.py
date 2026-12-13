"""
Procedural Synthetoceras tricornatus (Late Miocene of North America) for map
colonies: the largest protoceratid, a deer-like relative of camels.

A long-legged, deer-sized browser. Males bore a pair of horns curving up behind
the eyes and one long nose horn that forked into a Y at the tip. Sandy brown
coat, pale belly.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/synthetoceras_tricornatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SynthetocerasTricornatus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402

NOSE = dict(t=0.80, u=0.05, len=0.28, r=0.032, dir=(0, -0.12, 1), tip=0.022)


def fork(mb, L, surf):
    """The male's rostral horn: a stout bony stem rising from the nasals just behind the nostrils,
    splitting into a transverse Y (seen as a V from the front; AMNH and UF skulls, Anton)."""
    o = q.Vector(L.h(NOSE["t"], 0, NOSE["u"]))
    p, n = surf.near(o)
    o = p - n * NOSE["r"] * 0.4
    base, tipc = q.horn_colours(L.s, dict(material="bone", color=HORN_COL))
    top = q.tube_tip(o, NOSE["dir"], NOSE["len"])
    mb.add(q.bent_tube(o, NOSE["dir"], NOSE["len"], NOSE["r"], tip_r=NOSE["tip"]),
           nh.horn_gradient(o, top, base, nh.lerp(base, tipc, 0.6)), alpha=nh.IVORY_ALPHA)
    mid = nh.lerp(base, tipc, 0.6)
    for sx in (-1, 1):
        d = (sx * 0.5, -0.10, 1)
        arm = q.bent_tube(top - q.Vector((0, 0, 0.02)), d, 0.19, NOSE["tip"] * 0.95, bend=(-sx * 0.2, 0, 0.1), tip_r=0.006)
        mb.add(arm, nh.horn_gradient(top, q.tube_tip(top, d, 0.19), mid, tipc), alpha=nh.IVORY_ALPHA)


HORN_COL = (0.34, 0.29, 0.23)


def barrel(b, L):
    """One smooth barrel over the builder's chest, tube and rump bulbs, so the trunk reads as a
    single egg-sectioned body (deep at the girth, Anton) instead of a sausage with knobs on its ends."""
    s = L.s
    gy, gz = s.girth
    c = q.colour_of(s, q.COAT)
    yc = (L.ys + L.yh) * 0.5
    b.add(nh.ellipsoid((0, yc + 0.01, L.axis_z(yc) - gz * 0.04), (gy * 1.0, s.length * 0.66, gz * 1.04), subdivisions=3), c)
    # withers rising into the neck, and a level croup
    b.add(nh.ellipsoid((0, L.ys + gy * 0.25, L.zf + gz * 0.25), (gy * 0.8, s.length * 0.3, gz * 0.8), subdivisions=3), c)
    b.add(nh.ellipsoid((0, L.yh - gy * 0.2, L.zh + gz * 0.12), (gy * 0.92, s.length * 0.32, gz * 0.88), subdivisions=3), c)

SPEC = q.Spec(
    name="SynthetocerasTricornatus",
    # Anton's skeletal (AMNH "Extreme Mammals"): withers 87-90 cm, belly about half-way down,
    # trunk (chest to buttock) ~1.25x withers height, stout cannon bones, deep barrel
    leg_f=0.50, leg_h=0.53, length=0.86, girth=(0.19, 0.25), belly=1.12,
    leg_r=(0.052, 0.054), leg_taper=0.5, foot="hoof", stride=0.12,
    neck_len=0.40, neck_angle=50, neck_r=(0.15, 0.10),
    # skull 46.5 cm (~0.52 withers): long, low, narrow-snouted
    head_len=0.50, head_r=(0.08, 0.09), snout_r=(0.038, 0.048), head_pitch=42, eye_t=0.32, eye_u=0.35,
    ears="point", ear_size=0.10,
    tail_len=0.24, tail_r=0.03, tail_droop=0.8,
    # postorbital horns: from behind the orbits, swept out sideways then curving up and in (crescents)
    horns=[dict(material="bone", t=0.24, s=sx * 0.10, u=0.17, len=0.24, r=0.027, dir=(sx * 1.0, 0.2, 0.3),
                bend=(-sx * 0.8, -0.15, 1.1), tip=0.011, knob=0.014, color=HORN_COL) for sx in (-1, 1)],
    coat=(0.60, 0.42, 0.26), dark=(0.36, 0.25, 0.16), pale=(0.86, 0.81, 0.71), countershade=0.7,
    pattern=q.lower_legs((0.80, 0.73, 0.60), z1=0.5, amount=0.55),   # pale stockings (Anton)
    extra=barrel, extra_details=fork,
    shag=0.0, voxel=0.015, max_tris=4600,
)

if __name__ == "__main__":
    q.main(SPEC)
