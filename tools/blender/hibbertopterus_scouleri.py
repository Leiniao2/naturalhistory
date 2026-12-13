"""
Procedural Hibbertopterus scouleri (Early Carboniferous of Scotland, a giant sweep-feeding
eurypterid about 1.6-1.8 m long and one of the heaviest arthropods ever) for map colonies
(Ground style: a trackway shows it walked over land).

A broad, heavy sea scorpion: a huge, rounded, shovel-like head shield with small kidney eyes
set near its middle, a very wide, segmented, oval body, a short tail ending in a stubby
lanceolate spike, two front pairs of legs fringed with long raking spines for combing small
animals out of the mud, and two stout rear walking legs. Dark grey-brown cuticle studded
with pale scale-like tubercles. Built with nh_sil_eurypterid. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hibbertopterus_scouleri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Hibbertopterus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_sil_eurypterid as eu  # noqa: E402

# Proportions (tools/dossiers/animals/hibbertopterus_scouleri.md): total ~1.8-2 m, carapace
# ~65 cm wide (~0.35 L) and wider than long, opisthosoma deep and vaulted (a compact, heavy
# body: depth ~0.2 L), short legs mostly under the carapace (the front three pairs with raking
# spines reach forward), short postabdomen and a hastate, keeled telson.


def egg_segment(y0, y1, w0, w1, h0, h1, flat, rings=5, sides=20):
    """Local swap for nh_sil_eurypterid.segment: true elliptical (vaulted) cross-sections and a
    gentle rear flare, instead of the superellipse rings, so the deep opisthosoma reads round
    from the front and doesn't stack into tiers from above."""
    sides = max(sides, 24)
    bm = bmesh.new()
    loops = []
    for i in range(rings + 1):
        t = i / rings
        y = y0 + (y1 - y0) * t
        ww = w0 + (w1 - w0) * nh.smoothstep(0.0, 1.0, t)
        hh = h0 + (h1 - h0) * t
        if t > 0.8:
            k = 1.0 + 0.025 * math.sin((t - 0.8) / 0.2 * math.pi * 0.5)
            ww *= k
            hh *= k
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            c, sn = math.cos(a), math.sin(a)
            x = ww * c * (1.0 + 0.08 * sn)
            zz = hh * sn * (1.0 if sn > 0 else flat)
            ring.append(bm.verts.new((x, y, zz)))
        loops.append(ring)
    for a, bb in zip(loops, loops[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], bb[j], bb[k]])
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


eu.segment = egg_segment

L = eu.LegSpec
SPEC = eu.Spec(
    name="Hibbertopterus",
    mode="ground", leg_lift=0.05,
    y_front=-0.62, y_pro=-0.25, pro_wf=0.25, pro_wb=0.30, pro_round=0.6, pro_h=0.16,
    pre_len=0.56, pre_w=[0.30, 0.31, 0.30, 0.27, 0.23, 0.185, 0.14], pre_h=0.19,
    post_len=0.16, post_w=[0.11, 0.09, 0.075], post_round=0.7, curl=8,
    telson="spike", telson_len=0.26, telson_w=0.065,
    eye="kidney", eye_x=0.28, eye_y=0.45, eye_size=0.9, chelicera="small", tubercles=0.45,
    legs=[L(0.08, 0.22, -78, 3, 0.06, 0.02), L(0.24, 0.26, -62, 4, 0.07, 0.024),
          L(0.46, 0.27, -38, 3, 0.05, 0.028), L(0.72, 0.25, 10, 0, 0.03, 0.036), L(0.92, 0.30, 38, 0, 0.03, 0.042)],
    shell=(0.28, 0.25, 0.21), shell_dark=(0.14, 0.12, 0.10), rim=(0.58, 0.52, 0.42),
    under=(0.46, 0.40, 0.32), leg=(0.32, 0.27, 0.21), leg_dark=(0.20, 0.17, 0.13), spine=(0.70, 0.62, 0.48),
)

if __name__ == "__main__":
    nh.run(lambda: eu.build(SPEC), SPEC.name, **eu.GROUND_VIEWS)
