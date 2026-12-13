"""
Procedural Sivatherium giganteum (Pliocene - Early Pleistocene of the Indian
subcontinent) for map colonies.

A massive, okapi-like giraffid, among the heaviest ruminants ever: a deep,
heavy body with strong shoulders, a short thick neck, and on the broad skull
two pairs of ossicones - a pair of large, palmate, branching ones at the back
of the head (dark at the root, weathered pale toward the knobbed tines) and a
pair of small cones over the eyes. Plain brown coat with a
pale belly and paler lower legs. Built with nh_neo_quad.py.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/sivatherium_giganteum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SivatheriumGiganteum.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


def rear_ossicones(mb, L, surf, t=0.12, side=0.11, u=0.30, length=0.36, width=0.27, r=0.042,
                   base=(0.27, 0.21, 0.16), tip=(0.80, 0.70, 0.54)):
    """The great rear ossicones (Iofrida 2022 skeletal; Abel 1919 skull, front view): from the back
    of the skull a stout stem runs out sideways and curves up, then widens into a flat blade whose
    broad face looks sideways (seen edge-on from the front, broad from the side), its upper rim
    broken into short blunt tines, the front and back tines the longest. Dark at the root,
    weathered pale toward the tines."""
    for sx in (-1, 1):
        o = Vector(L.h(t, sx * side, u))
        p, n = surf.near(o)
        o = p - n * r * 0.6
        out = Vector((sx * 0.95, 0.12, 0.22)).normalized()        # first leg of the stem: outward
        d = Vector((sx * 0.80, 0.22, 1.0)).normalized()           # the blade rises up and a little out and back
        bend = o + out * length * 0.30
        top = bend + d * length * 0.36
        part = nh.MeshBuilder()
        part.add(nh.tube([tuple(o - out * r), tuple(o + out * length * 0.15), tuple(bend), tuple(top)],
                         [r * 1.25, r * 1.1, r * 0.95, r * 0.8], sides=12), base)
        # blade plane: spanned by d and the fore-aft axis (orthogonalised)
        # twisted half-way between fore-aft and outward, so the blade reads broad both from the side
        # (Iofrida skeletal) and from the front (Abel's skull)
        w = Vector((sx * 0.75, 1.0, 0))
        w = (w - d * w.dot(d)).normalized()
        nrm = w.cross(d).normalized()
        rot = Matrix((w, d, nrm)).transposed()
        c = top + d * length * 0.10
        # the stem flattens and widens gradually into the blade (no stick-and-fan)
        for k in (0.25, 0.55, 0.85):
            qq = bend.lerp(top, k)
            part.add(nh.ellipsoid(tuple(qq), (r * (1.1 + 1.6 * k), length * 0.12, r * 0.75), rotation=rot), base)
        th = r * 0.40
        for along, across, a_r, l_r in ((-0.08, 0.0, 0.14, 0.16), (0.04, 0.0, 0.42, 0.20),
                                        (0.10, -0.26, 0.20, 0.16), (0.10, 0.26, 0.20, 0.16)):
            qq = c + d * (along * length) + w * (across * width / 0.55)
            part.add(nh.ellipsoid(tuple(qq), (width * a_r * 1.5, length * l_r, th), rotation=rot), base)
        # blunt tines along the upper rim; the outer (front and back) ones longest
        for a, ln in ((-1.15, 0.30), (-0.55, 0.22), (0.0, 0.20), (0.55, 0.22), (1.15, 0.30)):
            k = (d * math.cos(a) + w * math.sin(a) * 1.15).normalized()
            q0 = c + d * length * 0.10 + w * (math.sin(a) * width * 0.30)
            q1 = q0 + k * length * ln
            part.add(nh.tube([tuple(q0), tuple(q1)], [r * 0.62, r * 0.40], sides=8), base)
            part.add(nh.ellipsoid(tuple(q1), (r * 0.40,) * 3, subdivisions=2), base)
        fused = part.fuse(voxel=r * 0.16, smooth=4, max_tris=1500)
        mb.add(fused, nh.horn_gradient(o, top + d * length * 0.45, base, tip, start=0.35), alpha=nh.IVORY_ALPHA)


# Proportions from the Iofrida (2022) skeletal (1 m bar): nose-rump ~3.5 m, withers 2.25 m, rump 2.0 m,
# chest 1.05 m deep, ground-belly 1.25 m, head 0.75 m, neck short and rising ~45 deg. 1 unit ~ 1.85 m.
SPEC = q.Spec(
    name="SivatheriumGiganteum",
    leg_f=0.73, leg_h=0.61, length=0.92, girth=(0.275, 0.29), belly=1.08,
    hump=0.28, hump_y=-0.40,
    leg_r=(0.085, 0.085), leg_taper=0.56, foot="hoof", foot_r=1.15, stride=0.13,
    neck_len=0.34, neck_angle=42, neck_r=(0.22, 0.15),
    head_len=0.44, head_r=(0.135, 0.14), snout_r=(0.075, 0.085), head_pitch=40, cranium=1.05,
    ears="point", ear_size=0.085,
    tail_len=0.36, tail_r=0.028, tail_tuft=0.04, tail_droop=0.92,
    # the small cones over the eyes; the great palmate pair behind them is extra_details
    horns=[dict(t=0.40, s=sx * 0.11, u=0.26, len=0.08, r=0.026, dir=(sx * 0.45, -0.15, 1), tip=0.009, knob=0.012,
                color=(0.24, 0.19, 0.15), tip_color=(0.82, 0.72, 0.56)) for sx in (-1, 1)],
    extra_details=lambda mb, L, surf: rear_ossicones(mb, L, surf),
    coat=(0.48, 0.35, 0.24), dark=(0.30, 0.21, 0.14), pale=(0.80, 0.72, 0.60),
    pattern=q.lower_legs((0.78, 0.70, 0.58), z1=0.35, amount=0.7), shag=0.0, voxel=0.018,
    max_tris=5900,
)

if __name__ == "__main__":
    q.main(SPEC)
