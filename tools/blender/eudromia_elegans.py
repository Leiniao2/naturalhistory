"""
Procedural elegant crested-tinamou (Eudromia elegans, today, the arid steppe and scrub of
Patagonia and central Argentina) for map colonies.

A small, plump, partridge-like bird, about 40 cm long, finely barred grey-brown for
camouflage in dry scrub, with a thin curved crest of feathers on its crown. Unlike the
true flightless ratites it is a capable (if weak and short-burst) flier: its usual escape
is to freeze, run in a low crouch, and only flush into a fast, whirring flight at the last
moment. It forages on the ground for seeds, shoots and insects in small coveys.
Built with nh_neo_bigbird.py (+ a small crown crest), standing. Faces -Y, pivot on the
ground.

Usage:
  blender --background --python tools/blender/eudromia_elegans.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EudromiaElegans.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_bigbird as q  # noqa: E402
import nh_birds_ratites_kit as rk  # noqa: E402

NAME = "EudromiaElegans"
CREST = (0.22, 0.18, 0.12)

SPEC = q.Spec(
    name=NAME,
    hip=0.145, body=(0.085, 0.125, 0.085), body_tilt=18, leg_r=0.018,
    neck=((0, -0.072, 0.040), (0, -0.095, 0.095), (0, -0.100, 0.145)), neck_r=(0.021, 0.016, 0.013),
    head_r=0.018, beak_len=0.028, beak_h=0.014, hook=0.10, wing=0.085, tail=0.03,
    feather=(0.42, 0.37, 0.27), dark=(0.20, 0.17, 0.12), pale=(0.66, 0.60, 0.46),
    beak_col=(0.30, 0.26, 0.20), leg_col=(0.76, 0.66, 0.46),
    stride=0.05, shag=0.012, voxel=0.0038, max_tris=5000,
)


def build():
    obj = q.build(SPEC)
    hc = rk.bigbird_head(SPEC)
    mb = nh.MeshBuilder()
    base = hc + Vector((0, -SPEC.head_r * 0.35, SPEC.head_r * 0.85))
    tip = base + Vector((0, -SPEC.head_r * 0.55, SPEC.head_r * 1.5))
    mid = base.lerp(tip, 0.6) + Vector((0, 0, SPEC.head_r * 0.1))
    mb.add(nh.tube([tuple(base), tuple(mid), tuple(tip)], [SPEC.head_r * 0.11, SPEC.head_r * 0.07, 0.0],
                   sides=5), CREST)
    return rk.attach(obj, mb)


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.50, 0.46, 0.34), views=((35, 20), (-90, 8), (0, 10)))
