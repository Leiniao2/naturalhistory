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

import math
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
BASE = 0.022   # body carried low on short furry legs
HIP = BASE - 0.015


def wing_col(u, v):
    c = nh.lerp(CREAM, (0.97, 0.95, 0.88), v * 0.4)
    for b in (0.35, 0.62):
        if abs(u - b - 0.1 * v) < 0.035:
            c = LINE
    return c


def fore_chord(u):
    """Forewing: broad, with the outer margin slanting back from a hooked (falcate) apex
    and a shallow notch just behind it (photos: Pairedmoths, Bombyx mori 4520/4521)."""
    w = 0.30 * (0.35 + 0.65 * nh.smoothstep(0.0, 0.4, u))
    front = -w * 0.22
    back = w * 0.78
    if u > 0.6:                         # outer margin slants back toward the apex
        t = (u - 0.6) / 0.4
        back = back + (front + 0.02 - back) * t ** 1.4
        back += 0.025 * math.sin(t * math.pi) * (1 if t < 0.8 else 0)   # the notch below the hook
    if u > 0.9:                         # the hook curls back
        front += (u - 0.9) * 0.6
    return (front, max(back, front + 0.006))


def hind_chord(u):
    w = 0.26 * (0.4 + 0.6 * nh.smoothstep(0.0, 0.35, u))
    if u > 0.65:
        w *= math.sqrt(max(0.0, 1 - ((u - 0.65) / 0.35) ** 2))
    w = max(w, 0.006)
    return (-w * 0.2, w * 0.8 + 0.01 * math.sin(u * 12))   # scalloped hind margin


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
    # wings: span ~2x the body length, held half spread and a little raised
    ik.place_wing(mb, lambda: ik.wing(0.56, fore_chord, wing_col, nu=18, nv=8, thickness=0.006,
                                      bend=lambda u, v: -0.03 * u * u),
                  hinge=(0.05, -0.10, BASE + 0.15), sweep=30, lift=12)
    ik.place_wing(mb, lambda: ik.wing(0.40, hind_chord, wing_col, nu=14, nv=7, thickness=0.006,
                                      bend=lambda u, v: -0.02 * u * u),
                  hinge=(0.05, 0.0, BASE + 0.14), sweep=52, lift=8)
    feet = []
    legs = [(-0.14, (0.11, -0.17, 0.05), (0.14, -0.22), 0),
            (-0.06, (0.13, -0.04, 0.05), (0.17, -0.01), 1),
            (0.02, (0.12, 0.10, 0.05), (0.15, 0.20), 2)]
    for s in (-1, 1):
        for y, (kx, ky, kz), (fx, fy), pair in legs:
            hip = Vector((s * 0.05, y, HIP))
            knee = Vector((s * kx, ky, BASE + kz))
            ankle = Vector((s * (fx - 0.01), fy - (0.04 if pair == 0 else -0.04 if pair == 2 else 0.0), 0.015))
            foot = Vector((s * fx, fy, 0.0))
            ik.leg(mb, [hip, knee, ankle, foot], [0.018, 0.014, 0.009, 0.004], ik.shade(CREAM_DARK, 0.2), tarsi=3)
            feet.append((pair, foot))
    return ik.ground_finish(mb, "DomesticSilkmoth", HIP, roughness=0.8, feet=feet)


# The caterpillar, the silkworm (species.json forms "caterpillar"): the final instar is 6-7.5 cm,
# longer than the moth's 4-5 cm wingspan (the moth model's span is 0.72 units, so ~1.1 units).
# Plump, smooth, creamy white to pale grey, the 2nd-3rd thoracic segments swollen into a hump
# behind the small, retractile grey-brown head; a pair of dark crescent "eye" marks on the
# 2nd abdominal segment and on the 5th; a short caudal horn on the 8th; stubby prolegs.
# (Commons: Silkworm (Bombyx mori).png labelled drawing, Bombyx mori caterpillar tagged2,
# Bombix mor larva.jpg, Bombyx mori 4520/4521; the zebra strain is a mutant, not modelled.)
LARVA = dict(length=1.1, segs=12, half_w=0.07, height=0.92, groove=0.96, rings_per_seg=5,
             width=((0.0, 0.55), (0.10, 0.95), (0.2, 1.0), (0.32, 0.86), (0.6, 0.9), (0.88, 0.82), (1.0, 0.45)),
             col=(0.90, 0.88, 0.82), band=(0.80, 0.78, 0.72), belly=(0.82, 0.80, 0.74),
             crescents=(4, (0.62, 0.56, 0.50), (0.30, 0.26, 0.24)),
             spots=((-0.55, (0.36, 0.32, 0.30), 0.18), (0.55, (0.36, 0.32, 0.30), 0.18)), spot_segs=(7, 7),
             head_r=0.032, head_col=(0.72, 0.66, 0.58), head_ratio=(1.0, 0.8, 0.9),
             antennae=0.01, legs=0.03, leg_col=(0.70, 0.62, 0.52), prolegs=(5, 6, 7, 8, 11),
             horn=0.06, horn_col=(0.78, 0.70, 0.60), gloss=0.35)


if __name__ == "__main__" and "--larva" in sys.argv:
    nh.run(lambda: ik.larva(LARVA, "Silkworm"), "Silkworm", **ik.GROUND_VIEWS)
elif __name__ == "__main__":
    nh.run(build, "DomesticSilkmoth", **ik.GROUND_VIEWS)
