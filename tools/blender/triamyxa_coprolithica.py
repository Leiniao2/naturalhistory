"""
Procedural Triamyxa coprolithica (Late Triassic myxophagan beetle, ~1.5 mm) for map colonies.

A tiny beetle from Krasiejów in Poland, found perfectly preserved in three dimensions
inside a fossil dropping, probably of the dinosaur relative Silesaurus that swallowed it by
accident (Qvarnström et al. 2021): an elongate, spindle-shaped, convex body about 2.4 times
as long as wide, tapering to a point behind; a prognathous head with large bulging eyes and
short clubbed antennae; a trapezoid pronotum widening back to the elytral base; elytra a
little shorter than the abdomen, whose pointed tip shows behind them; slender legs. Like its living relatives it likely
grazed algae on damp surfaces at the water's edge. Faces -Y, pivot on the ground.

Output: Assets/Resources/Models/Species/Triamyxa.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402

SHELL = (0.16, 0.10, 0.06)
SHINE = (0.46, 0.30, 0.16)
HEAD = (0.12, 0.08, 0.05)
LEG = (0.42, 0.28, 0.14)
EYE = (0.02, 0.02, 0.02)
BASE = 0.06


def elytra_col(co, n):
    c = nh.lerp(SHELL, SHINE, 0.6 * nh.smoothstep(0.5, 0.95, n.z) * nh.smoothstep(0.05, -0.15, co.y))
    if abs(co.x) < 0.008 and co.y > -0.16:          # elytral suture
        c = nh.lerp(c, (0.05, 0.03, 0.02), 0.8)
    # fine rows of punctures
    k = 0.5 + 0.5 * math.sin(co.x * 140.0)  # punctate striae
    return nh.lerp(c, (0.08, 0.05, 0.03), 0.3 * nh.smoothstep(0.85, 1.0, k))


def build():
    mb = nh.MeshBuilder()
    z0 = BASE + 0.10
    # elytra: a convex spindle, widest just behind the shoulders, tapering to the apex
    mb.add(ik.body([(0, -0.17, z0, 0.0, 0.0), (0, -0.165, z0, 0.16, 0.09), (0, -0.14, z0 + 0.01, 0.19, 0.13),
                    (0, -0.04, z0 + 0.015, 0.195, 0.145), (0, 0.08, z0 + 0.01, 0.185, 0.135),
                    (0, 0.19, z0, 0.165, 0.115), (0, 0.29, z0 - 0.01, 0.115, 0.08), (0, 0.36, z0 - 0.02, 0.035, 0.03),
                    (0, 0.375, z0 - 0.02, 0.0, 0.0)], sides=24, steps=4), elytra_col)
    # the pointed abdominal tip showing behind the elytra (ventrites 5-6)
    mb.add(ik.body([(0, 0.25, z0 - 0.05, 0.0, 0.0), (0, 0.26, z0 - 0.05, 0.08, 0.05), (0, 0.36, z0 - 0.035, 0.06, 0.045),
                    (0, 0.42, z0 - 0.03, 0.025, 0.02), (0, 0.45, z0 - 0.03, 0.0, 0.0)], sides=12), HEAD)
    # pronotum: trapezoid, narrow in front, as wide as the elytra behind, convex
    mb.add(ik.body([(0, -0.36, z0 - 0.01, 0.0, 0.0), (0, -0.355, z0 - 0.01, 0.11, 0.06), (0, -0.33, z0, 0.13, 0.085),
                    (0, -0.26, z0 + 0.005, 0.165, 0.10), (0, -0.19, z0 + 0.005, 0.185, 0.105), (0, -0.165, z0, 0.175, 0.08),
                    (0, -0.16, z0, 0.0, 0.0)], sides=20, steps=3, power=2.3),
           lambda co, n: nh.lerp(HEAD, SHINE, 0.45 * nh.smoothstep(0.6, 0.95, n.z)))
    # head: prognathous, visible from above, with big bulging eyes at the sides
    hc = Vector((0, -0.42, z0 - 0.02))
    mb.add(nh.uv_ellipsoid(hc, (0.10, 0.08, 0.06), 14, 9), HEAD)
    mb.add(nh.uv_ellipsoid(hc + Vector((0, -0.07, -0.01)), (0.065, 0.04, 0.035), 10, 6), HEAD)    # clypeus
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid(hc + Vector((s * 0.09, 0.0, 0.01)), (0.035, 0.045, 0.04), 10, 7),
               ik.shade(EYE, 0.6))
        # short antennae with a three-segment club
        a0 = hc + Vector((s * 0.07, -0.06, 0.01))
        d = Vector((s * 0.55, -0.8, 0.05)).normalized()
        mb.add(nh.tube([a0, a0 + d * 0.10], [0.010, 0.008], sides=6), LEG)
        for k_, rr in enumerate((0.013, 0.017, 0.019)):
            mb.add(nh.uv_ellipsoid(a0 + d * (0.115 + 0.035 * k_), (rr, rr, rr * 0.8), 8, 5), HEAD)
        # slender legs: femur out and down, tibia down to the ground, a short tarsus
        for y, fy, out in ((-0.30, -0.36, 0.28), (-0.10, -0.02, 0.31), (0.00, 0.20, 0.30)):
            hip = Vector((s * 0.09, y, BASE + 0.03))
            knee = Vector((s * (out - 0.02), (y + fy) * 0.5, BASE + 0.07))
            ankle = Vector((s * out, fy, 0.012))
            foot = ankle + Vector((s * 0.02, (fy - y) * 0.25 + 0.0001, -0.01))
            ik.leg(mb, [hip, knee, ankle, foot], [0.016, 0.013, 0.009, 0.005], LEG, tarsi=3, claw=False, sides=8)
    obj = mb.to_object("Triamyxa", roughness=0.25)
    nh.ground_to_zero(obj)
    zs = [v.co.z for v in obj.data.vertices]
    print(f"height {max(zs):.3f}, hip {BASE:.3f} -> mapHip {BASE / max(zs):.2f}")
    return obj


if __name__ == "__main__":
    nh.run(build, "Triamyxa", ground=(0.36, 0.40, 0.22), views=((35, 30), (0, 80), (-90, 10)))
