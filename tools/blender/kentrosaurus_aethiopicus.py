"""
Procedural Kentrosaurus aethiopicus (Late Jurassic Tendaguru Formation stegosaur, Tanzania)
for map colonies.

A smaller, spikier African cousin of Stegosaurus, about 4.5 m long: pairs of narrow plates
over the neck and shoulders turn into pairs of long, sharp spikes along the hips and tail,
and a long spike juts back from each shoulder. High hips, short forelimbs, small low head
with a beak. Ochre-tan with dark brown bands over the back and a pale belly; the plates and
spikes bone-coloured with dark tips. Built with nh_jur_quadruped. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/kentrosaurus_aethiopicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Kentrosaurus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_quadruped as qd  # noqa: E402
from mathutils import Vector  # noqa: E402

BONE = (0.86, 0.78, 0.60)
TIP = (0.20, 0.15, 0.11)


def tip_color(p, ln):
    def fn(co, n):
        return nh.lerp(BONE, TIP, nh.smoothstep(0.45, 1.0, (co - p).length / ln))
    return fn


def extras(ctx):
    sp = ctx.spine
    crisp = []
    # neck and shoulder plates (pairs), s high = toward the head: narrow, leaf-shaped plates
    # (Mallison 2011 / Hennig 1925 mount) growing from ~0.12 on the neck to ~0.3 over the back,
    # turning into plate-spikes over the mid back
    for i, s in enumerate((0.95, 0.91, 0.865, 0.815, 0.765, 0.715, 0.665)):
        p, up = sp.top(s, inset=0.1)
        hgt = 0.1 + 0.032 * i
        for sx in (1, -1):
            base = p + Vector((sx * 0.035, 0, 0))
            crisp.append((kit.plate(base, hgt, hgt * 0.75, 0.018, up=up, lean=0.25, sx=sx * 0.3, shape="kite"),
                          tip_color(base, hgt * 1.2)))
    for i, s in enumerate((0.615, 0.565)):
        p, up = sp.top(s, inset=0.12)
        for sx in (1, -1):
            base = p + Vector((sx * 0.04, 0, 0))
            crisp.append((kit.plate(base, 0.3 + 0.03 * i, 0.15, 0.02, up=up, lean=0.45, sx=sx * 0.35, shape="spike"),
                          tip_color(base, 0.33)))
    # spikes from the hips to the tail tip, longest at the tail base
    # (longest toward the tail end, the last pairs ~0.7 m: Hennig mount, Mallison 2011)
    for i, s in enumerate((0.51, 0.45, 0.39, 0.33, 0.27, 0.21, 0.15, 0.09, 0.035)):
        p, up = sp.top(s, inset=0.15)
        ln = 0.2 + 0.32 * (1.0 - s / 0.51) ** 0.8  # last pair ~0.5 = 0.7 m (core 731 mm)
        for sx in (1, -1):
            base = p + Vector((sx * 0.04, 0, 0))
            tip = base + (up * 0.75 + Vector((sx * 0.35, 0.55, 0))).normalized() * ln
            crisp.append((kit.cone(base, tip, 0.024, sides=6), tip_color(base, ln)))
    # shoulder spikes pointing back and out
    s = sp.s_at_y(-0.78)
    for sx in (1, -1):
        base = sp.side_pt(s, sx, height=0.1, inset=0.15)
        # (side_pt's sx is mirrored relative to world x, so point outward by the base's own side)
        tip = base + Vector((math.copysign(0.24, base.x), 0.48, 0.12))
        crisp.append((kit.cone(base, tip, 0.045, sides=8), tip_color(base, 0.55)))
    return [], crisp


SPEC = qd.Spec(
    name="Kentrosaurus",
    paint=kit.paint(back=(0.42, 0.30, 0.16), flank=(0.66, 0.52, 0.30), belly=(0.88, 0.82, 0.64),
                    stripe=(0.24, 0.15, 0.08), freq=18.0, y_range=(-1.2, 2.2), stripe_amt=0.75),
    hip_h=0.9, shoulder_h=0.5, body_len=0.85, body_hw=0.29, body_hh=0.34, belly_drop=0.1,
    tail_len=1.7, tail_droop=0.12, tail_r=0.7,
    # neck nearly level from the low shoulders, head carried clear of the ground (~0.45 hip height)
    neck=((0.0, -0.18, 0.0), (0.0, -0.33, -0.01), (0.0, -0.45, -0.03)), neck_r=(0.15, 0.105, 0.072),
    head_len=0.25, head_h=0.075, head_w=0.06, head_pitch=14, snout_taper=0.5,
    thigh_r=0.145, shin_r=0.09, foot_r=0.085, arm_r=0.11, forearm_r=0.08, hand_r=0.07,
    front_nails=3, hind_nails=3, beak=(0.25, 0.22, 0.18), voxel=0.014,
    extras=extras,
)

if __name__ == "__main__":
    nh.run(lambda: qd.build(SPEC), "Kentrosaurus", **qd.PREVIEW)
