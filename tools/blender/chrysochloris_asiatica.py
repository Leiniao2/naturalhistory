"""
Procedural Chrysochloris asiatica (Cape golden mole; living, south-western South
Africa) for map colonies.

A palm-sized (9-14 cm, 30-50 g) blind burrower: a smooth, cylindrical,
spindle-shaped body with no visible neck, tail, eyes or ears (the eyes are
covered by furred skin, the ear openings hidden in the fur), a flat, wedge-shaped
leathery nose shield for pushing soil, short powerful forelimbs tucked under the
chest with two huge pick-like claws (the third finger's is the largest) and two
small outer ones, and small hind feet. Dense, soft fur, dark olive-brown to
slate with a bronze iridescent sheen, paler and greyer below.

Lofted from measured cross-sections (nh_loft_ungulate.trunk) and fused; the
claws and the nose shield are crisp parts. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/chrysochloris_asiatica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ChrysochlorisAsiatica.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_loft_ungulate as lu  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

NAME = "ChrysochlorisAsiatica"
TOP = (0.20, 0.20, 0.21)       # dark slate-grey back (photos IMG_7117/7120)
SHEEN = (0.30, 0.30, 0.24)     # faint bronze-green iridescence on the flanks
BELLY = (0.34, 0.33, 0.32)     # a little paler below
CREAM = (0.86, 0.78, 0.58)     # cream patch on the sides of the snout
NOSE = (0.86, 0.64, 0.58)      # pink leathery nose shield
SKIN = (0.86, 0.64, 0.58)      # pink palms / soles
CLAW = (0.88, 0.80, 0.70)      # pale claws

# body, metres (length ~0.13): y, (centre z, half-width, top, bottom, top pinch, bottom pinch, squareness)
BODY = [   # photos IMG_7117/7120: a tall loaf, highest behind the middle, the blunt head held low
    (-0.066, (0.0120, 0.0050, 0.0035, 0.0035, 0.0, 0.0, 2.0)),
    (-0.062, (0.0125, 0.0090, 0.0062, 0.0058, 0.0, 0.0, 2.1)),   # behind the nose shield
    (-0.050, (0.0150, 0.0150, 0.0120, 0.0095, 0.0, 0.1, 2.2)),
    (-0.034, (0.0195, 0.0215, 0.0190, 0.0135, 0.0, 0.1, 2.2)),   # head, no neck
    (-0.014, (0.0240, 0.0270, 0.0260, 0.0180, 0.0, 0.1, 2.3)),
    (0.008, (0.0265, 0.0300, 0.0300, 0.0205, 0.0, 0.1, 2.3)),
    (0.030, (0.0270, 0.0305, 0.0305, 0.0210, 0.0, 0.1, 2.3)),    # highest and widest over the hips
    (0.048, (0.0255, 0.0265, 0.0255, 0.0195, 0.0, 0.1, 2.2)),
    (0.059, (0.0230, 0.0175, 0.0165, 0.0140, 0.0, 0.1, 2.1)),
    (0.064, (0.0215, 0.0060, 0.0055, 0.0050, 0.0, 0.0, 2.0)),    # blunt rump, no tail
]
CLAWS = []   # (base, direction, length, radius)


def forelimb(b, sx):
    """Short, powerful forearm tucked under the chest; the hand turned in, its two big claws
    pointing forward and down, the outer two small."""
    sh = Vector((sx * 0.016, -0.030, 0.016))
    wr = Vector((sx * 0.017, -0.040, 0.006))
    b.add(nh.tube([tuple(sh), tuple(sh.lerp(wr, 0.5) + Vector((sx * 0.002, 0, 0))), tuple(wr)],
                  [0.0070, 0.0060, 0.0048], sides=12), TOP)
    b.add(nh.ellipsoid(tuple(wr + Vector((0, -0.003, -0.001))), (0.0055, 0.0060, 0.0035), subdivisions=2), SKIN)
    base = wr + Vector((0, -0.005, 0.0))
    for k, (dx, L, r) in enumerate(((-0.0032, 0.0045, 0.0013), (-0.0011, 0.0085, 0.0026), (0.0013, 0.0110, 0.0031),
                                    (0.0034, 0.0040, 0.0012))):
        d = Vector((sx * dx * 8, -1.0, -0.8)).normalized()   # a stout pick, the claws held together
        CLAWS.append((base + Vector((sx * dx, 0, 0)), d, L, r))


def hindlimb(b, sx):
    hip = Vector((sx * 0.018, 0.038, 0.014))
    ft = Vector((sx * 0.022, 0.040, 0.003))   # small, tucked under the body
    b.add(nh.tube([tuple(hip), tuple(ft)], [0.0060, 0.0040], sides=10), TOP)
    b.add(nh.ellipsoid(tuple(ft + Vector((sx * 0.001, -0.002, 0))), (0.0040, 0.0065, 0.0022), subdivisions=2), SKIN)
    for k in range(4):
        a = (k - 1.5) * 0.35
        d = Vector((math.sin(a) + sx * 0.2, -math.cos(a), -0.15)).normalized()
        CLAWS.append((ft + Vector((sx * 0.001, -0.007, 0.0)) + Vector((math.sin(a) * 0.002, 0, 0)), d, 0.0035, 0.0007))


def paint(co, n, c):
    p = Vector(co)
    col = nh.lerp(BELLY, TOP, nh.smoothstep(-0.55, 0.35, n.z))
    # bronze sheen where the fur turns from the back to the flanks
    col = nh.lerp(col, SHEEN, 0.45 * max(0.0, 1.0 - abs(n.z - 0.1) * 2.2) * abs(n.x))
    col = nh.lerp(col, nh.lerp(col, (0.12, 0.10, 0.08), 0.5), 0.35 * max(0.0, noise.noise(p * 900.0)))
    # cream patch on the sides of the snout, up to where the hidden eyes are
    k = nh.smoothstep(-0.046, -0.056, p.y) * nh.smoothstep(0.2, 0.6, abs(n.x) + max(0.0, -n.y) * 0.5) * nh.smoothstep(0.85, 0.4, n.z)
    col = nh.lerp(col, CREAM, 0.9 * k)
    # naked tip of the snout behind the shield
    if p.y < -0.060:
        col = nh.lerp(col, NOSE, nh.smoothstep(-0.060, -0.066, p.y))
    if c[0] > 0.75 and c[2] > 0.5:   # palms / soles painted SKIN
        col = (c[0], c[1], c[2])
    return col


def crisp(mb, surf):
    # the leathery nose shield: a flat, wedge-shaped pad tilted up at the front
    rot = Matrix.Rotation(math.radians(-30), 3, "X")   # its flat face looks forward and up
    mb.add(nh.ellipsoid((0, -0.0650, 0.0130), (0.0078, 0.0022, 0.0056), subdivisions=3, rotation=rot), NOSE)
    for sx in (-1, 1):   # tiny nostril slits under the shield's front edge
        mb.add(nh.ellipsoid((sx * 0.0028, -0.0668, 0.0088), (0.0013, 0.0008, 0.0006), subdivisions=1), (0.20, 0.12, 0.10))
    for base, d, L, r in CLAWS:
        tip = base + d * L + Vector((0, 0, -L * 0.25))
        mid = base + d * L * 0.5 + Vector((0, 0, L * 0.05))
        mb.add(nh.tube([tuple(base - d * r), tuple(mid), tuple(tip)], [r, r * 0.75, 0.0], sides=8, scale_xy=(0.55, 1.0)),
               CLAW, alpha=nh.HORN_ALPHA)


def build():
    CLAWS.clear()
    b = nh.MeshBuilder()
    b.add(lu.trunk(BODY, steps=36, sides=28), TOP)
    for sx in (-1, 1):
        forelimb(b, sx)
        hindlimb(b, sx)
    fused = b.fuse(voxel=0.0012, smooth=6, smooth_factor=0.5, max_tris=6500)
    fused.normal_update()
    for v in fused.verts:   # soft, dense fur: a fine ripple, none on the palms
        if v.co.z > 0.004 and v.co.y > -0.058:
            v.co += v.normal * 0.0004 * noise.noise(v.co * 700.0)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            c = paint(l.vert.co, l.vert.normal, l[col])
            l[col] = (c[0], c[1], c[2], 1.0)
    surf = lu.Surface(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    crisp(mb, surf)
    obj = mb.to_object(NAME)
    nh.ground_to_zero(obj)
    print(NAME, "tris", sum(len(p.vertices) - 2 for p in obj.data.polygons))
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
