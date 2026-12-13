"""
Procedural Gogia spiralis (middle Cambrian eocrinoid echinoderm, a few cm).

A bowling-pin / vase-shaped body: a slim ringed holdfast stem swelling smoothly into an
elongate cup (theca) of irregular polygonal plates with sutural pores (epispires); from
the summit five ambulacra split into pairs, giving ten long, slender, biserial brachioles
that fan up and out, each loosely coiled ("spiralis"). Cream and rust-coloured plates
(colour inferred). Fixed: pivot on the seabed.

Output: Assets/Resources/Models/Species/Gogia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

PLATE = (0.90, 0.78, 0.60)
SEAM = (0.62, 0.34, 0.20)
ARM = (0.80, 0.50, 0.32)
STALK = (0.66, 0.46, 0.30)


EPISPIRE = (0.42, 0.22, 0.12)


def plates(co, n):
    """Irregular polygonal thecal plates (Voronoi cells) with dark sutures and a ring of
    sutural pores (epispires) round each plate."""
    d, _ = noise.voronoi(Vector((co.x, co.y, co.z * 0.8)) * 13.0, distance_metric='DISTANCE', exponent=2.5)
    edge = d[1] - d[0]
    c = nh.lerp(SEAM, PLATE, nh.smoothstep(0.03, 0.1, edge))
    ring = abs(d[0] - 0.42)
    return nh.lerp(c, EPISPIRE, 0.6 * nh.smoothstep(0.09, 0.02, ring) * nh.smoothstep(0.12, 0.2, edge))


THECA_H = 0.62


def theca_r(t):
    """Bowling-pin / club profile (pin end in the mud): slim ringed holdfast at the base,
    widening steadily upward into the elongate cup, widest ~82% up, broad rounded summit
    (t = 0 ground .. 1 summit)."""
    R = 0.115
    if t < 0.82:
        return 0.026 + (R - 0.026) * nh.smoothstep(0.08, 0.82, t) ** 1.15
    return R * math.sqrt(max(0.0, 1 - ((t - 0.82) / 0.18) ** 2)) ** 0.8 + 0.004


def build():
    mb = nh.MeshBuilder()
    n = 64
    pts = [(0.012 * math.sin(i / n * 2.0), 0.0, THECA_H * i / n) for i in range(n + 1)]
    rad = [theca_r(i / n) for i in range(n + 1)]
    rad[-1] = 0.0
    def col(co, nrm):
        if co.z < 0.26 * THECA_H:
            return nh.lerp(STALK, SEAM, 0.6 * nh.smoothstep(0.6, 1.0, abs(math.sin(co.z * 105))))
        return plates(co, nrm)
    mb.add(nh.tube(pts, rad, sides=44), col)
    mb.add(ec.frond_disc(0.05, 0.015, rings=2), STALK)
    # five ambulacra, each split into a pair of long, loosely coiled, biserial brachioles,
    # fanning up and out from the summit
    top = Vector((pts[-1][0], 0.0, THECA_H - 0.02))
    for k in range(10):
        amb = k // 2
        a0 = amb / 5 * math.tau + (0.22 if k % 2 else -0.22)
        tilt = math.radians(14 + 16 * ((k * 7) % 5) / 4)
        d = Vector((math.cos(a0) * math.sin(tilt), math.sin(a0) * math.sin(tilt), math.cos(tilt)))
        side = Vector((-math.sin(a0), math.cos(a0), 0.0))
        up = d.cross(side).normalized()
        L = 0.62 + 0.08 * ((k * 3) % 4) / 3
        bp, br = [], []
        m = 22
        for i in range(m + 1):
            t = i / m
            ph = t * math.tau * 2.2 + k
            coil = 0.022 * t ** 0.7
            p = top + d * (0.03 + L * t) + side * (coil * math.cos(ph)) + up * (coil * math.sin(ph))
            p += Vector((math.cos(a0), math.sin(a0), 0)) * (0.06 * t * t)      # droop outward
            bp.append(p)
            br.append(0.013 * (1 - 0.6 * t))
        br[-1] = 0.0
        mb.add(nh.tube(bp, br, sides=5), kit.ringed(ARM, SEAM, period=0.022, sharp=0.25, axis=2))
    return ec.ground(mb.to_object("Gogia", roughness=0.55))


if __name__ == "__main__":
    ec.export(build, "Gogia", fixed=True)
