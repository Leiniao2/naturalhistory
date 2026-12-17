"""
Procedural Dilophosaurus wetherilli (Early Jurassic Kayenta Formation theropod) for map colonies.

A slender, long-necked predator with a pair of thin, half-moon crests running side by side
along the top of the skull (barred red and cream here), a kinked upper jaw with a notch
behind the narrow snout tip, long legs, a long tail and four-fingered arms. Sandy yellow-
brown with dark stripes down the back and a pale belly. Built with nh_jur_theropod.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dilophosaurus_wetherilli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Dilophosaurus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_theropod as th  # noqa: E402
import bmesh  # noqa: E402

CREST = (0.78, 0.22, 0.12)
CREST_BAR = (0.92, 0.86, 0.72)


def crest_color(co, n):
    s = 0.5 + 0.5 * math.sin(co.y * 140.0)
    return CREST if s < 0.6 else CREST_BAR


def extras(ctx):
    crisp = []
    for sx in (1, -1):
        out = []
        # long, low arched plate from over the orbit to the nostril (longer than tall)
        samples = [(0.12, 0.0), (0.2, 0.075), (0.32, 0.108), (0.46, 0.112), (0.6, 0.095), (0.74, 0.055), (0.88, 0.0)]
        for t, z in samples:
            top, bot, w = ctx.head_row(t)
            p = ctx.head(t, z=top - 0.015 + z * ctx.spec.head_len / 0.38)  # scales with the skull
            out.append((p.y, p.z))
        top, bot, w = ctx.head_row(0.45)
        bm = kit.blade(out, 0.008, x=sx * w * 0.32)
        # lean each crest slightly outward
        for v in bm.verts:
            v.co.x += sx * max(0.0, v.co.z - out[0][1]) * 0.12
        crisp.append((bm, crest_color))
    return [], crisp


SPEC = th.Spec(
    name="Dilophosaurus",
    paint=kit.paint(back=(0.40, 0.31, 0.16), flank=(0.70, 0.58, 0.34), belly=(0.92, 0.86, 0.70),
                    stripe=(0.18, 0.13, 0.08), freq=26.0, y_range=(-0.8, 1.6), stripe_sharp=(0.55, 0.85)),
    # slender, long-tailed (tail ~0.57 of length), small skull (~53 cm in 7 m: ~0.1 of length)
    # on a long S-neck raised ~30-35 deg (Marsh & Rowe 2020 skeletal, life restorations)
    # everything but the legs x1.12 so hip height / length is ~0.29 (was 0.32: legs read too long)
    body_len=0.62, body_hw=0.145, body_hh=0.225, tail_len=2.02,
    neck_len=0.56, neck_angle=33, neck_r=0.078, head_len=0.35, head_h=0.129, head_w=0.073, snout_taper=0.45,
    jaw_open=7,
    thigh_r=0.12, shin_r=0.06, meta_r=0.038, toe_len=0.15,
    tooth_len=0.024, teeth=11,
    arm_len=0.38, arm_r=0.042, fingers=4, finger_len=0.09,
    extras=extras,
)

if __name__ == "__main__":
    nh.run(lambda: th.build(SPEC), "Dilophosaurus", **th.PREVIEW)
