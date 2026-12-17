"""
Procedural Melittosphex burmensis (mid-Cretaceous bee-like wasp, Burmese amber, Myanmar), flying.

A tiny insect, about 3 mm long, preserved in roughly 99-million-year-old amber and described
in 2006 as the oldest bee-like fossil. It mixes wasp features (narrow hind legs, wing veins)
with bee ones: branched, feathery body hairs of the kind bees use to pick up pollen, so it
probably visited early flowers. Dark brown body, a fuzzy thorax, a short waist, jointed legs
(five-part tarsi, slender hind legs), elbowed antennae, and two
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

BODY = (0.17, 0.11, 0.06)
HAIR = (0.58, 0.44, 0.27)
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


def leg(mb, sx, hip, knee, ankle, toe, r=0.012, hind=False):
    """Coxa at the hip, femur, tibia and a five-part tarsus, so the joints read."""
    mb.add(nh.uv_ellipsoid(hip, (0.018, 0.018, 0.02), segments=8, rings=5), BODY)    # coxa
    mb.add(nh.tube([hip, knee], [r, r * 0.85], sides=6), LEG)                           # femur
    mb.add(nh.tube([knee, ankle], [r * 0.75, r * (0.85 if hind else 0.6)], sides=6), LEG)  # tibia
    prev = ankle
    for j in range(1, 6):
        t = j / 5
        p = ankle.lerp(toe, 1 - (1 - t) ** 1.4)   # long basitarsus, short distal joints
        mb.add(nh.tube([prev, p], [r * 0.5, r * 0.4], sides=5), nh.lerp(LEG, HAIR, 0.25))
        prev = p
    for k in (-1, 1):  # paired claws
        mb.add(cc.cone(toe, toe + Vector((k * 0.008, 0.004, -0.012)), 0.003, sides=3), BODY)
    if hind:  # branched hairs on the hind tibia
        for j in range(5):
            p = knee.lerp(ankle, 0.15 + j * 0.17)
            mb.add(cc.cone(p, p + Vector((sx * 0.025, 0.012, -0.012)), 0.0035, sides=3), HAIR)


def build():
    body = nh.MeshBuilder()
    body.add(nh.ellipsoid((0, -0.36, 0.03), (0.095, 0.065, 0.085), subdivisions=3), BODY)     # head
    body.add(nh.ellipsoid((0, -0.19, 0.04), (0.10, 0.15, 0.10), subdivisions=3), BODY)       # mesosoma
    body.add(cc.limb([(0, -0.04, 0.03), (0, 0.02, 0.02)], [0.028, 0.03]), BODY)                # short petiole
    body.add(nh.ellipsoid((0, 0.19, 0.0), (0.095, 0.19, 0.085), subdivisions=3), BODY)       # metasoma
    fused = body.fuse(voxel=0.012, smooth=6)
    fused = cc.sculpt(fused, cc.fuzz_disp(0.0018, 90.0))

    def paint(co, n):
        c = BODY
        if -0.32 < co.y < -0.03:
            c = nh.lerp(BODY, HAIR, 0.35 * (0.5 + 0.5 * noise.noise(co * 40.0)))   # hairy mesosoma
        if co.y > 0.03:
            # dark tergites with narrow paler hind margins
            ph = ((co.y - 0.03) / 0.07) % 1.0
            c = nh.lerp(BODY, HAIR, 0.45 * nh.smoothstep(0.78, 0.95, ph) * max(0.0, n.z + 0.3))
        return cc.mottle(c, co, 0.08, 30.0)
    mb = nh.MeshBuilder()
    mb.add(fused, paint)
    for sx in (1, -1):
        # large oval compound eyes, flush with the sides of the head
        mb.add(nh.ellipsoid((sx * 0.066, -0.375, 0.035), (0.032, 0.042, 0.062), subdivisions=2), EYE)
        # elbowed antenna: scape, then a filiform flagellum
        sc0 = Vector((sx * 0.025, -0.42, 0.06))
        sc1 = Vector((sx * 0.045, -0.47, 0.12))
        mb.add(nh.tube([sc0, sc1], [0.009, 0.008], sides=5), LEG)
        mb.add(nh.tube([sc1, Vector((sx * 0.09, -0.56, 0.15)), Vector((sx * 0.15, -0.65, 0.13)),
                        Vector((sx * 0.19, -0.71, 0.09))], [0.007, 0.006, 0.006, 0.005], sides=5), LEG)
        wing(mb, sx, (sx * 0.06, -0.23, 0.12), 0.62, 0.17, 18, 18, FORE_VEINS, 21 + sx)
        wing(mb, sx, (sx * 0.06, -0.13, 0.10), 0.44, 0.115, 28, 12, HIND_VEINS, 25 + sx)
        # legs hanging in flight: fore forward-down, mid down, hind trailing
        leg(mb, sx, Vector((sx * 0.05, -0.26, -0.04)), Vector((sx * 0.13, -0.30, -0.10)),
            Vector((sx * 0.15, -0.37, -0.20)), Vector((sx * 0.17, -0.42, -0.30)))
        leg(mb, sx, Vector((sx * 0.06, -0.17, -0.05)), Vector((sx * 0.17, -0.12, -0.12)),
            Vector((sx * 0.21, -0.06, -0.24)), Vector((sx * 0.24, 0.0, -0.35)), r=0.011)
        leg(mb, sx, Vector((sx * 0.06, -0.09, -0.05)), Vector((sx * 0.18, 0.02, -0.12)),
            Vector((sx * 0.20, 0.20, -0.20)), Vector((sx * 0.21, 0.38, -0.26)), r=0.012, hind=True)
    obj = mb.to_object("Melittosphex", roughness=0.5)
    cc.centre(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Melittosphex", background=(0.22, 0.32, 0.20), views=((35, 25), (0, 80)), size=640)
