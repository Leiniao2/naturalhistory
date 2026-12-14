"""
Procedural low-poly Selenidium pendula, an archigregarine (a sporozoan) from the gut of marine
worms.

A long, worm-like single cell, round in section and tapering to both ends, bent in a gentle S as
it sways and coils in its host's gut. The front end carries a small pointed mucron that it holds
on with; the surface is drawn into a dozen low lengthwise pleats, shown as fine pale and dark
stripes, and the round nucleus shows through in the middle. Pale golden, translucent-looking.
Colour is in vertex colours (see nh_model).

Usage:
  blender --background --python tools/blender/selenidium.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Selenidium.fbx
Faces -Y (front), long axis along Y, ~1.6 units long. Pivot at the body centre (Drift).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402

LENGTH = 1.5
RADIUS = 0.10         # ~25 um wide on a 200 um cell (w/l 0.13)
MUCRON_R = 0.05
FLAT = 0.8            # slightly flattened in section
FOLD = 0.07           # height of the longitudinal folds, share of the radius
PLEATS = 16           # folds round the cell
BEND = 0.16           # sideways S-bend (pendular movement)

BODY = (0.86, 0.76, 0.50)
BODY_DEEP = (0.70, 0.58, 0.34)
PLEAT_LIGHT = (0.94, 0.88, 0.66)
NUCLEUS = (0.56, 0.44, 0.26)
NUCLEOLUS = (0.36, 0.26, 0.14)
MUCRON = (0.76, 0.64, 0.40)


def axis(t):
    """Point on the body axis, t from 0 (front) to 1 (rear)."""
    y = -LENGTH / 2 + LENGTH * t
    return Vector((BEND * math.sin(t * math.tau * 0.9), y, 0.04 * math.sin(t * math.pi * 2.0 + 0.5)))


def width(t):
    """Radius along the cell: globular mucron knob, a slight neck, widest ~a quarter back, then a long
    taper to a fine pointed rear (Rueckert et al. 2017 PLoS ONE 12:e0187430, Fig 1A-C, H)."""
    if t < 0.035:   # the rounded mucron knob
        u = t / 0.035
        return MUCRON_R * math.sqrt(max(0.0, 1.0 - (1.0 - 2.0 * u) ** 2)) if u < 0.5 else MUCRON_R
    if t < 0.06:    # the neck (slight restriction)
        return MUCRON_R * 0.86
    u = (t - 0.06) / 0.94
    if u < 0.23:    # swelling from the neck to the widest point
        return RADIUS * (0.55 + 0.45 * math.sin(0.5 * math.pi * u / 0.23))
    return RADIUS * max(0.0, 1.0 - (u - 0.23) / 0.77) ** 0.9


def build():
    mb = nh.MeshBuilder()
    n = 72
    pts, radii = [], []
    for k in range(n + 1):
        t = k / n
        pts.append(axis(t))
        radii.append(width(t))
    samples = [(axis(k / 200), k / 200) for k in range(201)]

    def nearest(co):
        return min(samples, key=lambda s: (s[0] - co).length_squared)

    def body_col(co, nrm):
        _, t = nearest(co)
        c = nh.lerp(BODY, BODY_DEEP, nh.smoothstep(0.55, 1.0, t) * 0.5)
        a = math.atan2(nrm.z, nrm.x)
        stripe = 0.5 + 0.5 * math.cos(a * PLEATS)
        c = nh.lerp(c, PLEAT_LIGHT, nh.smoothstep(0.4, 0.95, stripe) * 0.5 * nh.smoothstep(0.06, 0.1, t))
        c = nh.lerp(c, BODY_DEEP, nh.smoothstep(0.4, 0.0, stripe) * 0.35)
        # the oval nucleus seen through the middle of the cell (top and bottom faces only)
        d = math.hypot((t - 0.5) * LENGTH / 0.075, (co.x - axis(t).x) / 0.07)
        c = nh.lerp(c, NUCLEUS, (1 - nh.smoothstep(0.7, 1.0, d)) * 0.75 * abs(nrm.z))
        return nh.lerp(c, NUCLEOLUS, (1 - nh.smoothstep(0.15, 0.3, d)) * 0.6 * abs(nrm.z))

    bm = nh.tube(pts, radii, sides=PLEATS * 4, scale_xy=(1.0, FLAT))
    # epicytic longitudinal folds as real ridges (none on the mucron)
    for v in bm.verts:
        c, t = nearest(v.co)
        rv = v.co - c
        a = math.atan2(rv.z / FLAT, rv.x)
        k = FOLD * nh.smoothstep(0.05, 0.1, t) * (1.0 - nh.smoothstep(0.85, 1.0, t))
        v.co = c + rv * (1.0 + k * (math.cos(a * PLEATS) ** 6 - 0.3))
    mb.add(bm, body_col)
    return mb.to_object("Selenidium", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "Selenidium", views=((35, 30), (90, 10), (0, 80)))
