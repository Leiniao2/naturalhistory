"""
Procedural Helianthaster rhenanus (Early Devonian sea star, Hunsrueck Slate, Germany) for
the map (Fixed style). Reworked 2026-12 (model-iterate): bigger disc with a scalloped ring of
marginal plates, arms of nearly even width with blunt tips and fringes of short edge spines.

A "sun star" about 20 cm across: a small, low central disc ringed by about sixteen long,
slender, flexible arms, each with rows of small plates and short spines along its edges and
a slight curl at the tip; the arms lie in gentle sinuous curves over the sea floor. Built
after nh_ord_echino.seastar (which has five arms). Orange-red with paler plate rows (colour
conjectural).

Usage:
  blender --background --python tools/blender/helianthaster_rhenanus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Helianthaster.fbx (pivot on the sea floor, z = 0)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402

PLATE = (0.84, 0.42, 0.22)
PLATE_DARK = (0.56, 0.22, 0.12)
MARGINAL = (0.96, 0.74, 0.52)
DISC = (0.74, 0.34, 0.20)

ARMS, R, R_DISC, ARM_W, H = 16, 0.82, 0.20, 0.036, 0.05
# Proportions from the Hunsrueck fossils (Commons: Bundenbach slab, YPM specimens, Naturhistorisches
# Museum slab): disc diameter ~0.25 of the span, ringed by a scalloped margin of marginal plates;
# ~16 long arms of nearly even width with blunt, slightly curled tips, both edges fringed with
# rows of short spines (the "feathery" look of the fossils).


def build():
    mb = nh.MeshBuilder()
    z0 = 0.0
    # low, flat disc (domed a little in the middle)
    mb.add(nh.ellipsoid((0, 0, z0 + H * 0.45), (R_DISC, R_DISC, H * 0.75), subdivisions=4),
           lambda co, n: nh.lerp(DISC, PLATE_DARK, 0.35 + 0.3 * noise.noise(co * 30)))
    mb.add(nh.ellipsoid((0.05, 0.04, z0 + H * 1.15), (0.022, 0.022, 0.008), subdivisions=2), MARGINAL)
    # scalloped ring of marginal plates round the disc, one between each pair of arms
    for k in range(ARMS):
        a = (k + 0.5) / ARMS * math.tau
        c = Vector((math.cos(a) * R_DISC * 0.97, math.sin(a) * R_DISC * 0.97, z0 + H * 0.42))
        mb.add(nh.uv_ellipsoid(tuple(c), (0.034, 0.034, 0.024), 8, 4), MARGINAL)
    for k in range(ARMS):
        a0 = k / ARMS * math.tau
        wig = 0.22 * math.sin(k * 2.3 + 1.0)
        L = R * (0.92 + 0.08 * math.sin(k * 1.7))
        pts, radii = [], []
        steps = 17
        for i in range(steps + 1):
            t = i / steps
            a = a0 + wig * t * t + 0.06 * math.sin(t * 5 + k)
            r = R_DISC * 0.55 + (L - R_DISC * 0.55) * t
            curl = 0.012 * nh.smoothstep(0.85, 1.0, t)
            pts.append(Vector((math.cos(a) * r, math.sin(a) * r, z0 + H * 0.38 + curl)))
            radii.append(ARM_W * (1.0 - 0.45 * t) + 0.004)
        # blunt rounded tip
        d = (pts[-1] - pts[-2]).normalized()
        pts.append(pts[-1] + d * radii[-1] * 0.8)
        radii.append(0.0)
        mb.add(nh.tube(pts, radii, sides=8, scale_xy=(1.0, 0.55)),
               lambda co, n: nh.lerp(nh.lerp(PLATE, PLATE_DARK, 0.6 * nh.smoothstep(0.55, 1.0, 0.5 + 0.5 * math.sin(co.length * 140))),
                                     MARGINAL, 0.45 * nh.smoothstep(0.30, 0.0, n.z)))
        # fringe of short spines along both arm edges (two per segment, slightly fanned)
        for i in range(1, steps):
            p, q = pts[i], pts[i + 1]
            dd = (q - p).normalized()
            side = Vector((-dd.y, dd.x, 0))
            w = radii[i]
            ln = 0.75 * w + 0.010
            for sg in (-1, 1):
                for f in (0.0, 0.5):
                    b = p + (q - p) * f + side * sg * w * 0.85
                    tip = b + (side * sg * 0.85 + dd * 0.45).normalized() * ln + Vector((0, 0, 0.004))
                    mb.add(nh.tube([b, tip], [0.0045, 0.0], sides=3), MARGINAL, smooth=False)
    return ec._finish(mb, "Helianthaster")


if __name__ == "__main__":
    nh.run(build, "Helianthaster", **ec.VIEWS)
