"""
Procedural Megapiranha paranensis (Late Miocene, Huayquerian, about 9-6.8 Ma, Ituzaingo
Formation, Argentina) for map colonies: a giant serrasalmid known only from a premaxilla with
a zig-zag row of seven triangular teeth, intermediate between pacus and piranhas.

Estimated at about 71 cm (conservative) to 1 m long. The body is unknown, so it is shown with
the proportions of its closest living look-alike, the red-bellied piranha (Pygocentrus
nattereri), measured on side photos (see tools/dossiers/animals/megapiranha_paranensis.md):
total length 1, body depth 0.43 with the deepest point 0.4 TL behind the snout, a steep convex
forehead, a deep jutting lower jaw (underbite) with the teeth showing at the lips, the eye on
the midline 0.085 TL behind the snout, an opercle edge at 0.2 TL, a slender caudal peduncle
(0.08 TL deep at 0.83 TL), a forked caudal fin 0.35 TL tall, a dorsal fin over the middle
(0.47-0.66 TL), a small adipose fin, a long anal fin with a deep falcate front lobe, low
pectoral and small pelvic fins. Cross-sections are lens/egg shaped with a keeled belly.
Grey-silver with a darker back, silver spangles and the red throat and belly of the
red-bellied piranha (a reconstruction choice). Built with nh_fish.py helpers. Faces -Y, pivot
at the body centre.

Usage:
  blender --background --python tools/blender/megapiranha_paranensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegapiranhaParanensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_fish as fish  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import noise, Vector  # noqa: E402

SILVER = (0.60, 0.62, 0.62)
BACK = (0.22, 0.25, 0.27)
RED = (0.74, 0.22, 0.12)
FIN = (0.24, 0.25, 0.26)
FIN_DARK = (0.10, 0.10, 0.11)
TOOTH = (0.94, 0.92, 0.86)
MOUTH = (0.08, 0.05, 0.05)
EX = 1.0          # elliptical cross-section (lower values flatten the flanks into a box)

Y0 = -0.505       # lower-jaw tip (snout at y = s - 0.5, s = fraction of total length)
Y1 = 0.345        # end of the scaled body at the caudal fin base
TAIL_Y = 0.33

# side-view outline measured on a red-bellied piranha photo, (s, z) in total lengths
TOP = [(-0.005, -0.030), (0.0, -0.010), (0.012, 0.022), (0.035, 0.056), (0.07, 0.088), (0.12, 0.125),
       (0.20, 0.165), (0.30, 0.200), (0.40, 0.212), (0.50, 0.205), (0.60, 0.150),
       (0.70, 0.098), (0.78, 0.064), (0.83, 0.052), (0.86, 0.050)]
BOT = [(-0.005, -0.050), (0.005, -0.074), (0.025, -0.097), (0.06, -0.117), (0.10, -0.136), (0.18, -0.167),
       (0.30, -0.200), (0.40, -0.216), (0.50, -0.214), (0.58, -0.204), (0.68, -0.135),
       (0.76, -0.058), (0.83, -0.030), (0.86, -0.030)]
WID = [(-0.005, 0.018), (0.01, 0.036), (0.04, 0.052), (0.10, 0.064), (0.18, 0.071), (0.30, 0.074),
       (0.45, 0.068), (0.60, 0.053), (0.75, 0.030), (0.83, 0.019), (0.86, 0.017)]


def curve(pts, s):
    """Catmull-Rom through (s, value) points, clamped at the ends."""
    if s <= pts[0][0]:
        return pts[0][1]
    if s >= pts[-1][0]:
        return pts[-1][1]
    for i in range(len(pts) - 1):
        if pts[i][0] <= s <= pts[i + 1][0]:
            break
    p0 = pts[max(i - 1, 0)]
    p1, p2 = pts[i], pts[i + 1]
    p3 = pts[min(i + 2, len(pts) - 1)]
    t = (s - p1[0]) / (p2[0] - p1[0])
    m1 = (p2[1] - p0[1]) / max(1e-6, p2[0] - p0[0]) * (p2[0] - p1[0])
    m2 = (p3[1] - p1[1]) / max(1e-6, p3[0] - p1[0]) * (p2[0] - p1[0])
    t2, t3 = t * t, t * t * t
    return (2 * t3 - 3 * t2 + 1) * p1[1] + (t3 - 2 * t2 + t) * m1 + (-2 * t3 + 3 * t2) * p2[1] + (t3 - t2) * m2


DEPTH = 1.05      # a little deeper than the piranha (0.43 TL), towards the pacu-like Helmke skeletal (0.485)


def top(y):
    return curve(TOP, y + 0.5) * DEPTH


def bot(y):
    return curve(BOT, y + 0.5) * DEPTH


def width(y):
    return curve(WID, y + 0.5)


def sx_(y, z):
    return fish.surface_x(top, bot, width, y, z, EX)


def pattern(co):
    y, z = co.y, co.z
    s = y + 0.5
    zt, zb = top(y), bot(y)
    mid = (zt + zb) * 0.5
    c = nh.lerp(SILVER, BACK, nh.smoothstep(mid + 0.01, zt, z) ** 0.8)
    # red throat and belly, fading out before the anal fin
    red = nh.smoothstep(mid - 0.02, zb + 0.03, z) * nh.smoothstep(0.66, 0.40, s) * nh.smoothstep(-0.01, 0.06, s)
    c = nh.lerp(c, RED, 0.85 * red)
    # dark opercle edge and a dusky head
    zn = (z - mid) / 0.2
    c = nh.lerp(c, BACK, 0.30 * math.exp(-((s - 0.195 + 0.045 * zn * zn) / 0.012) ** 2))
    # head a little duskier than the flanks
    c = nh.lerp(c, BACK, 0.25 * nh.smoothstep(0.20, 0.10, s) * nh.smoothstep(mid - 0.05, zt, z))
    # faint silver sheen on the flanks (fine spangles belong to the normal map)
    sp = 0.5 + 0.5 * noise.noise(Vector((y * 30, z * 30, 0.3)))
    c = nh.lerp(c, (0.85, 0.87, 0.86), 0.18 * sp * nh.smoothstep(0.18, 0.30, s) * nh.smoothstep(0.85, 0.70, s)
                * nh.smoothstep(zb + 0.04, mid, z))
    return c


def fin_line(s_a, s_b, sign, height, cols, shape, sweep):
    """Base on the dorsal (sign 1) or ventral (sign -1) outline and a swept, round-tipped edge.
    shape(u) -> 0..1 fin height along the base, sweep(u) -> backward shift of the edge."""
    edge_z = top if sign > 0 else bot
    base, edge = [], []
    for i in range(cols):
        u = i / (cols - 1)
        y = s_a - 0.5 + (s_b - s_a) * u
        z = edge_z(y) - sign * 0.010
        base.append((0.0, y, z))
        edge.append((0.0, y + sweep(u), z + sign * (0.006 + height * shape(u))))
    return base, edge


def outline_fin(s_a, s_b, sign, pts):
    """Median fin from a measured outline: pts = [(f, h)], f = position along the base as a
    fraction of its length (may run past 1 where the fin overhangs behind), h = height in TL."""
    edge_z = top if sign > 0 else bot
    n = len(pts)
    base, edge = [], []
    for i, (f, h) in enumerate(pts):
        u = i / (n - 1)
        y = s_a - 0.5 + (s_b - s_a) * u
        z = edge_z(y) - sign * 0.010
        base.append((0.0, y, z))
        ye = s_a - 0.5 + (s_b - s_a) * f
        edge.append((0.0, ye, edge_z(min(ye, s_b - 0.5)) - sign * 0.010 + sign * h))
    return base, edge


# dorsal: long convex leading edge rising to a rounded tip over the back of the base,
# short steep trailing edge (measured on the Karlsruhe and Hamburg photos)
DORSAL = [(0.0, 0.006), (0.12, 0.040), (0.25, 0.072), (0.40, 0.098), (0.55, 0.116), (0.68, 0.127),
          (0.80, 0.131), (0.90, 0.128), (0.98, 0.118), (1.04, 0.098), (1.06, 0.070), (1.04, 0.040),
          (1.0, 0.008)]
# anal: deep falcate front lobe leaning back, then a long low margin to the peduncle
ANAL = [(0.0, 0.008), (0.06, 0.050), (0.14, 0.085), (0.24, 0.103), (0.32, 0.102), (0.38, 0.088),
        (0.46, 0.068), (0.58, 0.052), (0.70, 0.042), (0.82, 0.032), (0.92, 0.022), (1.0, 0.008)]


def build():
    mb = nh.MeshBuilder()
    fish.body(mb, top, bot, width, Y0, Y1, pattern, stations=56, ring=28, ex=EX, close_end=False)

    # dorsal fin: high front rays, round tip, sloping trailing edge
    base, edge = outline_fin(0.47, 0.655, 1, DORSAL)
    fish.fin(mb, base, edge, lambda u, v, co: nh.lerp(BACK, FIN_DARK, v * 0.7), rows=5, th0=0.012, th1=0.002)
    # adipose fin: a small fleshy lobe
    base, edge = fin_line(0.755, 0.80, 1, 0.022, 6, lambda u: math.sin(math.pi * u) ** 0.7,
                          lambda u: 0.012 * u)
    fish.fin(mb, base, edge, lambda u, v, co: BACK, rows=2, th0=0.010, th1=0.005)
    # anal fin: long, a deep falcate front lobe, low behind
    base, edge = outline_fin(0.575, 0.815, -1, ANAL)
    fish.fin(mb, base, edge, lambda u, v, co: nh.lerp(nh.lerp(RED, BACK, 0.5), FIN_DARK, v), rows=5,
             th0=0.012, th1=0.002)

    # caudal fin: forked, two tapered lobes with rounded tips
    yc = TAIL_Y
    base, edge = [], []
    n = 17
    for i in range(n):
        u = i / (n - 1)
        a = 2 * u - 1                       # -1 lower tip .. 1 upper tip
        zb = 0.006 + 0.052 * a                                  # rays fan out from the whole peduncle end
        base.append((0.0, yc - 0.022 * abs(a) ** 2, zb))
        reach = 0.172 - 0.058 * (1 - abs(a)) ** 1.2             # fork notch in the middle
        tip = max(0.0, abs(a) - 0.8) / 0.2                       # round off the lobe tips
        z = 0.006 + 0.176 * a * (0.62 + 0.38 * abs(a)) * (1.0 - 0.06 * tip * tip)
        edge.append((0.0, yc + reach - 0.030 * tip ** 2, z))
    fish.fin(mb, base, edge, lambda u, v, co: nh.lerp(FIN, FIN_DARK, v), rows=5, th0=0.014, th1=0.002)

    # pectoral fins: low behind the gill cover, swept back, oval
    for sx in (1, -1):
        y0 = 0.215 - 0.5
        z0 = -0.150
        x0 = sx_(y0, z0)
        base, edge = [], []
        for i in range(5):
            u = i / 4
            base.append((sx * x0 * 0.92, y0 + 0.02 * u, z0 + 0.012 * (u - 0.5)))
            ln = 0.075 * math.sin(math.pi * (0.25 + 0.6 * u)) ** 0.5
            edge.append((sx * (x0 + 0.022), y0 + 0.02 * u + ln, z0 - 0.020 - 0.012 * u))
        fish.fin(mb, base, edge, lambda u, v, co: nh.lerp(RED, (0.55, 0.30, 0.22), v), rows=3,
                 th0=0.008, th1=0.002)
        # pelvic fins: small, on the belly in front of the anal fin
        y0 = 0.47 - 0.5
        z0 = bot(y0) + 0.012
        x0 = sx_(y0, z0)
        base, edge = [], []
        for i in range(4):
            u = i / 3
            base.append((sx * x0 * 0.8, y0 + 0.025 * u, z0))
            ln = 0.05 * math.sin(math.pi * (0.25 + 0.6 * u)) ** 0.5
            edge.append((sx * (x0 + 0.012), y0 + 0.025 * u + ln, z0 - 0.022))
        fish.fin(mb, base, edge, lambda u, v, co: nh.lerp(RED, BACK, v), rows=2, th0=0.007, th1=0.002)

    # mouth: dark gape line from the jaw tip back under the eye, the lower jaw jutting
    mouth = [(Y0 + 0.004 + 0.07 * t, -0.036 - 0.012 * t ** 1.5) for t in (i / 8 for i in range(9))]
    fish.stripe(mb, top, bot, width, mouth, 0.0035, lambda a, b: MOUTH, offset=0.002, ex=EX, inset=0.995)
    # teeth: the zig-zag row of triangular teeth showing at the lips (upper and lower jaw)
    for i in range(6):
        u = i / 5
        y = Y0 + 0.010 + 0.050 * u
        zl = -0.036 - 0.012 * (u * 0.7) ** 1.5
        for sx in (1, -1):
            x = sx_(y, zl) + 0.002
            zig = 0.004 * (i % 2)
            h = 0.011 - 0.004 * u
            mb.add(nh.tube([(sx * (x + zig * 0.5), y, zl - 0.004), (sx * (x + zig * 0.3), y, zl + h)],
                           [0.0045, 0.0], sides=4), TOOTH)
            if i < 3:
                yu = y + 0.006
                mb.add(nh.tube([(sx * (x - 0.002), yu, zl + 0.004), (sx * (x - 0.002), yu, zl - h * 0.5)],
                               [0.0035, 0.0], sides=4), TOOTH)

    ey, ez = 0.085 - 0.5, -0.005
    fish.eyes(mb, ey, ez, sx_(ey, ez), 0.018, (0.75, 0.30, 0.12))
    return mb.to_object("MegapiranhaParanensis")


if __name__ == "__main__":
    nh.run(build, "MegapiranhaParanensis", **fish.PREVIEW)
