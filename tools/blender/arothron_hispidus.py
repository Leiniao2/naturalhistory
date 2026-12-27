"""Procedural white-spotted puffer (Arothron hispidus), half blown up: a round, plump scaleless
body covered in small prickles that stand up when it inflates, a blunt head with a small beak of
four fused tooth plates, big eyes, small fan pectorals, one small dorsal and anal fin set far
back over each other, and a rounded tail. Grey-olive brown back and flanks sprinkled with white
spots, white belly with dark stripes on its lower sides, and rings of dark and white round the
eyes and round the black pectoral-fin base.
Output: Assets/Resources/Models/Species/ArothronHispidus.fbx (Swim: pivot at the body centre,
facing -Y)."""
import math
import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_fish as fish  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_tl_reef_fish as rf  # noqa: E402

BACK = (0.40, 0.38, 0.31)
BELLY = (0.93, 0.91, 0.86)
SPOT = (0.94, 0.93, 0.88)
DARK = (0.13, 0.11, 0.09)
FIN = (0.44, 0.42, 0.33)
EYE_S, EYE_Z = 0.165, 0.065
PEC_S, PEC_Z = 0.30, -0.02


def rings(d, period, dark=DARK, light=SPOT):
    return dark if (d / period) % 1.0 < 0.5 else light


def paint(s, t, base, co):
    y, z = co.y, co.z
    # rings round the pectoral base (black centre) and round the eye
    dp = math.hypot(s - PEC_S, (z - PEC_Z) * 1.0)
    if dp < 0.080:
        return DARK if dp < 0.032 else rings(dp - 0.032, 0.032)
    de = math.hypot(s - EYE_S, z - EYE_Z)
    if 0.026 < de < 0.074:
        return rings(de - 0.026, 0.032, nh.lerp(DARK, base, 0.25))
    if t < -0.35:
        # white belly, dark stripes on its lower sides
        if t > -0.75 and s > 0.10 and s < 0.66:
            f = ((t + 0.03 * math.sin(s * 25)) / 0.13) % 1.0
            if f < 0.30:
                return nh.lerp(DARK, BELLY, 0.45)
        return BELLY
    return base  # the white spots are laid on as little discs (extras)


def extras(mb, c):
    # prickles all over the body (not on the snout or the tail stalk), raised by the inflation
    for i in range(22):
        s = 0.07 + 0.58 * i / 21
        y = s - 0.5
        zt, zb = c.top(y), c.bot(y)
        zc, hz = (zt + zb) * 0.5, (zt - zb) * 0.5
        n = 16
        for k in range(n):
            a = (k + 0.5 * (i % 2)) / n * math.tau
            sa = math.sin(a)
            z = zc + hz * sa * 0.98
            x = c.sx(y, z) * math.copysign(1.0, math.cos(a))
            if abs(math.cos(a)) < 0.05:
                x = 0.0
            p = Vector((x, y, z))
            out = Vector((x, 0.0, z - zc)).normalized()
            out = (out + Vector((0.0, 0.35, 0.0))).normalized()   # prickles lie back a little
            if math.hypot(s - EYE_S, z - EYE_Z) < 0.045 and abs(x) > 0.02:
                continue
            col = SPOT if sa < -0.35 else nh.lerp(BACK, SPOT, 0.5)
            mb.add(nh.tube([tuple(p - out * 0.004), tuple(p + out * 0.018)], [0.0045, 0.0], sides=4), col)
    # white spots on the back and flanks: small discs just proud of the skin, between the prickles
    for i in range(28):
        s = 0.04 + 0.72 * i / 27
        y = s - 0.5
        zt, zb = c.top(y), c.bot(y)
        zc, hz = (zt + zb) * 0.5, (zt - zb) * 0.5
        n = max(5, int(22 * hz / 0.18))
        for k in range(n):
            a = (k + 0.5 * (i % 2) + 0.25) / n * math.tau
            sa = math.sin(a)
            if sa < -0.30:
                continue  # the belly is plain white
            z = zc + hz * sa * 0.985
            x = c.sx(y, z) * math.copysign(1.0, math.cos(a))
            if math.hypot(s - EYE_S, z - EYE_Z) < 0.075 or math.hypot(s - PEC_S, z - PEC_Z) < 0.09:
                continue
            out = Vector((x, 0.0, z - zc)).normalized()
            p = Vector((x, y, z))
            r = 0.0095 * (0.6 + 0.4 * hz / 0.18)
            mb.add(nh.tube([tuple(p - out * 0.001), tuple(p + out * 0.0025)], [r, r], sides=5, cap_start=False), SPOT)
    # beak: four white tooth plates, two above and two below the mouth slit
    for z, ry in ((-0.025, 0.012), (-0.045, 0.011)):
        for sx in (1, -1):
            mb.add(nh.ellipsoid((sx * 0.012, -0.498, z), (0.013, ry, 0.009), subdivisions=2), (0.95, 0.94, 0.88),
                   alpha=nh.IVORY_ALPHA)
    # pectoral fins: small upright fans just behind the ringed black base
    for sx in (1, -1):
        y0 = PEC_S - 0.5 + 0.02
        base, edge = [], []
        for j in range(7):
            u = j / 6
            z = PEC_Z - 0.035 + 0.07 * u
            x = c.sx(y0, z) * 0.97
            base.append((sx * x, y0, z))
            f = math.sin(math.pi * (0.1 + 0.8 * u)) ** 0.5
            edge.append((sx * (x + 0.035 * f), y0 + 0.07 * f + 0.01, PEC_Z + (z - PEC_Z) * 1.7))
        fish.fin(mb, base, edge, lambda u, v, co: nh.lerp((0.62, 0.56, 0.38), (0.80, 0.74, 0.52), v), rows=3,
                 th0=0.006, th1=0.002)
    # nostril tentacles (little forked flaps in front of the eyes)
    for sx in (1, -1):
        x = c.sx(-0.40, 0.07)
        mb.add(nh.tube([(sx * x, -0.40, 0.07), (sx * (x + 0.012), -0.405, 0.085)], [0.004, 0.002], sides=4), BACK)


SPEC = dict(
    tail_s=0.80,
    top=[(0, -0.015), (0.04, 0.060), (0.12, 0.130), (0.25, 0.168), (0.40, 0.162), (0.55, 0.118), (0.68, 0.060),
         (0.76, 0.040), (0.80, 0.036)],
    bot=[(0, -0.055), (0.04, -0.105), (0.12, -0.160), (0.25, -0.190), (0.40, -0.178), (0.55, -0.118),
         (0.68, -0.055), (0.76, -0.036), (0.80, -0.032)],
    wid=[(0, 0.030), (0.05, 0.090), (0.15, 0.150), (0.28, 0.168), (0.42, 0.152), (0.58, 0.098), (0.70, 0.046),
         (0.80, 0.024)],
    ex=1.0, grad0=-0.5, grad1=-0.3, stations=72, ring=40,
    col=dict(back=BACK, belly=BELLY, fin=FIN, iris=(0.30, 0.34, 0.26)),
    paint=paint,
    dorsals=[dict(a=0.62, b=0.71, h=0.075, peak=0.35, sweep=0.7, color=(FIN, (0.55, 0.52, 0.40)))],
    anals=[dict(a=0.62, b=0.71, h=0.070, peak=0.35, sweep=0.7, color=(FIN, (0.55, 0.52, 0.40)))],
    caudal=dict(kind="round", reach=0.19, h=0.105, pw=0.035, color=(FIN, (0.36, 0.34, 0.27))),
    eye=(EYE_S, EYE_Z, 0.024, 0.92),
    mouth=[(0.0, -0.036), (0.012, -0.036)],
    extras=extras,
    roughness=0.5,
)

if __name__ == "__main__":
    rf.run(SPEC, "ArothronHispidus")
