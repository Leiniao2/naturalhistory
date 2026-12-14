"""
Procedural Lithornis celetius (late Paleocene, ~60-56 Ma, North America) for map colonies.
Built with nh_pal_bird.py.

A lithornithid: one of the oldest palaeognath birds, relatives of ostriches, emus and
tinamous that could still fly. About 40 cm long and built much like a living tinamou:
a plump body, short tail, short neck, small head and a long, narrow, slightly
down-curved bill that it probed into soft ground for insects and worms. Plumage (unknown):
mottled and barred brown like a tinamou, paler buff below.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/lithornis_celetius.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LithornisCeletius.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_pal_bird as nb  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

WING_COL = (0.36, 0.26, 0.16)


def bill(b, s, bb):
    """nh_pal_bird beak_fn: the long, slender probing bill of lithornithids (about 1.6x the
    skull), fairly deep and wide at the base, tapering evenly and curving gently down along
    its whole length (not a straight needle). Also adds the long folded wings of a good flier."""
    L, H, W = s.beak_len, s.beak_h, s.beak_w
    pts, radii = [], []
    for k in range(9):
        u = k / 8
        pts.append(tuple(bb + Vector((0, -L * u, -L * 0.22 * u ** 1.8))))
        radii.append(max(s.voxel * 1.1, H * 0.55 * (1 - u) ** 0.6))
    b.add(nh.tube(pts, radii, sides=20, scale_xy=(W / H, 1.0)), s.beak_col)
    bx, by, bz = s.body
    for sx in (-1, 1):
        w = nh.ellipsoid((0, 0, 0), (bx * 0.3, by * 0.9, bz * 0.42), subdivisions=3)
        nh.transform(w, nh.Matrix.Rotation(math.radians(-14), 4, "X"))
        nh.transform(w, nh.Matrix.Rotation(math.radians(-sx * 2), 4, "Z"))
        nh.transform(w, nh.Matrix.Translation((sx * bx * 0.6, by * 0.36, s.body_z + bz * 0.22)))
        b.add(w, WING_COL)


def eye(mb, e, sx, s, hc):
    """Large dark eye (big optic lobes: crepuscular forest bird) set into the head, no ring."""
    e = e + Vector((-sx * s.eye_r * 0.45, 0, 0))
    mb.add(nh.ellipsoid(tuple(e), (s.eye_r * 0.8, s.eye_r, s.eye_r)), (0.04, 0.03, 0.03))


SPEC = nb.Spec(
    name="LithornisCeletius",
    body=(0.17, 0.33, 0.19), body_z=0.52, body_pitch=-12,
    neck_len=0.2, neck_r=0.055, neck_lean=34, head_r=0.07,
    beak_len=0.22, beak_h=0.05, beak_w=0.04, beak_fn=bill,
    leg_len=0.4, leg_r=0.022, thigh_r=0.065, toe_len=0.1,
    wing=0.0, tail=0.08,
    plumage=(0.50, 0.38, 0.24), back=(0.36, 0.26, 0.16), wing_col=WING_COL, head_col=(0.46, 0.36, 0.24),
    beak_col=(0.30, 0.26, 0.20), leg_col=(0.55, 0.50, 0.40), eye_r=0.017, eye_fn=eye, shaggy=0.3,
    voxel=0.008, max_tris=10000, ground=(0.40, 0.42, 0.28),
)

DARK = (0.18, 0.12, 0.07)
BUFF = (0.80, 0.68, 0.48)


def build():
    obj = nb.build(SPEC)
    me = obj.data
    col = me.color_attributes["Col"]
    top = max(v.co.z for v in me.vertices)
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index]
            p, n = v.co, v.normal
            c = tuple(col.data[li].color_srgb[:3])
            # leave beak, legs and eyes alone: only the feathered body above the legs
            if p.z < SPEC.leg_len * 0.75 or abs(c[0] - SPEC.beak_col[0]) < 0.02 and abs(c[1] - SPEC.beak_col[1]) < 0.02:
                continue
            if max(c) < 0.12 or (c[0] > 0.8 and c[1] > 0.6 and c[2] < 0.4):
                continue
            c = nh.lerp(c, BUFF, 0.6 * nh.smoothstep(-0.1, -0.7, n.z))
            bar = 0.5 + 0.5 * noise.noise((p.x * 30, p.y * 55, p.z * 30))
            c = nh.lerp(c, DARK, 0.7 * nh.smoothstep(0.52, 0.66, bar) * nh.smoothstep(-0.3, 0.3, n.z))
            spot = noise.noise((p.x * 70, p.y * 70, p.z * 70))
            c = nh.lerp(c, BUFF, 0.45 * nh.smoothstep(0.45, 0.6, spot) * nh.smoothstep(0.0, 0.5, n.z))
            col.data[li].color_srgb = (c[0], c[1], c[2], 1.0)
    return obj


if __name__ == "__main__":
    nh.run(build, SPEC.name, ground=SPEC.ground, views=((35, 20), (-90, 5), (150, 35)))
