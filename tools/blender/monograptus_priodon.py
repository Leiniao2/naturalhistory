"""
Procedural Monograptus priodon (Silurian monograptid graptolite, planktonic worldwide
from the Llandovery to the Wenlock) for map colonies (Drift style).

A planktonic colony of a single, long, gently curved branch (stipe), often 10 cm or more
long, carried by a fine thread (nema) and started from a small conical sicula at one
end. Along one side runs a row of close-set cups (thecae), each housing a filter-feeding
zooid, whose mouths are curled back into little hooks - the "saw-tooth" (priodon) edge.
Amber-brown, translucent-looking organic skeleton. Pivot at the colony centre.

Usage:
  blender --background --python tools/blender/monograptus_priodon.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MonograptusPriodon.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

NAME = "MonograptusPriodon"
AMBER = (0.80, 0.56, 0.26)
AMBER_PALE = (0.95, 0.80, 0.50)
AMBER_DARK = (0.42, 0.24, 0.10)
THREAD = (0.90, 0.82, 0.64)

LEN = 1.7
THECAE = 34
BEND = 0.05


def fusellar(co, n):
    band = 0.5 + 0.5 * math.sin((co.x + co.z) * 150.0)
    return nh.lerp(AMBER, AMBER_PALE, 0.2 + 0.45 * band)


def axis(t):
    """Point along the gently curved stipe (t 0 = sicula end .. 1), and its downward normal."""
    x = -LEN / 2 + LEN * t
    z = BEND * (1 - (2 * t - 1) ** 2)
    dz = BEND * (-4 * (2 * t - 1)) / LEN
    tan = Vector((1.0, 0.0, dz)).normalized()
    down = Vector((tan.z, 0.0, -tan.x))
    return Vector((x, 0.0, z)), tan, down


def build():
    mb = nh.MeshBuilder()
    pts = [axis(i / 20)[0] for i in range(21)]
    mb.add(nh.tube(pts, [0.022 + 0.012 * i / 20 for i in range(21)], sides=10), fusellar)
    # sicula at the proximal end and the nema thread running on beyond it
    p0, tan0, down0 = axis(0.0)
    mb.add(nh.tube([p0 + tan0 * 0.02, p0 - tan0 * 0.05 + down0 * 0.03, p0 - tan0 * 0.10 + down0 * 0.08],
                   [0.016, 0.026, 0.034], sides=8), fusellar)
    p1, tan1, _ = axis(1.0)
    mb.add(nh.tube([p1, p1 + tan1 * 0.15 + Vector((0, 0, 0.03)), p1 + tan1 * 0.35 + Vector((0, 0, 0.02))],
                   [0.006, 0.005, 0.0], sides=4, cap_start=False), THREAD)
    # hooked thecae along the lower (ventral) side, comb-like: each theca leaves the common
    # canal leaning distally, rises at right angles to the stipe, then its apertural part
    # curls back through ~200 degrees into a lobate hook (the "priodon" saw-tooth). Proximal
    # thecae are smaller and less hooked (YPM IP 236717 isolated 3D stipes).
    for k in range(THECAE):
        t = (k + 0.7) / (THECAE + 0.3)
        base, tan, down = axis(t)
        g = 0.55 + 0.55 * min(1.0, t * 1.8)
        hook = 0.55 + 0.45 * min(1.0, t * 2.0)
        h = 0.072 * g
        pts, rad = [], []
        n = 9
        for m in range(n):
            u = m / (n - 1)
            if u < 0.5:      # straight-ish shaft, leaning distally
                w = u / 0.5
                p = base + down * (0.008 + h * w) + tan * (0.012 * g * w)
            else:            # curl back over toward the proximal side
                w = (u - 0.5) / 0.5
                ang = math.pi * 1.15 * hook * w
                r = 0.024 * g
                c0 = base + down * (0.008 + h) + tan * (0.012 * g - r)
                p = c0 + tan * (r * math.cos(ang)) + down * (r * math.sin(ang))
            pts.append(p)
            rad.append((0.026 - 0.008 * u) * g)
        mb.add(nh.tube(pts, rad, sides=7, cap_start=False), fusellar)
        mb.add(nh.ellipsoid(tuple(pts[-1]), (0.015 * g,) * 3, 1), AMBER_DARK)
    obj = mb.to_object(NAME, roughness=0.35)
    corners = [Vector(c) for c in obj.bound_box]
    centre = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, views=((30, 25), (0, 85), (90, 5)))
