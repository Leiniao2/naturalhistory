"""
Procedural Haasiophis terrasanctus (Late Cretaceous, ~95 Ma, Cenomanian, Ein Yabrud,
West Bank) for map colonies. Built on nh_pal_snake.py.

A small marine snake, the single known specimen about 88 cm long (missing only the
tail tip). Unlike Najash, its skull is already fully snake-like and wide-gaped
(macrostomatan), with no distinct lizard-like cheek region, yet it kept a pair of
tiny but complete hind legs just in front of the vent, each ending in a miniature
ankle and a little clawless foot with toes. It lived in a warm, shallow carbonate
sea and probably hunted fish. Pattern: olive-grey above fading to a pale cream
belly, faint darker speckling (colour unknown for a fully marine snake).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/haasiophis_terrasanctus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Haasiophis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_pal_snake as sn  # noqa: E402

SPEC = sn.Spec(
    name="Haasiophis",
    # macrostomatan: head about as wide as a snake's, no lizard-like cheek bulge
    length=2.4, girth=0.062, head_len=0.14, head_w=0.052, neck=0.74, tail=0.17,
    base=(0.33, 0.37, 0.33), saddle=(0.20, 0.23, 0.20), belly=(0.86, 0.85, 0.74),
    saddles=16, saddle_w=0.30, side_spots=0.22, blotch=0.0, head_col=(0.28, 0.31, 0.27),
)
LEG = (0.42, 0.45, 0.40)
TOE = (0.34, 0.37, 0.32)


def build(s):
    b = nh.MeshBuilder()
    n = 50
    y0 = -s.length / 2 + s.head_len * 0.6
    pts, rr = [], []
    for i in range(n + 1):
        t = i / n
        y = y0 + (s.length / 2 - y0) * t
        r = s.girth * (s.neck + (1 - s.neck) * nh.smoothstep(0.0, 0.2, t))
        r *= 1.0 - nh.smoothstep(1 - s.tail - 0.05, 1.0, t) * 0.92
        r = max(r, s.voxel * 1.2)
        pts.append((0, y, r * 0.86))
        rr.append(r)
    b.add(nh.tube(pts, rr, sides=16, scale_xy=(1.08, 0.9)), s.base)
    # a fully snake-like head: smoothly tapered, no distinct cheeks or snout step
    hy = -s.length / 2 + s.head_len * 0.5
    hz = rr[0] * 0.82
    b.add(nh.ellipsoid((0, hy, hz), (s.head_w, s.head_len * 0.52, s.head_w * 0.6)), s.base)
    b.add(nh.ellipsoid((0, hy - s.head_len * 0.3, hz - s.head_w * 0.02), (s.head_w * 0.72, s.head_len * 0.3, s.head_w * 0.5)), s.base)
    fused = b.fuse(voxel=s.voxel, smooth=4, smooth_factor=0.5)

    period = (s.length - s.head_len) / s.saddles

    def paint(co, nrm):
        c = s.base
        u = (co.y - (-s.length / 2 + s.head_len)) / period
        if co.y > -s.length / 2 + s.head_len * 1.1:
            ph = (u + 0.2 * noise.noise(co * 6)) % 1.0
            top = nh.smoothstep(0.1, 0.6, nrm.z)
            dark = 1.0 - nh.smoothstep(s.saddle_w - 0.06, s.saddle_w + 0.06, ph)
            c = nh.lerp(c, s.saddle, dark * top * 0.6)
            side = nh.smoothstep(0.55, 0.15, abs(nrm.z)) * s.side_spots
            ph2 = (u + 0.5) % 1.0
            c = nh.lerp(c, s.saddle, side * (1.0 - nh.smoothstep(0.2, 0.3, abs(ph2 - 0.5))))
        else:
            c = nh.lerp(c, s.head_col, nh.smoothstep(0.0, 0.5, nrm.z))
        return nh.lerp(c, s.belly, nh.smoothstep(-0.25, -0.65, nrm.z))

    mb = nh.MeshBuilder()
    mb.add(fused, color=paint)
    for sx in (-1, 1):
        e = Vector((sx * s.head_w * 0.78, hy - s.head_len * 0.1, hz + s.head_w * 0.1))
        mb.add(nh.ellipsoid(tuple(e), (s.head_w * 0.11, s.head_w * 0.13, s.head_w * 0.11), subdivisions=2), sn.EYE)
        mb.add(nh.ellipsoid(tuple(e + Vector((sx * s.head_w * 0.07, 0, 0))), (s.head_w * 0.035, s.head_w * 0.07, s.head_w * 0.09),
                            subdivisions=1), sn.PUPIL)

    # the small, fully formed hind legs just ahead of the vent: thigh, tiny ankle, small foot
    # with four little toes (Haasiophis's best-preserved feature: femur, tibia, fibula, ankle
    # bones and toes)
    vy = -s.length / 2 + (s.length - s.head_len * 0.6) * (1 - s.tail) + s.head_len * 0.6
    i = min(n, int(n * (1 - s.tail)))
    r = rr[i]
    for sx in (-1, 1):
        hip = Vector((sx * r * 0.75, vy - 0.01, r * 0.4))
        ankle = hip + Vector((sx * r * 0.42, r * 0.28, -r * 0.28))
        foot = ankle + Vector((sx * r * 0.08, r * 0.16, -r * 0.08))
        mb.add(nh.tube([tuple(hip), tuple(ankle), tuple(foot)], [r * 0.2, r * 0.12, r * 0.08], sides=8), LEG)
        for k in (-1, 0, 1):
            tip = foot + Vector((sx * r * 0.05 + k * r * 0.055, r * 0.18, -r * 0.03))
            mb.add(nh.tube([tuple(foot), tuple(tip)], [r * 0.035, r * 0.012], sides=4), TOE)

    tip = Vector((0, -s.length / 2 - s.head_len * 0.12, hz - s.head_w * 0.26))
    fork = tip + Vector((0, -s.head_len * 0.32, -s.head_w * 0.1))
    mb.add(nh.tube([tuple(tip + Vector((0, s.head_len * 0.1, 0))), tuple(fork)], [s.head_w * 0.045, s.head_w * 0.035], sides=5),
           sn.TONGUE)
    for sx in (-1, 1):
        mb.add(nh.tube([tuple(fork), tuple(fork + Vector((sx * s.head_w * 0.16, -s.head_len * 0.11, 0)))],
                       [s.head_w * 0.03, 0.0], sides=5), sn.TONGUE)
    obj = mb.to_object(s.name)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(lambda: build(SPEC), SPEC.name, ground=(0.10, 0.22, 0.30), views=((35, 30), (-90, 8), (0, 75)))
