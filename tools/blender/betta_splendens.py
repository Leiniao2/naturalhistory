"""Procedural Siamese fighting fish (Betta splendens), a displaying male: a small slender body with
an upturned mouth, dwarfed by its flowing fins: a tall dorsal fin swept back, a long-based anal fin
hanging down and back, a big rounded fan tail, and long narrow pelvic fins with pale tips; the
fin membranes ruffle in folds. Deep red with rows of iridescent blue-green scales on the flanks,
red fins streaked with iridescent blue along the rays (the colours of wild males when they
display, much brighter in aquarium strains).
Output: Assets/Resources/Models/Species/BettaSplendens.fbx"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tl_fresh_fish as ff  # noqa: E402

RED = (0.70, 0.05, 0.06)
DARK = (0.24, 0.02, 0.04)
BLUE = (0.10, 0.32, 0.72)
TEAL = (0.10, 0.48, 0.55)
FIN_RED = (0.74, 0.06, 0.07)
FIN_DARK = (0.34, 0.02, 0.05)
TIP = (0.92, 0.90, 0.88)


def paint(s, t, base, co):
    c = nh.lerp(RED, DARK, 0.6 * nh.smoothstep(0.3, 0.95, t))
    if s < 0.12:
        c = nh.lerp(c, DARK, 0.5)
    # iridescent scale rows on the flank
    if 0.12 < s and -0.7 < t < 0.75:
        w = co.z / 0.016
        row = math.floor(w)
        u = co.y / 0.018 + 0.5 * row
        fu, fw = u - math.floor(u), w - row
        glint = 1.0 - nh.smoothstep(0.26, 0.40, math.hypot(fu - 0.5, (fw - 0.5) * 0.9))
        mix = (0.5 + 0.5 * ff.mottle(co, 30.0, 2.0))
        c = nh.lerp(c, nh.lerp(BLUE, TEAL, mix), 0.85 * glint * (1.0 - 0.5 * nh.smoothstep(0.4, 0.75, abs(t))))
    return c


def fin_paint(n_rays, edge_blue=0.0):
    rays = ff.ray_streaks(FIN_RED, BLUE, n_rays, strength=0.6, sharp=4.0)

    def color(u, v, co):
        c = rays(u, v, co)
        c = nh.lerp(FIN_DARK, c, nh.smoothstep(0.0, 0.25, v))          # darker at the base
        if edge_blue:
            c = nh.lerp(c, BLUE, edge_blue * nh.smoothstep(0.80, 0.95, v))
        return c
    return color


SPEC = dict(
    tail_s=0.50,
    stations=56,
    ring=24,
    top=[(0, 0.004), (0.02, 0.016), (0.06, 0.038), (0.12, 0.060), (0.22, 0.076), (0.32, 0.074), (0.42, 0.060),
         (0.50, 0.046)],
    bot=[(0, -0.006), (0.02, -0.020), (0.06, -0.044), (0.12, -0.066), (0.22, -0.080), (0.32, -0.076),
         (0.42, -0.060), (0.50, -0.046)],
    wid=[(0, 0.008), (0.02, 0.020), (0.06, 0.034), (0.12, 0.042), (0.22, 0.044), (0.32, 0.038), (0.42, 0.028),
         (0.50, 0.020)],
    ex=0.85,
    col=dict(back=DARK, belly=RED, fin=FIN_RED, iris=(0.55, 0.12, 0.08)),
    paint=paint,
    dorsals=[], anals=[], caudal=None,
    pect=dict(s=0.15, z=0.45, len=0.050, wid=0.018, drop=0.1, out=0.5, color=((0.6, 0.25, 0.25), (0.8, 0.6, 0.6))),
    eye=(0.065, 0.020, 0.017, 0.95),
    mouth=[(0.002, 0.002), (0.014, -0.006)],
)


def extras(mb, c):
    # dorsal: tall, swept back, flowing
    n = 21
    base, edge = [], []
    for i in range(n):
        u = i / (n - 1)
        y = 0.28 - 0.5 + 0.22 * u
        z = c.top(y) - 0.008
        base.append((0.0, y, z))
        h = 0.10 + 0.14 * u ** 0.8
        edge.append((0.0, y + 0.10 + 0.20 * u, z + h * (1.0 - 0.35 * u ** 3)))
    ff.outline_fin(mb, base, edge, fin_paint(9, 0.8), rows=8, th0=0.008, th1=0.002, wave=(0.025, 2.0, 0.0))
    # anal: long base, hanging deep and back
    base, edge = [], []
    for i in range(n):
        u = i / (n - 1)
        y = 0.16 - 0.5 + 0.34 * u
        z = c.bot(y) + 0.008
        base.append((0.0, y, z))
        h = 0.12 + 0.16 * math.sin(math.pi * min(1.0, 0.25 + 0.75 * u)) ** 0.5
        edge.append((0.0, y + 0.08 + 0.20 * u ** 1.3, z - h))
    ff.outline_fin(mb, base, edge, fin_paint(14, 0.7), rows=8, th0=0.008, th1=0.002, wave=(0.03, 3.0, 1.0))
    # big rounded fan tail
    y0 = 0.50 - 0.5
    base, edge = [], []
    m = 25
    for i in range(m):
        u = i / (m - 1)
        a = 2 * u - 1
        base.append((0.0, y0 - 0.006 * abs(a), 0.040 * a))
        ang = a * math.radians(80)
        r = 0.46 * (1.0 - 0.10 * abs(a) ** 2)
        edge.append((0.0, y0 + r * math.cos(ang) * 0.95, r * math.sin(ang) * 0.70))
    ff.outline_fin(mb, base, edge, fin_paint(12, 0.6), rows=10, th0=0.009, th1=0.002, wave=(0.035, 3.5, 0.5))
    # pelvic fins: long narrow red streamers with white tips, down and back
    for sx in (1, -1):
        y = 0.16 - 0.5
        z = c.bot(y)
        pts = [(sx * 0.012, y, z + 0.005), (sx * 0.024, y + 0.04, z - 0.07), (sx * 0.030, y + 0.10, z - 0.15),
               (sx * 0.032, y + 0.15, z - 0.20)]
        ff.filament(mb, pts, 0.008, 0.004, FIN_RED, sides=6)
        ff.filament(mb, [pts[-1], (sx * 0.033, y + 0.17, z - 0.225)], 0.004, 0.002, TIP, sides=6)


SPEC["extras"] = extras

if __name__ == "__main__":
    ff.run(SPEC, "BettaSplendens")
