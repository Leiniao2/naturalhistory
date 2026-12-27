"""Procedural European eel (Anguilla anguilla), yellow-eel stage: a long snake-like round body
that becomes compressed toward the tail, a small pointed head with the lower jaw slightly longer
than the upper, small eyes, small rounded pectoral fins behind the gill slit, and one continuous
fin fringe: the dorsal fin starts about a third of the way back, runs round the pointed tail and
joins the anal fin (no separate tail fin, no pelvic fins). Dark olive-brown back, yellowish
flanks, pale yellow belly. Swims with a whole-body wave (species.json mapUndulate).
Output: Assets/Resources/Models/Species/AnguillaAnguilla.fbx"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tl_fresh_fish as ff  # noqa: E402

BACK = (0.26, 0.23, 0.09)
FLANK = (0.52, 0.45, 0.17)
BELLY = (0.92, 0.82, 0.42)
FIN = (0.26, 0.22, 0.09)
FIN_EDGE = (0.55, 0.47, 0.20)


def paint(s, t, base, co):
    c = nh.lerp(BELLY, FLANK, nh.smoothstep(-0.75, -0.2, t))
    c = nh.lerp(c, BACK, nh.smoothstep(0.05, 0.75, t))
    c = nh.lerp(c, tuple(x * 0.8 for x in c), 0.5 + 0.5 * ff.mottle(co, 60.0))
    if s < 0.012:                                   # dark lip tips
        c = nh.lerp(c, BACK, 0.6)
    return c


SPEC = dict(
    tail_s=0.995,
    snout_s=0.0,
    stations=110,
    ring=16,
    top=[(0, -0.004), (0.015, 0.006), (0.05, 0.016), (0.10, 0.024), (0.16, 0.027), (0.35, 0.029), (0.55, 0.028),
         (0.75, 0.024), (0.90, 0.016), (0.97, 0.008), (1.0, 0.002)],
    bot=[(0, -0.008), (0.015, -0.013), (0.05, -0.018), (0.10, -0.024), (0.16, -0.027), (0.35, -0.029),
         (0.55, -0.028), (0.75, -0.024), (0.90, -0.016), (0.97, -0.008), (1.0, -0.002)],
    wid=[(0, 0.004), (0.015, 0.010), (0.05, 0.017), (0.10, 0.023), (0.16, 0.025), (0.35, 0.025), (0.55, 0.021),
         (0.75, 0.014), (0.90, 0.008), (0.97, 0.004), (1.0, 0.001)],
    ex=0.9,
    col=dict(back=BACK, belly=BELLY, fin=FIN, iris=(0.72, 0.62, 0.30)),
    paint=paint,
    # one continuous fringe: dorsal from a third of the way back, anal from about 0.42, both run to the tip
    dorsals=[dict(a=0.32, b=0.995, h=0.028, prof="flat", sweep=0.1, th=0.006, color=(FIN, FIN_EDGE))],
    anals=[dict(a=0.42, b=0.995, h=0.024, prof="flat", sweep=0.1, th=0.006, color=(FIN, FIN_EDGE))],
    caudal=None,
    pect=dict(s=0.125, z=0.42, len=0.030, wid=0.014, drop=0.15, out=0.55, color=(FIN_EDGE, (0.45, 0.38, 0.16))),
    eye=(0.034, 0.010, 0.0065, 0.92),
    mouth=[(0.003, -0.007), (0.020, -0.009), (0.036, -0.006)],
)


def extras(mb, c):
    # rounded tip where dorsal and anal fringes meet
    ff.polar_fin(mb, (0.0, 0.488, 0.0), [0.018, 0.026, 0.030, 0.026, 0.018], [-70, -35, 0, 35, 70],
                 lambda u, v, co: nh.lerp(FIN, FIN_EDGE, v), root_len=0.01, rows=3, th0=0.005)
    # gill slit just in front of each pectoral fin
    for sx in (1, -1):
        mb.add(nh.ellipsoid((sx * c.sx(-0.385, -0.004) * 0.98, -0.385, -0.004), (0.002, 0.002, 0.007),
                            subdivisions=1), (0.05, 0.04, 0.02))
        # nostril tubes on the snout
        mb.add(nh.ellipsoid((sx * 0.004, -0.495, 0.002), (0.0015, 0.0025, 0.0015), subdivisions=1), FIN)


SPEC["extras"] = extras

if __name__ == "__main__":
    ff.run(SPEC, "AnguillaAnguilla")
