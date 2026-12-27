"""Procedural northern pike (Esox lucius): a long, torpedo-shaped ambush hunter with a long, flat
"duck-bill" snout and a huge mouth (the lower jaw a little longer), eyes set high on the head,
and the dorsal and anal fins placed far back, opposite each other just in front of the forked
tail, so that body, dorsal, anal and tail act together as one paddle for the lunge. Olive-green
back, greenish flanks with rows of pale yellow bean-shaped spots, creamy white belly; the fins
olive to orange-red with dark blotches.
Output: Assets/Resources/Models/Species/EsoxLucius.fbx"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_tl_fresh_fish as ff  # noqa: E402

BACK = (0.13, 0.19, 0.08)
FLANK = (0.34, 0.40, 0.16)
BELLY = (0.90, 0.88, 0.76)
SPOT = (0.86, 0.82, 0.48)
FIN = (0.50, 0.36, 0.14)
FIN_RED = (0.68, 0.30, 0.10)
BLOTCH = (0.12, 0.10, 0.05)


def bean_spots(co):
    """Pale horizontally elongated spots in loose rows along the flank."""
    dist, _p = noise.voronoi(Vector((co.x * 2.0, co.y * 40.0, co.z * 80.0)), distance_metric="DISTANCE")
    return 1.0 - nh.smoothstep(0.28, 0.38, dist[0])


def paint(s, t, base, co):
    c = nh.lerp(BELLY, FLANK, nh.smoothstep(-0.55, -0.15, t))
    c = nh.lerp(c, BACK, nh.smoothstep(0.25, 0.85, t))
    if 0.22 < s < 0.86 and -0.45 < t < 0.75:
        k = bean_spots(co) * (1.0 - nh.smoothstep(0.55, 0.75, t))
        c = nh.lerp(c, SPOT, 0.85 * k)
    if s < 0.22:   # head: plain olive above, a pale cheek, fine dark freckles on the snout
        c = nh.lerp(c, BACK, 0.25 * nh.smoothstep(0.0, 0.6, t))
    c = nh.lerp(c, tuple(x * 0.85 for x in c), 0.5 + 0.5 * ff.mottle(co, 35.0, 4.0))
    return c


def blotched(c0, c1):
    def color(u, v, co):
        c = nh.lerp(c0, c1, v)
        k = ff.spots(co, 70.0, 0.18, 0.28, seed=7.0, flat=1.0)
        return nh.lerp(c, BLOTCH, 0.75 * k)
    return color


SPEC = dict(
    tail_s=0.86,
    stations=96,
    ring=32,
    # flat, broad duck-bill snout (s < 0.12), deepest about mid-body, long tapering tail stock
    top=[(0, -0.008), (0.012, -0.002), (0.04, 0.003), (0.09, 0.013), (0.15, 0.030), (0.22, 0.046), (0.35, 0.060), (0.50, 0.064),
         (0.62, 0.058), (0.72, 0.044), (0.80, 0.030), (0.86, 0.024)],
    bot=[(0, -0.014), (0.012, -0.020), (0.04, -0.024), (0.09, -0.030), (0.15, -0.040), (0.22, -0.050), (0.35, -0.058),
         (0.50, -0.060), (0.62, -0.054), (0.72, -0.040), (0.80, -0.028), (0.86, -0.022)],
    wid=[(0, 0.012), (0.012, 0.021), (0.04, 0.026), (0.09, 0.030), (0.15, 0.034), (0.22, 0.042), (0.35, 0.050), (0.50, 0.048),
         (0.62, 0.040), (0.72, 0.028), (0.80, 0.018), (0.86, 0.012)],
    ex=0.85,
    col=dict(back=BACK, belly=BELLY, fin=FIN, iris=(0.85, 0.70, 0.25)),
    paint=paint,
    dorsals=[dict(a=0.62, b=0.79, h=0.070, peak=0.35, sweep=0.7, color=None)],
    anals=[dict(a=0.65, b=0.80, h=0.062, peak=0.35, sweep=0.7, color=None)],
    caudal=dict(kind="fork", reach=0.15, h=0.085, pw=0.022, notch=0.45, color=(FIN, FIN_RED)),
    pect=dict(s=0.235, z=0.18, len=0.075, wid=0.022, drop=0.25, out=0.5, color=(FIN, FIN_RED)),
    pelv=dict(s=0.52, z=0.08, len=0.065, wid=0.02, drop=0.35, out=0.4, color=(FIN, FIN_RED)),
    eye=(0.135, 0.026, 0.012, 0.92),
    mouth=[(0.002, -0.010), (0.05, -0.016), (0.10, -0.020), (0.135, -0.018)],
)
# median fins with the dark blotches (vg passes the colour pair to a gradient; patch in a painter)
_orig_median = ff.vg.median_fin


def _median(mb, c, s_a, s_b, sign, hmax, color, peak=0.4, sweep=0.5, prof="tri", rows=4, th=0.010, gap=0.0):
    edge_z = c.top if sign > 0 else c.bot
    n = 11
    base, edge = [], []
    for i in range(n):
        u = i / (n - 1)
        y = s_a - 0.5 + (s_b - s_a) * u
        z = edge_z(y) - sign * 0.008
        # pike dorsal/anal: rounded, highest a third of the way back, trailing edge fairly upright
        h = hmax * math.sin(math.pi * min(1.0, 0.12 + u * 0.80)) ** 0.7
        ye = y + sweep * (s_b - s_a) * (h / hmax) * 0.35
        base.append((0.0, y, z))
        edge.append((0.0, ye, z + sign * (0.004 + h)))
    ff.outline_fin(mb, base, edge, blotched(FIN, FIN_RED), rows=5, th0=th, th1=0.002)


ff.vg.median_fin = _median


def extras(mb, c):
    for sx in (1, -1):
        # the long jaw: a pale lower-jaw edge under the gape, and pores along it
        # gill cover rim
        pts = [(sx * c.sx(-0.29, z) * 1.01, -0.29 + 0.012 * math.cos(z * 20), z) for z in (0.03, 0.01, -0.01, -0.03)]
        ff.filament(mb, pts, 0.0025, 0.0025, (0.25, 0.28, 0.12), sides=4)


SPEC["extras"] = extras

if __name__ == "__main__":
    ff.run(SPEC, "EsoxLucius")
