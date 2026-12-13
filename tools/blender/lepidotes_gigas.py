"""
Procedural Lepidotes gigas (Early Jurassic ginglymodian fish, Europe) for map colonies.

A heavily armoured ray-finned fish, relative of today's gars, up to about 1 m long:
a deep, spindle-shaped body covered in thick, shiny, rhombic ganoid scales set in
diagonal rows, a small mouth with rows of button-like crushing teeth for snails and
shellfish, a single dorsal fin set far back opposite the anal fin, and a nearly
symmetrical tail fin. Bronze-olive scales with dark rims, pale belly and dusky fins.
Built with nh_jur_fish (nh_fish). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/lepidotes_gigas.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Lepidotes.fbx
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

BACK = (0.30, 0.30, 0.16)
SCALE = (0.62, 0.50, 0.24)
BELLY = (0.88, 0.82, 0.62)
RIM = (0.18, 0.15, 0.08)
FIN = (0.30, 0.26, 0.18)

# fusiform, only moderately compressed: about four times as long as deep (Lopez-Arbarello 2012)
OUT = jf.Outline([(-0.75, -0.01, -0.03, 0.01), (-0.72, 0.035, -0.065, 0.045), (-0.6, 0.11, -0.12, 0.09),
                  (-0.4, 0.17, -0.165, 0.115), (-0.15, 0.19, -0.175, 0.115), (0.1, 0.165, -0.15, 0.095),
                  (0.35, 0.10, -0.085, 0.055), (0.5, 0.065, -0.05, 0.033), (0.6, 0.055, -0.042, 0.024),
                  (0.63, 0.055, -0.042, 0.02)])


def skin(co):
    zt, zb = OUT.top(co.y), OUT.bot(co.y)
    z = (co.z - (zt + zb) * 0.5) / max(0.01, (zt - zb) * 0.5)
    c = nh.lerp(BELLY, SCALE, nh.smoothstep(-0.7, -0.2, z))
    c = nh.lerp(c, BACK, nh.smoothstep(0.3, 0.9, z))
    if co.y > -0.55:  # rhombic ganoid scales in diagonal rows (head behind the gill cover is bare)
        f = 34.0
        a = math.sin((co.y + co.z) * f)
        b = math.sin((co.y - co.z) * f)
        edge = min(abs(a), abs(b))
        c = nh.lerp(RIM, c, nh.smoothstep(0.05, 0.3, edge))
    else:
        c = tuple(v * 0.85 for v in c)
    return c


def fin_col(u, v, co):
    return nh.lerp(FIN, (0.18, 0.16, 0.12), v * 0.7)


def bez(p0, c, p1, n=12):
    p0, c, p1 = Vector(p0), Vector(c), Vector(p1)
    return [p0 * (1 - t) ** 2 + c * (2 * t * (1 - t)) + p1 * t * t for t in [k / (n - 1) for k in range(n)]]


def foil(mb, r0, c0, r1, c1, tip, th=0.02, hint=(1, 0, 0)):
    """Aerofoil fin: thick leading edge r0 -> tip (fringing fulcra), thin trailing edge
    r1 -> tip, ending in a rounded tip."""
    lead, trail = bez(r0, c0, tip), bez(r1, c1, tip)
    trail[-1] = trail[-1] + (trail[-2] - lead[-2]) * 0.3
    mb.add(cc.membrane(lead, trail, nv=6, thickness=th, normal_hint=Vector(hint)), FIN)


def build():
    mb = nh.MeshBuilder()
    OUT.body(mb, skin, stations=140, ring=48)
    t = OUT.top
    o = OUT.bot
    # short, deep dorsal behind mid-body, rounded tip, leading edge thick with fulcra
    foil(mb, (0, 0.04, t(0.04) - 0.01), (0, 0.10, t(0.04) + 0.10), (0, 0.24, t(0.24) - 0.01), (0, 0.25, t(0.24) + 0.05),
         (0, 0.20, t(0.12) + 0.14), th=0.022)
    # short, deep anal fin further back, near the peduncle
    foil(mb, (0, 0.26, o(0.26) + 0.01), (0, 0.31, o(0.26) - 0.09), (0, 0.42, o(0.42) + 0.01), (0, 0.44, o(0.42) - 0.04),
         (0, 0.40, o(0.30) - 0.12), th=0.02)
    # hemi-heterocercal caudal, one web: root at the peduncle, margin shallowly forked with
    # rounded lobe tips, the upper lobe a little longer; thick at the root, thin at the margin
    root = [Vector((0, 0.60 - 0.01 * math.sin(math.pi * k / 16), 0.052 - 0.094 * k / 16)) for k in range(17)]
    margin = (bez((0, 0.74, 0.25), (0, 0.84, 0.27), (0, 0.86, 0.20), 4)[:-1]
              + bez((0, 0.86, 0.20), (0, 0.76, 0.02), (0, 0.83, -0.17), 11)[:-1]
              + bez((0, 0.83, -0.17), (0, 0.81, -0.23), (0, 0.72, -0.21), 4))
    mb.add(cc.membrane(root, margin, nv=8, thickness=0.03, normal_hint=Vector((1, 0, 0))), FIN)
    for sx in (1, -1):
        # small pectorals low behind the gill cover, swept back
        foil(mb, (sx * 0.075, -0.52, -0.12), (sx * 0.13, -0.46, -0.17), (sx * 0.07, -0.45, -0.135),
             (sx * 0.11, -0.39, -0.16), (sx * 0.17, -0.34, -0.21), th=0.016, hint=(0, 0, 1))
        # small abdominal pelvics
        foil(mb, (sx * 0.06, -0.02, -0.165), (sx * 0.10, 0.03, -0.21), (sx * 0.05, 0.06, -0.16),
             (sx * 0.08, 0.10, -0.19), (sx * 0.12, 0.15, -0.24), th=0.014, hint=(0, 0, 1))
    # gill cover line
    for sx in (1, -1):
        pts = []
        for k in range(7):
            z = -0.12 + k * 0.038
            y = -0.55 + 0.03 * math.sin(k / 6 * math.pi)
            pts.append((sx * (fish.surface_x(OUT.top, OUT.bot, OUT.width, y, z) + 0.002), y, z))
        mb.add(nh.tube(pts, [0.006] * len(pts), sides=4), RIM)
    fish.eyes(mb, -0.64, 0.04, fish.surface_x(OUT.top, OUT.bot, OUT.width, -0.64, 0.04), 0.022, (0.85, 0.75, 0.4))
    return kit.finish(mb, "Lepidotes", pivot="center", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "Lepidotes", **fish.PREVIEW)
