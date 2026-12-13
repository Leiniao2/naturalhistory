"""
Procedural Corumbella werneri (latest Ediacaran, Brazil / Paraguay / USA): a slender, upright,
four-sided tube built of a stack of overlapping rings of small hardened plates, narrowing to
a small attachment at the base; four darker grooves run down the corners (its four-fold
symmetry). At the open top the soft polyp shows a small ring of pale tentacles.
Grey-brown armour with paler ring edges. Fixed style: pivot on the seabed (z = 0).

Usage:
  blender --background --python tools/blender/corumbella_werneri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Corumbella.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

PLATE = (0.52, 0.48, 0.42)
EDGE = (0.80, 0.76, 0.66)
GROOVE = (0.24, 0.20, 0.17)
TENT = (0.92, 0.80, 0.70)
N = 64          # rings (fossils show many narrow, closely spaced rings)
H = 1.2
R_TOP = 0.040   # half-width of a face at the aperture: length / width ~15 (Pacheco et al. 2015)
R_BASE = 0.010  # narrow conical aboral end
SIDES = 20


def axis(t):
    """A gently sinuous, slightly leaning tube (cf. the Hahn / Pacheco reconstructions)."""
    return Vector((0.085 * math.sin(t * 4.2 - 0.5) * t ** 0.8, 0.04 * math.sin(t * 2.0 + 0.6) * t, t * H))


def radius(t):
    return R_BASE + (R_TOP - R_BASE) * min(1.0, t / 0.55) ** 0.7 * (1.0 + 0.06 * max(0.0, t - 0.55))


def square(a):
    """Four-sided section: a rounded square (superellipse) with a shallow groove down the middle
    of each face, where the rings of the two halves meet; corners are low ridges."""
    c, s = abs(math.cos(a)), abs(math.sin(a))
    k = (c ** 4.0 + s ** 4.0) ** -0.25
    af = ((a + math.pi / 4) % (math.pi / 2)) - math.pi / 4      # angle from the face centre
    return k * (1.0 - 0.07 * math.exp(-(af / 0.10) ** 2))


def build():
    mb = nh.MeshBuilder()
    for i in range(N):
        t0, t1 = i / N, min(1.0, (i + 1.12) / N)
        tm = (t0 + t1) / 2
        p0, p1 = axis(t0), axis(t1)
        r0, r1 = radius(t0), radius(t1)
        # each ring swells a little at its upper rim, overlapping the next one
        ring = nh.tube([p0, p0.lerp(p1, 0.55), p1], [r0 * 0.97, r1 * 1.0, r1 * 1.05], sides=SIDES)
        c = axis(tm)
        for v in ring.verts:
            d = Vector((v.co.x - c.x, v.co.y - c.y, 0.0))
            a = math.atan2(d.y, d.x)
            f = square(a)
            v.co.x = c.x + d.x * f
            v.co.y = c.y + d.y * f

        def col(co, n, z0=p0.z, z1=p1.z, c=c, i=i):
            u = (co.z - z0) / max(z1 - z0, 1e-4)
            a = math.atan2(co.y - c.y, co.x - c.x)
            af = ((a + math.pi / 4) % (math.pi / 2)) - math.pi / 4
            corner = nh.smoothstep(0.62, 0.78, abs(af))            # near a corner ridge
            mid = math.exp(-(af / 0.08) ** 2)                      # face-midline groove
            base = nh.lerp(PLATE, EDGE, nh.smoothstep(0.55, 1.0, u))
            base = tuple(x * (0.94 + 0.06 * ((i * 7) % 3)) for x in base)
            base = nh.lerp(base, EDGE, corner * 0.25)
            return nh.lerp(base, GROOVE, mid * 0.75)
        mb.add(ring, col)
    mb.add(ec.frond_disc(0.03, 0.012), GROOVE)
    # the soft polyp just showing at the open aperture: a low dome and a ring of short tentacles
    top = axis(1.0) + Vector((0, 0, 0.004))
    mb.add(nh.ellipsoid(top, (0.036, 0.036, 0.014), subdivisions=2), TENT)
    kit.crown(mb, top, 0.032, 16, 0.07, 0.0045, TENT, spread=35, droop=-0.3, seed=2)
    return ec.ground(mb.to_object("Corumbella", roughness=0.55))


if __name__ == "__main__":
    ec.export(build, "Corumbella", fixed=True)
