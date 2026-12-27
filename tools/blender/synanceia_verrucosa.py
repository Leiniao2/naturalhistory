"""Procedural reef stonefish (Synanceia verrucosa), up to 40 cm: a squat, lumpy, scaleless fish
that looks like a weed-covered rock. Huge broad head with a big mouth that opens straight upward
at the top of the snout, small eyes on top of the head in bony sockets behind warty ridges, the
body tapering quickly to a short rounded tail. Low dorsal crest of 13 thick venomous spines
hidden in warty skin; huge fleshy fan pectorals spread flat to the sides. Skin covered in warts
and flaps, mottled grey-brown with patches of rust red, orange and dull yellow (algae and
encrusting growth), pale belly.
Output: Assets/Resources/Models/Species/SynanceiaVerrucosa.fbx (Swim: pivot at the body centre,
facing -Y)."""
import math
import random
import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_fish as fish  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_tl_reef_fish as rf  # noqa: E402
import nh_vg_fish as vg  # noqa: E402

GREY = (0.53, 0.48, 0.40)
DARK = (0.33, 0.29, 0.24)
RUST = (0.62, 0.30, 0.18)
ORANGE = (0.78, 0.50, 0.25)
OCHRE = (0.70, 0.62, 0.38)
BELLY = (0.70, 0.62, 0.52)


def mottle(co):
    a = vg.blotch(co, 14.0, 1.0)
    b = vg.blotch(co, 30.0, 5.0)
    col = nh.lerp(DARK, GREY, nh.smoothstep(0.35, 0.6, b))
    if a > 0.66:
        col = nh.lerp(col, RUST, nh.smoothstep(0.66, 0.76, a))
    elif a < 0.30:
        col = nh.lerp(col, OCHRE, nh.smoothstep(0.30, 0.20, a))
    if vg.blotch(co, 55.0, 9.0) > 0.74:
        col = ORANGE
    return col


def paint(s, t, base, co):
    col = mottle(co)
    return nh.lerp(col, BELLY, 0.7 * nh.smoothstep(-0.55, -0.9, t))


def fan_color(u, v, co):
    col = mottle(co)
    return nh.lerp(col, ORANGE, 0.55 * nh.smoothstep(0.75, 1.0, v))


def wart_lumps():
    rnd = random.Random(7)
    lumps = []
    for _ in range(95):
        s = rnd.uniform(0.04, 0.68)
        a = rnd.uniform(-0.25, 1.25) * math.pi  # mostly over the back and the upper flanks
        y = s - 0.5
        lumps.append((s, a, rnd.uniform(0.010, 0.022)))
    return lumps


WARTS = wart_lumps()


def extras(mb, c):
    # low dorsal crest: 13 thick spines sheathed in warty skin
    for i in range(13):
        s = 0.16 + 0.42 * i / 12
        y = s - 0.5
        z = c.top(y) - 0.006
        h = 0.026 + 0.010 * math.sin(math.pi * i / 12)
        mb.add(nh.tube([(0.0, y, z), (0.0, y + 0.012, z + h * 0.6), (0.0, y + 0.02, z + h)],
                       [0.013, 0.009, 0.0], sides=6), lambda co, n: mottle(co))
    base, edge = [], []
    for i in range(11):
        u = i / 10
        s = 0.16 + 0.50 * u
        y = s - 0.5
        z = c.top(y) - 0.006
        base.append((0.0, y, z))
        edge.append((0.0, y + 0.01, z + 0.028 * math.sin(math.pi * (0.1 + 0.85 * u)) ** 0.6))
    fish.fin(mb, base, edge, lambda u, v, co: mottle(co), rows=2, th0=0.014, th1=0.006)

    # huge fleshy fan pectorals spread flat out to the sides
    for sx in (1, -1):
        base, edge = [], []
        for i in range(9):
            u = i / 8
            s = 0.16 + 0.24 * u
            y = s - 0.5
            z = c.bot(y) * 0.45
            x = c.sx(y, z) * 0.95
            base.append((sx * x, y, z))
            a = math.radians(-30 + 125 * u)  # from forward-out to back-out
            r = 0.19 * (0.75 + 0.25 * math.sin(math.pi * u))
            edge.append((sx * (x + r * math.cos(a) * 0.95), y + r * math.sin(a) * 0.9 + 0.02, z - 0.045))
        fish.fin(mb, base, edge, fan_color, rows=4, th0=0.016, th1=0.006)

    # eyes on top of the head, in sockets behind a warty brow ridge
    for sx in (1, -1):
        y, z = -0.385, c.top(-0.385) - 0.004
        x = 0.048
        mb.add(nh.ellipsoid((sx * x, y + 0.010, z + 0.010), (0.022, 0.012, 0.012), subdivisions=2),
               lambda co, n: mottle(co))
        mb.add(nh.ellipsoid((sx * x, y, z + 0.004), (0.014, 0.014, 0.012), subdivisions=2), (0.55, 0.20, 0.12))
        mb.add(nh.ellipsoid((sx * (x + 0.002), y - 0.003, z + 0.012), (0.007, 0.007, 0.005), subdivisions=1),
               (0.03, 0.03, 0.03))
    # the big upturned mouth: a thick lower lip rising at the front, dark gape behind it
    mb.add(nh.ellipsoid((0.0, -0.488, 0.050), (0.070, 0.018, 0.024), subdivisions=3), lambda co, n: mottle(co))
    mb.add(nh.ellipsoid((0.0, -0.468, 0.066), (0.060, 0.016, 0.006), subdivisions=2), (0.10, 0.05, 0.04))
    # skin flaps hanging round the lips
    for k in range(5):
        a = (k + 0.5) / 5 * math.pi
        x = 0.06 * math.cos(a)
        mb.add(nh.ellipsoid((x, -0.497, 0.028), (0.010, 0.006, 0.012), subdivisions=1), lambda co, n: mottle(co))


def lumps_from(c):
    out = []
    for s, a, r in WARTS:
        y = s - 0.5
        zt, zb = c.top(y), c.bot(y)
        zc, hz = (zt + zb) * 0.5, (zt - zb) * 0.5
        z = zc + hz * math.sin(a) * 0.97
        x = c.sx(y, z) * math.copysign(1.0, math.cos(a))
        out.append(((x, y, z), (r, r * 1.1, r * 0.9), (0.4, 0.36, 0.31)))
    return out


SPEC = dict(
    tail_s=0.78,
    top=[(0, 0.030), (0.05, 0.075), (0.12, 0.100), (0.25, 0.110), (0.40, 0.100), (0.55, 0.078), (0.70, 0.048),
         (0.78, 0.040)],
    bot=[(0, -0.020), (0.05, -0.075), (0.12, -0.105), (0.25, -0.118), (0.40, -0.108), (0.55, -0.078),
         (0.70, -0.044), (0.78, -0.035)],
    wid=[(0, 0.060), (0.06, 0.125), (0.15, 0.155), (0.30, 0.148), (0.45, 0.118), (0.62, 0.070), (0.78, 0.028)],
    ex=0.7, grad0=-0.6, grad1=-0.2, stations=60, ring=36,
    col=dict(back=GREY, belly=BELLY, fin=GREY),
    paint=paint,
    anals=[dict(a=0.56, b=0.68, h=0.035, prof="flat", color=(GREY, DARK))],
    caudal=dict(kind="round", reach=0.20, h=0.090, pw=0.035, color=(GREY, (0.45, 0.38, 0.30))),
    extras=extras,
    voxel=0.008, smooth=3, repaint=True, max_tris=9000,
    roughness=0.85,
)

if __name__ == "__main__":
    SPEC["lumps"] = lumps_from(vg.Ctx(SPEC))
    rf.run(SPEC, "SynanceiaVerrucosa")
