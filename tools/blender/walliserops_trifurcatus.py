"""
Procedural Walliserops trifurcatus for the map: a spiny acastid (phacopid) trilobite from
the Early Devonian (Emsian, about 400 million years ago) of the Jebel Oufatene area,
Morocco; about 7-8 cm long without its spines.

Its trademark is a long, three-pronged "trident" growing forward from the front of the
head - possibly used by males in contests, like the horns of a stag beetle. It also had
big schizochroal eyes topped by a small spike, long genal spines sweeping back from the
cheeks, a tall spine on every axial ring of the thorax and long, backward-curving pleural
spines, plus spines on the small pygidium.

Built with nh_dev_trilobite.py plus the trident and eye spikes. Colours are unknown:
amber-brown. Faces -Y, pivot at the body centre (Swim style).

Usage:
  blender --background --python tools/blender/walliserops_trifurcatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Walliserops.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402
import nh_dev_trilobite as tri  # noqa: E402

SPEC = tri.Spec(
    name="Walliserops",
    length=1.0, ceph_frac=0.36, pyg_frac=0.18, ceph_w=0.36, thorax_w=0.29, pyg_w=0.12,
    dome=0.11, glabella=0.14, glabella_w=0.15, eye_size=0.95, eye_x=0.6, eye_h=0.10,
    genal_spine=0.0, axial_spines=0.09, pleural_spines=0.0, tubercles=0.3,  # spines drawn in extras()
    rows_seg=3, cols=24,
    shell=(0.50, 0.34, 0.18), shell_light=(0.74, 0.56, 0.34), axis=(0.56, 0.38, 0.20),
    groove=(0.20, 0.12, 0.06), under=(0.44, 0.32, 0.20),
)


def extras(mb, body):
    """Walliserops-specific spines (refs: FossilEra specimen photos, HMNS specimen):
    - trident ~0.85 x body length: a shaft rising ~25 deg from the glabella front, then three
      long, nearly parallel, spatulate prongs about as long as the shaft;
    - tall curved spines on the eyes (~0.2 x body length);
    - long genal spines curving back along the thorax;
    - every thoracic pleura ending in a long spine curving back and down, and 4 pairs of long
      curved pygidial spines, giving the fringe of spines round the body."""
    s = SPEC
    yf = body.y_front
    z0 = body.height(0, yf + 0.06)
    root = Vector((0, yf + 0.06, z0 - 0.01))
    fork = Vector((0, yf - 0.32, z0 + 0.15))
    mb.add(nh.tube([root, root.lerp(fork, 0.5) + Vector((0, 0, 0.012)), fork], [0.030, 0.022, 0.017], sides=8),
           s.shell)
    d = Vector((0, -1.0, 0.30)).normalized()
    for k in (-1, 0, 1):
        p0 = fork + Vector((k * 0.008, 0, 0))
        pts = [p0, p0 + d * 0.06 + Vector((k * 0.035, 0, 0)), p0 + d * 0.16 + Vector((k * 0.055, 0, 0)),
               p0 + d * 0.30 + Vector((k * 0.060, 0, 0)), p0 + d * 0.40 + Vector((k * 0.058, 0, 0))]
        mb.add(nh.tube(pts, [0.013, 0.011, 0.016, 0.014, 0.0], sides=6), s.shell_light)
    for sx in (-1, 1):
        ex, ey = body.eyes()[0 if sx < 0 else 1]
        z = body.height(ex, ey) + 0.05
        mb.add(tri.spine((ex, ey, z - 0.02), (ex + sx * 0.04, ey + 0.07, z + 0.21), 0.016,
                         bend=(sx * 0.015, -0.025, 0.01)), s.shell)
        # genal spine from the hind corner of the cephalon, curving back along the thorax
        yb = body.y_ceph - 0.04
        w = body.half_width(yb)
        mb.add(tri.spine((sx * (w - 0.02), yb, 0.0), (sx * (w + 0.03), body.y_ceph + 0.34, -0.05), 0.022,
                         bend=(sx * 0.05, 0, 0.01)), s.shell)
        # pleural spines
        for k in range(s.segments):
            y = body.y_ceph + body.seg * (k + 0.5)
            w = body.half_width(y)
            L = 0.16 + 0.08 * k / (s.segments - 1)
            mb.add(tri.spine((sx * (w - 0.03), y, -0.004), (sx * (w + 0.13 - 0.03 * k / s.segments), y + L, -0.07),
                             0.013, bend=(sx * 0.05, -0.03, 0.01)), s.shell)
        # pygidial spines
        for k in range(4):
            t = (k + 0.5) / 4
            y = body.y_pyg + (body.y_back - body.y_pyg) * t * 0.8
            w = body.half_width(y)
            mb.add(tri.spine((sx * (w * 0.85), y, -0.004), (sx * (w * 0.6 + 0.08 - 0.02 * k), y + 0.24, -0.07), 0.013,
                             bend=(sx * 0.03, -0.01, 0.0)), s.shell)


if __name__ == "__main__":
    nh.run(lambda: tri.build(SPEC, extras), "Walliserops", views=((30, 40), (0, 85), (-90, 12), (150, 30)))
