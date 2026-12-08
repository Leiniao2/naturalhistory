"""
Procedural Bombyx mori (domestic silkmoth) walking, for map colonies.

A plump, furry, creamy-white moth about 2-2.5 cm long with a wingspan of 4-5 cm, bred from the
wild Bombyx mandarina in China over some 5,000 years. The adults cannot fly: the small white
wings, with faint brownish cross lines and a hooked forewing tip, are held half spread and
fluttered as it walks. A heavy, ringed abdomen; dark, comb-like (bipectinate) antennae; no
working mouthparts. Its caterpillar spins the silk cocoon.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/bombyx_mori.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DomesticSilkmoth.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

CREAM = (0.93, 0.90, 0.80)
CREAM_DARK = (0.78, 0.74, 0.62)
LINE = (0.62, 0.55, 0.42)
ANT = (0.25, 0.18, 0.12)
BASE = 0.045
HIP = BASE - 0.015


def wing_col(u, v):
    c = nh.lerp(CREAM, (0.97, 0.95, 0.88), v * 0.4)
    for b in (0.35, 0.62):
        if abs(u - b - 0.1 * v) < 0.02:
            c = LINE
    return c


def build():
    mb = nh.MeshBuilder()
    fur = ik.shade(CREAM, 0.15, under=0.4, mottle=0.08, mscale=70.0)

    def body_col(co, n):
        c = fur(co, n)
        if co.y > 0.0 and (co.y * 16) % 1.0 < 0.12:
            c = nh.lerp(c, CREAM_DARK, 0.7)
        return c
    mb.add(ik.body([(0, -0.24, BASE + 0.07, 0.0, 0.0), (0, -0.23, BASE + 0.07, 0.05, 0.05), (0, -0.17, BASE + 0.08, 0.085, 0.08),
                    (0, -0.06, BASE + 0.09, 0.10, 0.09), (0, 0.10, BASE + 0.08, 0.12, 0.10), (0, 0.26, BASE + 0.07, 0.09, 0.08),
                    (0, 0.36, BASE + 0.06, 0.04, 0.04), (0, 0.38, BASE + 0.06, 0.0, 0.0)], sides=16), body_col)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.04, -0.22, BASE + 0.06), (0.02, 0.02, 0.022), (0.08, 0.06, 0.05))
        base = Vector((s * 0.025, -0.23, BASE + 0.1))
        tip = Vector((s * 0.12, -0.33, BASE + 0.2))
        ik.antenna(mb, [base, base.lerp(tip, 0.5) + Vector((0, 0, 0.02)), tip], 0.006, 0.004, ANT, segs=6)
        for k in range(8):
            p = base.lerp(tip, (k + 1) / 9)
            for side in (-1, 1):
                d = Vector((side * 0.5 * s, -0.3, 0.5)) * 0.045 * (1.0 - abs(k - 3.5) / 6)
                mb.add(nh.tube([p, p + d], [0.003, 0.002], sides=4), ANT)
    # wings half spread, small and rounded with a hooked forewing tip
    ik.place_wing(mb, lambda: ik.wing(0.40, ik.ellipse_chord(0.26, offset=0.25, tip_round=0.3, root=0.4, skew=-0.12),
                                      wing_col, nu=10, nv=6, thickness=0.006),
                  hinge=(0.05, -0.10, BASE + 0.15), sweep=34, lift=28)
    ik.place_wing(mb, lambda: ik.wing(0.28, ik.ellipse_chord(0.22, offset=0.2, tip_round=0.45, root=0.5),
                                      wing_col, nu=8, nv=5, thickness=0.006),
                  hinge=(0.05, 0.0, BASE + 0.14), sweep=58, lift=22)
    feet = []
    legs = [(-0.14, (0.13, -0.18, 0.07), (0.18, -0.26), 0),
            (-0.06, (0.16, -0.03, 0.08), (0.22, 0.01), 1),
            (0.02, (0.15, 0.12, 0.08), (0.18, 0.28), 2)]
    for s in (-1, 1):
        for y, (kx, ky, kz), (fx, fy), pair in legs:
            hip = Vector((s * 0.05, y, HIP))
            knee = Vector((s * kx, ky, BASE + kz))
            ankle = Vector((s * (fx - 0.01), fy - (0.04 if pair == 0 else -0.04 if pair == 2 else 0.0), 0.015))
            foot = Vector((s * fx, fy, 0.0))
            ik.leg(mb, [hip, knee, ankle, foot], [0.012, 0.010, 0.007, 0.003], ik.shade(CREAM_DARK, 0.2), tarsi=3)
            feet.append((pair, foot))
    return ik.ground_finish(mb, "DomesticSilkmoth", HIP, roughness=0.8, feet=feet)


if __name__ == "__main__":
    nh.run(build, "DomesticSilkmoth", **ik.GROUND_VIEWS)
