"""
Procedural Palaeoisopus problematicus (Early Devonian sea spider, Hunsrueck Slate, Germany)
for map colonies (Swim style).

A giant stem-group pycnogonid (Sabroux et al. 2024): body >= 12.5 cm, leg span up to about
40 cm. Cylindrical proboscis, box-shaped cephalon with robust chelifores, 11-segment palps
and 12-segment ovigers, three trunk segments, four abdominal segments and a sword-like
telson. Legs broad and flattened (leaf-shaped podomeres fringed with setae), leg 1 longest,
ending in hooked claws. Eyes disputed (probably blind): none modelled. Reddish-brown
(inferred). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/palaeoisopus_problematicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Palaeoisopus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_sil_eurypterid as eu  # noqa: E402

NAME = "Palaeoisopus"
SHELL = (0.52, 0.28, 0.18)
DARK = (0.30, 0.15, 0.09)
LEG = (0.62, 0.36, 0.22)
JOINT = (0.36, 0.19, 0.11)
PALE = (0.80, 0.62, 0.44)
SETAE = (0.74, 0.56, 0.40)
CLAW = (0.20, 0.10, 0.06)

# Sabroux et al. 2024 (Wikipedia figures; Junnn11 2020 dorsal reconstruction): cylindrical
# proboscis, box-shaped cephalon carrying leg 1, three trunk segments with long lateral
# processes for legs 2-4, four flexible abdominal segments and a long sword-like telson.
# Body (no proboscis) >= 12.5 cm against a 40 cm leg span: ~0.33 of the span here.
# Legs: 3 short coxae, then broad, flattened leaf-shaped podomeres (femur, two tibiae) with
# marginal setae, a short tarsus, a curved propodus and a hooked claw; leg 1 longest and
# widest, legs shorter backwards. Swimming pose: knees raised, tips down.
Y_PROB = (-0.46, -0.30)
Y_CEPH = (-0.30, -0.19)
LEG_Y = (-0.225, -0.135, -0.055, 0.025)
TRUNK_Y = [(-0.19, -0.095), (-0.095, -0.015), (-0.015, 0.06)]
LEGS = [  # (angle from +x toward -y, length, half-width, curl in degrees along the leg)
    (-50, 1.00, 0.054, -34),
    (-14, 0.80, 0.045, 14),
    (16, 0.74, 0.041, 18),
    (44, 0.68, 0.038, 20),
]
PODS = [("cx", 0.05, 0.40), ("cx", 0.05, 0.45), ("cx", 0.06, 0.50), ("f", 0.24, 1.0),
        ("t", 0.21, 0.95), ("t", 0.19, 0.85), ("ta", 0.06, 0.45), ("p", 0.11, 0.40), ("cl", 0.05, 0.22)]


def lens(mb, a, b, w, flat, color, sides=10, fringe=False):
    """One podomere: a flattened lens, widest mid-way, narrow at the joints."""
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, t) for t in (0.0, 0.2, 0.5, 0.8, 1.0)]
    rad = [w * k for k in (0.55, 0.88, 1.0, 0.88, 0.55)]
    mb.add(nh.tube(pts, rad, sides=sides, scale_xy=(1.0, flat)), color)
    if fringe:  # marginal setae: a thin flat rim round the paddle
        mb.add(nh.tube(pts[1:4], [w * 1.12, w * 1.32, w * 1.12], sides=sides, scale_xy=(1.0, 0.07)), SETAE)


def leg(mb, root, ang, length, w, curl, first):
    """Chain of podomeres from the tip of the lateral process."""
    p = Vector(root)
    total = sum(l for _, l, _ in PODS)
    s = 0.0
    for k, (kind, l, wk) in enumerate(PODS):
        s0 = s / total
        s += l
        s1 = s / total
        a = math.radians(ang + curl * ((s0 + s1) / 2) ** 1.5)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        d.x *= 1 if root[0] > 0 else -1
        # knee raised at the femur/tibia joint, tips down
        z_at = lambda t: 0.13 * math.sin(min(t / 0.45, 1.0) * math.pi / 2) - 0.21 * max(0.0, t - 0.45) ** 1.3
        q = p + d * (l * length / total * 1.0)
        q.z = root[2] + z_at(s1)
        width = w * wk
        if kind == "cl":
            hook = q + Vector((0, 0, -0.03))
            mb.add(nh.tube([p, q, hook], [width, width * 0.6, 0.0], sides=6), CLAW)
        else:
            flat = 0.62 if kind == "cx" else 0.30 if kind in ("f", "t") else 0.55
            col = SHELL if kind == "cx" else LEG
            lens(mb, p, q, width, flat, col, sides=10 if kind in ("f", "t") else 8,
                 fringe=kind in ("f", "t") and (not first or k >= 4))
            mb.add(nh.ellipsoid(q, (width * 0.55, width * 0.55, width * 0.55 * flat * 1.4), 1), JOINT)
        p = q


def build():
    mb = nh.MeshBuilder()
    # proboscis: a long, slightly barrel-shaped cylinder with a blunt, three-lipped tip
    mb.add(nh.tube([(0, Y_PROB[1], 0.0), (0, -0.36, -0.004), (0, -0.42, -0.008), (0, -0.455, -0.010), (0, -0.462, -0.010)],
                   [0.040, 0.044, 0.040, 0.030, 0.0], sides=12), PALE)
    # cephalon: box-like, rounded, a little wider than the trunk
    mb.add(nh.tube([(0, Y_CEPH[0], 0.0), (0, -0.28, 0.004), (0, -0.24, 0.006), (0, Y_CEPH[1], 0.004)],
                   [0.064, 0.080, 0.084, 0.066], sides=12, scale_xy=(1.0, 0.62)), SHELL)
    for y0, y1 in TRUNK_Y:
        ym = (y0 + y1) / 2
        mb.add(nh.tube([(0, y0, 0.0), (0, ym, 0.003), (0, y1, 0.0)], [0.052, 0.062, 0.050], sides=12,
                       scale_xy=(1.0, 0.62)), SHELL)
        mb.add(nh.ellipsoid((0, y1, 0.0), (0.048, 0.012, 0.030), 1), JOINT)
    # abdomen: four flexible segments tapering backwards, then the sword-like telson
    ys = [0.06, 0.10, 0.14, 0.175, 0.205]
    for k in range(4):
        r0, r1 = 0.040 - 0.005 * k, 0.035 - 0.005 * k
        mb.add(nh.tube([(0, ys[k], 0.004 * k), (0, ys[k + 1], 0.004 * (k + 1))], [r0, r1], sides=10,
                       scale_xy=(1.0, 0.75)), SHELL)
        mb.add(nh.ellipsoid((0, ys[k + 1], 0.004 * (k + 1)), (r1 * 0.9, 0.008, r1 * 0.65), 1), JOINT)
    mb.add(nh.tube([(0, 0.205, 0.016), (0, 0.25, 0.020), (0, 0.32, 0.018), (0, 0.39, 0.012), (0, 0.43, 0.008)],
                   [0.016, 0.018, 0.014, 0.007, 0.0], sides=8, scale_xy=(1.0, 0.45)), DARK)
    # lateral processes and legs
    for i, (ang, length, w, curl) in enumerate(LEGS):
        y = LEG_Y[i]
        for sx in (-1, 1):
            a = math.radians(ang * 0.5)
            d = Vector((sx * math.cos(a), math.sin(a), 0.0))
            base = Vector((sx * 0.045, y, 0.0))
            proc = base + d * (0.075 if i else 0.06)
            mb.add(nh.tube([base, base.lerp(proc, 0.5), proc], [0.034, 0.030, 0.028], sides=8,
                           scale_xy=(1.0, 0.8)), SHELL)
            leg(mb, proc, ang, length, w, curl, i == 0)
    # robust chelifores (pincers) above the proboscis base, slender palps and curled ovigers
    for sx in (-1, 1):
        b = Vector((sx * 0.028, -0.29, 0.022))
        m = b + Vector((sx * 0.025, -0.07, 0.020))
        c = m + Vector((sx * 0.010, -0.06, -0.006))
        mb.add(nh.tube([b, m, c], [0.014, 0.012, 0.010], sides=8), SHELL)
        for f in (0.0, 1.0):  # two fingers of the chela
            tip = c + Vector((sx * (0.012 - 0.020 * f), -0.040, -0.004 + 0.006 * f))
            mb.add(nh.tube([c, tip], [0.008, 0.0], sides=6), CLAW)
        # palp: 11 thin segments arching forward and out
        pp = [Vector((sx * 0.050, -0.27, 0.006))]
        for k in range(1, 7):
            t = k / 6
            pp.append(pp[0] + Vector((sx * 0.14 * t, -0.14 * math.sin(t * 1.4), 0.04 * math.sin(t * math.pi))))
        mb.add(nh.tube(pp, [0.008] * 6 + [0.0], sides=6), LEG)
        for q in pp[1:-1]:
            mb.add(nh.ellipsoid(q, (0.0085,) * 3, 1), JOINT)
        # oviger: curled under the cephalon
        ov = [Vector((sx * 0.045, -0.21, -0.025))]
        for k in range(1, 9):
            t = k / 8 * math.pi * 1.2
            ov.append(Vector((sx * (0.06 + 0.05 * math.sin(t)), -0.21 - 0.04 * math.sin(t * 0.8), -0.03 - 0.035 * (1 - math.cos(t)) * 0.5)))
        mb.add(nh.tube(ov, [0.007] * 8 + [0.0], sides=6), LEG)
    obj = mb.to_object(NAME, roughness=0.5)
    vs = obj.data.vertices
    xs, zs, ys = [v.co.x for v in vs], [v.co.z for v in vs], [v.co.y for v in vs]
    off = Vector((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -(min(zs) + max(zs)) / 2))
    for v in vs:
        v.co += off
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, **eu.VIEWS)
