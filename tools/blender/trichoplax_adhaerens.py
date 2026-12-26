"""
Procedural Trichoplax (Trichoplax adhaerens) for the map (Swim style).

The simplest known animal: a flat, irregularly lobed, amoeba-like disc with no front, back,
mouth or organs, a few cell layers thick. Modelled as a thin, wavy-edged, translucent pale
cream disc with a faintly darker, mottled underside (where it digests biofilm). Pivot at the
body centre (it has no fixed top or bottom in life, but the model needs a stable orientation).

Usage:
  blender --background --python tools/blender/trichoplax_adhaerens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Trichoplax.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 2
R = 0.30
THICK = 0.012

TOP = (0.90, 0.88, 0.78)
TOP_EDGE = (0.95, 0.93, 0.85)
BOTTOM = (0.74, 0.68, 0.52)
BOTTOM_DARK = (0.56, 0.50, 0.36)


def outline(rng, n=48):
    seed = Vector((rng.random() * 40, rng.random() * 40, 3.0))
    pts = []
    for i in range(n):
        a = i / n * math.tau
        d = Vector((math.cos(a), math.sin(a), 0.0))
        lobe = 1.0 + 0.22 * noise.noise(d * 2.2 + seed) + 0.10 * noise.noise(d * 5.0 + seed * 1.7)
        pts.append(d * R * lobe)
    return pts


def disc(rng):
    pts = outline(rng)
    n = len(pts)
    bm = bmesh.new()
    top_rim = [bm.verts.new((p.x, p.y, THICK * 0.5 * (0.6 + 0.4 * math.sin(i * 2.1)))) for i, p in enumerate(pts)]
    bot_rim = [bm.verts.new((p.x, p.y, -THICK * 0.5)) for p in pts]
    top_c = bm.verts.new((0, 0, THICK * 0.55))
    bot_c = bm.verts.new((0, 0, -THICK * 0.6))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([top_c, top_rim[i], top_rim[j]])
        bm.faces.new([bot_c, bot_rim[j], bot_rim[i]])
        bm.faces.new([top_rim[i], bot_rim[i], bot_rim[j], top_rim[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n_):
        edge = math.hypot(co.x, co.y) / R
        if n_.z > 0.3:
            c = nh.lerp(TOP, TOP_EDGE, nh.smoothstep(0.7, 1.0, edge))
            mott = 0.5 + 0.5 * noise.noise(co * 18.0)
            return nh.lerp(c, TOP_EDGE, 0.15 * mott)
        if n_.z < -0.3:
            c = nh.lerp(BOTTOM, BOTTOM_DARK, 0.4 + 0.4 * noise.noise(co * 22.0))
            return c
        return nh.lerp(TOP_EDGE, BOTTOM, 0.5)

    return bm, color


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    mb.add(*disc(rng))
    return mb.to_object("Trichoplax", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "Trichoplax", background=(0.03, 0.14, 0.20), views=((30, 40), (0, 85), (-90, 10)))
