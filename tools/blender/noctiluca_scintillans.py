"""
Procedural low-poly Noctiluca scintillans, "sea sparkle": a large, nearly spherical predatory
dinoflagellate whose mechanically-triggered blue-green flashes light up breaking waves and boat
wakes, and whose blooms turn the sea pink-red by day.

A big, pale, balloon-like spherical cell (mostly a huge vacuole), with the small, dense mass of
cytoplasm, nucleus and food vacuoles pushed off to one side near a shallow ventral groove. From the
groove a single stout, muscular feeding tentacle reaches out to snare prey (diatoms, fish eggs,
other dinoflagellates) and sweep it to the cytostome, and a short, slender flagellum beats within
the groove. Scattered over the whole surface, tiny bright scintillon granules catch the light --
the organelles that flash blue-green when the cell is jolted. Colour is in vertex colours (see
nh_model).

Usage:
  blender --background --python tools/blender/noctiluca_scintillans.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Noctiluca.fbx
Body ~1.0 across, tentacle reaching ~0.7 further. Faces -Y (tentacle side). Pivot at the centre of
the bounds (Drift).
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 33
BODY_R = 0.52
TENTACLE_LEN = 0.62
SCINTILLON_COUNT = 70

BODY = (0.74, 0.86, 0.82)
BODY_DIM = (0.60, 0.74, 0.72)
GROOVE = (0.52, 0.62, 0.56)
MASS = (0.62, 0.52, 0.34)
MASS_DEEP = (0.46, 0.38, 0.24)
TENTACLE = (0.68, 0.78, 0.72)
FLAGELLUM = (0.86, 0.92, 0.86)
SCINTILLON = (0.55, 0.95, 0.85)

GROOVE_DIR = Vector((0, -1, -0.15)).normalized()  # ventral groove points this way from centre


def make_body(rng):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=BODY_R)
    for v in bm.verts:
        n = v.co.normalized()
        wobble = 1.0 + noise.noise(n * 1.3) * 0.04
        v.co = n * BODY_R * wobble
    bm.normal_update()
    for f in bm.faces:
        f.smooth = True

    def color(co, n):
        groove = max(0.0, n.dot(GROOVE_DIR))
        c = nh.lerp(BODY, GROOVE, groove ** 3 * 0.6)
        mass_dir = (GROOVE_DIR + Vector((0.3, 0.1, 0.5))).normalized()
        md = max(0.0, n.dot(mass_dir))
        c = nh.lerp(c, BODY_DIM, 0.12 * (1 - md))
        return tuple(k * (1.0 + 0.02 * noise.noise(co * 6.0)) for k in c)

    return bm, color


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    mb.add(*make_body(rng))

    # the dense cytoplasmic mass, pushed to one side near the groove
    mass_dir = (GROOVE_DIR + Vector((0.35, 0.05, 0.55))).normalized()
    mass_c = mass_dir * BODY_R * 0.55
    mb.add(nh.ellipsoid(tuple(mass_c), (0.22, 0.20, 0.24), subdivisions=2,
                        deform=lambda n: 1.0 + 0.06 * noise.noise(n * 3.0)), MASS)
    mb.add(nh.ellipsoid(tuple(mass_c + Vector((0.03, -0.02, 0.04))), (0.09, 0.09, 0.09), subdivisions=1), MASS_DEEP)

    # ventral groove: a shallow furrow dimpled into the surface
    groove_c = GROOVE_DIR * BODY_R
    mb.add(nh.ellipsoid(tuple(groove_c * 0.9), (0.16, 0.10, 0.16), subdivisions=2), GROOVE)

    # the stout feeding tentacle, reaching out from the groove
    base = groove_c * 0.96
    out = GROOVE_DIR
    p1 = base + out * TENTACLE_LEN * 0.35 + Vector((0.05, 0, -0.03))
    p2 = base + out * TENTACLE_LEN * 0.75 + Vector((0.02, 0.03, -0.05))
    tip = base + out * TENTACLE_LEN
    mb.add(nh.tube([base, p1, p2, tip], [0.11, 0.09, 0.06, 0.025], sides=12), TENTACLE)

    # the short flagellum, beating within the groove
    fb = groove_c * 0.85 + Vector((-0.12, 0.02, 0.05))
    ft = fb + Vector((-0.18, -0.10, 0.22))
    fm = fb + Vector((-0.10, -0.06, 0.12))
    mb.add(nh.tube([fb, fm, ft], [0.018, 0.012, 0.0], sides=5), FLAGELLUM)

    # scattered bright scintillon granules over the surface
    for d in _fibonacci_sphere(SCINTILLON_COUNT, rng):
        p = d * BODY_R * 1.002
        r = rng.uniform(0.012, 0.02)
        mb.add(nh.ellipsoid(tuple(p), (r, r, r), subdivisions=1), SCINTILLON)

    obj = mb.to_object("Noctiluca", roughness=0.3)
    vs = obj.data.vertices
    mid = Vector([(max(v.co[i] for v in vs) + min(v.co[i] for v in vs)) / 2 for i in range(3)])
    for v in vs:
        v.co -= mid
    return obj


def _fibonacci_sphere(n, rng):
    pts = []
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for i in range(n):
        y = 1.0 - (i + 0.5) / n * 2.0
        r = math.sqrt(max(0.0, 1.0 - y * y))
        theta = golden * i
        v = Vector((math.cos(theta) * r, y, math.sin(theta) * r))
        pts.append(v.normalized())
    return pts


if __name__ == "__main__":
    nh.run(build, "Noctiluca", views=((35, 25), (-150, 15), (-90, 10)))
