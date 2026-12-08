"""
Procedural Hymenopus coronatus (orchid mantis, female, rainforests of Southeast Asia)
standing in ambush, for map colonies.

A praying mantis that looks like a flower: females are about 6-7 cm long, white flushed with
pink. The middle and hind legs carry broad, petal-like lobes on the femora; the abdomen is
broad and leaf-flat, tilted up at the tip; the short wings lie over it. In front a slender
prothorax rises to a triangular head with big conical eyes and a pointed crown, and the
spined raptorial forelegs are held folded, ready to strike at pollinating insects.
Stands on four legs; the forelegs are raised. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hymenopus_coronatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OrchidMantis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

WHITE = (0.98, 0.88, 0.91)
PINK = (0.93, 0.52, 0.68)
GREENISH = (0.80, 0.82, 0.62)
EYE = (0.70, 0.55, 0.55)
BROWN = (0.45, 0.30, 0.25)
BASE = 0.13
HIP = BASE - 0.005


def petal(co, n):
    """White with a pink blush toward the edges and the abdomen tip."""
    r = math.hypot(co.x, 0.0)
    c = nh.lerp(WHITE, PINK, nh.smoothstep(0.05, 0.22, r) * 0.8 + nh.smoothstep(0.35, 0.6, co.y) * 0.5)
    c = nh.lerp(c, ik.darker(c, 0.75), max(0.0, -n.z) * 0.5)
    return nh.lerp(c, (1, 1, 1), max(0.0, n.dot(ik.LIGHT_DIR)) ** 8 * 0.3)


def lobe(c, along, half_len, width, side, tilt=0.0):
    """A flat, rounded petal lobe centred at c, long axis `along`, sticking out to `side`."""
    a = Vector(along).normalized()
    out = a.cross(Vector((0, 0, 1)))
    out = Vector((out.x, out.y, 0)).normalized()
    if out.y < 0:
        out = -out                                       # lobes on the hind edge of the femur
    pts = []
    for k in range(16):
        t = k / 16 * math.tau
        x, y = math.cos(t) * half_len, math.sin(t) * width
        bulge = 1.0 if y > 0 else 0.55                  # mostly on the outer side
        pts.append(Vector(c) + a * x + out * (y * bulge) + Vector((0, 0, tilt * y)))
    return nh.flat_panel([tuple(p) for p in pts], 0.012)


def build():
    mb = nh.MeshBuilder()
    # abdomen: broad, flat, the tip tilted up; wings over it
    rows = [(0, -0.02, BASE + 0.05, 0.05, 0.04), (0, 0.08, BASE + 0.05, 0.13, 0.04), (0, 0.22, BASE + 0.06, 0.17, 0.035),
            (0, 0.36, BASE + 0.09, 0.15, 0.03), (0, 0.46, BASE + 0.15, 0.09, 0.025), (0, 0.50, BASE + 0.19, 0.0, 0.0)]
    mb.add(ik.body(rows, sides=18, power=2.0), petal)
    for s in (-1, 1):  # side flanges on the abdomen segments
        for k in range(4):
            y = 0.06 + k * 0.09
            mb.add(nh.uv_ellipsoid((s * 0.15, y, BASE + 0.055 + k * 0.008), (0.04, 0.035, 0.01), 8, 4), petal)
    ik.place_wing(mb, lambda: ik.wing(0.30, ik.ellipse_chord(0.09, offset=0.5, tip_round=0.5, root=0.6),
                                      lambda u, v: nh.lerp(WHITE, GREENISH, 0.2 + 0.3 * u), nu=8, nv=3),
                  hinge=(0.015, -0.03, BASE + 0.095), sweep=84, lift=-4)
    # thorax: mesothorax and the long prothorax rising to the head
    pro = [Vector((0, 0.0, BASE + 0.05)), Vector((0, -0.10, BASE + 0.08)), Vector((0, -0.22, BASE + 0.16)),
           Vector((0, -0.30, BASE + 0.24))]
    mb.add(kit.limb(pro, [0.05, 0.035, 0.03, 0.035], sides=10), petal)
    mb.add(nh.uv_ellipsoid((0, -0.25, BASE + 0.19), (0.06, 0.05, 0.015), 10, 6), petal)  # prothorax shield
    # triangular head with conical eyes and a pointed crown
    hc = Vector((0, -0.34, BASE + 0.27))
    mb.add(nh.uv_ellipsoid(hc, (0.07, 0.035, 0.05), 14, 8), petal)
    mb.add(kit.cone(hc + Vector((0, 0.0, 0.03)), hc + Vector((0, -0.01, 0.10)), 0.02, sides=6), petal, smooth=False)
    mb.add(nh.uv_ellipsoid(hc + Vector((0, -0.03, -0.04)), (0.03, 0.02, 0.035), 8, 6), PINK)
    for s in (-1, 1):
        ik.compound_eye(mb, hc + Vector((s * 0.075, 0.0, 0.025)), (0.03, 0.03, 0.035), EYE, (1, 0.9, 0.9))
        mb.add(kit.cone(hc + Vector((s * 0.085, 0, 0.04)), hc + Vector((s * 0.10, 0.0, 0.08)), 0.018, sides=6), EYE, smooth=False)
        ik.antenna(mb, [hc + Vector((s * 0.02, -0.03, 0.03)), hc + Vector((s * 0.06, -0.15, 0.10)),
                        hc + Vector((s * 0.12, -0.30, 0.08))], 0.004, 0.002, BROWN, segs=12)
        # raptorial forelegs, folded and raised in front of the body
        hip = Vector((s * 0.03, -0.27, BASE + 0.18))
        knee = Vector((s * 0.07, -0.36, BASE + 0.06))
        wrist = Vector((s * 0.06, -0.30, BASE + 0.18))
        claw = wrist + Vector((0, -0.07, -0.04))
        mb.add(kit.limb([hip, hip.lerp(knee, 0.5) + Vector((s * 0.01, -0.01, 0)), knee], [0.014, 0.02, 0.012], sides=8), petal)
        mb.add(nh.tube([knee, wrist], [0.016, 0.012], sides=6), petal)
        mb.add(nh.tube([wrist, claw], [0.009, 0.002], sides=5), PINK)
        for k in range(4):  # spines on the femur
            b = hip.lerp(knee, 0.3 + 0.17 * k)
            mb.add(kit.cone(b, b + Vector((-s * 0.012, 0.012, 0.0)), 0.005, sides=4), BROWN, smooth=False)
    # middle and hind legs: petal lobes on the femora
    feet = []
    for s in (-1, 1):
        for y, (kx, ky, kz), (fx, fy) in ((0.0, (0.28, -0.10, 0.08), (0.36, -0.24)),
                                          (0.04, (0.30, 0.16, 0.08), (0.36, 0.38))):
            hip = Vector((s * 0.04, y, HIP))
            knee = Vector((s * kx, ky, BASE + kz))
            ankle = Vector((s * fx, fy, 0.02))
            foot = Vector((s * (fx + 0.02), fy + (0.04 if fy > 0 else -0.04), 0.0))
            ik.leg(mb, [hip, knee, ankle, foot], [0.016, 0.012, 0.008, 0.004], petal, tarsi=3)
            mid = hip.lerp(knee, 0.62) + Vector((0, 0, -0.004))
            mb.add(lobe(mid, knee - hip, (knee - hip).length * 0.36, 0.085, s, tilt=0.15),
                   lambda co, n: nh.lerp(petal(co, n), PINK, 0.35), smooth=False)
            feet.append(foot)
    obj = ik.ground_finish(mb, "OrchidMantis", HIP, roughness=0.5)
    ys = [v.co.y for v in obj.data.vertices]
    print("feet y", [round(f.y, 3) for f in feet], "body y", round(min(ys), 3), round(max(ys), 3))
    return obj


if __name__ == "__main__":
    nh.run(build, "OrchidMantis", **ik.GROUND_VIEWS)
