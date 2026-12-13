"""
Procedural Gargoyleosaurus parkpinorum (Late Jurassic Morrison Formation ankylosaur,
Wyoming) for map colonies.

One of the earliest true ankylosaurs, about 3-4 m long: a low, broad, barrel-shaped body
carried on short, splayed legs and covered from neck to tail in rows of keeled, conical
bony osteoderms, with a fringe of longer spikes along each flank and two rings of plates
over the neck. The short triangular head bears a small horn at each back corner. No tail
club yet: the tail is stiff and edged with small spikes. Painted dark brown-grey with
paler bone-coloured armour, pale horn spikes with dark tips and a buff belly. Built with nh_jur_quadruped. Faces -Y, pivot
on the ground.

Usage:
  blender --background --python tools/blender/gargoyleosaurus_parkpinorum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Gargoyleosaurus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_quadruped as qd  # noqa: E402
from mathutils import Vector  # noqa: E402

SCUTE = (0.56, 0.48, 0.36)
SPIKE = (0.84, 0.78, 0.62)         # flank spikes and skull horns: keratin (HORN_ALPHA), pale root ...
SPIKE_TIP = (0.20, 0.16, 0.12)     # ... dark tip


def ray_ellipsoid(c, n, e, R):
    """Distance along unit n from c (inside) to the surface of the ellipsoid (centre e, radii R)."""
    o = Vector(((c.x - e.x) / R[0], (c.y - e.y) / R[1], (c.z - e.z) / R[2]))
    d = Vector((n.x / R[0], n.y / R[1], n.z / R[2]))
    a, b, cc = d.dot(d), 2 * o.dot(d), o.dot(o) - 1.0
    disc = b * b - 4 * a * cc
    return 0.0 if disc < 0 else (-b + math.sqrt(disc)) / (2 * a)


def extras(ctx):
    sp = ctx.spine
    crisp = []
    spec = ctx.spec
    # broad oval trunk in top view (ankylosaurs are widest mid-trunk, not slab-sided): a fused
    # ellipsoid over the spine loft; osteoderms and spikes sit on whichever surface is outermost
    e = Vector((0.0, -spec.body_len * 0.45, spec.hip_h + spec.body_hh * 0.2))
    R = (spec.body_hw * 1.14, spec.body_len * 0.78, spec.body_hh * 1.04)
    fused = [(nh.ellipsoid(tuple(e), R, subdivisions=4), (0.5,) * 3)]

    def surf(c, p):
        n = (p - c).normalized()
        return c + n * max((p - c).length, ray_ellipsoid(c, n, e, R)), n
    # cobblestone cover of broad, low, keeled oval osteoderms over the back (Kilbourne & Carpenter
    # 2005 mount; Carpenter et al. 1998): 5 rows a side plus the midline, largest over the hips
    for i in range(24):
        s = 0.06 + 0.84 * i / 23
        c, tan, hw, hh = sp.at(s)
        for h in (0.97, 0.82, 0.62, 0.4, 0.15):
            if hw < 0.12 and h < 0.5:
                continue
            for sx in ((1, -1) if h < 0.9 else (1,)):
                p = sp.side_pt(s, sx, height=h, inset=0.04) if h < 0.9 else sp.top(s, inset=0.04)[0]
                p, n = surf(c, p)
                p = p - n * 0.008
                r = (0.022 + 0.07 * min(hw, 0.33)) * (1.0 - 0.25 * (1.0 - h))
                crisp.append((kit.cone(p - n * 0.006, p + n * r * 0.75, r, sides=7), SCUTE))
    # lateral spike fringe
    for i in range(16):
        s = 0.12 + 0.7 * i / 15
        for sx in (1, -1):
            p = sp.side_pt(s, sx, height=-0.1, inset=0.03)
            sx = 1 if p.x > 0 else -1
            c, tan, hw, hh = sp.at(s)
            p = surf(c, p)[0] - Vector((sx * 0.01, 0, 0))
            ln = 0.06 + 0.07 * min(1.0, hw / 0.3)
            tip = p + Vector((sx * 1.0, 0.25, -0.05)).normalized() * ln
            crisp.append((kit.cone(p, tip, 0.022, sides=5), nh.horn_gradient(p, tip, SPIKE, SPIKE_TIP, 0.3), nh.HORN_ALPHA))
    # horns at the back corners of the skull
    for sx in (1, -1):
        b = ctx.head(0.1, x=sx * ctx.spec.head_w * 0.8, z=ctx.spec.head_h * 0.2)
        tip = b + ctx.head_dir((sx * 0.05, 0.03, 0.01))
        crisp.append((kit.cone(b, tip, 0.018, sides=5), nh.horn_gradient(b, tip, SPIKE, SPIKE_TIP, 0.3), nh.HORN_ALPHA))
    return fused, crisp


SPEC = qd.Spec(
    name="Gargoyleosaurus",
    paint=kit.paint(back=(0.36, 0.30, 0.22), flank=(0.50, 0.42, 0.30), belly=(0.80, 0.72, 0.54),
                    mottle=0.15),
    # back arched highest over the hips, broad oval trunk, tail ~0.4 of length (mounts)
    hip_h=0.38, shoulder_h=0.31, body_len=0.8, body_hw=0.33, body_hh=0.25, belly_drop=0.03,
    tail_len=1.05, tail_droop=0.14, tail_r=0.6,
    neck=((0.0, -0.12, -0.0), (0.0, -0.22, -0.02), (0.0, -0.3, -0.04)), neck_r=(0.15, 0.12, 0.1),
    head_len=0.22, head_h=0.085, head_w=0.12, head_pitch=10, snout_taper=0.5, head_power=2.3,
    thigh_r=0.1, shin_r=0.075, foot_r=0.08, arm_r=0.09, forearm_r=0.07, hand_r=0.07,
    front_nails=4, hind_nails=3, beak=(0.22, 0.19, 0.15), voxel=0.012, stride=0.08,
    extras=extras,
)

if __name__ == "__main__":
    nh.run(lambda: qd.build(SPEC), "Gargoyleosaurus", **qd.PREVIEW)
