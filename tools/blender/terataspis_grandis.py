"""
Procedural Terataspis grandis for the map: the giant lichid trilobite of the Middle
Devonian (Eifelian, about 390 million years ago) Onondaga Limestone of New York and
Ontario, one of the largest trilobites known at up to about 60 cm long.

A broad, flattish lichid: a semicircular cephalon with a big, lobed glabella, long
genal spines, a thorax of about ten segments each ending in a backward-curving pleural
spine with a short spine on its axial ring, and a large, wide pygidium fringed with
paired marginal spines. The whole dorsal shell was covered in tubercles and small
spines.

Built with nh_dev_spiny.py (nh_ord_trilobite shell) plus tubercles and axial spines.
Colours are unknown: warm brown with paler tubercles. Faces -Y, pivot at the body
centre (Swim style).

Usage:
  blender --background --python tools/blender/terataspis_grandis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Terataspis.fbx
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_dev_spiny as sp  # noqa: E402
from mathutils import Vector  # noqa: E402

SHELL = (0.42, 0.27, 0.15)
LIGHT = (0.66, 0.48, 0.30)
TUBER = (0.62, 0.44, 0.27)

# Proportions after the Wikipedia/Commons restoration (Terataspis_grandis_e) and the lichid
# body plan (Acanthopyge, Hoplolichoides): an elongate oval body about 0.55 as wide as long
# without spines, a big swollen lichid glabella reaching the front margin, long curved genal
# spines, 11 thoracic segments with long sickle pleural spines, and a large pygidium with four
# pairs of long, slightly curved, barbed marginal spines; spines and tubercles everywhere.
SPEC = sp.tri.Spec(
    name="Terataspis",
    length=1.3, segments=11, ceph_frac=0.26, pyg_frac=0.29,
    ceph_w=0.40, thorax_w=0.38, thorax_w_back=0.32, pyg_w=0.36,
    ceph_p=1.8, ceph_q=2.2, pyg_p=1.6, pyg_q=1.8,
    dome=0.07, axis_frac=0.30, axis_h=0.07, pyg_axis=0.55, pyg_ribs=3,
    glab_w=0.42, glab_front=1.5, glab_len=1.0, glab_h=0.16, glab_furrows=2,
    eye_size=0.8, eye_x=0.62, eye_y=0.35, eye_h=0.04,
    genal_spine=0.62, genal_spread=0.50, genal_r=0.034, genal_curve=0.10,
    pleural_spine=0.30, pleural_grow=0.04, pleural_back=0.62, pleural_r=0.020, pleural_curve=0.18,
    pyg_spines=[],
    border=0.10, rows_seg=4,
    shell=SHELL, shell_light=LIGHT, axis=(0.36, 0.22, 0.12),
    groove=(0.15, 0.09, 0.05), under=(0.34, 0.24, 0.15),
)


def pygidial_spines(mb, body):
    """Four pairs of long marginal spines on the pygidium, curving back, each with two small
    barbs on its outer edge."""
    y0, y1 = body.y_pyg, body.y_back
    for sx in (-1, 1):
        for k, (f, L, out) in enumerate(((0.15, 0.34, 0.55), (0.40, 0.36, 0.40), (0.64, 0.34, 0.25),
                                         (0.86, 0.28, 0.10))):
            y = y0 + (y1 - y0) * f
            w = body.half_width(y) * 0.97
            z = body.height(sx * w * 0.9, y) * 0.5
            base = Vector((sx * w, y, z))
            d0 = Vector((sx * out * 1.6, 1.0, 0)).normalized()
            d1 = Vector((sx * out * 0.4, 1.0, 0)).normalized()
            pts = []
            q = base.copy()
            for i in range(6):
                pts.append(q.copy())
                q = q + d0.lerp(d1, i / 5).normalized() * (L / 5)
            sp.curl(mb, pts, SPEC.pleural_r * 1.4, LIGHT, sides=6)
            for u in (0.35, 0.65):  # barbs
                i = int(u * 5)
                bp = pts[i].lerp(pts[i + 1], u * 5 - i)
                mb.add(sp.tri.spine(bp, bp + Vector((sx * 0.05, 0.03, 0.01)), SPEC.pleural_r * 0.5), LIGHT)


def extras(mb, body):
    sp.tubercles(mb, body, 300, 0.010, TUBER, seed=7)
    # small upright spinelets scattered among the tubercles (the shell "bristled with spines")
    rnd = random.Random(11)
    for _ in range(70):
        y = rnd.uniform(body.y_front + 0.08, body.y_back - 0.05)
        w = body.half_width(y)
        x = rnd.uniform(-w * 0.85, w * 0.85)
        z = body.height(x, y)
        mb.add(sp.tri.spine((x, y, z - 0.005), (x * 1.05, y + 0.012, z + 0.035), 0.008, flat=1.0), LIGHT)
    sp.axial_spines(mb, body, 0.08, 0.015, LIGHT, lean=0.25)
    pygidial_spines(mb, body)
    # a pair of spines on the occipital ring and on the glabellar lobes
    for sx in (-1, 1):
        for (fx, fy, L) in ((0.10, body.y_ceph - 0.05, 0.12), (0.16, body.y_ceph - 0.20, 0.08)):
            z = body.height(sx * fx, fy)
            mb.add(sp.tri.spine((sx * fx, fy, z - 0.01), (sx * (fx + 0.03), fy + 0.06, z + L), 0.018, flat=1.0),
                   LIGHT)


if __name__ == "__main__":
    nh.run(lambda: sp.build(SPEC, extras), SPEC.name, **sp.VIEWS)
