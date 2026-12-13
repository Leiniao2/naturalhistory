"""
Procedural Moorowipora chamberensis (early Cambrian coral, Botoman Moorowie Formation,
Flinders Ranges, South Australia) for the map.

After Fuller & Jenkins 1994 (Trans. R. Soc. S. Aust. 118: 227-235, fig. 2) and Sorauf &
Savarese 1995 (Palaeontology 38: 757-770, text-figs 4-5): a small colony (largest known
corallum ~120 x 55 mm) shaped like a cone or fan, its corallites diverging upward from a
single first corallite (protocorallite). The corallites are long, straight to slightly wavy,
4-6-sided tubes 3-4 mm wide sharing thick walls (cerioid) low down; near the top some separate
(subcerioid to fasciculate) and end in open, sediment-filled calices floored by tabulae.

Built as a bundle of hexagonal tubes fanning out from a small encrusting foot: each tube is
a slightly wavy hexagonal prism (growth annulations where the tabulae sit), widening upward,
with a recessed calice (rim, sloping wall, tabula floor) at its top. Outer tubes lean outward
and stand a little lower so the top is a low dome; the fan is wider in X than in Y. Corallites
are drawn ~3x too wide (real 3-4 mm in a 12 cm colony) so they read at map size. Pale buff walls,
ochre-brown polyp calices (living colour unknown). Fixed style: pivot on the seabed (z = 0).

Usage:
  blender --background --python tools/blender/moorowipora_chamberensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Moorowipora.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 7
CELL = 0.105          # corallite spacing at the top (centre to centre)
RX, RY = 0.46, 0.32   # half-extent of the top of the fan
HEIGHT = 1.0
FOOT = (0.15, 0.11)   # half-size of the bundle where it leaves the foot

WALL = (0.90, 0.84, 0.70)      # pale buff corallite walls
WALL_DARK = (0.72, 0.64, 0.50)
CUP = (0.80, 0.62, 0.40)       # calice walls
POLYP = (0.50, 0.28, 0.15)     # ochre-brown polyp / tabula floor
FOOT_C = (0.66, 0.58, 0.46)


def frame(axis):
    ref = Vector((0, 1, 0)) if abs(axis.y) < 0.9 else Vector((1, 0, 0))
    u = axis.cross(ref).normalized()
    v = axis.cross(u).normalized()
    return u, v


def corallite(mb, base, top, r0, r1, rng):
    """Hexagonal tube from base to top, radius r0 -> r1, wavy (tabulae annulations), with a
    recessed calice at the top."""
    axis = (top - base).normalized()
    u, v = frame(axis)
    rot = rng.uniform(0, math.pi / 3)
    length = (top - base).length
    nr = max(4, int(length / 0.055))
    phase = rng.uniform(0, math.tau)
    bend = (u * rng.uniform(-1, 1) + v * rng.uniform(-1, 1)) * 0.025
    bm = bmesh.new()
    rings = []
    for i in range(nr + 1):
        t = i / nr
        c = base.lerp(top, t) + bend * math.sin(math.pi * t)
        r = r0 + (r1 - r0) * t ** 0.8
        r *= 1.0 + 0.06 * math.sin(t * length / 0.05 * math.pi + phase)
        rings.append([bm.verts.new(c + (u * math.cos(a) + v * math.sin(a)) * r)
                      for a in (rot + k * math.pi / 3 for k in range(6))])
    # calice: inner rim, sloping wall, tabula floor
    inner = [bm.verts.new(top + (u * math.cos(a) + v * math.sin(a)) * r1 * 0.72 + axis * 0.004)
             for a in (rot + k * math.pi / 3 for k in range(6))]
    deep = [bm.verts.new(top + (u * math.cos(a) + v * math.sin(a)) * r1 * 0.6 - axis * r1 * 0.55)
            for a in (rot + k * math.pi / 3 for k in range(6))]
    floor = bm.verts.new(top - axis * r1 * 0.6)
    bottom = bm.verts.new(base - axis * 0.01)
    for k in range(6):
        j = (k + 1) % 6
        bm.faces.new([bottom, rings[0][j], rings[0][k]])
        for a, b in zip(rings, rings[1:]):
            bm.faces.new([a[k], a[j], b[j], b[k]])
        top_ring = rings[-1]
        bm.faces.new([top_ring[k], top_ring[j], inner[j], inner[k]])
        bm.faces.new([inner[k], inner[j], deep[j], deep[k]])
        bm.faces.new([deep[k], deep[j], floor])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # make sure the shell faces point away from the axis
    for f in bm.faces:
        c = f.calc_center_median()
        rel = c - base
        radial = rel - axis * rel.dot(axis)
        if radial.length > r0 * 0.5 and f.normal.dot(radial) < -0.2 and (c - top).length > r1 * 0.8:
            f.normal_flip()
    tint = rng.uniform(0.93, 1.06)

    def col(co, n, top=top, r1=r1, axis=axis, tint=tint):
        d = (co - top)
        along = d.dot(axis)
        rad = (d - axis * along).length
        if along > -r1 * 0.7 and rad < r1 * 0.75:
            c = nh.lerp(POLYP, CUP, nh.smoothstep(r1 * 0.3, r1 * 0.72, rad))
        else:
            h = co.z / HEIGHT
            c = nh.lerp(WALL_DARK, WALL, nh.smoothstep(0.05, 0.6, h))
        return tuple(min(1.0, x * tint) for x in c)
    mb.add(bm, col)


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    # hex grid of corallite tops inside the ellipse
    tops = []
    dy = CELL * 0.866
    j = -int(RY / dy) - 1
    while j * dy <= RY + 1e-6:
        off = 0.5 * CELL * (j % 2)
        i = -int(RX / CELL) - 1
        while i * CELL + off <= RX + 1e-6:
            x, y = i * CELL + off, j * dy
            if (x / RX) ** 2 + (y / RY) ** 2 <= 1.0:
                tops.append((x, y))
            i += 1
        j += 1
    n = 0
    for x, y in tops:
        e = math.sqrt((x / RX) ** 2 + (y / RY) ** 2)
        z = HEIGHT * (1.0 - 0.22 * e ** 2) + rng.uniform(-0.07, 0.05)
        # outer corallites lean out and are a little more separate (subcerioid) at the top
        spread = 1.0 + 0.12 * e ** 2
        top = Vector((x * spread, y * spread, z))
        base = Vector((x / RX * FOOT[0], y / RY * FOOT[1], 0.06 + 0.38 * e ** 1.5))
        r1 = CELL * 0.5 / math.cos(math.pi / 6) * (0.97 - 0.1 * e ** 2) * rng.uniform(0.95, 1.03)
        r0 = r1 * 0.45
        corallite(mb, base, top, r0, r1, rng)
        n += 1
    # small encrusting foot around the protocorallite
    foot = nh.uv_ellipsoid((0, 0, 0.03), (FOOT[0] * 1.6, FOOT[1] * 1.6, 0.05), segments=18, rings=8)
    for vv in foot.verts:
        a = math.atan2(vv.co.y, vv.co.x)
        k = 1.0 + 0.18 * math.sin(3 * a + 1.0) + 0.1 * math.sin(5 * a)
        vv.co.x *= k
        vv.co.y *= k
    mb.add(foot, FOOT_C)
    print(f"Moorowipora: {n} corallites")
    obj = mb.to_object("Moorowipora", roughness=0.85)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Moorowipora", ground=(0.75, 0.70, 0.55), views=((35, 25), (10, 65), (-90, 10)))
