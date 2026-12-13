"""
Procedural Oncorhynchus rastrosus (Late Miocene to earliest Pliocene of the North
Pacific coast) for map colonies: the "spike-toothed" (formerly "sabre-toothed") salmon.

The largest salmon known, about 2.4-2.7 m long: a plankton-straining fish with many
gill rakers. Breeding adults carried a pair of short, curved premaxillary spikes that
stuck out sideways from the snout tip like a warthog's tusks (Claeson et al. 2024,
PLOS ONE; earlier reconstructions had them pointing down as fangs). Shown in
sockeye-like spawning colours after Ray Troll's 2023 restoration: red flanks, olive
head, pale lower jaw and belly, green-olive tail. Built with nh_fish.py helpers.
Faces -Y, pivot at the body centre. Dossier: tools/dossiers/animals/oncorhynchus_rastrosus.md

Usage:
  blender --background --python tools/blender/oncorhynchus_rastrosus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OncorhynchusRastrosus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_fish as fish  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import noise, Vector  # noqa: E402

RED = (0.66, 0.15, 0.11)
BACK = (0.36, 0.10, 0.08)
HEAD = (0.24, 0.31, 0.17)
HEAD_TOP = (0.14, 0.20, 0.11)
JAW = (0.80, 0.80, 0.74)
BELLY = (0.78, 0.76, 0.70)
FIN = (0.30, 0.24, 0.20)
TAIL = (0.36, 0.40, 0.20)
TOOTH = (0.92, 0.89, 0.80)

Y0, Y1 = -0.50, 0.40          # snout tip and caudal-fin base: standard length 0.90
SL = Y1 - Y0


def curve(pts):
    """Smooth (Catmull-Rom) interpolation through [(s, v), ...], s = 0 snout .. 1 tail base."""
    def f(y):
        s = (y - Y0) / SL
        if s <= pts[0][0]:
            return pts[0][1]
        if s >= pts[-1][0]:
            return pts[-1][1]
        for i in range(len(pts) - 1):
            if pts[i][0] <= s <= pts[i + 1][0]:
                break
        p0 = pts[max(i - 1, 0)][1]
        p1, p2 = pts[i][1], pts[i + 1][1]
        p3 = pts[min(i + 2, len(pts) - 1)][1]
        t = (s - pts[i][0]) / (pts[i + 1][0] - pts[i][0])
        return 0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                      + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
    return f


# Side-view outline after the spawning sockeye male and Troll 2023: a hooked, slightly
# knobbed snout, a hump just behind the head (max depth ~0.28 SL at 0.35 SL) and a slim
# caudal peduncle (~0.09 SL).
top = curve([(0.0, -0.004), (0.015, 0.018), (0.04, 0.034), (0.08, 0.050), (0.14, 0.075),
             (0.22, 0.112), (0.32, 0.148), (0.44, 0.146), (0.58, 0.112), (0.72, 0.074),
             (0.85, 0.046), (0.94, 0.040), (1.0, 0.043)])
bot = curve([(0.0, -0.010), (0.02, -0.024), (0.06, -0.040), (0.12, -0.058), (0.22, -0.080),
             (0.35, -0.104), (0.50, -0.104), (0.62, -0.088), (0.75, -0.060), (0.86, -0.042),
             (0.94, -0.036), (1.0, -0.040)])
# half thickness: width/depth ~0.5 at the deepest point (laterally compressed, egg section)
width = curve([(0.0, 0.004), (0.03, 0.020), (0.10, 0.040), (0.20, 0.054), (0.32, 0.063),
               (0.50, 0.060), (0.68, 0.045), (0.84, 0.027), (1.0, 0.016)])

EYE_Y, EYE_Z, EYE_R = -0.405, 0.030, 0.0125
OPERC_Y = -0.300                      # rear edge of the gill cover (head ~0.22 SL)


def mouth_z(y):
    """Mouth line: from just under the snout tip back and down to below the eye."""
    t = nh.smoothstep(Y0, -0.37, y)
    return -0.008 - 0.012 * t


def operc_y(z):
    """Rear edge of the gill cover: a curve bulging back at mid-height."""
    t = (z + 0.09) / 0.175
    return OPERC_Y - 0.030 + 0.034 * math.sin(math.pi * max(0.0, min(1.0, t))) ** 0.8


def pattern(co):
    y, z = co.y, co.z
    zt, zb = top(y), bot(y)
    mid = (zt + zb) * 0.5
    c = nh.lerp(RED, BACK, nh.smoothstep(mid + 0.02, zt, z))
    # pale belly
    c = nh.lerp(c, BELLY, 0.9 * nh.smoothstep(mid - 0.005, mid - 0.045, z) * nh.smoothstep(0.30, 0.10, y))
    # dark mottling on the back
    c = nh.lerp(c, (0.12, 0.06, 0.06), 0.5 * nh.smoothstep(0.55, 0.78, noise.noise(Vector((y * 28, z * 28, 0.3)))) *
                nh.smoothstep(mid, zt, z))
    # olive head ending in the curved gill-cover edge, darker on the crown, pale lower jaw
    edge = operc_y(z)
    h = nh.smoothstep(edge + 0.010, edge - 0.004, y)
    head = nh.lerp(HEAD, HEAD_TOP, nh.smoothstep(mid, zt, z))
    head = nh.lerp(head, JAW, nh.smoothstep(mouth_z(y) + 0.002, mouth_z(y) - 0.008, z))
    c = nh.lerp(c, head, h)
    return c


def median_fin(y_a, y_b, sign, reach, sweep, cols=11, peak=0.25, tip=0.35):
    """Dorsal/anal-type fin: tall leading rays, a swept, concave trailing edge and a
    rounded top corner (not a plain triangle)."""
    edge_z = top if sign > 0 else bot
    base, edge = [], []
    for i in range(cols):
        u = i / (cols - 1)
        y = y_a + (y_b - y_a) * u
        z = edge_z(y) - sign * 0.008
        base.append((0.0, y, z))
        rise = math.sin(math.pi * min(1.0, u / (2 * peak))) ** 0.7 if u < peak else 1.0
        fall = 1.0 - (1.0 - tip) * nh.smoothstep(peak, 1.0, u) ** 0.8
        h = 0.010 + reach * rise * fall
        edge.append((0.0, y + sweep * (0.3 + 0.7 * u), z + sign * h))
    return base, edge


def paired_fin(root, chord, length, down, out, sx, cols=6):
    """A paired fin as a rounded, swept paddle held near the flank: a short oblique root
    (from `root`, running back and up by `chord`) and rays splaying back and down, the
    leading rays longest, so the outline is a rounded fan, not a strip or triangle."""
    rx, ry, rz = root
    base, edge = [], []
    for i in range(cols):
        u = i / (cols - 1)
        b = Vector((rx, ry + chord * 0.6 * u, rz + chord * 0.8 * u))
        reach = length * (1.0 - 0.45 * u ** 1.3) * (0.9 + 0.1 * math.sin(math.pi * u))
        d = Vector((sx * out, 1.0, -down * (1.0 - 0.6 * u))).normalized()
        base.append(tuple(b))
        edge.append(tuple(b + d * reach))
    return base, edge


def build():
    mb = nh.MeshBuilder()
    fish.body(mb, top, bot, width, Y0, Y1 + 0.01, pattern, stations=64, ring=32, close_end=False)

    # mouth line, gill-cover edge
    fish.stripe(mb, top, bot, width, [(Y0 + 0.010 + 0.13 * t, mouth_z(Y0 + 0.010 + 0.13 * t)) for t in
                                      (i / 12 for i in range(13))], 0.0028,
                lambda a, b: (0.07, 0.05, 0.05), offset=0.002, inset=0.97)
    fish.stripe(mb, top, bot, width, [(operc_y(0.085 - 0.175 * t), 0.085 - 0.175 * t)
                                      for t in (i / 14 for i in range(15))], 0.0022,
                lambda a, b: (0.10, 0.12, 0.07), offset=0.002, inset=0.94)

    # dorsal fin at mid-length, adipose fin, anal fin
    base, edge = median_fin(-0.095, 0.030, 1, 0.085, 0.045)
    fish.fin(mb, base, edge, lambda u, v, co: nh.lerp(BACK, FIN, v), rows=4, th0=0.012, th1=0.002)
    base, edge = median_fin(0.255, 0.300, 1, 0.022, 0.018, cols=6, peak=0.45, tip=0.6)
    fish.fin(mb, base, edge, lambda u, v, co: BACK, rows=2, th0=0.010, th1=0.004)
    base, edge = median_fin(0.150, 0.255, -1, 0.065, 0.040)
    fish.fin(mb, base, edge, lambda u, v, co: nh.lerp(RED, FIN, v), rows=3, th0=0.011, th1=0.002)

    # forked caudal fin: two pointed-but-rounded lobes, moderate fork
    base, edge = [], []
    n = 15
    for i in range(n):
        u = i / (n - 1)
        a = abs(u - 0.5) * 2
        zb0 = -0.036 + 0.076 * u
        base.append((0.0, Y1 - 0.004, zb0))
        lobe = 0.085 + 0.080 * a ** 1.5 - 0.020 * nh.smoothstep(0.85, 1.0, a)
        edge.append((0.0, Y1 + lobe, 0.004 + (u - 0.5) * 2 * (0.115 - 0.010 * nh.smoothstep(0.9, 1.0, a))))
    fish.fin(mb, base, edge, lambda u, v, co: nh.lerp(FIN, TAIL, nh.smoothstep(0.1, 0.7, v)),
             rows=5, th0=0.012, th1=0.002)

    for sx in (1, -1):
        # pectoral fins low behind the gill cover, pelvic fins under the dorsal
        x = fish.surface_x(top, bot, width, OPERC_Y + 0.006, -0.078)
        base, edge = paired_fin((sx * x * 0.95, OPERC_Y + 0.006, -0.078), 0.034, 0.135, 0.28, 0.70, sx)
        fish.fin(mb, base, edge, lambda u, v, co: nh.lerp((0.55, 0.50, 0.45), FIN, v), rows=3,
                 th0=0.008, th1=0.0015)
        x = fish.surface_x(top, bot, width, 0.000, -0.096)
        base, edge = paired_fin((sx * x * 0.85, 0.000, -0.096), 0.020, 0.075, 0.55, 0.65, sx)
        fish.fin(mb, base, edge, lambda u, v, co: nh.lerp((0.55, 0.45, 0.40), FIN, v), rows=3,
                 th0=0.007, th1=0.0015)

        # the premaxillary "spikes": short, curved tusks jutting sideways (slightly down and
        # back) from the snout tip, ~2-3% of total length (5 cm on a 2.4 m fish), a little
        # enlarged so they read at map size
        y, z = Y0 + 0.020, mouth_z(Y0 + 0.020) + 0.006
        r0 = Vector((sx * fish.surface_x(top, bot, width, y, z) * 0.7, y, z))
        pts = [r0, r0 + Vector((sx * 0.016, 0.002, -0.003)), r0 + Vector((sx * 0.030, 0.008, -0.010)),
               r0 + Vector((sx * 0.038, 0.016, -0.019))]
        mb.add(nh.tube([tuple(p) for p in pts], [0.0055, 0.0045, 0.0028, 0.0], sides=8),
               nh.horn_gradient(pts[0], pts[-1], TOOTH, (0.80, 0.74, 0.60)), alpha=nh.IVORY_ALPHA)

    ex = fish.surface_x(top, bot, width, EYE_Y, EYE_Z)
    fish.eyes(mb, EYE_Y, EYE_Z, ex, EYE_R, (0.80, 0.60, 0.18))
    return mb.to_object("OncorhynchusRastrosus")


if __name__ == "__main__":
    nh.run(build, "OncorhynchusRastrosus", **fish.PREVIEW)
