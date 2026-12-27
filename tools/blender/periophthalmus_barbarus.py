"""Procedural Atlantic mudskipper (Periophthalmus barbarus): a goby that lives out of water on
mangrove mudflats. A big blunt head with a steep snout and wide mouth, the eyes bulging on top of
the head close together like periscopes, a long round body tapering to a compressed tail with a
lance-shaped tail fin, a tall fan-like first dorsal fin (raised in display), a long low second
dorsal and anal fin, and muscular, arm-like pectoral fins on fleshy stalks that it props itself
up and "crutches" on; the pelvic fins are joined into a cup under the chest. Olive-brown above
with small blue spots and a few dark oblique bands, pale below; first dorsal grey with a black
band bordered by white and a bright blue band toward its edge; the second dorsal dark with two
bluish-white bands.
Output: Assets/Resources/Models/Species/PeriophthalmusBarbarus.fbx"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_tl_fresh_fish as ff  # noqa: E402

BACK = (0.30, 0.27, 0.15)
FLANK = (0.48, 0.42, 0.26)
BELLY = (0.82, 0.78, 0.66)
DARK = (0.12, 0.10, 0.06)
OCELLUS = (0.30, 0.55, 0.90)
GREY = (0.42, 0.42, 0.40)
BLACK = (0.04, 0.04, 0.05)
WHITE = (0.92, 0.92, 0.90)
BLUE = (0.10, 0.45, 0.92)
FIN = (0.36, 0.32, 0.22)


def paint(s, t, base, co):
    c = nh.lerp(BELLY, FLANK, nh.smoothstep(-0.65, -0.2, t))
    c = nh.lerp(c, BACK, nh.smoothstep(0.1, 0.7, t))
    # a few dark oblique bands on the upper flank
    if 0.25 < s < 0.85 and t > 0.0:
        k = ff.band(math.fmod(s * 9.0 + t * 0.6 + 10.0, 1.0), 0.5, 0.10, 0.08)
        c = nh.lerp(c, DARK, 0.45 * k * nh.smoothstep(0.0, 0.4, t))
    # scattered small blue ocelli above and on the flanks
    if t > -0.35 and s > 0.08:
        k = ff.spots(co, 90.0, 0.12, 0.18, seed=3.0, flat=1.0)
        c = nh.lerp(c, OCELLUS, 0.9 * k)
    c = nh.lerp(c, tuple(x * 0.85 for x in c), 0.5 + 0.5 * ff.mottle(co, 45.0, 1.0))
    return c


def first_dorsal(u, v, co):
    c = GREY
    c = nh.lerp(c, BLUE, ff.band(v, 0.62, 0.07, 0.03))
    c = nh.lerp(c, WHITE, ff.band(v, 0.73, 0.025, 0.015))
    c = nh.lerp(c, BLACK, ff.band(v, 0.83, 0.06, 0.02))
    c = nh.lerp(c, WHITE, nh.smoothstep(0.92, 0.97, v))
    c = nh.lerp(c, BLACK, 0.7 * (1.0 - nh.smoothstep(0.0, 0.12, u)))   # dark leading edge
    return c


def second_dorsal(u, v, co):
    c = nh.lerp((0.22, 0.20, 0.15), (0.16, 0.15, 0.13), v)
    c = nh.lerp(c, (0.70, 0.82, 0.95), ff.band(v, 0.55, 0.06, 0.03))
    c = nh.lerp(c, (0.70, 0.82, 0.95), ff.band(v, 0.82, 0.06, 0.03))
    return c


SPEC = dict(
    tail_s=0.84,
    stations=72,
    ring=28,
    # steep blunt snout, big head, long tapering tail
    top=[(0, -0.010), (0.015, 0.024), (0.04, 0.056), (0.08, 0.074), (0.13, 0.076), (0.22, 0.066), (0.40, 0.056),
         (0.60, 0.040), (0.75, 0.028), (0.84, 0.022)],
    bot=[(0, -0.028), (0.015, -0.044), (0.04, -0.056), (0.08, -0.064), (0.13, -0.066), (0.22, -0.064),
         (0.40, -0.052), (0.60, -0.040), (0.75, -0.026), (0.84, -0.020)],
    wid=[(0, 0.022), (0.015, 0.044), (0.04, 0.060), (0.08, 0.068), (0.13, 0.068), (0.22, 0.062), (0.40, 0.048),
         (0.60, 0.032), (0.75, 0.020), (0.84, 0.014)],
    ex=0.8,
    col=dict(back=BACK, belly=BELLY, fin=FIN, iris=(0.55, 0.50, 0.30)),
    paint=paint,
    dorsals=[dict(a=0.47, b=0.80, h=0.050, prof="flat", sweep=0.3, color=None)],
    anals=[dict(a=0.50, b=0.80, h=0.038, prof="flat", sweep=0.3, color=(FIN, (0.55, 0.50, 0.38)))],
    caudal=dict(kind="round", reach=0.13, h=0.058, pw=0.020, color=(FIN, (0.25, 0.22, 0.15))),
    mouth=[(0.002, -0.022), (0.03, -0.034), (0.07, -0.040)],
)
_orig_median = ff.vg.median_fin


def _median(mb, c, s_a, s_b, sign, hmax, color, peak=0.4, sweep=0.5, prof="tri", rows=4, th=0.010, gap=0.0):
    if color is None:   # the second dorsal: painted bands
        edge_z = c.top
        base, edge = [], []
        for i in range(15):
            u = i / 14
            y = s_a - 0.5 + (s_b - s_a) * u
            z = edge_z(y) - 0.008
            h = hmax * math.sin(math.pi * min(1.0, 0.1 + u * 0.85)) ** 0.4
            base.append((0.0, y, z))
            edge.append((0.0, y + 0.03 * (h / hmax), z + 0.004 + h))
        ff.outline_fin(mb, base, edge, second_dorsal, rows=8, th0=th, th1=0.002)
        return
    _orig_median(mb, c, s_a, s_b, sign, hmax, color, peak, sweep, prof, rows, th, gap)


ff.vg.median_fin = _median


def extras(mb, c):
    # periscope eyes on top of the head, close together
    ey = 0.075 - 0.5
    ff.top_eyes(mb, ey, c.top(ey) + 0.010, 0.022, 0.024, (0.62, 0.56, 0.34))
    # tall rounded first dorsal fin (raised, as in display)
    ff.polar_fin(mb, (0.0, 0.36 - 0.5, c.top(0.36 - 0.5) - 0.006),
                 [0.10, 0.125, 0.13, 0.125, 0.11, 0.09, 0.06], [95, 85, 72, 58, 44, 30, 16],
                 first_dorsal, root_len=0.09, rows=12, th0=0.008, th1=0.002)
    # arm-like pectoral fins: fleshy stalk then a rounded fan, angled down and forward as props
    for sx in (1, -1):
        y0 = 0.20 - 0.5
        z0 = c.bot(y0) + 0.035
        x0 = c.sx(y0, z0) * 0.9
        root = Vector((sx * x0, y0, z0))
        elbow = root + Vector((sx * 0.045, -0.012, -0.035))
        mb.add(nh.tube([tuple(root), tuple(elbow)], [0.016, 0.012], sides=8), FLANK)
        base, edge = [], []
        for i in range(9):
            u = i / 8
            a = math.radians(-60 + 120 * u)
            b = elbow + Vector((0.0, 0.010 * math.sin(a), 0.010 * math.cos(a) * 0.4))
            base.append(tuple(b))
            ln = 0.068 * (0.75 + 0.25 * math.cos(a))
            edge.append(tuple(b + Vector((sx * 0.030, ln * math.sin(a) * 0.6 - 0.016, -ln * 0.85))))
        ff.outline_fin(mb, base, edge, lambda u, v, co: nh.lerp(FIN, (0.55, 0.50, 0.38), v), rows=4, th0=0.008,
                       th1=0.003)
    # fused pelvic cup under the chest
    yp = 0.25 - 0.5
    mb.add(nh.ellipsoid((0.0, yp, c.bot(yp) - 0.008), (0.022, 0.030, 0.010), subdivisions=2), (0.70, 0.66, 0.54))
    # gill openings: puffed cheeks holding water
    for sx in (1, -1):
        yc = 0.13 - 0.5
        mb.add(nh.ellipsoid((sx * c.sx(yc, -0.02) * 0.82, yc, -0.022), (0.012, 0.034, 0.026), subdivisions=2),
               FLANK)


SPEC["extras"] = extras

if __name__ == "__main__":
    ff.run(SPEC, "PeriophthalmusBarbarus")
