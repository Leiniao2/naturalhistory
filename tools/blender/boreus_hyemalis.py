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

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

BRONZE = (0.10, 0.085, 0.045)      # glossy bronze-black tergites
HI = (0.75, 0.65, 0.35)
PALE = (0.62, 0.55, 0.36)          # pale yellowish pleural membrane along the abdomen sides
LEG = (0.55, 0.33, 0.13)           # long orange-brown legs
BEAK = (0.62, 0.38, 0.12)          # yellow-brown rostrum
ANT = (0.16, 0.11, 0.06)
HIP = 0.22


def _abdomen_col(co, n):
    """Dark glossy tergites over pale side membranes, with darker segment seams."""
    c = BRONZE
    side = nh.smoothstep(0.30, -0.15, n.z)           # below the mid-side: pale membrane
    c = nh.lerp(c, PALE, side * 0.85)
    seam = abs(math.sin((co.y + 0.12) / 0.072 * math.pi))
    c = nh.lerp(c, ik.darker(c, 0.6), nh.smoothstep(0.25, 0.0, seam) * 0.8)
    return nh.lerp(c, HI, max(0.0, n.dot(ik.LIGHT_DIR)) ** 14 * 0.7)


def build():
    """Slim, elongate snow scorpionfly (male): small head with big eyes drawn down into a long
    yellow-brown rostrum, a narrow thorax, a long cylindrical abdomen tilted up toward the
    upturned male genital bulb, two pairs of hooked bristle-like wing remnants, very long thin
    legs that hold the body high, and long thread antennae (photos: Commons Boreus hyemalis
    male/female series)."""
    mb = nh.MeshBuilder()
    body = ik.shade(BRONZE, gloss=0.75, under=0.4, power=14, hi_col=HI)
    # long abdomen: 10 segments, deepest in its front half, rising toward the tip
    rows = [(0, -0.13, HIP + 0.06, 0.0, 0.0), (0, -0.11, HIP + 0.06, 0.050, 0.050)]
    for k in range(9):
        t = k / 8
        y = -0.08 + t * 0.48
        w = 0.112 * (1.0 - 0.50 * t ** 1.6) * (0.85 + 0.15 * math.sin(math.pi * min(1.0, t * 2.5)))
        rows.append((0, y, HIP + 0.085 + 0.06 * t ** 1.5, w * 0.92, w))
    rows.append((0, 0.42, HIP + 0.15, 0.0, 0.0))
    mb.add(ik.body(rows, sides=18), _abdomen_col)
    # male genital bulb, turned up over the tip
    mb.add(nh.uv_ellipsoid((0, 0.43, HIP + 0.18), (0.042, 0.045, 0.05), 12, 8), ik.shade(ik.darker(LEG, 0.8), 0.6))
    for s in (-1, 1):
        mb.add(nh.tube([Vector((s * 0.015, 0.45, HIP + 0.20)), Vector((s * 0.02, 0.44, HIP + 0.245)),
                        Vector((s * 0.01, 0.41, HIP + 0.255))], [0.010, 0.007, 0.003], sides=5), ik.shade(LEG, 0.4))
    # narrow thorax, slightly humped at the mesonotum
    mb.add(ik.body([(0, -0.33, HIP + 0.06, 0.0, 0.0), (0, -0.32, HIP + 0.065, 0.032, 0.032),
                    (0, -0.27, HIP + 0.075, 0.048, 0.052), (0, -0.20, HIP + 0.085, 0.064, 0.070),
                    (0, -0.13, HIP + 0.08, 0.062, 0.066), (0, -0.10, HIP + 0.07, 0.0, 0.0)], sides=14), body)
    # head: small, big eyes, the face drawn straight down into the rostrum
    hc = Vector((0, -0.37, HIP + 0.075))
    mb.add(nh.uv_ellipsoid(hc, (0.046, 0.042, 0.052), 12, 8), body)
    beak = [hc + Vector((0, -0.012, -0.02)), hc + Vector((0, -0.025, -0.08)), hc + Vector((0, -0.028, -0.15)),
            hc + Vector((0, -0.022, -0.19))]
    mb.add(kit.limb(beak, [0.026, 0.020, 0.015, 0.010], sides=8), ik.shade(BEAK, 0.5))
    for s in (-1, 1):
        mb.add(nh.tube([beak[-1] + Vector((s * 0.006, 0, 0.01)), beak[-1] + Vector((s * 0.012, -0.008, -0.012))],
                       [0.006, 0.002], sides=4), ik.shade(ik.darker(BEAK, 0.6), 0.3))
        ik.compound_eye(mb, (s * 0.038, -0.375, HIP + 0.088), (0.026, 0.03, 0.034), (0.07, 0.05, 0.04))
        ik.antenna(mb, [(s * 0.016, -0.40, HIP + 0.10), (s * 0.06, -0.50, HIP + 0.22), (s * 0.13, -0.62, HIP + 0.27),
                        (s * 0.20, -0.74, HIP + 0.24), (s * 0.25, -0.82, HIP + 0.17)], 0.0065, 0.004, ANT, segs=22)
        # male's wing remnants: two pairs of hooked bristles lying back over the thorax
        for y, ln in ((-0.23, 0.17), (-0.15, 0.15)):
            r = Vector((s * 0.04, y, HIP + 0.14))
            pts = [r, r + Vector((s * 0.025, ln * 0.55, 0.035)), r + Vector((s * 0.012, ln, 0.02)),
                   r + Vector((s * 0.0, ln * 1.08, -0.01))]
            mb.add(kit.limb(pts, [0.011, 0.008, 0.005, 0.002], sides=6), ik.shade((0.40, 0.27, 0.10), 0.5))
    feet = []
    # very long, thin legs (hind legs longest), holding the body high off the snow
    legs = [(-0.30, (0.13, -0.40, 0.12), (0.17, -0.58), 0),
            (-0.23, (0.17, -0.22, 0.14), (0.30, -0.24), 1),
            (-0.16, (0.18, -0.02, 0.18), (0.29, 0.22), 2)]
    for s in (-1, 1):
        for y, (kx, ky, kz), (fx, fy), pair in legs:
            hip = Vector((s * 0.035, y, HIP + 0.03))
            knee = Vector((s * kx, ky, HIP + kz))
            ankle = Vector((s * (fx - 0.015), fy - 0.04 if pair == 0 else fy + (0.04 if pair == 2 else 0), 0.04))
            foot = Vector((s * fx, fy, 0.0))
            ik.leg(mb, [hip, knee, ankle, foot], [0.012, 0.010, 0.007, 0.0035], LEG, tarsi=5, claw=True, sides=6)
            feet.append((pair, foot))
    return ik.ground_finish(mb, "SnowScorpionfly", HIP, roughness=0.35, feet=feet)


if __name__ == "__main__":
    nh.run(build, "SnowScorpionfly", ground=(0.86, 0.88, 0.92), views=((35, 25), (0, 80), (-90, 8)))
