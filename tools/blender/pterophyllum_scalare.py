"""Procedural freshwater angelfish (Pterophyllum scalare), wild form: a very thin, disc-shaped
cichlid as tall as it is long, with a small pointed snout and steep forehead, the dorsal and anal
fins drawn out into tall swept-back triangles (fish and fins together much taller than long), the
pelvic fins reduced to two long trailing threads, and a fan tail whose upper and lower rays end
in streamers. Silver with a faint olive-brown back, four black vertical bars (through the eye,
from the dorsal fin's front to the anal fin's front, a second broad bar from the fins' middles,
and a faint one across the tail base) that run on into the fins; red eye.
Output: Assets/Resources/Models/Species/PterophyllumScalare.fbx"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tl_fresh_fish as ff  # noqa: E402

SILVER = (0.80, 0.80, 0.76)
BACK = (0.55, 0.50, 0.36)
BELLY = (0.90, 0.88, 0.84)
BLACK = (0.04, 0.04, 0.04)
FIN = (0.70, 0.70, 0.66)
FIN_EDGE = (0.88, 0.88, 0.86)


def bars(y, z):
    """0..1 darkness of the vertical bars at side-view (y, z); bars lean back a little with height."""
    s = y + 0.5
    lean = 0.10 * z
    k = 0.0
    k = max(k, 0.95 * ff.band(s - lean, 0.115, 0.018, 0.008))                  # eye bar
    k = max(k, 1.00 * ff.band(s - lean * 1.6, 0.34, 0.034, 0.012))            # first body bar
    k = max(k, 0.95 * ff.band(s - lean * 2.2, 0.55, 0.042, 0.014))            # second body bar
    k = max(k, 0.55 * ff.band(s, 0.715, 0.016, 0.008))                         # tail-base bar
    return k


def paint(s, t, base, co):
    c = nh.lerp(BELLY, SILVER, nh.smoothstep(-0.8, -0.2, t))
    c = nh.lerp(c, BACK, 0.7 * nh.smoothstep(0.35, 0.95, t))
    c = nh.lerp(c, tuple(x * 0.9 for x in c), 0.5 + 0.5 * ff.mottle(co, 40.0))
    return nh.lerp(c, BLACK, bars(co.y, co.z))


SPEC = dict(
    tail_s=0.72,
    stations=72,
    ring=28,
    top=[(0, -0.010), (0.03, 0.012), (0.07, 0.050), (0.12, 0.110), (0.20, 0.170), (0.30, 0.200), (0.42, 0.190),
         (0.55, 0.140), (0.65, 0.075), (0.72, 0.045)],
    bot=[(0, -0.022), (0.03, -0.040), (0.07, -0.075), (0.12, -0.120), (0.20, -0.175), (0.30, -0.205),
         (0.42, -0.190), (0.55, -0.140), (0.65, -0.075), (0.72, -0.045)],
    wid=[(0, 0.006), (0.03, 0.016), (0.07, 0.026), (0.12, 0.034), (0.22, 0.040), (0.35, 0.040), (0.50, 0.032),
         (0.62, 0.020), (0.72, 0.012)],
    ex=0.9,
    col=dict(back=BACK, belly=BELLY, fin=FIN, iris=(0.72, 0.10, 0.06)),
    paint=paint,
    dorsals=[], anals=[], caudal=None,
    pect=dict(s=0.22, z=0.42, len=0.060, wid=0.018, drop=0.15, out=0.45, color=((0.82, 0.82, 0.80), (0.9, 0.9, 0.9))),
    eye=(0.115, 0.040, 0.022, 0.95),
    mouth=[(0.002, -0.014), (0.016, -0.020)],
)


def fin_color(u, v, co):
    c = nh.lerp(FIN, FIN_EDGE, v)
    c = nh.lerp(c, BLACK, 0.92 * bars(co.y, co.z))
    return c


def sail(mb, c, sign, s_a, s_b, tip_s, tip_z):
    """Tall swept-back triangular dorsal (sign 1) or anal (sign -1) fin."""
    edge_z = c.top if sign > 0 else c.bot
    n = 33
    lead = 0.62   # share of the columns on the leading edge
    base, edge = [], []
    for i in range(n):
        u = i / (n - 1)
        y = s_a - 0.5 + (s_b - s_a) * u
        z = edge_z(y) - sign * 0.010
        base.append((0.0, y, z))
        if u <= lead:
            w = u / lead
            ye = (s_a - 0.5 + 0.03) + (tip_s - s_a - 0.03) * w
            ze = z + sign * 0.02 + (tip_z - z - sign * 0.02) * (w ** 0.9)
            ye += 0.025 * math.sin(math.pi * w)          # a slightly convex leading edge
        else:
            w = (u - lead) / (1 - lead)
            ye = tip_s - 0.5 + (s_b - tip_s + 0.04) * w
            ze = tip_z + (edge_z(s_b - 0.5) + sign * 0.03 - tip_z) * (w ** 0.7)
        edge.append((0.0, ye, ze))
    ff.outline_fin(mb, base, edge, fin_color, rows=14, th0=0.010, th1=0.003)
    # the dark first ray along the leading edge
    pts = [(0.0, (s_a - 0.5 + 0.03) + (tip_s - s_a - 0.03) * w + 0.025 * math.sin(math.pi * w),
            edge_z(s_a - 0.5) + sign * 0.01 + (tip_z - edge_z(s_a - 0.5)) * w ** 0.9) for w in (0, 0.25, 0.5, 0.75, 1.0)]
    ff.filament(mb, pts, 0.0045, 0.0025, (0.12, 0.12, 0.12), sides=5)


def extras(mb, c):
    sail(mb, c, 1, 0.26, 0.69, 0.80, 0.62)
    sail(mb, c, -1, 0.33, 0.69, 0.82, -0.60)
    # fan tail with top and bottom streamers
    y0 = 0.72 - 0.5
    base, edge = [], []
    n = 13
    for i in range(n):
        u = i / (n - 1)
        a = 2 * u - 1
        base.append((0.0, y0 - 0.005 * abs(a), 0.040 * a))
        r = 0.16 * (1 - 0.18 * (1 - abs(a)) ** 1.5) + 0.10 * nh.smoothstep(0.75, 1.0, abs(a))
        edge.append((0.0, y0 + r, 0.12 * a * (0.6 + 0.4 * abs(a))))
    ff.outline_fin(mb, base, edge, lambda u, v, co: nh.lerp(nh.lerp(FIN, FIN_EDGE, v), BLACK,
                   0.5 * ff.band(co.y + 0.5, 0.715, 0.016, 0.008)), rows=5, th0=0.010, th1=0.002)
    # pelvic threads: long, from under the chest, trailing down and back
    for sx in (1, -1):
        y = 0.30 - 0.5
        z = c.bot(y)
        pts = [(sx * 0.012, y, z + 0.01), (sx * 0.02, y + 0.03, z - 0.12), (sx * 0.024, y + 0.09, z - 0.30),
               (sx * 0.026, y + 0.17, z - 0.46)]
        ff.filament(mb, pts, 0.006, 0.0018, (0.86, 0.86, 0.84), sides=5)
        mb.add(nh.ellipsoid(pts[-1], (0.003, 0.003, 0.003), subdivisions=1), (0.9, 0.9, 0.9))


SPEC["extras"] = extras

if __name__ == "__main__":
    ff.run(SPEC, "PterophyllumScalare")
