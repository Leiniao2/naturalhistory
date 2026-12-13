"""
Procedural Lepidaster grayi (a many-armed Silurian starfish, about 15-20 cm across, from
the Wenlock Limestone of Dudley, England) for map colonies (Fixed, like the other
starfish).

A sun-star-like early starfish: a broad, flat central disc covered in small scale-like
plates, ringed by thirteen tapering arms, each edged with rows of block-like marginal
plates and with tube feet underneath. It crept over the reef floor preying on shellfish
and other slow animals. Orange-tan with darker plates. Built in the style of
nh_ord_echino.seastar (which only makes five arms). Fixed style: pivot on the sea floor,
facing -Y.

Usage:
  blender --background --python tools/blender/lepidaster_grayi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LepidasterGrayi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402

NAME = "LepidasterGrayi"
PLATE = (0.84, 0.52, 0.30)
PLATE_DARK = (0.56, 0.30, 0.16)
MARGINAL = (0.94, 0.74, 0.52)

# Herringshaw et al. 2007 (BGS GSM27515, NHM specimen and camera-lucida drawing): R ~5.5 cm,
# disc radius ~0.4 R, 13 broad, nearly parallel-sided arms (width ~0.22 R) with blunt rounded
# tips, covered by rows of large rounded plates - "arms like corns-on-the-cob".
ARMS, R, R_DISC, ARM_W, HEIGHT = 13, 0.80, 0.34, 0.088, 0.07
ROWS, PER_ROW = 4, 7


def build():
    mb = nh.MeshBuilder()
    z0 = 0.02
    mb.add(nh.ellipsoid((0, 0, z0 + HEIGHT * 0.3), (R_DISC, R_DISC, HEIGHT * 0.75), subdivisions=4),
           lambda co, n: nh.lerp(PLATE, PLATE_DARK, 0.6 * nh.smoothstep(0.1, 0.4, noise.noise(co * 60))))
    mb.add(nh.ellipsoid((0.10, 0.08, z0 + HEIGHT * 1.0), (0.035, 0.035, 0.012), subdivisions=2), MARGINAL)
    rows_u = [(-1.0 + (2 * j + 1) / ROWS) for j in range(ROWS)]
    for k in range(ARMS):
        a = k / ARMS * math.tau - math.pi / 2 + 0.06 * math.sin(k * 1.7)
        d = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-d.y, d.x, 0))
        bend = 0.06 * math.sin(k * 2.3)
        L = R * (0.92 + 0.08 * math.sin(k * 3.1))
        n = 10
        pts, radii = [], []
        for i in range(n + 1):
            t = i / n
            p = d * (R_DISC * 0.6 + (L - R_DISC * 0.6) * t) + side * bend * t * t \
                + Vector((0, 0, z0 + HEIGHT * 0.35 + 0.03 * t ** 3))
            pts.append(p)
            w = ARM_W * (1.0 - 0.30 * t)
            if t > 0.85:                       # blunt, rounded tip
                w *= math.sqrt(max(0.0, 1.0 - ((t - 0.85) / 0.15) ** 2))
            radii.append(w)
        mb.add(nh.tube(pts, radii, sides=8, scale_xy=(1.0, 0.45)), PLATE)

        def arm_at(t):
            f = t * n
            i = min(n - 1, int(f))
            return pts[i].lerp(pts[i + 1], f - i), radii[i] + (radii[i + 1] - radii[i]) * (f - i)

        # corn-cob plates: ROWS longitudinal rows of rounded plates over the arm
        t0 = (R_DISC * 0.95 - R_DISC * 0.6) / (L - R_DISC * 0.6)
        for i in range(PER_ROW):
            t = t0 + (0.96 - t0) * (i + 0.5) / PER_ROW
            p, w = arm_at(t)
            step = (L - R_DISC * 0.6) * (0.96 - t0) / PER_ROW
            for j, u in enumerate(rows_u):
                off = 0.5 * step * (j % 2) * 0.0
                pr = p + side * (u * w * 0.82) + d * off
                zt = w * 0.45 * math.sqrt(max(0.0, 1.0 - (u * 0.82) ** 2))
                sz = min(step * 0.55, w * 0.50)
                mb.add(nh.ellipsoid(tuple(pr + Vector((0, 0, zt * 0.85))), (sz, sz, sz * 0.55), subdivisions=1,
                                    rotation=None),
                       MARGINAL if abs(u) > 0.5 else PLATE)
    obj = mb.to_object(NAME, roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, **ec.VIEWS)
