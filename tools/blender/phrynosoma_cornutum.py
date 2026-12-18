"""
Procedural Texas horned lizard (Phrynosoma cornutum, today; arid grassland and
desert scrub of the southern Great Plains and northern Mexico) for map colonies.

A small "horny toad", 7-10 cm snout to vent: a very flat, wide, almost round
body on short sprawling legs, a short broad head with a crown of big horns at
the back of the skull (the two central occipital horns the longest, three
temporal horns on each side, a small horn over each eye), two rows of pointed
fringe scales along each flank, scattered spiny scales on the back and a short,
flat tail. It eats mainly harvester ants and squirts blood from its eyes to put
off predators.
One seamless fused body (pancake torso, short wide head, stubby legs, short tail)
with a fine bumpy scale texture, repainted procedurally: sandy tan with paired dark
brown blotches edged in pale cream, a pale stripe down the middle of the back,
dark bars radiating from the eyes, dark bands on the tail and a cream belly.
Crisp details on top: horns, flank fringe, dorsal spines, eyes, nostrils and
clawed toes. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/phrynosoma_cornutum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PhrynosomaCornutum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

# linear values: the old sand (0.70) rendered pinkish-tan; photos show grey-brown
SAND = (0.36, 0.29, 0.21)
SAND_LIGHT = (0.48, 0.40, 0.30)
BLOTCH = (0.11, 0.075, 0.05)
RIM = (0.66, 0.60, 0.48)
STRIPE = (0.64, 0.58, 0.44)
BELLY = (0.90, 0.85, 0.72)
HORN = (0.60, 0.52, 0.40)
HORN_TIP = (0.40, 0.30, 0.20)
FRINGE = (0.62, 0.56, 0.44)
SPINE = (0.42, 0.34, 0.25)
IRIS = (0.62, 0.48, 0.22)
PUPIL = (0.02, 0.02, 0.02)
NOSTRIL = (0.20, 0.14, 0.10)
CLAW = (0.25, 0.20, 0.15)
TOE = (0.66, 0.52, 0.36)

HEAD_Y = -0.175
BODY_Z = 0.042
BODY_RX, BODY_RY, BODY_RZ = 0.112, 0.135, 0.034
TAIL_PTS = [Vector(p) for p in ((0.0, 0.10, 0.032), (0.0, 0.17, 0.022), (0.006, 0.24, 0.014),
                                (0.014, 0.30, 0.009), (0.02, 0.34, 0.006))]
TAIL_R = [0.040, 0.026, 0.016, 0.009, 0.0]

# paired dark blotches on the back: (y, x offset, radius)
BLOTCHES = [(-0.135, 0.038, 0.024), (-0.07, 0.05, 0.026), (-0.005, 0.054, 0.026),
            (0.06, 0.05, 0.024), (0.115, 0.034, 0.018)]


# ---------------------------------------------------------------- paint

def blotch(co):
    """0..1 dark blotch, 0..1 pale rim around it."""
    dark, rim = 0.0, 0.0
    for by, bx, br in BLOTCHES:
        dx = abs(co.x) - bx
        dy = (co.y - by) * 1.25
        d = math.sqrt(dx * dx + dy * dy) + 0.006 * noise.noise(co * 45.0) + 0.003 * noise.noise(co * 110.0)
        dark = max(dark, 1.0 - nh.smoothstep(br - 0.004, br + 0.002, d))
        behind = nh.smoothstep(-0.2, 0.6, dy / max(d, 1e-6))      # pale edge on the rear rim only
        rim = max(rim, behind * nh.smoothstep(br - 0.002, br + 0.002, d)
                  * (1.0 - nh.smoothstep(br + 0.004, br + 0.009, d)))
    return dark, rim


def paint(co, n):
    c = nh.lerp(SAND, SAND_LIGHT, 0.3 + 0.3 * noise.noise(co * 18.0))
    top = nh.smoothstep(0.1, 0.5, n.z)
    if co.y > 0.13:                                         # tail: dark bands
        ph = ((co.y - 0.13) / 0.045) % 1.0
        if ph < 0.35:
            c = nh.lerp(c, BLOTCH, 0.75 * top)
    elif co.y > HEAD_Y + 0.035:                             # back
        dark, rim = blotch(co)
        c = nh.lerp(c, RIM, 0.8 * rim * top)
        c = nh.lerp(c, BLOTCH, dark * top)
        c = nh.lerp(c, STRIPE, top * (1.0 - nh.smoothstep(0.004, 0.009, abs(co.x))))
        # dark freckles over the flanks
        if noise.noise(co * 90.0) > 0.45:
            c = nh.lerp(c, BLOTCH, 0.4)
    else:                                                   # head: dark bars radiating from the eyes
        for sx in (-1, 1):
            e = Vector((sx * 0.036, HEAD_Y - 0.006, 0.07))
            d = co - e
            if d.length < 0.04:
                a = math.atan2(d.z, d.y * sx)
                bar = abs(math.sin(a * 2.0 + 0.6))
                if bar < 0.35 and d.length > 0.008:
                    c = nh.lerp(c, BLOTCH, 0.85 * (1.0 - nh.smoothstep(0.028, 0.04, d.length)))
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.25, -0.6, n.z))
    fine = noise.noise(co * 140.0)
    if fine > 0.45:
        c = nh.lerp(c, BLOTCH, 0.2)
    elif fine < -0.45:
        c = nh.lerp(c, SAND_LIGHT, 0.35)
    return c


def displace(co, n):
    """Fine granular scales, a little coarser on the back."""
    amp = 0.0006 + 0.0006 * max(0.0, n.z)
    return amp * noise.noise(co * 160.0) + 0.0004 * noise.noise(co * 320.0)


# ---------------------------------------------------------------- fused body parts

def body_parts():
    parts = []
    # very flat, wide, round body; flatter and broader in the middle
    parts.append(nh.uv_ellipsoid((0, 0.0, BODY_Z), (BODY_RX, BODY_RY, BODY_RZ), 32, 18,
                                 deform=lambda v: 1.0 + 0.06 * (1.0 - abs(v.z)) * (1.0 - abs(v.y))))
    parts.append(nh.uv_ellipsoid((0, -0.115, BODY_Z + 0.002), (0.075, 0.05, 0.03), 20, 12))   # shoulders / neck
    parts.append(nh.uv_ellipsoid((0, 0.10, BODY_Z - 0.004), (0.07, 0.05, 0.028), 20, 12))     # hips
    # short, wide head with a flat crown and a blunt rounded snout
    parts.append(nh.uv_ellipsoid((0, HEAD_Y + 0.004, 0.05), (0.054, 0.042, 0.025), 24, 14,
                                 deform=lambda v: (1.0 - 0.15 * max(0.0, v.z) ** 2) * (1.0 + 0.12 * v.y)))
    parts.append(nh.uv_ellipsoid((0, HEAD_Y - 0.03, 0.043), (0.028, 0.024, 0.016), 18, 10))
    for sx in (1, -1):
        parts.append(nh.uv_ellipsoid((sx * 0.034, HEAD_Y - 0.006, 0.062), (0.013, 0.016, 0.01), 12, 8))   # brow
        parts.append(nh.uv_ellipsoid((sx * 0.04, HEAD_Y + 0.018, 0.042), (0.02, 0.026, 0.02), 12, 8))     # cheek
    # short sprawling legs
    for sx in (1, -1):
        parts.append(nh.tube([(sx * 0.06, -0.09, 0.04), (sx * 0.098, -0.1, 0.034), (sx * 0.112, -0.118, 0.015),
                              (sx * 0.115, -0.126, 0.006)], [0.02, 0.016, 0.012, 0.01], sides=10))
        parts.append(nh.uv_ellipsoid((sx * 0.118, -0.132, 0.005), (0.012, 0.013, 0.005), 10, 6))   # front palm
        parts.append(nh.tube([(sx * 0.06, 0.09, 0.038), (sx * 0.11, 0.10, 0.032), (sx * 0.13, 0.124, 0.014),
                              (sx * 0.133, 0.134, 0.006)], [0.024, 0.018, 0.012, 0.011], sides=10))
        parts.append(nh.uv_ellipsoid((sx * 0.09, 0.095, 0.036), (0.034, 0.024, 0.019), 12, 8))   # thigh
        parts.append(nh.uv_ellipsoid((sx * 0.138, 0.142, 0.005), (0.013, 0.015, 0.005), 10, 6))   # hind sole
    # short tail, broad and flat at the base
    parts.append(nh.tube(TAIL_PTS, [max(r, 0.004) for r in TAIL_R], sides=14, scale_xy=(1.3, 0.6)))
    return parts


# ---------------------------------------------------------------- crisp details

class Surface:
    def __init__(self, bm):
        self.tree = BVHTree.FromBMesh(bm)

    def snap(self, p):
        hit, normal, _i, _d = self.tree.find_nearest(Vector(p))
        return hit, normal

    def top(self, x, y):
        hit, normal, _i, _d = self.tree.ray_cast(Vector((x, y, 1.0)), Vector((0, 0, -1)))
        return hit, normal

    def side(self, y, z, sx):
        """Outermost surface point at (y, z) on side sx."""
        hit, normal, _i, _d = self.tree.ray_cast(Vector((sx * 1.0, y, z)), Vector((-sx, 0, 0)))
        return hit, normal


def cone(base, direction, length, radius, sides=6, bend=None):
    """Pointed horn / scale: a tapered tube from `base` along `direction`, optionally curving
    toward `bend` at the tip."""
    d = Vector(direction).normalized()
    p0 = Vector(base) - d * radius * 0.6
    p1 = Vector(base) + d * length * 0.5
    d2 = (d + Vector(bend) * 0.35).normalized() if bend is not None else d
    p2 = p1 + d2 * length * 0.5
    return nh.tube([p0, p1, p2], [radius, radius * 0.55, 0.0], sides=sides)


def horn_colour(base, direction, length):
    """Keratin horn: pale, set off from the sandy head, browning toward the tip."""
    tip = Vector(base) + Vector(direction).normalized() * length
    return nh.horn_gradient(base, tip, nh.contrast(HORN, SAND), HORN_TIP, start=0.45)


def horns(surf):
    out = []
    for sx in (1, -1):
        # two long central occipital horns, pointing back and up
        p, _n = surf.snap((sx * 0.011, HEAD_Y + 0.034, 0.07))
        out.append((cone(p, (sx * 0.2, 1.0, 0.8), 0.05, 0.0075, sides=8, bend=(0, 0.3, -0.2)),
                    horn_colour(p, (sx * 0.2, 1.0, 0.8), 0.05), nh.HORN_ALPHA))
        # three temporal horns on each side of the crown, splaying outward
        for k, (x, y, z, L, out_x) in enumerate(((0.027, HEAD_Y + 0.032, 0.066, 0.036, 0.5),
                                                (0.041, HEAD_Y + 0.026, 0.06, 0.03, 0.9),
                                                (0.052, HEAD_Y + 0.014, 0.052, 0.022, 1.4))):
            p, _n = surf.snap((sx * x, y, z))
            out.append((cone(p, (sx * out_x, 1.0, 0.5), L, 0.0062 - 0.0007 * k, sides=7),
                        horn_colour(p, (sx * out_x, 1.0, 0.5), L), nh.HORN_ALPHA))
        # small horn over each eye and a row of short spikes along the jaw edge
        p, _n = surf.snap((sx * 0.036, HEAD_Y - 0.004, 0.072))
        out.append((cone(p, (sx * 0.5, 0.6, 1.0), 0.011, 0.0038, sides=6), horn_colour(p, (sx * 0.5, 0.6, 1.0), 0.011),
                    nh.HORN_ALPHA))
        for k in range(5):
            y = HEAD_Y + 0.03 - k * 0.012
            p, n = surf.side(y, 0.032, sx)
            if p is not None:
                out.append((cone(p, (sx * 1.0, 0.5, -0.1), 0.007 - 0.0008 * k, 0.0026, sides=5),
                            horn_colour(p, (sx * 1.0, 0.5, -0.1), 0.007 - 0.0008 * k), nh.HORN_ALPHA))
    return out


def fringe(surf):
    """Two rows of pointed fringe scales along each flank."""
    out = []
    for sx in (1, -1):
        for row, (dz, L, r) in enumerate(((0.004, 0.011, 0.0034), (-0.008, 0.008, 0.0028))):
            y = -0.115 + row * 0.006
            while y < 0.105:
                p, n = surf.side(y, BODY_Z + dz, sx)
                if p is not None:
                    d = Vector((n.x, n.y + 0.45, -0.15 if row else 0.05)).normalized()
                    out.append((cone(p, d, L, r, sides=5), FRINGE))
                y += 0.013
    return out


def dorsal_spines(surf):
    """Scattered enlarged spiny scales in loose rows over the back and tail base."""
    out = []
    for row, x in enumerate((0.022, 0.05, 0.078)):
        y = -0.12 + 0.006 * row
        ymax = 0.12 if x < 0.07 else 0.08
        while y < ymax:
            for sx in (1, -1):
                jx = sx * x + 0.004 * noise.noise((x * 40, y * 40, sx))
                hit, n = surf.top(jx, y)
                if hit is None:
                    continue
                if abs(hit.x) / BODY_RX + abs(hit.y) / BODY_RY > 1.45:
                    continue
                L = 0.0065 + 0.0025 * noise.noise((x * 70, y * 70, 1.0))
                d = (n + Vector((sx * 0.2, 0.35, 0))).normalized()
                out.append((cone(hit, d, L, 0.0026, sides=5), SPINE))
            y += 0.024 + 0.006 * noise.noise((x * 30, y * 30, 2.0))
    return out


def toes(palm, forward, outward, lengths, spread):
    out = []
    count = len(lengths)
    for k, L in enumerate(lengths):
        a = (k / (count - 1) - 0.5) * spread
        d = (forward * math.cos(a) + outward * math.sin(a)).normalized()
        p0 = palm + Vector((0, 0, 0.004))
        p1 = p0 + d * L * 0.5 + Vector((0, 0, 0.001))
        p2 = p0 + d * L
        p2.z = 0.0025
        out.append((nh.tube([p0, p1, p2], [0.0032, 0.0026, 0.002], sides=6), TOE))
        out.append((nh.tube([p2, p2 + d * 0.006 + Vector((0, 0, -0.0018))], [0.0018, 0.0], sides=5), CLAW, nh.HORN_ALPHA))
    return out


def details(surf):
    out = horns(surf) + fringe(surf) + dorsal_spines(surf)
    for sx in (1, -1):
        side = Vector((sx, 0, 0))
        # eyes under the brow
        p, n = surf.snap((sx * 0.042, HEAD_Y - 0.01, 0.06))
        out.append((nh.ellipsoid(p - n * 0.002, (0.0062, 0.0062, 0.0062), subdivisions=2), IRIS))
        out.append((nh.ellipsoid(p + n * 0.0036, (0.0028, 0.0028, 0.0028), subdivisions=1), PUPIL))
        # nostrils
        p, n = surf.snap((sx * 0.012, HEAD_Y - 0.062, 0.052))
        out.append((nh.ellipsoid(p, (0.002, 0.002, 0.0012), subdivisions=1), NOSTRIL))
        # clawed toes
        out += toes(Vector((sx * 0.12, -0.14, 0.0)), Vector((0.3 * sx, -1, 0)).normalized(), side,
                    [0.012, 0.017, 0.02, 0.018, 0.012], 1.9)
        out += toes(Vector((sx * 0.14, 0.15, 0.0)), Vector((0.6 * sx, 0.8, 0)).normalized(), side,
                    [0.013, 0.019, 0.025, 0.03, 0.017], 1.7)
    return out


def build():
    body = nh.MeshBuilder()
    for p in body_parts():
        body.add(p, SAND)
    fused = body.fuse(voxel=0.0075, smooth=4, smooth_factor=0.5)  # no decimation: keeps the blotches crisp
    fused.normal_update()
    for v in fused.verts:
        v.co += v.normal * displace(v.co, v.normal)
    fused.normal_update()
    surf = Surface(fused)
    extra = details(surf)
    mb = nh.MeshBuilder()
    mb.add(fused, color=paint)
    for bm, col, *alpha in extra:  # (mesh, colour[, material mark])
        mb.add(bm, col, alpha=alpha[0] if alpha else 1.0)
    obj = mb.to_object("PhrynosomaCornutum", roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "PhrynosomaCornutum", ground=(0.66, 0.55, 0.40), views=((35, 30), (-90, 8), (0, 80), (20, 15)))
