"""Procedural giant moray (Gymnothorax javanicus), up to 3 m: a long, thick, laterally flattened
scaleless body with no pectoral or pelvic fins; one continuous fin runs from behind the head over
the back, round the tail and along the belly. Pointed head with a thick muscular "neck" swelling
behind it, a long gape held a little open over rows of fangs, small eyes high on the head, tube
nostrils at the snout tip. Light brown with dense dark brown spots, small on the head, merging
into leopard blotches toward the tail, and a black patch round the small gill opening.
Output: Assets/Resources/Models/Species/GymnothoraxJavanicus.fbx (Swim: pivot at the body
centre, facing -Y)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tl_reef_fish as rf  # noqa: E402
import nh_vg_fish as vg  # noqa: E402

BASE = (0.58, 0.47, 0.30)
BELLY = (0.66, 0.57, 0.40)
SPOT = (0.15, 0.10, 0.06)
GILL = (0.05, 0.04, 0.03)
FIN = (0.50, 0.40, 0.25)
TOOTH = (0.94, 0.93, 0.88)
GILL_S, GILL_Z = 0.135, -0.010


def spotted(s, co, scale_head=120.0, scale_tail=60.0):
    sc = scale_head + (scale_tail - scale_head) * nh.smoothstep(0.1, 0.7, s)
    n = vg.blotch(co, sc, 7.0)
    thr = 0.60 - 0.04 * nh.smoothstep(0.2, 0.8, s)
    return n > thr


def paint(s, t, base, co):
    if math.hypot(s - GILL_S, (co.z - GILL_Z) * 1.3) < 0.016:
        return GILL
    if spotted(s, co):
        return SPOT
    return base


def fin_color(u, v, co):
    s = co.y + 0.5
    return SPOT if spotted(s, co, 90.0, 55.0) else nh.lerp(FIN, (0.40, 0.32, 0.20), v)


def extras(mb, c):
    # the continuous fin: dorsal from behind the head, round the tail, anal along the rear belly
    def strip(s_a, s_b, sign, h):
        n = 40
        base, edge = [], []
        for i in range(n):
            u = i / (n - 1)
            s = s_a + (s_b - s_a) * u
            y = s - 0.5
            z = (c.top(y) if sign > 0 else c.bot(y)) - sign * 0.004
            hh = h * min(1.0, u / 0.08) * (1.0 - 0.3 * u)
            base.append((0.0, y, z))
            edge.append((0.0, y + 0.004, z + sign * (0.002 + hh)))
        vg.fish.fin(mb, base, edge, fin_color, rows=2, th0=0.008, th1=0.003)
    strip(0.12, 0.985, 1, 0.022)
    strip(0.47, 0.985, -1, 0.016)
    # rounded tail tip joining the two
    base, edge = [], []
    for i in range(9):
        a = -1.0 + 2.0 * i / 8
        base.append((0.0, 0.473, 0.008 * a))
        edge.append((0.0, 0.473 + 0.03 * math.cos(a * 1.2), 0.022 * a))
    vg.fish.fin(mb, base, edge, fin_color, rows=2, th0=0.008, th1=0.003)

    # fangs along the slightly open gape (upper and lower rows) and two long front fangs
    for i in range(9):
        s = 0.010 + 0.009 * i
        y = s - 0.5
        zu = -0.002 - 0.0018 * i
        zl = zu - 0.008
        for sx in (1, -1):
            x = c.sx(y, zu) * 0.8
            h = 0.007 if i < 2 else 0.005
            mb.add(nh.tube([(sx * x, y, zu + 0.002), (sx * x, y, zu - h)], [0.0022, 0.0], sides=4), TOOTH)
            mb.add(nh.tube([(sx * x, y + 0.005, zl - 0.002), (sx * x, y + 0.005, zl + h * 0.8)], [0.0020, 0.0],
                           sides=4), TOOTH)
    # dark inside of the open mouth
    mb.add(nh.ellipsoid((0.0, -0.457, -0.011), (0.012, 0.040, 0.005), subdivisions=2), (0.20, 0.08, 0.07))
    # tube nostrils at the snout tip
    for sx in (1, -1):
        mb.add(nh.tube([(sx * 0.005, -0.493, 0.004), (sx * 0.008, -0.502, 0.010)], [0.0025, 0.0018], sides=5), BASE)


SPEC = dict(
    tail_s=0.975,
    top=[(0, 0.000), (0.02, 0.009), (0.05, 0.022), (0.09, 0.034), (0.13, 0.041), (0.18, 0.040), (0.30, 0.038),
         (0.55, 0.036), (0.80, 0.030), (0.93, 0.018), (0.975, 0.010)],
    bot=[(0, -0.009), (0.02, -0.016), (0.05, -0.024), (0.10, -0.033), (0.16, -0.036), (0.30, -0.036),
         (0.55, -0.034), (0.80, -0.027), (0.93, -0.016), (0.975, -0.009)],
    wid=[(0, 0.005), (0.03, 0.014), (0.08, 0.024), (0.14, 0.026), (0.30, 0.022), (0.60, 0.019), (0.85, 0.013),
         (0.975, 0.004)],
    ex=0.85, grad0=-0.9, grad1=0.2, stations=170, ring=36,
    col=dict(back=BASE, belly=BELLY, fin=FIN, iris=(0.72, 0.66, 0.30)),
    paint=paint,
    eye=(0.045, 0.018, 0.0065, 0.92),
    mouth=[(0.004, -0.004), (0.035, -0.008), (0.065, -0.013), (0.09, -0.017)],
    mouth_w=0.0045,
    extras=extras,
    roughness=0.4,
)

if __name__ == "__main__":
    rf.run(SPEC, "GymnothoraxJavanicus")
