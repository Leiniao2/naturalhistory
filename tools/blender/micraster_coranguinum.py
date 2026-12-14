"""
Procedural Micraster coranguinum (Late Cretaceous heart urchin, the European Chalk) for map
colonies (Fixed style).

An irregular, burrowing sea urchin about 6 cm long: a heart-shaped test, broadest in front
of the middle and narrowing to a blunt, truncated rear (the periproct high on the rear face),
notched at the front where the frontal groove runs from the apex down to the mouth; a dome
highest behind the apex, which sits a little forward; four short, sunken, paired petals (two
rows of pore pairs each) in an X, the fifth (front) ambulacrum lying in the groove; a flat
underside and a dense coat of short, fine spines lying back. Pale buff test, brownish spines,
darker petals (colours conjectural).
Pivot on the sea floor (z = 0), faces -Y.

Usage:
  blender --background --python tools/blender/micraster_coranguinum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Micraster.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, Matrix  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b2_cretaceous_inverts as iv  # noqa: E402

TEST = (0.86, 0.78, 0.60)
PETAL = (0.76, 0.66, 0.48)
PORE = (0.50, 0.38, 0.24)
SPINE = (0.62, 0.46, 0.30)

APEX = Vector((0.0, -0.06))       # apical disc, a little forward of the middle (top view)
# the four paired petals (directions from the apex, -Y = front) and their lengths
PETALS = [(math.radians(a), L) for a, L in ((-132, 0.30), (132, 0.30), (-40, 0.35), (40, 0.35))]


def petal_at(x, y):
    """(index, across) if (x, y) lies in a petal, across = -1..1 over its width; else None."""
    d = Vector((x, y)) - APEX
    rho = d.length
    if rho < 0.035:
        return None
    th = math.atan2(d.x, -d.y)                      # 0 = front, + = to the right
    for k, (a, L) in enumerate(PETALS):
        if rho > L:
            continue
        f = (rho - 0.035) / (L - 0.035)
        w = 0.03 * math.sin(math.pi * min(1.0, 0.15 + 0.85 * f)) + 0.008   # lanceolate, closed at the tip
        across = math.sin(math.atan2(math.sin(th - a), math.cos(th - a))) * rho / w
        if abs(across) < 1.0:
            return k, across
    return None


def deform(v):
    x, y, z = v.co
    # truncated rear: the back is pushed in to a blunt vertical face
    if y > 0.36:
        y = 0.36 + (y - 0.36) * 0.45
    u = y / 0.56
    if z > 0.02:
        z = 0.02 + (z - 0.02) * (1.0 + 0.16 * u)    # highest behind the apex
        # frontal groove: from the apex down the front to the notch
        if y < APEX.y:
            g = math.exp(-(x / 0.075) ** 2) * nh.smoothstep(APEX.y, APEX.y - 0.12, y)
            z -= 0.05 * g * nh.smoothstep(0.02, 0.12, z)
        if petal_at(x, y):
            _k, a = petal_at(x, y)
            z -= 0.010 * (1.0 - a * a)                 # sunken petals
    v.co = Vector((x, y, z))


def paint(co, n):
    if n.z < -0.5:
        return nh.lerp(TEST, (0.95, 0.9, 0.8), 0.3)
    p = petal_at(co.x, co.y)
    if p:
        _k, a = p
        c = PETAL
        if abs(abs(a) - 0.55) < 0.22:                # two rows of pore pairs
            c = PORE
        return c
    if co.y < APEX.y and abs(co.x) < 0.05 and co.z > 0.05:
        return nh.lerp(TEST, PETAL, 0.4)            # the frontal ambulacrum in its groove
    return TEST


def radial(th, t):
    front = -math.pi / 2
    dd = abs(math.atan2(math.sin(th - front), math.cos(th - front)))
    m = 1.0 - 0.14 * math.exp(-(dd / 0.22) ** 2)      # the frontal notch
    m *= 1.0 + 0.06 * math.cos(th - front)            # broadest in front of the middle
    return m


def build():
    mb = nh.MeshBuilder()
    R = 0.5
    prof = [(0.0, 0.0), (0.85 * R, 0.0)]
    for k in range(25):
        a = k / 24 * math.pi / 2
        prof.append((R * math.cos(a), 0.04 + 0.42 * math.sin(a) ** 0.9))
    prof[-1] = (0.0, 0.46)
    test = iv.revolve(prof, segments=96, radial=radial)
    nh.transform(test, Matrix.Diagonal((1.0, 1.12, 1.0, 1.0)))
    for v in test.verts:
        deform(v)
    test.normal_update()
    col = test.loops.layers.color["Col"]
    for f in test.faces:
        for lp in f.loops:
            c = paint(lp.vert.co, lp.vert.normal)
            lp[col] = (c[0], c[1], c[2], 1.0)
    # spines: a dense, even fuzz scattered over the upper test (not in rings)
    rnd = random.Random(5)
    faces = [f for f in test.faces if f.calc_center_median().z > 0.05]
    areas = [f.calc_area() for f in faces]
    tot = sum(areas)
    pts = []
    for f, a in zip(faces, areas):
        for _ in range(int(a / tot * 1100 + rnd.random())):
            vs = [v.co for v in f.verts]
            w = [rnd.random() for _ in vs]
            s = sum(w)
            p = sum((c * (wi / s) for c, wi in zip(vs, w)), Vector())
            pts.append((p, f.normal.copy()))
    mb.add(test, None)
    iv.spine_fuzz(mb, pts, 0.022, 0.005, SPINE, tilt=(0, 0.7, -0.2))
    obj = mb.to_object("Micraster", roughness=0.7)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Micraster", background=(0.05, 0.15, 0.18), ground=(0.30, 0.29, 0.26),
           views=((30, 30), (0, 80), (-90, 8)))
