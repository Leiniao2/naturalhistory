"""
Procedural Brontoscorpio anglicus (a giant Late Silurian scorpion from Shropshire,
England, estimated at about 90 cm long from one huge pincer finger) for map colonies
(Swim style: like other early scorpions it probably still lived in water).

A heavy, dark scorpion: broad, low carapace with a central eye tubercle, massive,
swollen pedipalp pincers, four pairs of stout walking legs, a broad seven-segment
preabdomen and a thick five-segment tail curled up over the back ending in a big bulb
and curved sting. Built with nh_sil_eurypterid.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/brontoscorpio_anglicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BrontoscorpioAnglicus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sil_eurypterid as eu  # noqa: E402
import nh_sil_extra as sx  # noqa: E402
from mathutils import Vector  # noqa: E402

L = eu.LegSpec
SPEC = eu.Spec(
    name="BrontoscorpioAnglicus",
    y_front=-0.55, y_pro=-0.28, pro_wf=0.14, pro_wb=0.19, pro_round=0.10, pro_h=0.055,
    pre_len=0.52, pre_w=[0.19, 0.205, 0.21, 0.21, 0.20, 0.18, 0.13], pre_h=0.065,
    post_len=0.58, post_w=[0.085, 0.082, 0.080, 0.078, 0.078], post_round=0.95,
    curl=115, curl_start=0.15, telson="sting", telson_len=0.18, telson_w=0.085,
    eye="tubercle", eye_y=0.40, eye_size=1.3, chelicera="small", pedipalp=0.42,
    legs=[L(0.30, 0.32, -25, 1, 0.02, 0.026), L(0.50, 0.35, -5, 1, 0.02, 0.027),
          L(0.70, 0.38, 15, 1, 0.02, 0.028), L(0.90, 0.40, 35, 1, 0.02, 0.029)],
    shell=(0.20, 0.15, 0.10), shell_dark=(0.09, 0.07, 0.05), rim=(0.42, 0.32, 0.20),
    under=(0.46, 0.36, 0.24), leg=(0.32, 0.24, 0.15), leg_dark=(0.16, 0.12, 0.08), tubercles=0.35,
)



def chelicerae(mb, b):
    """Small chelicerae plus long pedipalps held out to the sides and forward, ending in a
    big chela with long, curved fingers (Praearcturus pedipalp chela up to 16 cm; Jun 2026
    reconstruction)."""
    s = b.s
    P = s.pedipalp
    for k in (-1, 1):
        p = Vector((k * 0.025, s.y_front - 0.005, -0.012))
        mb.add(nh.tube([p + Vector((0, 0.03, 0)), p, p + Vector((k * 0.005, -0.035, -0.005))],
                       [0.016, 0.014, 0.0], sides=6), s.leg_dark)
        base = Vector((k * 0.07, s.y_front + 0.06, -0.01))
        j1 = base + Vector((k * P * 0.62, -P * 0.08, 0.02))      # femur out sideways
        j2 = j1 + Vector((-k * P * 0.08, -P * 0.48, 0.02))        # patella forward
        eu.pincer(mb, s, k, base, j1, j2, P * 2.0, P * 0.62, 0, palm_col=s.shell)


eu.chelicerae = chelicerae


def extras(mb):
    s = SPEC
    b = eu.Body(s)
    # swollen chela hands
    P = s.pedipalp
    for k in (1, -1):
        base = Vector((k * 0.07, s.y_front + 0.06, -0.01))
        j2 = base + Vector((k * P * 0.54, -P * 0.56, 0.04))
        mb.add(nh.uv_ellipsoid(tuple(j2 + Vector((0, -P * 0.16, 0))), (0.06, 0.10, 0.045), 14, 8),
               lambda co, n: nh.lerp(s.shell, s.rim, 0.35 * max(0.0, n.z)))
    # mesosomal epimera: flat, backward-pointing lateral lobes on each tergite
    n = len(s.pre_w)
    seg = s.pre_len / n
    for i, w in enumerate(s.pre_w[:-1]):
        y0 = s.y_pro + seg * i + seg * 0.15
        y1 = s.y_pro + seg * (i + 1)
        L = 0.05 + 0.012 * i
        for k in (1, -1):
            out = [(k * (w - 0.02), y0, 0.0), (k * (w + 0.018), y0 + seg * 0.25, 0.0),
                   (k * (w + 0.03), y1 + L * 0.6, 0.0), (k * (w - 0.01), y1 - 0.01, 0.0)]
            if k < 0:
                out.reverse()
            mb.add(nh.flat_panel(out, thickness=0.012),
                   lambda co, nn: nh.lerp(s.shell, s.rim, 0.5) if nn.z > -0.3 else s.under, smooth=False)


if __name__ == "__main__":
    nh.run(lambda: sx.with_extras(lambda: eu.build(SPEC), extras), SPEC.name, **eu.VIEWS)
