"""
Procedural Melittosphex burmensis (mid-Cretaceous bee-like wasp, Burmese amber, Myanmar), flying.

A tiny insect, about 3 mm long, preserved in roughly 99-million-year-old amber and described
in 2006 as the oldest bee-like fossil. It mixes wasp features (narrow hind legs, wing veins)
with bee ones: branched, feathery body hairs of the kind bees use to pick up pollen, so it
probably visited early flowers. Dark brown body, a fuzzy thorax, a slender waist, and two
pairs of clear wings raised in flight: see-through membranes (nh_model.WING_ALPHA) with the
few fine veins of a wasp's wing (laid out with apis_mellifera.vein_parts).
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/melittosphex_burmensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Melittosphex.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import apis_mellifera as bee  # noqa: E402  (the shared bee/wasp wing veins)

BODY = (0.20, 0.13, 0.07)
HAIR = (0.62, 0.46, 0.26)
EYE = (0.06, 0.05, 0.04)
WING = (0.72, 0.72, 0.68)     # clear, faintly smoky (see-through: nh_model.WING_ALPHA)
VEIN = (0.22, 0.16, 0.10)
VEIN_PALE = (0.38, 0.32, 0.25)

# A wasp's few-celled wing, as in the fossil's apoid relatives: the costa and radius to a big
# dark pterostigma, a marginal cell ending short of the tip, two submarginal and two discoidal
# cells; hindwing with a few veins only. Veins end short of the margin.
FORE_VEINS = [
    ([(0.0, 0.0), (0.22, 0.0), (0.42, 0.0)], 1.3),                               # costa
    ([(0.01, 0.06), (0.20, 0.08), (0.40, 0.04)], 1.1),                            # Sc + R
    ([(0.40, 0.015), (0.50, 0.03), (0.54, 0.02)], 2.4),                           # pterostigma
    ([(0.54, 0.02), (0.68, 0.04), (0.78, 0.09)], 0.7),                            # R1
    ([(0.46, 0.08), (0.58, 0.15), (0.70, 0.14), (0.78, 0.09)], 0.75),             # Rs (marginal cell)
    ([(0.01, 0.12), (0.15, 0.26), (0.30, 0.38)], 0.9),                            # M + Cu
    ([(0.30, 0.38), (0.36, 0.22), (0.42, 0.065)], 0.85),                          # basal vein
    ([(0.30, 0.38), (0.48, 0.40), (0.66, 0.42)], 0.7),                            # M
    ([(0.66, 0.42), (0.82, 0.48)], 0.3),
    ([(0.56, 0.14), (0.585, 0.27), (0.565, 0.40)], 0.55),                         # 1rs-m
    ([(0.69, 0.14), (0.66, 0.28), (0.67, 0.42)], 0.55),                           # 2rs-m
    ([(0.30, 0.38), (0.46, 0.54), (0.62, 0.62)], 0.7),                            # Cu
    ([(0.62, 0.62), (0.76, 0.70)], 0.3),
    ([(0.50, 0.40), (0.53, 0.575)], 0.5),                                         # 1m-cu
    ([(0.03, 0.25), (0.18, 0.52), (0.33, 0.74)], 0.6),                            # anal vein
    ([(0.20, 0.31), (0.24, 0.56)], 0.45),                                         # cu-a
]
HIND_VEINS = [
    ([(0.0, 0.02), (0.30, 0.03), (0.50, 0.0)], 1.0),
    ([(0.32, 0.04), (0.56, 0.13), (0.76, 0.16)], 0.55),
    ([(0.01, 0.12), (0.22, 0.32), (0.38, 0.44)], 0.8),
    ([(0.38, 0.44), (0.58, 0.48), (0.72, 0.53)], 0.5),
    ([(0.38, 0.44), (0.54, 0.64)], 0.45),
    ([(0.42, 0.08), (0.42, 0.26), (0.38, 0.44)], 0.5),
    ([(0.04, 0.28), (0.20, 0.58)], 0.4),
]
LEG = (0.28, 0.18, 0.10)


def fuzzy(base, light):
    def col(co, n):
        return nh.lerp(base, light, 0.5 + 0.5 * noise.noise(co * 40.0))
    return col


def wing(mb, sx, root, length, width, sweep, lift, veins, seed):
    a = math.radians(sweep)
    d = Vector((sx * math.cos(a), math.sin(a), math.tan(math.radians(lift))))
    perp = Vector((-sx * math.sin(a) * 0.3, 1.0, 0.0)).normalized()
    lead, trail = [], []
    for i in range(10):
        t = i / 9
        p = Vector(root) + d * length * t
        w = width * math.sin(math.pi * min(1.0, 0.15 + t * 0.85)) ** 0.7
        lead.append(p)
        trail.append(p + perp * w)
    mb.add(cc.membrane(lead, trail, nv=3, thickness=0.006), WING, smooth=False, alpha=nh.WING_ALPHA)

    def pos(u, v):
        x = min(u * 0.97, 1.0) * 9
        i = min(int(x), 8)
        f, b = lead[i].lerp(lead[i + 1], x - i), trail[i].lerp(trail[i + 1], x - i)
        return f.lerp(b, v)
    for bm, c in bee.vein_parts(pos, veins, seed, 0.0024, VEIN, VEIN_PALE, thickness=0.008,
                                normal=d.cross(perp)):
        mb.add(bm, c, smooth=False)


def build():
    body = nh.MeshBuilder()
    body.add(nh.ellipsoid((0, -0.36, 0.02), (0.09, 0.07, 0.085), subdivisions=3), BODY)      # head
    body.add(nh.ellipsoid((0, -0.17, 0.04), (0.11, 0.15, 0.11), subdivisions=3), BODY)      # thorax
    body.add(cc.limb([(0, -0.03, 0.03), (0, 0.02, 0.02)], [0.03, 0.025]), BODY)               # waist
    body.add(nh.ellipsoid((0, 0.20, 0.0), (0.10, 0.20, 0.09), subdivisions=3), BODY)        # abdomen
    fused = body.fuse(voxel=0.012, smooth=4)
    fused = cc.sculpt(fused, cc.fuzz_disp(0.006, 45.0))

    def paint(co, n):
        c = BODY
        if -0.3 < co.y < -0.02:
            c = fuzzy(BODY, HAIR)(co, n)                      # hairy thorax
        if co.y > 0.05:
            band = 0.5 + 0.5 * math.sin((co.y - 0.05) * 38.0)
            c = nh.lerp(BODY, HAIR, 0.45 * nh.smoothstep(0.7, 0.9, band))
        return cc.mottle(c, co, 0.1, 30.0)
    mb = nh.MeshBuilder()
    mb.add(fused, paint)
    for sx in (1, -1):
        mb.add(nh.ellipsoid((sx * 0.07, -0.38, 0.03), (0.035, 0.05, 0.06), subdivisions=2), EYE)
        mb.add(nh.tube([(sx * 0.03, -0.42, 0.07), (sx * 0.08, -0.52, 0.14), (sx * 0.14, -0.64, 0.12)],
                       [0.008, 0.007, 0.005], sides=5), LEG)
        wing(mb, sx, (sx * 0.06, -0.22, 0.12), 0.55, 0.16, 18, 18, FORE_VEINS, 21 + sx)
        wing(mb, sx, (sx * 0.06, -0.12, 0.10), 0.40, 0.11, 28, 12, HIND_VEINS, 25 + sx)
        for k, (y, out, back) in enumerate(((-0.22, 0.20, -0.12), (-0.15, 0.24, 0.05), (-0.08, 0.26, 0.25))):
            hip = Vector((sx * 0.07, y, -0.04))
            knee = hip + Vector((sx * out * 0.6, back * 0.4, -0.06))
            foot = hip + Vector((sx * out, back, -0.16))
            mb.add(nh.tube([hip, knee, foot], [0.014, 0.011, 0.006], sides=5), LEG)
            if k == 2:      # branched hairs on the hind legs
                for j in range(5):
                    p = knee.lerp(foot, j / 5)
                    mb.add(cc.cone(p, p + Vector((sx * 0.03, 0.01, -0.01)), 0.004, sides=3), HAIR)
    obj = mb.to_object("Melittosphex", roughness=0.5)
    cc.centre(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Melittosphex", background=(0.22, 0.32, 0.20), views=((35, 25), (0, 80)), size=640)
