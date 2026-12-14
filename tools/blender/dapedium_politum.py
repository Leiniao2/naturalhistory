"""
Procedural Dapedium politum (Early Jurassic dapediid fish, England and Germany) for map colonies.

A deep-bodied, almost disc-shaped ray-finned fish about 35 cm long, like a Jurassic
butterflyfish or bream: a nearly round outline, a small mouth with peg-like and button teeth
for crushing hard-shelled prey, a large eye, long low dorsal and anal fins running along the
back and belly, and a short tail stalk with a squarish tail fin. Its whole body was armoured
with thick, shiny, rhombic ganoid scales. Painted dark bronze with glossy, dark-rimmed
scales, a paler belly and dusky fins. Built with nh_jur_fish. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/dapedium_politum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Dapedium.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_fish as fish  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_fish as jf  # noqa: E402
import nh_foil  # noqa: E402

BACK = (0.18, 0.16, 0.12)
SCALE = (0.50, 0.40, 0.22)
BELLY = (0.80, 0.72, 0.52)
RIM = (0.10, 0.08, 0.05)
FIN = (0.22, 0.18, 0.12)

_CTRL = [(-0.5, 0.0, -0.04, 0.01), (-0.47, 0.08, -0.1, 0.05), (-0.38, 0.28, -0.26, 0.09), (-0.2, 0.42, -0.4, 0.11),
         (0.0, 0.45, -0.43, 0.11), (0.18, 0.38, -0.36, 0.09), (0.32, 0.2, -0.18, 0.06), (0.42, 0.08, -0.07, 0.03),
         (0.48, 0.06, -0.05, 0.02), (0.5, 0.06, -0.05, 0.018)]


def _smooth_rows(ctrl, per=6):
    """Catmull-Rom resample of the control rows so the disc outline is a smooth curve, not a
    polygon of straight segments (jf.Outline interpolates linearly)."""
    out = []
    n = len(ctrl)
    for i in range(n - 1):
        p0, p1, p2, p3 = ctrl[max(i - 1, 0)], ctrl[i], ctrl[i + 1], ctrl[min(i + 2, n - 1)]
        for k in range(per):
            t = k / per
            out.append(tuple(0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                    + (-a + 3 * b - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(ctrl[-1])
    return out


# depth ~0.75 of standard length (Lyme Regis D. politum and Holzmaden fossils, 1904 restoration):
# a deep oval rather than a perfect disc
OUT = jf.Outline([(y, t * 0.86, bt * 0.86, w) for y, t, bt, w in _smooth_rows(_CTRL)])


def skin(co):
    zt, zb = OUT.top(co.y), OUT.bot(co.y)
    z = (co.z - (zt + zb) * 0.5) / max(0.01, (zt - zb) * 0.5)
    c = nh.lerp(BELLY, SCALE, nh.smoothstep(-0.8, -0.2, z))
    c = nh.lerp(c, BACK, nh.smoothstep(0.3, 0.9, z))
    if co.y > -0.36:
        f = 30.0
        a = math.sin((co.y + co.z * 0.6) * f)
        b = math.sin((co.y - co.z * 0.6) * f)
        c = nh.lerp(RIM, c, nh.smoothstep(0.05, 0.3, min(abs(a), abs(b))))
    else:
        c = tuple(v * 0.8 for v in c)
    return c


def fin_col(u, v, co):
    return nh.lerp(FIN, (0.10, 0.08, 0.06), v * 0.7)


def build():
    mb = nh.MeshBuilder()
    OUT.body(mb, skin, stations=120, ring=44)
    # long low dorsal and anal fins: rounded outlines, highest in front, base sunk in the body,
    # thick at the base and thin at the edge (fish.fin), not triangles
    def median(y0, y1, hmax, sign, n=18):
        base, edge = [], []
        for i in range(n):
            u = i / (n - 1)
            y = y0 + (y1 - y0) * u
            zb = (OUT.top(y) - 0.012) if sign > 0 else (OUT.bot(y) + 0.012)
            # rises quickly at the front, then runs long and low, rounding off at the rear
            h = hmax * nh.smoothstep(0.0, 0.12, u) * (1.0 - 0.35 * u) * (0.35 + 0.65 * nh.smoothstep(1.0, 0.8, u))
            base.append((0.0, y, zb))
            edge.append((0.0, y + 0.045 * u + 0.01, zb + sign * (h + 0.012)))
        fish.fin(mb, base, edge, lambda u, v, co: fin_col(u, v, co), rows=4, th0=0.02, th1=0.004, normal=(1, 0, 0))
    median(-0.05, 0.42, 0.06, 1)
    median(0.08, 0.42, 0.055, -1)
    fc = lambda co, n: nh.lerp(FIN, (0.10, 0.08, 0.06), nh.smoothstep(0.5, 0.7, co.y) * 0.6)
    # tail: broad, shallowly forked, rounded lobe tips
    lobe = [(0.0, -0.03, 0.11), (0.06, -0.01, 0.12), (0.12, 0.02, 0.15), (0.17, 0.05, 0.18), (0.205, 0.09, 0.195)]
    for d in ((0, 0.12, 1), (0, 0.12, -1)):
        mb.add(nh_foil.foil((0, 0.48, 0.005), (0, 1, 0), d, lobe, 0.022, rows=12, nc=8), fc)
    for sx in (1, -1):
        # pectoral fins low behind the gill cover, swept back, rounded
        mb.add(nh_foil.foil((sx * 0.07, -0.27, -0.2), (0, 1, 0), (sx * 0.55, 0.25, -0.8),
                            [(0.0, 0.0, 0.08), (0.05, 0.02, 0.10), (0.1, 0.05, 0.10), (0.13, 0.08, 0.095)], 0.012), fc)
        # small pelvic fins on the belly
        mb.add(nh_foil.foil((sx * 0.04, 0.06, OUT.bot(0.06) + 0.02), (0, 1, 0), (sx * 0.4, 0.2, -0.9),
                            [(0.0, 0.0, 0.06), (0.04, 0.015, 0.07), (0.075, 0.04, 0.065)], 0.01), fc)
    for sx in (1, -1):
        pts = []
        for k in range(8):
            z = -0.22 + k * 0.055
            y = -0.34 + 0.03 * math.sin(k / 7 * math.pi)
            pts.append((sx * (fish.surface_x(OUT.top, OUT.bot, OUT.width, y, z) + 0.002), y, z))
        mb.add(nh.tube(pts, [0.006] * len(pts), sides=4), RIM)
    fish.eyes(mb, -0.4, 0.07, fish.surface_x(OUT.top, OUT.bot, OUT.width, -0.4, 0.07), 0.03, (0.85, 0.70, 0.35))
    return kit.finish(mb, "Dapedium", pivot="center", roughness=0.3)


if __name__ == "__main__":
    nh.run(build, "Dapedium", **fish.PREVIEW)
