"""
Procedural Boreus hyemalis (snow scorpionfly, Europe): a tiny (3-5 mm) flightless scorpionfly
active on snow in winter. Bronze-black glossy body with a rounded, high-domed abdomen, the head
drawn down into a long beak (rostrum), long thread antennae and long thin brown legs for
hopping. The male's wings are reduced to two pairs of curved bristle-like spines over its back.
Faces -Y, pivot on the ground (Ground, mapLegs 3, Hop gait).

Usage:
  blender --background --python tools/blender/boreus_hyemalis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SnowScorpionfly.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

BRONZE = (0.14, 0.12, 0.05)
HI = (0.75, 0.65, 0.35)
LEG = (0.42, 0.26, 0.12)
BEAK = (0.30, 0.18, 0.08)
HIP = 0.17


def build():
    mb = nh.MeshBuilder()
    body = ik.shade(BRONZE, gloss=0.75, under=0.4, power=14, hi_col=HI)
    # domed abdomen, sloping down to the tip
    mb.add(ik.body([(0, -0.02, HIP + 0.08, 0.0, 0.0), (0, 0.0, HIP + 0.09, 0.08, 0.08),
                    (0, 0.10, HIP + 0.12, 0.12, 0.12), (0, 0.22, HIP + 0.11, 0.11, 0.11),
                    (0, 0.32, HIP + 0.07, 0.07, 0.07), (0, 0.38, HIP + 0.04, 0.0, 0.0)], sides=18), body)
    # thorax
    mb.add(ik.body([(0, -0.20, HIP + 0.06, 0.0, 0.0), (0, -0.19, HIP + 0.065, 0.05, 0.05),
                    (0, -0.10, HIP + 0.07, 0.07, 0.065), (0, 0.0, HIP + 0.07, 0.065, 0.06),
                    (0, 0.02, HIP + 0.07, 0.0, 0.0)], sides=14), body)
    # head and long downward beak
    mb.add(nh.uv_ellipsoid((0, -0.25, HIP + 0.08), (0.05, 0.05, 0.055), 12, 8), body)
    beak = [Vector((0, -0.28, HIP + 0.05)), Vector((0, -0.31, HIP - 0.02)), Vector((0, -0.32, HIP - 0.10))]
    mb.add(kit.limb(beak, [0.03, 0.022, 0.013], sides=8), ik.shade(BEAK, 0.4))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.045, -0.26, HIP + 0.09), (0.022, 0.025, 0.028), (0.06, 0.05, 0.04))
        ik.antenna(mb, [(s * 0.02, -0.29, HIP + 0.11), (s * 0.07, -0.38, HIP + 0.20), (s * 0.12, -0.50, HIP + 0.19),
                        (s * 0.15, -0.58, HIP + 0.14)], 0.008, 0.005, LEG, segs=16)
        # male's wing remnants: curved spines over the back
        for y, ln in ((-0.12, 0.16), (-0.05, 0.13)):
            r = Vector((s * 0.05, y, HIP + 0.11))
            pts = [r, r + Vector((s * 0.03, ln * 0.5, 0.05)), r + Vector((s * 0.01, ln, 0.07))]
            mb.add(kit.limb(pts, [0.016, 0.01, 0.003], sides=6), ik.shade((0.30, 0.20, 0.08), 0.5))
    feet = []
    legs = [(-0.17, (0.17, -0.24, 0.12), (0.22, -0.32), 0),
            (-0.09, (0.19, -0.06, 0.12), (0.27, -0.02), 1),
            (-0.02, (0.20, 0.14, 0.22), (0.26, 0.36), 2)]
    for s in (-1, 1):
        for y, (kx, ky, kz), (fx, fy), pair in legs:
            hip = Vector((s * 0.045, y, HIP))
            knee = Vector((s * kx, ky, HIP + kz - 0.1))
            ankle = Vector((s * (fx - 0.01), fy - 0.03 if pair == 0 else fy + (0.03 if pair == 2 else 0), 0.035))
            foot = Vector((s * fx, fy, 0.0))
            ik.leg(mb, [hip, knee, ankle, foot], [0.016, 0.013, 0.009, 0.004], LEG, tarsi=4, claw=True)
            feet.append((pair, foot))
    return ik.ground_finish(mb, "SnowScorpionfly", HIP, roughness=0.35, feet=feet)


if __name__ == "__main__":
    nh.run(build, "SnowScorpionfly", ground=(0.86, 0.88, 0.92), views=((35, 25), (0, 80), (-90, 8)))
