"""
Procedural Aspidorhynchus acutirostris (Late Jurassic aspidorhynchid fish, Solnhofen, Germany)
for map colonies.

A slim, fast predatory fish about 60 cm long, shaped like a garfish or needlefish: a very
long, pointed snout in which the upper jaw runs well past the shorter lower jaw, a long,
torpedo-shaped body covered with big, shiny ganoid scales (a row of deep scales along each
flank), dorsal and anal fins set far back near the forked tail. Painted steel-blue back,
silver flanks and a white belly. Built with nh_jur_fish. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/aspidorhynchus_acutirostris.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Aspidorhynchus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_fish as fish  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_fish as jf  # noqa: E402
import nh_cre_core as cc  # noqa: E402
from mathutils import Vector  # noqa: E402

BACK = (0.16, 0.24, 0.32)
SILVER = (0.70, 0.74, 0.76)
BELLY = (0.94, 0.94, 0.90)
RIM = (0.30, 0.34, 0.38)
FIN = (0.30, 0.36, 0.40)

OUT = jf.Outline([(-1.0, 0.005, -0.0, 0.004), (-0.85, 0.012, -0.004, 0.008), (-0.7, 0.03, -0.02, 0.018), (-0.6, 0.06, -0.05, 0.035),
                  (-0.5, 0.085, -0.075, 0.05), (-0.3, 0.1, -0.09, 0.06), (0.0, 0.1, -0.09, 0.058), (0.3, 0.08, -0.07, 0.045),
                  (0.5, 0.045, -0.04, 0.025), (0.6, 0.03, -0.028, 0.016), (0.64, 0.03, -0.028, 0.014)])


def skin(co):
    zt, zb = OUT.top(co.y), OUT.bot(co.y)
    z = (co.z - (zt + zb) * 0.5) / max(0.005, (zt - zb) * 0.5)
    c = nh.lerp(BELLY, SILVER, nh.smoothstep(-0.8, -0.2, z))
    c = nh.lerp(c, BACK, nh.smoothstep(0.2, 0.7, z))
    if co.y > -0.52:
        f = 40.0
        a = math.sin(co.y * f)
        b = math.sin(co.z * f * 1.4)
        c = nh.lerp(RIM, c, 0.75 + 0.25 * nh.smoothstep(0.04, 0.25, min(abs(a), abs(b))))
    return c


def fin_col(u, v, co):
    return nh.lerp(FIN, (0.15, 0.20, 0.25), v * 0.7)


def bez(p0, c, p1, n=12):
    p0, c, p1 = Vector(p0), Vector(c), Vector(p1)
    return [p0 * (1 - t) ** 2 + c * (2 * t * (1 - t)) + p1 * t * t for t in [k / (n - 1) for k in range(n)]]


def foil(mb, r0, c0, r1, c1, tip, th=0.016, hint=(1, 0, 0)):
    """Aerofoil fin: thick leading edge r0 -> tip, thin trailing edge r1 -> tip, rounded tip."""
    lead, trail = bez(r0, c0, tip), bez(r1, c1, tip)
    trail[-1] = trail[-1] + (trail[-2] - lead[-2]) * 0.3
    mb.add(cc.membrane(lead, trail, nv=6, thickness=th, normal_hint=Vector(hint)), FIN)


def build():
    mb = nh.MeshBuilder()
    OUT.body(mb, skin, stations=160, ring=32)
    # lower jaw: shorter than the snout
    mb.add(nh.tube([(0, -0.5, -0.05), (0, -0.7, -0.03), (0, -0.82, -0.012)], [0.02, 0.01, 0.002], sides=8), SILVER)
    t, o = OUT.top, OUT.bot
    # dorsal and anal fins far back, opposite each other, swept, rounded tips
    foil(mb, (0, 0.27, t(0.27) - 0.005), (0, 0.31, t(0.27) + 0.06), (0, 0.42, t(0.42) - 0.005), (0, 0.44, t(0.42) + 0.03),
         (0, 0.40, t(0.32) + 0.085))
    foil(mb, (0, 0.29, o(0.29) + 0.005), (0, 0.33, o(0.29) - 0.055), (0, 0.44, o(0.44) + 0.005), (0, 0.46, o(0.44) - 0.025),
         (0, 0.42, o(0.34) - 0.075))
    # deeply forked, symmetrical homocercal caudal: one web from the peduncle root to the margin
    root = [Vector((0, 0.60 - 0.008 * math.sin(math.pi * k / 16), 0.03 - 0.058 * k / 16)) for k in range(17)]
    margin = (bez((0, 0.76, 0.20), (0, 0.87, 0.24), (0, 0.885, 0.19), 4)[:-1]
              + bez((0, 0.885, 0.19), (0, 0.52, 0.0), (0, 0.885, -0.18), 13)[:-1]
              + bez((0, 0.885, -0.18), (0, 0.87, -0.23), (0, 0.76, -0.19), 4))
    mb.add(cc.membrane(root, margin, nv=8, thickness=0.022, normal_hint=Vector((1, 0, 0))), FIN)
    for sx in (1, -1):
        # pectorals low behind the head, swept back; small abdominal pelvics
        foil(mb, (sx * 0.05, -0.42, -0.06), (sx * 0.09, -0.37, -0.10), (sx * 0.045, -0.36, -0.07),
             (sx * 0.07, -0.31, -0.09), (sx * 0.12, -0.28, -0.12), th=0.012, hint=(0, 0, 1))
        foil(mb, (sx * 0.04, 0.04, -0.08), (sx * 0.06, 0.08, -0.11), (sx * 0.035, 0.10, -0.08),
             (sx * 0.05, 0.13, -0.10), (sx * 0.075, 0.16, -0.125), th=0.01, hint=(0, 0, 1))
    fish.eyes(mb, -0.55, 0.02, fish.surface_x(OUT.top, OUT.bot, OUT.width, -0.55, 0.02), 0.018, (0.85, 0.80, 0.55))
    return kit.finish(mb, "Aspidorhynchus", pivot="center", roughness=0.3)


if __name__ == "__main__":
    nh.run(build, "Aspidorhynchus", **fish.PREVIEW)
