"""
Procedural Tshekardocoleus magnus (Early Permian protocoleopteran, Tshekarda, Urals) for map colonies.

One of the first beetle relatives: a flat, elongate insect whose forewings have
become elytra, but not yet the closed, smooth shield of a modern beetle. The
elytra are long, flat and sculptured with rows of window-like cells (drawn as
grids of dark pits between raised ribs); they reach a little beyond the tip of
the abdomen, and their inner edges meet only at the base, leaving a narrow gap
that widens toward the tips. A broad flat pronotum with flanged sides, a
forward-pointing head with big eyes and beaded antennae, six splayed running
legs. Dark chestnut brown, the ribs paler. Faces -Y, pivot on the ground (feet
at z = 0).

Usage:
  blender --background --python tools/blender/tshekardocoleus_magnus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Tshekardocoleus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

ELYTRON = (0.36, 0.20, 0.10)
RIB = (0.55, 0.36, 0.20)
PIT = (0.12, 0.06, 0.03)
PRONOTUM = (0.30, 0.17, 0.08)
FLANGE = (0.52, 0.34, 0.18)
BODY = (0.22, 0.12, 0.06)
LEG = (0.40, 0.24, 0.12)
LEG_DARK = (0.20, 0.11, 0.05)
EYE = (0.04, 0.03, 0.03)

BASE = 0.045                      # underside of the body above the ground
EL_Y0, EL_LEN, EL_W = -0.20, 0.80, 0.17
EL_ZB, EL_H = BASE + 0.085, 0.105     # elytral shell: centre line height, crown height above it
CELLS_X, CELLS_Y = 8, 26              # window cells per elytron: rows across, cells along
SUB = 2                               # grid vertices per cell (centre one sunk = a window pit)


def _el_r(t):        # half-width of one elytron along its length: long, parallel, pointed tip
    return EL_W * max(0.05, 1.0 - t ** 2.6) ** 0.55 * (0.93 + 0.07 * math.sin(math.pi * min(1.0, t * 1.8)))


def _el_h(t):
    return EL_H * max(0.10, 1.0 - t ** 3.0) ** 0.5 * (0.90 + 0.10 * math.sin(math.pi * min(1.0, t * 1.5)))


def _gap(t):         # elytra meet at the suture, a narrow gap opening only toward the tips
    return 0.003 + 0.014 * t ** 3


def _el_pos(side, t, f, sink=0.0):
    """Point on one convex elytron: f 0 at the suture .. 1 at the lateral edge, wrapping down
    over the flank (epipleuron). sink pushes the point into the shell (window pits)."""
    th = math.radians(2 + 104 * f)
    r, h = _el_r(t) * (1 - sink), _el_h(t) * (1 - sink)
    return Vector((side * (_gap(t) + r * math.sin(th)), EL_Y0 + EL_LEN * t, EL_ZB + h * math.cos(th)))


def elytron(side):
    """One elytron as a curved, solid shell (sub-cylindrical body, Ponomarenko 2000) with a
    grid of window punctures: CELLS_X x CELLS_Y cells whose centres are sunk and dark, the
    cell walls raised and paler."""
    bm = bmesh.new()
    col = bm.loops.layers.color.new("Col")
    nu, nv = CELLS_Y * SUB, CELLS_X * SUB
    grid, cols = [], {}
    for i in range(nu + 1):
        row = []
        for j in range(nv + 1):
            t, f = i / nu, j / nv
            pit = (i % SUB == 1) and (j % SUB == 1) and 0 < i < nu and 0 < j < nv
            v = bm.verts.new(_el_pos(side, t, f, 0.05 if pit else 0.0))
            cols[v] = PIT if pit else (RIB if (i % SUB == 0 or j % SUB == 0) else ELYTRON)
            row.append(v)
        grid.append(row)
    # close each elytron into a solid half-lens (outer pitted surface + a straight chord surface
    # from suture to lateral edge underneath, both ends capped): no thin shell for the bake to
    # see through
    chord = []
    for i in range(nu + 1):
        a0, a1 = grid[i][0].co, grid[i][nv].co
        chord.append([grid[i][0]] + [bm.verts.new(a0.lerp(a1, k / nv) + Vector((0, 0, -0.01 * math.sin(math.pi * k / nv))))
                                     for k in range(1, nv)] + [grid[i][nv]])
        for v in chord[i][1:-1]:
            cols[v] = BODY
    faces = []
    for i in range(nu):
        for j in range(nv):
            faces.append([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]])
            faces.append([chord[i][j + 1], chord[i + 1][j + 1], chord[i + 1][j], chord[i][j]])
    for i, rev in ((0, False), (nu, True)):
        ring = grid[i][:] + chord[i][-2:0:-1]
        faces.append(list(reversed(ring)) if rev else ring)
    for q in faces:
        f = bm.faces.new(q)
        for l in f.loops:
            c = cols[l.vert]
            l[col] = (c[0], c[1], c[2], 1.0)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    return nh.outward(bm)          # closed solid: faces point out


def leg(mb, s, hip, knee, foot):
    tarsus = foot + Vector((s * 0.03, (foot - knee).normalized().y * 0.045, 0.0))
    mb.add(nh.tube([hip, hip.lerp(knee, 0.5) + Vector((0, 0, 0.006)), knee], [0.018, 0.020, 0.013], sides=6,
                   scale_xy=(1.0, 0.6)), LEG)
    mb.add(nh.tube([knee, foot], [0.012, 0.008], sides=5), LEG)
    mb.add(nh.tube([foot, tarsus], [0.007, 0.003], sides=4), LEG_DARK)


def build():
    mb = nh.MeshBuilder()
    # sub-cylindrical body under the shell: abdomen (ends a quarter short of the elytral tips),
    # meso/metathorax
    body = nh.MeshBuilder()
    body.add(nh.uv_ellipsoid((0, 0.14, EL_ZB), (0.15, 0.30, 0.07), 16, 10), BODY)
    body.add(nh.uv_ellipsoid((0, -0.17, EL_ZB + 0.01), (0.13, 0.09, 0.08), 14, 8), BODY)
    mb.add(body.fuse(voxel=0.012, smooth=3, max_tris=1400))
    # pronotum: transverse (1.8x as broad as long), widest in its hind third, the disc raised
    # over broad flat paranotal flanges
    pc = Vector((0, -0.30, EL_ZB + 0.03))
    PW, PL = 0.175, 0.097
    outline = []
    for k in range(40):
        a = k / 40 * math.tau
        outline.append((pc.x + math.cos(a) * PW * (1.0 + 0.10 * math.sin(a)), pc.y + math.sin(a) * PL, 0.0))
    pro = nh.flat_panel(outline, 0.016)
    bmesh.ops.subdivide_edges(pro, edges=pro.edges[:], cuts=2, use_grid_fill=True)
    for v in pro.verts:
        r = math.hypot(v.co.x / PW, (v.co.y - pc.y) / PL)
        v.co.z += pc.z + 0.055 * max(0.0, 1.0 - (r / 0.75) ** 2) ** 0.7 - 0.012 * r * r
    mb.add(pro, lambda co, n: nh.lerp(PRONOTUM, FLANGE, nh.smoothstep(0.68, 0.95, math.hypot(co.x / PW, (co.y - pc.y) / PL))))
    # small head (length ~ width), big eyes set high on its sides, filiform beaded antennae
    hc = Vector((0, -0.44, EL_ZB - 0.005))
    mb.add(nh.uv_ellipsoid(hc, (0.068, 0.07, 0.045), 14, 9), PRONOTUM)
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid(hc + Vector((s * 0.055, -0.005, 0.018)), (0.024, 0.032, 0.026), 10, 6), EYE)
        mb.add(nh.tube([hc + Vector((s * 0.022, -0.06, -0.015)), hc + Vector((s * 0.035, -0.10, -0.03))],
                       [0.011, 0.003], sides=4), LEG_DARK)
        a0 = hc + Vector((s * 0.045, -0.045, 0.012))
        pts = [a0 + Vector((s * 0.06 * t + s * 0.05 * t * t, -0.20 * t, 0.03 * math.sin(t * math.pi))) for t in (k / 12 for k in range(13))]
        mb.add(nh.tube(pts, [0.008 + 0.002 * (k == 12) for k in range(13)], sides=5), LEG_DARK)
        for p in pts[1:]:
            mb.add(nh.ellipsoid(p, (0.0105,) * 3, 1), LEG_DARK)
    # six SHORT legs (mid and hind femora don't reach past the body outline)
    legs = [(-0.27, (0.15, -0.03), (0.21, -0.10)), (-0.15, (0.16, 0.02), (0.22, 0.05)),
            (-0.03, (0.15, 0.06), (0.22, 0.17))]
    for s in (-1, 1):
        for y, (kx, kdy), (fx, fdy) in legs:
            leg(mb, s, Vector((s * 0.07, y, BASE + 0.02)), Vector((s * kx, y + kdy, BASE + 0.035)), Vector((s * fx, y + fdy, 0.0)))
    # the elytra
    for s in (-1, 1):
        mb.add(elytron(s), smooth=True)
    obj = mb.to_object("Tshekardocoleus", roughness=0.45)
    nh.ground_to_zero(obj)
    zs = [v.co.z for v in obj.data.vertices]
    print(f"height {max(zs):.3f}, hip {BASE + 0.02:.3f} -> mapHip {(BASE + 0.02) / max(zs):.2f}")
    return obj


if __name__ == "__main__":
    nh.run(build, "Tshekardocoleus", ground=(0.30, 0.26, 0.18), views=((35, 30), (0, 80), (-90, 10)))
