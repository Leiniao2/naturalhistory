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

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_pal_bird as nb  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

WING_COL = (0.36, 0.30, 0.19)
TAIL_COL = (0.38, 0.33, 0.21)


def bill_and_tail(b, s, bb):
    """nh_pal_bird beak_fn: a short straight rail bill, plus the parts the builder draws too
    crudely for this bird: the long tail as a flattened, slightly fanned feather wedge with a
    rounded end (the builder's tail is a cone that read as a spike from above), and short
    rounded folded wings lying on the flanks."""
    L, H, W = s.beak_len, s.beak_h, s.beak_w
    pts, radii = [], []
    for k in range(7):
        u = k / 6
        pts.append(tuple(bb + Vector((0, -L * u, -H * 0.25 * u ** 1.5))))
        radii.append(max(s.voxel * 1.1, H * 0.55 * (1 - u) ** 0.75))
    b.add(nh.tube(pts, radii, sides=16, scale_xy=(W / H, 1.0)), s.beak_col)
    bx, by, bz = s.body
    t0 = Vector((0, by * 0.62, s.body_z + bz * 0.2))
    tl = 0.30
    tpts = [t0 + Vector((0, tl * u, tl * 0.22 * u)) for u in (0.0, 0.35, 0.7, 0.92, 1.0)]
    b.add(nh.tube([tuple(q) for q in tpts], [bz * 0.45, bx * 0.55, bx * 0.62, bx * 0.5, s.voxel * 1.5],
                  sides=14, scale_xy=(1.0, 0.3)), TAIL_COL)
    for sx in (-1, 1):
        w = nh.ellipsoid((0, 0, 0), (bx * 0.35, by * 0.72, bz * 0.5), subdivisions=3)
        nh.transform(w, nh.Matrix.Rotation(math.radians(-8), 4, "X"))
        nh.transform(w, nh.Matrix.Translation((sx * bx * 0.62, by * 0.2, s.body_z + bz * 0.25)))
        b.add(w, WING_COL)


def eye(mb, e, sx, s, hc):
    """Dark eye set into the head (no yellow ring: it read as goggles)."""
    e = e + Vector((-sx * s.eye_r * 0.45, 0, 0))
    mb.add(nh.ellipsoid(tuple(e), (s.eye_r * 0.8, s.eye_r, s.eye_r)), (0.08, 0.04, 0.03))


SPEC = nb.Spec(
    name="MesselornisCristata",
    body=(0.11, 0.28, 0.14), body_z=0.50, body_pitch=-4,
    neck_len=0.22, neck_r=0.05, neck_lean=32, head_r=0.062,
    beak_len=0.12, beak_h=0.045, beak_w=0.03, beak_fn=bill_and_tail,
    leg_len=0.40, leg_r=0.018, thigh_r=0.045, toe_len=0.14,
    wing=0.0, tail=0.0,
    plumage=(0.44, 0.38, 0.26), back=(0.38, 0.33, 0.21), wing_col=(0.36, 0.30, 0.19),
    head_col=(0.50, 0.50, 0.48),
    beak_col=(0.62, 0.52, 0.30), leg_col=(0.60, 0.48, 0.32), eye_r=0.014, eye_fn=eye, shaggy=0.35,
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
