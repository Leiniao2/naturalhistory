"""
Procedural Asaphus kowalewskii (Middle Ordovician asaphid trilobite from the St Petersburg
region, Russia) for map colonies (Swim style).

An asaphid with a broad semicircular cephalon and pygidium of similar size, eight
thoracic segments, a smooth, partly effaced glabella and short rounded genal angles -
and its famous compound eyes perched on top of very long, slender stalks rising
straight up from the cheeks, letting it watch while buried in the sediment.
Grey-brown shell (colour conjectural). Built with nh_ord_trilobite.py.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/asaphus_kowalewskii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AsaphusKowalewskii.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_trilobite as tri  # noqa: E402

import math  # noqa: E402
from mathutils import Vector  # noqa: E402

SPEC = tri.Spec(
    name="AsaphusKowalewskii",
    # effaced, vaulted asaphid: big semicircular cephalon and pygidium, 8 thoracic
    # segments, rounded genal angles (no genal spines); eyes on very long stalks
    length=1.5, segments=8, ceph_frac=0.34, pyg_frac=0.32,
    ceph_w=0.52, thorax_w=0.50, thorax_w_back=0.46, pyg_w=0.47,
    ceph_p=2.2, ceph_q=1.9, pyg_p=2.0, pyg_q=1.9,
    dome=0.26, axis_frac=0.32, axis_h=0.07, pyg_axis=0.75, pyg_ribs=0,
    glab_w=0.26, glab_front=1.25, glab_len=0.8, glab_h=0.06,
    eye_size=1.0, eye_x=0.50, eye_y=0.42, eye_h=0.02, eye_stalk=0.62,
    genal_spine=0.0, genal_spread=0.0, border=0.08,
    shell=(0.52, 0.38, 0.24), shell_light=(0.70, 0.55, 0.38),
    axis=(0.45, 0.32, 0.20), groove=(0.24, 0.16, 0.10), under=(0.42, 0.32, 0.22),
    eye=(0.16, 0.12, 0.09),
)


_stalk = tri.lean_stalk  # long forward/outward-leaning stalks with capped eyes (builder opt-in, moved from here)


def build(s=SPEC):
    """tri.build without its builder eye stalks (straight vertical pole + black ball): the
    shell, legs and antennae as in the builder, plus _stalk() eyes."""
    body = tri.Body(s)
    mb = nh.MeshBuilder()
    mb.add(body.shell(), body.color)
    for sx in (-1, 1):
        _stalk(mb, s, body, sx)
        yf = body.y_front
        mb.add(nh.tube([(sx * 0.06, yf + 0.06, -0.02), (sx * 0.10, yf - 0.04, -0.018),
                        (sx * 0.17, yf - 0.11, -0.012), (sx * 0.25, yf - s.antenna, -0.008)],
                       [0.012, 0.010, 0.007, 0.0], sides=5), s.groove)
        for k in range(s.segments):
            y = body.y_ceph + body.seg * (k + 0.5)
            w = body.half_width(y)
            mb.add(nh.tube([(sx * (w - 0.08), y, -0.03), (sx * (w - 0.005), y + 0.012, -0.04),
                            (sx * (w + 0.025), y + 0.03, -0.055)],
                           [0.013, 0.010, 0.0], sides=4), s.leg)
    obj = mb.to_object(s.name, roughness=0.5)
    vs = obj.data.vertices
    zs = [v.co.z for v in vs]
    ys = [v.co.y for v in vs]
    off = Vector((0, -(min(ys) + max(ys)) / 2, -(min(zs) + max(zs)) / 2))
    for v in vs:
        v.co += off
    return obj


if __name__ == "__main__":
    nh.run(build, SPEC.name, background=(0.05, 0.18, 0.22),
           views=((30, 30), (0, 85), (-90, 8)))
