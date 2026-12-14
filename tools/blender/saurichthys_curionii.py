"""
Procedural Saurichthys curionii (Middle Triassic ray-finned fish, ~50 cm) for map colonies.

A slim ambush hunter shaped like a modern garfish or barracuda, from Monte San Giorgio:
a long, needle-like beak of a snout (about a quarter of its length) lined with small
teeth, a slender body with rows of bony scutes, the dorsal and anal fins set far back
opposite each other for a sudden lunge, and a symmetrical forked tail. Painted grey-green
above, silver below. Faces -Y, pivot at the body centre.

Output: Assets/Resources/Models/Species/Saurichthys.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_fish as fish  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_fish as jf  # noqa: E402
import nh_foil as nf  # noqa: E402


BACK = (0.20, 0.26, 0.22)
FLANK = (0.56, 0.60, 0.56)
BELLY = (0.90, 0.90, 0.86)
SCUTE = (0.14, 0.17, 0.15)
FIN = (0.36, 0.40, 0.34)

# jaws ~1/3 of the length: a long tapering wedge (not a needle) from a deep skull;
# the body is a slim spindle; the tail is an abbreviate-diphycercal symmetrical fork
OUT = jf.Outline([(-0.95, 0.004, -0.004, 0.004), (-0.86, 0.012, -0.013, 0.010), (-0.76, 0.021, -0.022, 0.017),
                  (-0.65, 0.031, -0.032, 0.025), (-0.54, 0.044, -0.044, 0.035), (-0.44, 0.058, -0.054, 0.044),
                  (-0.32, 0.066, -0.060, 0.048), (-0.10, 0.068, -0.060, 0.047), (0.12, 0.064, -0.057, 0.043),
                  (0.30, 0.052, -0.048, 0.034), (0.44, 0.038, -0.036, 0.024), (0.54, 0.024, -0.024, 0.015),
                  (0.60, 0.018, -0.018, 0.011), (0.63, 0.015, -0.015, 0.008)])


def skin(co):
    zt, zb = OUT.top(co.y), OUT.bot(co.y)
    z = (co.z - (zt + zb) * 0.5) / max(0.004, (zt - zb) * 0.5)
    c = nh.lerp(BELLY, FLANK, nh.smoothstep(-0.7, -0.1, z))
    c = nh.lerp(c, BACK, nh.smoothstep(0.3, 0.8, z))
    if co.y > -0.45:   # rows of scutes along the back, the midflank and the belly
        for zr in (0.85, 0.0, -0.8):
            if abs(z - zr) < 0.12:
                c = nh.lerp(c, SCUTE, 0.5 * (0.5 + 0.5 * math.sin(co.y * 120.0)))
    return c


def fin_col(u, v, co):
    return nh.lerp(FIN, (0.20, 0.22, 0.18), v * 0.6)


def build():
    mb = nh.MeshBuilder()
    OUT.body(mb, skin, stations=120, ring=24)
    def fin(origin, span, stations, th=0.010):
        mb.add(nf.foil(origin, (0, 1, 0), span, stations, th, rows=10, nc=8),
               lambda co, n: nh.lerp(FIN, (0.20, 0.22, 0.18), 0.4))
    # dorsal and anal fins far back, opposite each other: swept, round-tipped
    st = [(0.0, 0.0, 0.13), (0.04, 0.022, 0.125), (0.08, 0.050, 0.118), (0.115, 0.082, 0.112), (0.135, 0.100, 0.108)]
    fin((0, 0.30, OUT.top(0.30) - 0.006), (0, 0.45, 1), st)
    fin((0, 0.30, OUT.bot(0.30) + 0.006), (0, 0.45, -1), st)
    # caudal: two equal lobes, tapering to rounded points
    lobe = [(0.0, -0.045, 0.045), (0.07, -0.010, 0.068), (0.15, 0.030, 0.085), (0.22, 0.068, 0.096), (0.255, 0.086, 0.098)]
    fin((0, 0.585, 0.004), (0, 0.62, 0.78), lobe, th=0.012)
    fin((0, 0.585, -0.004), (0, 0.62, -0.78), lobe, th=0.012)
    # pectoral and small pelvic fins
    for sx in (1, -1):
        fin((sx * 0.036, -0.40, -0.032), (sx * 0.75, 0.45, -0.45),
            [(0.0, 0.0, 0.05), (0.04, 0.02, 0.055), (0.075, 0.045, 0.058), (0.09, 0.054, 0.058)], th=0.008)
        fin((sx * 0.030, 0.12, -0.050), (sx * 0.6, 0.45, -0.65),
            [(0.0, 0.0, 0.035), (0.03, 0.015, 0.04), (0.05, 0.03, 0.042), (0.06, 0.037, 0.042)], th=0.006)
    for sx in (1, -1):   # mouth line along the beak
        pts = [(sx * (fish.surface_x(OUT.top, OUT.bot, OUT.width, y, -0.002) + 0.0015), y, -0.002)
               for y in (-0.93, -0.80, -0.68, -0.58, -0.50)]
        mb.add(nh.tube(pts, [0.0025] * len(pts), sides=4), SCUTE)
    fish.eyes(mb, -0.46, 0.020, fish.surface_x(OUT.top, OUT.bot, OUT.width, -0.46, 0.020), 0.017, (0.85, 0.75, 0.40))
    return kit.finish(mb, "Saurichthys", pivot="center", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "Saurichthys", **fish.PREVIEW)
