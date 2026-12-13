"""
Procedural Megarachne servinei (latest Carboniferous, Gzhelian, Bajo de Veliz Formation of
San Luis, Argentina; a freshwater eurypterid about 54 cm long, described in 1980 as a giant
spider and reinterpreted by Selden, Corronca & Hunicken 2005 as a mycteroptid eurypterid close
to Woodwardopterus) for map colonies (Swim style).

A broad sweep-feeding sea scorpion: a parabolic head shield (carapace) longer than wide with
small trapezoidal eyes and a round median eye tubercle near its middle, a wide, vaulted
opisthosoma whose large, round second tergite makes the broadest point of the body, a short
narrow postabdomen and a hastate (spear-shaped) telson; the front three leg pairs fringed with
forward-raking blades and spines for combing prey out of the mud, two long rear walking legs
(no swimming paddle, as in all mycteroptids). Dark chestnut-brown cuticle with pale
scale-like tubercles, the segments edged paler.
Built with nh_sil_eurypterid (true elliptical, vaulted segments swapped in locally while this
script runs). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/megarachne_servinei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Megarachne.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_sil_eurypterid as eu  # noqa: E402

# Proportions (tools/dossiers/animals/megarachne_servinei.md), total length L ~1.3 units:
# carapace ~0.3 L long and ~0.3 L wide, parabolic; opisthosoma broadest (~0.36 L) at the
# round second tergite; postabdomen short; telson hastate ~0.18 L.


def egg_segment(y0, y1, w0, w1, h0, h1, flat, rings=5, sides=20, flare=0.06, **_):
    """Local swap for nh_sil_eurypterid.segment: elliptical (vaulted) cross-sections and only a
    slight rear flare, so the opisthosoma reads round from the front and as a smooth oval, not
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
    name="Megarachne",
    mode="swim",
    y_front=-0.56, y_pro=-0.16, pro_wf=0.19, pro_wb=0.22, pro_round=0.32, pro_h=0.10,
    pre_len=0.46, pre_w=[0.27, 0.31, 0.31, 0.29, 0.245, 0.175, 0.12], pre_h=0.13, seg_smooth=0.8,
    post_len=0.18, post_w=[0.085, 0.072, 0.062], post_round=0.75,
    telson="spike", telson_len=0.18, telson_w=0.08,
    eye="kidney", eye_x=0.32, eye_y=0.42, eye_size=0.55, chelicera="small", tubercles=0.35,
    legs=[L(0.12, 0.44, -62, 3, 0.05, 0.020), L(0.30, 0.50, -40, 3, 0.055, 0.022),
          L(0.50, 0.55, -18, 3, 0.05, 0.024), L(0.70, 0.58, 22, 0, 0.03, 0.026),
          L(0.90, 0.64, 48, 0, 0.03, 0.028)],
    shell=(0.30, 0.18, 0.10), shell_dark=(0.16, 0.09, 0.05), rim=(0.56, 0.40, 0.24),
    under=(0.46, 0.34, 0.22), leg=(0.36, 0.24, 0.14), leg_dark=(0.22, 0.14, 0.08), spine=(0.66, 0.52, 0.34),
)


def build():
    old = eu.segment
    eu.segment = egg_segment  # only while Megarachne builds: other eurypterids unchanged
    try:
        return eu.build(SPEC)
    finally:
        eu.segment = old


if __name__ == "__main__":
    nh.run(build, SPEC.name, **eu.VIEWS)
