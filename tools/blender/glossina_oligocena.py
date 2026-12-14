"""
Procedural Glossina oligocena (tsetse fly, late Eocene-early Oligocene, Florissant lake beds,
Colorado) for map swarms. A robust, housefly-like blood-sucking fly about 1.5 cm long: big
red-brown compound eyes, a long, stiff, piercing proboscis held straight forward, a grey-brown
striped thorax, a tan abdomen with dark bands, and long brownish wings folded flat over the
back one on top of the other like closed scissors, reaching well past the abdomen: clear,
faintly brown see-through membranes (nh_model.WING_ALPHA) with a tsetse's fine veins - the
costa round the front to the tip, long radial veins, and the medial vein's sharp forward bend
that gives the discal cell its butcher's-cleaver ("hatchet") shape, the mark of Glossina
(laid out with apis_mellifera.vein_parts); the halteres behind the wing bases.
Faces -Y, pivot at the body centre (Swarm).

Usage:
  blender --background --python tools/blender/glossina_oligocena.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/GlossinaOligocena.fbx
--flight: GlossinaOligocenaFlight.fbx, the same fly in flight: the wings spread out to the sides
along X, a little swept back (what the map's wing beat swings), legs hanging loosely, the body
tilted a little nose up.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import apis_mellifera as bee  # noqa: E402  (the shared few-celled wing veins)

DARK = (0.12, 0.10, 0.08)
THORAX = (0.42, 0.36, 0.28)
STRIPE = (0.20, 0.17, 0.13)
ABD = (0.62, 0.48, 0.30)
BAND = (0.22, 0.15, 0.09)
EYE = (0.28, 0.12, 0.07)        # dark red-brown, as in living Glossina
EYE_SHEEN = (0.52, 0.30, 0.20)
WING = (0.64, 0.60, 0.52)        # clear, faintly brown: see-through (nh_model.WING_ALPHA)
WING_ROOT = (0.50, 0.42, 0.30)
VEIN = (0.20, 0.15, 0.10)
VEIN_PALE = (0.34, 0.28, 0.21)

# Tsetse wing veins in (u, v): u root 0 .. tip 1, v 0 on the costal (outer, when folded) edge.
VEINS = [
    ([(0.0, 0.0), (0.45, 0.0), (0.93, 0.03)], 1.2),                               # costa
    ([(0.01, 0.05), (0.16, 0.05), (0.27, 0.0)], 0.6),                             # Sc
    ([(0.01, 0.08), (0.25, 0.09), (0.43, 0.0)], 0.9),                             # R1
    ([(0.10, 0.10), (0.42, 0.13), (0.68, 0.09), (0.88, 0.02)], 0.75),             # R2+3
    ([(0.10, 0.10), (0.42, 0.22), (0.74, 0.24), (0.96, 0.22)], 0.75),             # R4+5
    ([(0.02, 0.16), (0.28, 0.34), (0.52, 0.43), (0.57, 0.36), (0.61, 0.31),       # M, with the
      (0.78, 0.36), (0.96, 0.44)], 0.7),                                          #   hatchet bend
    ([(0.40, 0.205), (0.42, 0.385)], 0.5),                                        # r-m
    ([(0.02, 0.22), (0.28, 0.48), (0.55, 0.60), (0.78, 0.86)], 0.7),              # CuA1
    ([(0.61, 0.31), (0.585, 0.47), (0.60, 0.615)], 0.5),                          # dm-cu
    ([(0.02, 0.30), (0.17, 0.60), (0.30, 0.88)], 0.55),                           # CuA2 + A1
    ([(0.15, 0.50), (0.20, 0.64)], 0.4),                                          # closing the cup cell
]
LEG = (0.30, 0.24, 0.17)

HEAD = Vector((0.0, -0.335, 0.055))   # set close against the thorax, no neck gap
THX = Vector((0.0, -0.14, 0.06))
ABD0 = Vector((0.0, 0.05, 0.03))


def build(flight=False):
    mb = nh.MeshBuilder()
    # head with large compound eyes
    mb.add(nh.uv_ellipsoid(HEAD, (0.085, 0.06, 0.075), segments=12, rings=8), THORAX)
    for sx in (-1, 1):
        mb.add(nh.uv_ellipsoid(HEAD + Vector((sx * 0.055, -0.01, 0.01)), (0.045, 0.05, 0.068), segments=10, rings=8),
               lambda co, n: nh.lerp(EYE, EYE_SHEEN, max(0.0, n.z) * 0.6))
        # short antennae with feathery arista
        b = HEAD + Vector((sx * 0.018, -0.055, 0.035))
        mb.add(nh.tube([b, b + Vector((sx * 0.02, -0.04, -0.01))], [0.01, 0.006], sides=4), STRIPE)
    # long stiff proboscis pointing straight forward, palps alongside
    base = HEAD + Vector((0, -0.04, -0.05))
    mb.add(nh.tube([base, base + Vector((0, -0.13, 0.0)), base + Vector((0, -0.27, 0.01))], [0.012, 0.009, 0.0],
                   sides=5), DARK)
    for sx in (-1, 1):
        mb.add(nh.tube([base + Vector((sx * 0.016, 0, 0.005)), base + Vector((sx * 0.016, -0.24, 0.012))],
                       [0.009, 0.004], sides=4), STRIPE)
    # thorax: grey-brown with dark stripes
    def thx(co, n):
        c = nh.lerp(THORAX, DARK, max(0.0, -n.z) * 0.6)
        if n.z > 0.3 and (abs(abs(co.x) - 0.035) < 0.012 or abs(co.x) < 0.006):
            c = nh.lerp(c, STRIPE, 0.85)
        return c
    mb.add(nh.uv_ellipsoid(THX, (0.11, 0.16, 0.1), segments=20, rings=14), thx)
    # abdomen: broad, flattened, banded
    def abd(co, n):
        t = (co.y - ABD0.y) / 0.36
        c = ABD
        ph = (t * 5) % 1.0
        if n.z > -0.2 and ph < 0.45 and abs(co.x) > 0.02:
            c = nh.lerp(c, BAND, 0.85)
        return nh.lerp(c, DARK, max(0.0, -n.z) * 0.3)
    # broad-based against the thorax (flies have no wasp waist), widest at the second segment
    mb.add(nh.uv_ellipsoid(ABD0 + Vector((0, 0.13, 0)), (0.105, 0.22, 0.062), segments=20, rings=14,
                           deform=lambda d: 1.0 + 0.18 * max(0.0, -d.y)), abd)
    # six legs: standing, or in flight hanging loosely below the body, the hind pair trailing
    for sx in (-1, 1):
        for k, (dy, fy) in enumerate(((-0.2, -0.32), (-0.13, -0.08), (-0.06, 0.18))):
            hip = Vector((sx * 0.07, dy, 0.0))
            if flight:
                knee = Vector((sx * 0.12, dy + 0.03 * k, -0.07))
                foot = Vector((sx * 0.10, dy + 0.06 + 0.07 * k, -0.17))
            else:
                knee = Vector((sx * 0.2, (dy + fy) * 0.5, 0.04))
                foot = Vector((sx * 0.25, fy, -0.12))
            mb.add(nh.tube([hip, knee, foot], [0.018, 0.014, 0.007], sides=5), LEG)
    # wings: folded flat over the abdomen, one over the other, just parted (scissors); in flight
    # swung out from the shoulders to the sides, a little swept back
    wings = ((1, 0.12, 72), (-1, 0.12, 72)) if flight else ((1, 0.112, 1.5), (-1, 0.104, 1.5))
    for sx, z, ang in wings:
        pts = []
        n = 16
        L, W = 0.62, 0.20
        for i in range(n + 1):
            t = i / n
            pts.append((W * 0.25 * math.sin(math.pi * t) * -1 + 0.0, t * L, 0.0))
        for i in range(n, -1, -1):
            t = i / n
            pts.append((W * math.sin(math.pi * min(1.0, t * 1.02)) ** 0.7 * (0.5 + 0.5 * t), t * L, 0.0))
        clean = []
        for p in pts:
            if not clean or (Vector(p) - Vector(clean[-1])).length > 1e-5:
                clean.append(p)
        if (Vector(clean[0]) - Vector(clean[-1])).length < 1e-5:
            clean.pop()
        clean = [(x * sx, y, zz) for x, y, zz in clean]
        bm = nh.flat_panel(clean, thickness=0.005)
        shoulder = Vector((sx * 0.06, -0.17, z)) if flight else Vector((sx * 0.005, -0.1, z))
        place = Matrix.Translation(shoulder) @ Matrix.Rotation(math.radians(-ang * sx), 4, "Z")
        nh.transform(bm, place)
        root = place @ Vector((0, 0, 0))

        def wc(co, nrm, root=root):
            return nh.lerp(WING_ROOT, WING, nh.smoothstep(0.0, 0.16, (co - root).length))
        mb.add(bm, wc, smooth=False, alpha=nh.WING_ALPHA)

        def pos(u, v, sx=sx, place=place):
            t = u * 0.97
            outer = W * math.sin(math.pi * min(1.0, t * 1.02)) ** 0.7 * (0.5 + 0.5 * t)
            inner = -W * 0.25 * math.sin(math.pi * t)
            return place @ Vector((sx * (outer + (inner - outer) * v), t * L, 0.0))
        for vbm, col in bee.vein_parts(pos, VEINS, 41 + sx, 0.0021, VEIN, VEIN_PALE, thickness=0.007):
            mb.add(vbm, col, smooth=False)
    for sx in (-1, 1):  # halteres: the hindwings, small knobbed stalks behind the wing bases
        base = THX + Vector((sx * 0.08, 0.12, 0.01))
        tip = base + Vector((sx * 0.03, 0.03, -0.005))
        mb.add(nh.tube([base, tip], [0.006, 0.004], sides=4), WING_ROOT)
        mb.add(nh.uv_ellipsoid(tip, (0.011, 0.011, 0.010), segments=6, rings=4), WING_ROOT)
    if flight:
        nh.transform(mb.bm, Matrix.Rotation(math.radians(-8), 4, "X"))  # a little nose up
    obj = mb.to_object("GlossinaOligocenaFlight" if flight else "GlossinaOligocena", roughness=0.4)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) * 0.5
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(lambda: build(flight=True), "GlossinaOligocenaFlight", background=(0.30, 0.40, 0.30),
               views=((35, 25), (20, 70), (180, -35)))
    else:
        nh.run(build, "GlossinaOligocena", background=(0.30, 0.40, 0.30), views=((35, 30), (-90, 5), (0, 80)))
