"""
Procedural Campylocephalus permianus (Late Permian hibbertopterid eurypterid, ~1.4 m) for map colonies.

The last known sea scorpion, from the Late Permian of Russia: a heavy, broad hibbertopterid
with a large, rounded head shield bearing small kidney-shaped eyes, a wide, rounded body
narrowing to a short tail with a spike, and front legs fringed with combs of spines that
raked small animals out of the mud. Dark reddish-brown armour with pale tubercles.
Built with nh_sil_eurypterid. Faces -Y, pivot at the body centre (Swim style).

Usage:
  blender --background --python tools/blender/campylocephalus_permianus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Campylocephalus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_sil_eurypterid as eu  # noqa: E402

# Proportions (tools/dossiers/animals/campylocephalus_permianus.md), total length L ~1.4 m:
# head shield subsemicircular, strongly convex and about as wide as the body (~0.36 L wide);
# opisthosoma a broad vaulted oval (tergites convex), tapering into a short postabdomen and a
# long lanceolate spike (~0.2 L); short legs tucked under the shield, the front pairs raking
# forward with comb spines (hibbertopterid plan, as Hibbertopterus and Megarachne).


def egg_segment(y0, y1, w0, w1, h0, h1, flat, rings=5, sides=20, flare=0.06, **_):
    """Local swap for nh_sil_eurypterid.segment: elliptical (vaulted) cross-sections and only a
    slight rear flare, so the body reads round from the front and as a smooth oval, not
    stacked tiers, from above."""
    sides = max(sides, 24)
    bm = bmesh.new()
    loops = []
    for i in range(rings + 1):
        t = i / rings
        y = y0 + (y1 - y0) * t
        ww = w0 + (w1 - w0) * nh.smoothstep(0.0, 1.0, t)
        hh = h0 + (h1 - h0) * t
        if t > 0.8:
            k = 1.0 + 0.4 * flare * math.sin((t - 0.8) / 0.2 * math.pi * 0.5)
            ww *= k
            hh *= k
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            c, sn = math.cos(a), math.sin(a)
            ring.append(bm.verts.new((ww * c * (1.0 + 0.06 * sn), y, hh * sn * (1.0 if sn > 0 else flat))))
        loops.append(ring)
    for a, bb in zip(loops, loops[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], bb[j], bb[k]])
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


L = eu.LegSpec
SPEC = eu.Spec(
    name="Campylocephalus",
    mode="swim",
    y_front=-0.62, y_pro=-0.20, pro_wf=0.30, pro_wb=0.36, pro_round=0.7, pro_h=0.16,
    pre_len=0.50, pre_w=[0.35, 0.37, 0.36, 0.33, 0.27, 0.20, 0.14], pre_h=0.19, seg_smooth=0.9,
    post_len=0.16, post_w=[0.12, 0.10, 0.085], post_round=0.85,
    telson="spike", telson_len=0.26, telson_w=0.065,
    eye="kidney", eye_x=0.30, eye_y=0.42, eye_size=1.0, chelicera="small", tubercles=0.5,
    legs=[L(0.08, 0.24, -76, 3, 0.06, 0.02), L(0.24, 0.27, -60, 4, 0.07, 0.024),
          L(0.46, 0.28, -36, 3, 0.05, 0.028), L(0.72, 0.26, 12, 0, 0.03, 0.036), L(0.92, 0.31, 40, 0, 0.03, 0.042)],
    shell=(0.36, 0.19, 0.12), shell_dark=(0.18, 0.09, 0.06), rim=(0.66, 0.46, 0.30),
    under=(0.56, 0.40, 0.28), leg=(0.40, 0.24, 0.15), leg_dark=(0.24, 0.13, 0.08), spine=(0.78, 0.64, 0.46),
    pattern="spots",
)


def build():
    old = eu.segment
    eu.segment = egg_segment  # only while Campylocephalus builds: other eurypterids unchanged
    try:
        return eu.build(SPEC)
    finally:
        eu.segment = old


if __name__ == "__main__":
    nh.run(build, SPEC.name, **eu.VIEWS)
