"""
Procedural Dytiscus marginalis (great diving beetle, Europe) swimming, for the map. A smooth,
flattened oval beetle 3-3.5 cm long, glossy dark olive-black with a yellow rim round the
shield behind the head and the wing cases; the hind legs are flattened oars fringed with
hairs, held out to the sides, the front legs carry sucker pads (males). Faces -Y, pivot at the
body centre (Swim).

Usage:
  blender --background --python tools/blender/dytiscus_marginalis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GreatDivingBeetle.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402
import math  # noqa: E402

OLIVE = (0.10, 0.11, 0.05)
RIM = (0.85, 0.66, 0.18)
LEG = (0.55, 0.38, 0.14)
HAIR = (0.75, 0.62, 0.35)


def oval_col(rim_at, side=0.55):
    base = ik.shade(OLIVE, gloss=0.85, under=0.3, power=18, hi_col=(0.75, 0.78, 0.55))

    def fn(co, n):
        if n.z < -0.2:
            return (0.30, 0.20, 0.06)                      # brownish underside
        if rim_at(co) or (abs(n.x) > side and n.z > -0.25):
            return ik.shade(RIM, 0.5)(co, n)
        if abs(co.x) < 0.004 and co.y > -0.02:
            return (0.02, 0.02, 0.01)                      # wing-case seam
        return base(co, n)
    return fn


def _half_w(rows, y):
    # elytral half-width at y (linear between rows): the yellow rim is the outer ~0.018 of it
    for a, b in zip(rows, rows[1:]):
        if a[1] <= y <= b[1]:
            t = (y - a[1]) / max(1e-6, b[1] - a[1])
            return a[3] + (b[3] - a[3]) * t
    return 0.0


def build():
    mb = nh.MeshBuilder()
    # wing cases: broad flat oval, widest behind the middle
    # Dytiscus: length : width : thickness about 1 : 0.58 : 0.27, the back an even low dome,
    # the belly flatter (centre raised so the underside is nearly flat)
    rows = [(0, -0.05, 0.010, 0.0, 0.0), (0, -0.04, 0.010, 0.20, 0.085), (0, 0.10, 0.018, 0.235, 0.105),
            (0, 0.26, 0.012, 0.22, 0.095), (0, 0.40, 0.002, 0.15, 0.06), (0, 0.47, -0.008, 0.0, 0.0)]
    mb.add(ik.body(rows, sides=32, power=2.0),
           oval_col(lambda co: 0.008 < co.z < 0.04 and abs(co.x) > _half_w(rows, co.y) - 0.022, side=2.0))
    # pronotum (shield) with yellow rim all round
    mb.add(ik.body([(0, -0.20, 0.002, 0.0, 0.0), (0, -0.19, 0.002, 0.13, 0.05), (0, -0.10, 0.008, 0.18, 0.068),
                    (0, -0.03, 0.010, 0.20, 0.082), (0, -0.01, 0.010, 0.0, 0.0)], sides=28, power=2.0),
           oval_col(lambda co: co.y < -0.18, side=0.8))
    # head
    mb.add(ik.body([(0, -0.30, -0.008, 0.0, 0.0), (0, -0.29, -0.008, 0.07, 0.03), (0, -0.24, -0.002, 0.11, 0.045),
                    (0, -0.18, 0.0, 0.10, 0.045), (0, -0.17, 0.0, 0.0, 0.0)], sides=20, power=2.0),
           oval_col(lambda co: co.y < -0.275, side=2.0))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.092, -0.240, 0.008), (0.016, 0.036, 0.024), (0.05, 0.04, 0.03))
        ik.antenna(mb, [(s * 0.06, -0.28, 0.01), (s * 0.12, -0.34, 0.02), (s * 0.18, -0.38, 0.01)], 0.006, 0.004, LEG, segs=11)
        mb.add(kit.limb([(s * 0.03, -0.29, -0.02), (s * 0.03, -0.32, -0.025), (s * 0.005, -0.335, -0.025)], [0.012, 0.009, 0.003], sides=5),
               ik.shade((0.3, 0.15, 0.05), 0.4))
        # front and middle legs (front ones with a sucker-pad disc)
        h = Vector((s * 0.06, -0.15, -0.04))
        k = Vector((s * 0.15, -0.22, -0.05))
        a = Vector((s * 0.20, -0.30, -0.045))
        ik.leg(mb, [h, k, a, a + Vector((s * 0.01, -0.05, 0))], [0.012, 0.011, 0.009, 0.004], LEG, tarsi=3, claw=True)
        mb.add(nh.uv_ellipsoid(a + Vector((0, -0.005, 0)), (0.022, 0.022, 0.008), 8, 4), ik.shade(LEG, 0.3))
        h = Vector((s * 0.08, -0.02, -0.05))
        k = Vector((s * 0.22, -0.06, -0.05))
        a = Vector((s * 0.30, -0.02, -0.04))
        ik.leg(mb, [h, k, a, a + Vector((s * 0.06, 0.02, 0))], [0.012, 0.011, 0.009, 0.004], LEG, tarsi=4, claw=True)
        # hind legs: flattened oars with hair fringes, swept out and back
        hip = Vector((s * 0.09, 0.08, -0.05))
        knee = Vector((s * 0.24, 0.12, -0.045))
        tip = Vector((s * 0.50, 0.30, -0.03))
        mb.add(nh.tube([hip, hip.lerp(knee, 0.5), knee], [0.02, 0.022, 0.018], sides=8), ik.shade(LEG, 0.35))
        d = (tip - knee).normalized()
        side = Vector((-d.y, d.x, 0)) * (1 if s > 0 else -1)
        # the oar: a flat blade (tibia + tarsus) with a pale hair fringe along its back edge
        oar = [knee + side * 0.0, knee.lerp(tip, 0.5), tip]
        mid = knee.lerp(tip, 0.5)
        ang = math.atan2(d.y, d.x)
        mb.add(nh.ellipsoid(mid, ((tip - knee).length * 0.52, 0.035, 0.008), 2, rotation=Matrix.Rotation(ang, 4, "Z")),
               ik.shade(LEG, 0.35))
        for t in [i / 9 for i in range(1, 9)]:
            p = knee.lerp(tip, t)
            mb.add(kit.cone(p, p + side * -0.0 + Vector((0, 0.05 * (1 - 0.4 * t), 0)) + d * 0.01, 0.009, sides=4), HAIR, smooth=False)
    return ik.flier_finish(mb, "GreatDivingBeetle", roughness=0.3)


if __name__ == "__main__":
    nh.run(build, "GreatDivingBeetle", **ik.WATER_VIEWS)
