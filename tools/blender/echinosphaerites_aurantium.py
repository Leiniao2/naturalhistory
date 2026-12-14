"""
Procedural Echinosphaerites aurantium (Middle Ordovician rhombiferan cystoid of the Baltic
region, a ball 2-4 cm across, so common it forms 'Echinosphaerites limestone') for the map.
A near-spherical theca of many thin polygonal plates crossed by pore rhombs (respiratory
pore slits across the sutures), a small mouth on top with a few short brachioles, the
anal pyramid on one side and a short stem stub; adults lay loose on the sea floor.
Orange-tan (colour conjectural). Built with nh_ord_echino.py.

Usage:
  blender --background --python tools/blender/echinosphaerites_aurantium.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EchinosphaeritesAurantium.fbx (Fixed style: pivot on the sea floor, z = 0)
"""

import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector, kdtree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402

NAME = "EchinosphaeritesAurantium"
PLATE, PLATE_DARK = (0.80, 0.58, 0.34), (0.60, 0.40, 0.21)
SUTURE, RHOMB = (0.38, 0.24, 0.13), (0.26, 0.15, 0.08)


def build(radius=0.5):
    """Species copy of ec.cystoid: ~160 plates (real theca has several hundred)
    as shallow geometric grooves, slightly tapered base, short brachioles."""
    mb = nh.MeshBuilder()
    rnd = random.Random(7)
    sb = bmesh.new()
    bmesh.ops.create_icosphere(sb, subdivisions=3, radius=1.0)
    seeds = []
    for v in sb.verts:
        p = v.co.normalized() + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.05
        seeds.append((p.normalized(), rnd.random()))
    sb.free()
    kd = kdtree.KDTree(len(seeds))
    for i, (p, _k) in enumerate(seeds):
        kd.insert(p, i)
    kd.balance()

    def plates(u):
        (p0, i0, d0), (p1, i1, d1) = kd.find_n(u, 2)
        return i0, d1 - d0

    def deform(u):
        _i, g = plates(u)
        k = 1.0 - 0.06 * max(0.0, -u.z) ** 2          # base tapers a little (pear-ish)
        return k * (1.0 - 0.010 * (1.0 - nh.smoothstep(0.004, 0.03, g)))

    c0 = Vector((0, 0, radius * 0.97))

    def col(co, n):
        u = (co - c0).normalized()
        i, g = plates(u)
        k0 = seeds[i][1]
        c = nh.lerp(PLATE, PLATE_DARK, 0.22 * k0)
        if k0 > 0.8 and g < 0.02:          # pore rhombs: dark slits across some sutures
            c = RHOMB
        return nh.lerp(c, SUTURE, 1.0 - nh.smoothstep(0.004, 0.026, g))

    mb.add(nh.ellipsoid(tuple(c0), (radius, radius, radius * 0.96), subdivisions=6, deform=deform), col)
    top = c0 + Vector((0, 0, radius * 0.95))
    mb.add(nh.ellipsoid(tuple(top), (0.035, 0.035, 0.015), subdivisions=2), SUTURE)
    for k in range(4):  # short brachioles round the mouth, bending outward
        a = k / 4 * math.tau + 0.4
        o = Vector((math.cos(a), math.sin(a), 0))
        b = top + o * 0.025
        mb.add(nh.tube([b, b + o * 0.03 + Vector((0, 0, 0.03)), b + o * 0.07 + Vector((0, 0, 0.035))],
                       [0.011, 0.009, 0.0], sides=6), PLATE_DARK)
    side = c0 + Vector((0.0, -1.0, 0.45)).normalized() * radius   # low anal pyramid
    nd = (side - c0).normalized()
    mb.add(nh.tube([side - nd * 0.01, side + nd * 0.03], [0.055, 0.0], sides=5), PLATE_DARK, smooth=False)
    mb.add(nh.tube([c0 - Vector((0, 0, radius * 0.88)), c0 + Vector((0.18, 0.08, -radius * 0.98))],
                   [0.04, 0.03], sides=6), PLATE_DARK)     # stem stub (lost in big adults)
    obj = ec._finish(mb, NAME)
    m = obj.modifiers.new("dec", "DECIMATE")
    m.ratio = 0.5
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=m.name)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, **ec.VIEWS)
