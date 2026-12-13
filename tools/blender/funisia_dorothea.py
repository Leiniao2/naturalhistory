"""
Procedural low-poly Funisia dorothea (Ediacaran tubular organism, Ediacara, South Australia).

A tight clump of slender, flexible, upright tubes of near-identical size, each
divided along its length into short serial units (bead-like rings) and rooted
on a small holdfast; tubes sway slightly apart towards their tips. Pale
olive-tan tubes with darker ring creases on sandy holdfasts.
Pivot on the seabed (Fixed).

Output: Assets/Resources/Models/Species/Funisia.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

TUBE = (0.74, 0.70, 0.50)
RING = (0.48, 0.44, 0.30)
TIP = (0.86, 0.82, 0.64)
HOLD = (0.62, 0.54, 0.40)


def build():
    """A dense, even-aged patch of near-upright tubes: each up to 30 cm tall and ~1 cm wide
    (Droser & Gehling 2008), built of short serial units about as long as wide (beaded),
    sub-parallel with a gentle sway; same size within the cluster."""
    rnd = random.Random(7)
    mb = nh.MeshBuilder()
    n_tubes = 13
    for i in range(n_tubes):
        a = i * 2.39996
        rr = 0.016 * math.sqrt(i + 0.3)
        base = Vector((rr * math.cos(a), rr * math.sin(a), 0.0))
        h = 0.30 * (1.0 + rnd.uniform(-0.08, 0.04))
        out = Vector((math.cos(a), math.sin(a), 0)) * (0.010 + 0.25 * rr)
        sway = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * 0.012
        ph = rnd.uniform(0, math.tau)
        units = 36
        r0 = 0.0052
        pts, radii = [], []
        for k in range(units * 2 + 1):
            t = k / (units * 2)
            wav = math.sin(t * math.pi * 1.5 + ph)
            p = base + out * (t * t) + sway * wav * t + Vector((0, 0, h * t))
            pts.append(p)
            radii.append(r0 * (0.78 if k % 2 == 0 else 1.0) * (1 - 0.12 * t))
        radii[0] = r0 * 1.15
        radii[-1] = r0 * 0.55

        def col(co, n, h=h):
            t = co.z / h
            c = nh.lerp(RING, TUBE, 0.55 + 0.45 * t)
            return nh.lerp(c, TIP, nh.smoothstep(0.85, 1.0, t))

        mb.add(nh.tube(pts, radii, sides=6), col)
        mb.add(nh.ellipsoid(base, (0.009, 0.009, 0.003), subdivisions=1), HOLD)
    return ec.ground(mb.to_object("Funisia", roughness=0.6))


if __name__ == "__main__":
    ec.export(build, "Funisia", fixed=True)
