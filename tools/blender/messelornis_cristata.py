"""
Procedural Messelornis cristata (middle Eocene, ~47 Ma, Messel pit, Germany) for map colonies.
Built with nh_pal_bird.py.

The "Messel rail", the most common bird of the Messel lake forest: a slender, rail-like
ground bird about 30 cm long with long legs and long toes, a small head on a fairly long
neck, a short straight bill, short rounded wings and an unusually long tail. Plumage
(unknown): olive-brown above, finely barred darker on the back and wings, grey on the
neck and breast like many living rails.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/messelornis_cristata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MesselornisCristata.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_pal_bird as nb  # noqa: E402
from mathutils import noise  # noqa: E402

SPEC = nb.Spec(
    name="MesselornisCristata",
    body=(0.11, 0.28, 0.14), body_z=0.50, body_pitch=-4,
    neck_len=0.22, neck_r=0.05, neck_lean=32, head_r=0.062,
    beak_len=0.13, beak_h=0.05, beak_w=0.03, beak_hook=0.0,
    leg_len=0.40, leg_r=0.018, thigh_r=0.045, toe_len=0.14,
    wing=0.28, tail=0.34,
    plumage=(0.44, 0.38, 0.26), back=(0.38, 0.33, 0.21), wing_col=(0.36, 0.30, 0.19),
    head_col=(0.50, 0.50, 0.48),
    beak_col=(0.62, 0.52, 0.30), leg_col=(0.60, 0.48, 0.32), eye_r=0.013, shaggy=0.35,
    voxel=0.008, max_tris=9000, ground=(0.30, 0.38, 0.24),
)

DARK = (0.16, 0.13, 0.08)
GREY = (0.52, 0.53, 0.52)
BUFF = (0.70, 0.64, 0.50)


def build():
    obj = nb.build(SPEC)
    me = obj.data
    col = me.color_attributes["Col"]
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index]
            p, n = v.co, v.normal
            c = tuple(col.data[li].color_srgb[:3])
            a = col.data[li].color_srgb[3]
            if a < 0.9 or p.z < SPEC.leg_len * 0.75 or max(c) < 0.12 or (c[0] > 0.8 and c[1] > 0.6):
                continue  # bare beak and legs, eyes
            # grey breast and fore-neck, buff vent
            front = nh.smoothstep(-0.12, -0.3, p.y) * nh.smoothstep(0.2, -0.5, n.z + 0.3 * n.y)
            c = nh.lerp(c, GREY, 0.7 * front)
            c = nh.lerp(c, BUFF, 0.4 * nh.smoothstep(-0.2, -0.8, n.z) * nh.smoothstep(-0.05, 0.15, p.y))
            # fine dark barring on the back, wings and tail
            bar = 0.5 + 0.5 * noise.noise((p.x * 30, p.y * 110, p.z * 30))
            c = nh.lerp(c, DARK, 0.7 * nh.smoothstep(0.52, 0.64, bar) * nh.smoothstep(-0.1, 0.4, n.z))
            col.data[li].color_srgb = (c[0], c[1], c[2], a)
    return obj


if __name__ == "__main__":
    nh.run(build, SPEC.name, ground=SPEC.ground, views=((35, 20), (-90, 5), (150, 35)))
