"""
Procedural snowy owl (Bubo scandiacus, Pleistocene to today; Arctic tundra,
and in the Ice Age across Europe) for map colonies, in flight.

A large, heavy owl about 55-70 cm long with a 1.3-1.5 m wingspan that hunts
lemmings and hares by day in the Arctic summer: broad, rounded wings with
slotted primaries, a big head that is broad and flat-faced (a facial disc, not a
ball), golden-yellow eyes under heavy lids, a small black hooked bill nearly
hidden in the face feathers, and thickly feathered white feet tucked under the
short rounded tail. The adult male is nearly pure white with a few dark spots;
the female (--female) is heavily barred dark brown over the back, wings, tail and
breast, with a white face and bib.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/bubo_scandiacus.py -- [--female] [--render out.png]

Output: Assets/Resources/Models/Species/BuboScandiacus.fbx (male)
        Assets/Resources/Models/Species/BuboScandiacusFemale.fbx (--female)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_flight  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

FEMALE = "--female" in sys.argv
NAME = "BuboScandiacusFemale" if FEMALE else "BuboScandiacus"

WHITE = (0.95, 0.95, 0.93)
WHITE_SHADE = (0.80, 0.81, 0.82)
BAR = (0.24, 0.19, 0.14)          # dark brown bars and spots
BILL = (0.06, 0.06, 0.06)
IRIS = (0.98, 0.78, 0.08)          # golden yellow
CLAW = (0.05, 0.05, 0.05)

# (y, top, bottom, half-width): broad head with a flat facial disc in front, no neck waist
HEAD_STATIONS = [
    (-0.24, 0.115, -0.115, 0.150),
    (-0.30, 0.150, -0.105, 0.162),
    (-0.36, 0.165, -0.090, 0.165),
    (-0.41, 0.155, -0.080, 0.155),
    (-0.445, 0.130, -0.070, 0.135),
    (-0.462, 0.095, -0.055, 0.100),
]
FACE_Y = -0.462


def loft(stations, sides=28):
    bm = bmesh.new()
    rings = []
    for y, top, bot, hw in stations:
        cz, hh = (top + bot) / 2, (top - bot) / 2
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sx, sz = math.cos(a), math.sin(a)
            # squarer section: owls' heads are broad and flat-topped
            px = math.copysign(abs(sx) ** 0.8, sx)
            pz = math.copysign(abs(sz) ** 0.8, sz)
            ring.append(bm.verts.new((px * hw, y, cz + pz * hh)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bars(co, n, strength=1.0):
    """0..1 darkness of the plumage pattern at co."""
    if FEMALE:
        # dense dark chevron spots in rows (barring broken into crescents)
        k = noise.noise(Vector((co.x * 16, co.y * 34, co.z * 16)))
        return strength * nh.smoothstep(0.12, 0.25, k)
    k = noise.noise(Vector((co.x * 22, co.y * 14, co.z * 22)))
    return strength * 0.85 * nh.smoothstep(0.52, 0.6, k)


def body_color(co, n):
    shade = nh.smoothstep(0.1, -0.9, n.z) * 0.35
    col = nh.lerp(WHITE, WHITE_SHADE, shade)
    face = co.y < -0.40 and n.y < -0.35          # facial disc stays white
    bib = co.y < -0.22 and n.z < -0.2            # white throat / bib
    if face or (bib and not FEMALE):
        return col
    if FEMALE and bib:
        return nh.lerp(col, BAR, bars(co, n, 0.6))
    top = n.z > -0.2
    return nh.lerp(col, BAR, bars(co, n, 1.0 if (top or FEMALE) else 0.0))


def wing_color(side):
    def fn(t, c, top):
        x = side * (0.12 + t * 0.95)
        y = -0.20 + c * 0.5
        co = Vector((x, y, 0.0))
        col = WHITE if top else nh.lerp(WHITE, WHITE_SHADE, 0.25)
        if FEMALE:
            k = nh.smoothstep(0.12, 0.25, noise.noise(Vector((t * 22.0, c * 16.0, side * 3.0))))
            col = nh.lerp(col, BAR, k * (1.0 if top else 0.35))
        else:
            # males: a few dark spots on the coverts and dark tips to the outer primaries
            k = nh.smoothstep(0.55, 0.62, noise.noise(co * 18.0)) * (1.0 if top else 0.0)
            col = nh.lerp(col, BAR, k * 0.8)
        tips = nh.smoothstep(0.82, 0.95, t) * nh.smoothstep(0.5, 0.9, c)
        return nh.lerp(col, BAR, tips * (0.7 if FEMALE else 0.45) * (1.0 if top else 0.5))
    return fn


def tail():
    """Short, broad, rounded tail."""
    outline = [(-0.10, 0.22, 0.0), (0.10, 0.22, 0.0)]
    n = 16
    for k in range(n + 1):
        a = math.pi * k / n
        outline.append((0.13 * math.cos(a), 0.42 + 0.06 * math.sin(a), 0.0))
    return nh.flat_panel(outline, thickness=0.02)


def build():
    parts = nh.MeshBuilder()
    # deep, heavy body: broad chest tapering to the tail
    ys = [-0.26, -0.18, -0.06, 0.06, 0.16, 0.25]
    rs = [0.150, 0.170, 0.172, 0.155, 0.115, 0.07]
    parts.add(nh.tube([(0, y, 0.0) for y in ys], rs, sides=24, scale_xy=(1.0, 0.8)), WHITE)
    parts.add(loft(HEAD_STATIONS), WHITE)
    # brow tufts over the eyes give the frowning face
    for sx in (-1, 1):
        parts.add(nh.ellipsoid((sx * 0.062, FACE_Y + 0.025, 0.105), (0.055, 0.04, 0.025), subdivisions=2), WHITE)
    # thickly feathered feet tucked under the tail
    for sx in (-1, 1):
        parts.add(nh.tube([(sx * 0.055, 0.08, -0.12), (sx * 0.06, 0.18, -0.12), (sx * 0.055, 0.25, -0.10)],
                          [0.05, 0.045, 0.03], sides=10), WHITE)
    shell = parts.fuse(voxel=0.011, smooth=6, smooth_factor=0.5, max_tris=7500)

    mb = nh.MeshBuilder()
    mb.add(shell, body_color)
    mb.add(tail(), lambda co, n: nh.lerp(WHITE, BAR, bars(co, n, 1.0 if FEMALE else 0.4)
                                         * (1.0 if n.z > 0 or FEMALE else 0.0)), smooth=False)
    # big golden eyes set in the flat face, heavy lids
    for sx in (-1, 1):
        # big flat golden iris with a black pupil and a thin dark rim (owl eyes face forward)
        e = Vector((sx * 0.058, FACE_Y - 0.002, 0.062))
        mb.add(nh.ellipsoid(tuple(e + Vector((0, 0.004, 0))), (0.031, 0.012, 0.026), subdivisions=3), BILL)
        mb.add(nh.ellipsoid(tuple(e), (0.028, 0.012, 0.023), subdivisions=3), IRIS)
        mb.add(nh.ellipsoid(tuple(e + Vector((0, -0.006, 0))), (0.012, 0.008, 0.012), subdivisions=2), BILL)
        mb.add(nh.ellipsoid(tuple(e + Vector((sx * -0.006, -0.011, 0.007))), (0.003, 0.002, 0.003),
                            subdivisions=1), (1.0, 1.0, 0.97))
        # heavy white upper lid over the top of the eye: the fierce look
        mb.add(nh.ellipsoid(tuple(e + Vector((0, -0.004, 0.017))), (0.034, 0.012, 0.012), subdivisions=2), WHITE)
    # small black hooked bill, mostly hidden in the face feathers
    b0 = Vector((0, FACE_Y - 0.002, 0.036))
    mb.add(nh.tube([b0, b0 + Vector((0, -0.016, -0.006)), b0 + Vector((0, -0.024, -0.022)),
                    b0 + Vector((0, -0.02, -0.036))], [0.014, 0.011, 0.006, 0.0], sides=10,
                   scale_xy=(0.8, 1.0)), BILL)
    # black claws just showing from the feathered feet
    for sx in (-1, 1):
        for dx in (-0.02, 0.0, 0.02):
            p = Vector((sx * 0.055 + dx, 0.27, -0.11))
            mb.add(nh.tube([p, p + Vector((0, 0.02, -0.015)), p + Vector((0, 0.022, -0.03))],
                           [0.007, 0.004, 0.0], sides=5), CLAW)
    # broad, rounded wings with slotted primaries, ~2.15 across
    for side in (1, -1):
        mb.add(*nh_flight.make_wing(side, 1.07, wing_color(side), root_x=0.12, y0=0.0, z0=0.03,
                                    leading=((0.0, -0.20), (0.45, -0.24), (0.8, -0.19), (1.0, -0.04)),
                                    chord=((0.0, 0.50), (0.45, 0.50), (0.8, 0.40), (1.0, 0.10)),
                                    dihedral=((0.0, 0.0), (0.45, 0.04), (1.0, 0.06)),
                                    thickness=((0.0, 0.10), (0.45, 0.05), (1.0, 0.01)),
                                    stations=44, chord_points=tuple(i / 22 for i in range(23))))
    return mb.to_object(NAME, roughness=0.8)


if __name__ == "__main__":
    nh.run(build, NAME, views=((30, 35), (0, 75), (-90, 5)))
