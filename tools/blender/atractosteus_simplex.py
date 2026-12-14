"""
Procedural Atractosteus simplex (early Eocene gar, Green River lakes of Wyoming) for map colonies.
A gar about 1 m long: a long, nearly cylindrical body sheathed in thick, shiny, diamond-shaped
ganoid scales in diagonal rows, a long narrow snout lined with needle teeth, and the dorsal and
anal fins set far back near the rounded tail, like living alligator gars. Olive-brown back with
dark spots, bronze flanks, pale belly.
Built with nh_jur_fish (nh_fish). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/atractosteus_simplex.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AtractosteusSimplex.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_fish as fish  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_fish as jf  # noqa: E402
from mathutils import noise, Vector  # noqa: E402

BACK = (0.22, 0.24, 0.13)
SCALE = (0.55, 0.46, 0.24)
BELLY = (0.86, 0.82, 0.66)
RIM = (0.14, 0.12, 0.07)
SPOT = (0.10, 0.09, 0.06)
FIN = (0.36, 0.30, 0.18)
TOOTH = (0.92, 0.89, 0.80)

# Atractosteus: a short, broad snout (about half the head, as in the alligator gar; Grande 2010),
# not the needle snout of Lepisosteus; body deepest behind the middle
OUT = jf.Outline([(-0.88, 0.0, -0.012, 0.01), (-0.86, 0.016, -0.018, 0.022), (-0.78, 0.024, -0.026, 0.032),
                  (-0.68, 0.036, -0.036, 0.042), (-0.58, 0.062, -0.058, 0.056), (-0.47, 0.082, -0.078, 0.07),
                  (-0.2, 0.09, -0.09, 0.075), (0.1, 0.088, -0.088, 0.072), (0.35, 0.068, -0.064, 0.052),
                  (0.52, 0.042, -0.038, 0.032), (0.6, 0.036, -0.03, 0.023), (0.64, 0.035, -0.03, 0.018)])


def _ease(a, b, t):
    return a + (b - a) * t


def lobe(y0, y1, z0, z1, height, rake, sign=1, n=11, back=0.35):
    """Rounded median fin: base along the body from (y0, z0) to (y1, z1); the edge is a smooth
    rounded lobe, tallest near the front, swept back by rake, rounded at the rear (no corners)."""
    base, edge = [], []
    for i in range(n):
        t = i / (n - 1)
        by, bz = _ease(y0, y1, t), _ease(z0, z1, t)
        h = height * (math.sin(math.pi * (0.06 + 0.94 * t)) ** 0.55) * (1 - back * t)
        h = max(h, 0.004)
        base.append((by, bz))
        edge.append((by + rake * h / height + 0.03 * t, bz + sign * h))
    return base, edge


def paddle(root0, root1, direction, length, n=9):
    """Paired fin: a rounded paddle (leaf outline) from a root line on the flank, swept back."""
    d = Vector(direction).normalized()
    r0, r1 = Vector(root0), Vector(root1)
    base, edge = [], []
    for i in range(n):
        t = i / (n - 1)
        b = r0.lerp(r1, t)
        k = max(0.08, math.sin(math.pi * (0.12 + 0.88 * t)) ** 0.6) * (1 - 0.25 * t)
        base.append(tuple(b))
        edge.append(tuple(b + d * length * k + Vector((0, 0.02 * t, 0))))
    return base, edge


def fan_tail(yb, ztop, zbot, length, n=13):
    """Rounded, slightly asymmetric (abbreviated heterocercal) gar tail: a fan from the tail stem."""
    base, edge = [], []
    for i in range(n):
        t = i / (n - 1)
        a = math.radians(_ease(75, -75, t))
        base.append((yb + 0.012 * abs(math.sin(a)), _ease(ztop, zbot, t)))
        r = length * (1.0 - 0.12 * max(0.0, -math.sin(a)))
        edge.append((yb + r * math.cos(a) * 0.95 + 0.02, (ztop + zbot) * 0.5 + 0.01 + r * math.sin(a) * 0.75))
    return base, edge


def skin(co):
    zt, zb = OUT.top(co.y), OUT.bot(co.y)
    z = (co.z - (zt + zb) * 0.5) / max(0.005, (zt - zb) * 0.5)
    c = nh.lerp(BELLY, SCALE, nh.smoothstep(-0.7, -0.2, z))
    c = nh.lerp(c, BACK, nh.smoothstep(0.25, 0.85, z))
    if co.y > -0.52:
        f = 46.0
        a = math.sin((co.y + co.z * 1.4) * f)
        b = math.sin((co.y - co.z * 1.4) * f)
        c = nh.lerp(RIM, c, nh.smoothstep(0.05, 0.3, min(abs(a), abs(b))))
        if z > -0.3 and noise.noise(Vector((co.x * 9, co.y * 9, co.z * 9))) > 0.32:
            c = nh.lerp(c, SPOT, 0.8)
    else:
        c = tuple(v * 0.8 for v in c)
        if co.y < -0.6 and noise.noise(Vector((co.x * 20, co.y * 20, co.z * 20))) > 0.3:
            c = nh.lerp(c, SPOT, 0.7)
    return c


def fin_col(u, v, co):
    c = nh.lerp(FIN, (0.2, 0.17, 0.1), v * 0.6)
    if noise.noise(Vector((co.x * 25, co.y * 25, co.z * 25))) > 0.25:
        c = nh.lerp(c, SPOT, 0.7)
    return c


def build():
    mb = nh.MeshBuilder()
    OUT.body(mb, skin, stations=140, ring=36)
    # dorsal and anal fins far back, opposite each other: rounded lobes, no corners
    b, e = lobe(0.34, 0.5, OUT.top(0.34) - 0.008, OUT.top(0.5) - 0.008, 0.085, 0.07)
    jf.midfin(mb, b, e, fin_col)
    b, e = lobe(0.3, 0.48, OUT.bot(0.3) + 0.008, OUT.bot(0.48) + 0.008, 0.095, 0.07, sign=-1)
    jf.midfin(mb, b, e, fin_col)
    # rounded fan tail
    b, e = fan_tail(0.585, 0.04, -0.03, 0.2)
    jf.midfin(mb, b, e, fin_col, th0=0.018)
    b, e = paddle((0.055, -0.48, -0.058), (0.055, -0.42, -0.064), (0.55, 0.75, -0.45), 0.13)
    jf.pairfin(mb, b, e, fin_col)
    b, e = paddle((0.045, -0.01, -0.08), (0.045, 0.07, -0.076), (0.45, 0.75, -0.5), 0.11)
    jf.pairfin(mb, b, e, fin_col)
    # needle teeth along both jaws of the long snout
    rows = []
    for k in range(9):
        y = -0.85 + k * 0.03
        w = OUT.width(y) * 0.95
        for sx in (1, -1):
            rows.append([(sx * w, y, -0.002), (sx * w * 1.05, y - 0.004, -0.016)])
            rows.append([(sx * w, y + 0.017, -0.004), (sx * w * 1.05, y + 0.013, 0.01)])
    for a, b in rows:
        mb.add(kit.cone(Vector(a), Vector(b), 0.0035, sides=4), TOOTH)
    # mouth line
    for sx in (1, -1):
        pts = [(sx * (OUT.width(y) + 0.001), y, -0.004) for y in (-0.87, -0.78, -0.68, -0.6, -0.56)]
        mb.add(nh.tube(pts, [0.003] * len(pts), sides=4), RIM)
    fish.eyes(mb, -0.6, 0.015, fish.surface_x(OUT.top, OUT.bot, OUT.width, -0.6, 0.015), 0.016, (0.85, 0.7, 0.35))
    return kit.finish(mb, "AtractosteusSimplex", pivot="center", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "AtractosteusSimplex", **fish.PREVIEW)
