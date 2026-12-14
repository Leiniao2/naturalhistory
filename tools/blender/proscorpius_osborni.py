"""
Procedural Proscorpius osborni (Late Silurian scorpion from the Bertie Group of New
York, about 4 cm long) for map colonies (Swim style; it may have lived in water).

Scorpion body plan: a squarish carapace with a median eye tubercle and tiny lateral
eye clusters, a pair of stout pedipalps ending in pincers, four pairs of walking legs,
a seven-segmented mesosoma and a narrow five-segmented metasoma curled up over the
back ending in a bulbous telson with a curved sting. Dark glossy brown. Built with
nh_sil_eurypterid.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/proscorpius_osborni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProscorpiusOsborni.fbx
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
    name="ProscorpiusOsborni",
    y_front=-0.58, y_pro=-0.30, pro_wf=0.13, pro_wb=0.17, pro_round=0.08, pro_h=0.05,
    pre_len=0.50, pre_w=[0.165, 0.175, 0.18, 0.18, 0.175, 0.16, 0.12], pre_h=0.06,
    post_len=0.62, post_w=[0.07, 0.066, 0.063, 0.060, 0.060], post_round=0.95,
    curl=165, curl_start=0.0, telson="sting", telson_len=0.14, telson_w=0.06,
    eye="tubercle", eye_y=0.35, eye_size=1.1, chelicera="small", pedipalp=0.42,
    legs=[L(0.30, 0.36, -30, 0, 0, 0.018), L(0.50, 0.40, -8, 0, 0, 0.019),
          L(0.70, 0.44, 14, 0, 0, 0.020), L(0.90, 0.48, 36, 0, 0, 0.021)],
    shell=(0.30, 0.20, 0.11), shell_dark=(0.14, 0.09, 0.05), rim=(0.52, 0.38, 0.22),
    under=(0.55, 0.42, 0.26), leg=(0.42, 0.30, 0.16), leg_dark=(0.26, 0.17, 0.09),
)



def chelicerae(mb, b):
    """Small chelicerae plus pedipalps held out to the sides and forward with the elbow
    out, as in living scorpions (pattern from brontoscorpio_anglicus.py)."""
    s = b.s
    P = s.pedipalp
    for k in (-1, 1):
        p = Vector((k * 0.022, s.y_front - 0.005, -0.010))
        mb.add(nh.tube([p + Vector((0, 0.03, 0)), p, p + Vector((k * 0.005, -0.03, -0.005))],
                       [0.014, 0.012, 0.0], sides=6), s.leg_dark)
        base = Vector((k * 0.06, s.y_front + 0.06, -0.01))
        j1 = base + Vector((k * P * 0.62, -P * 0.08, 0.02))      # femur out sideways
        j2 = j1 + Vector((-k * P * 0.08, -P * 0.48, 0.02))        # patella forward
        eu.pincer(mb, s, k, base, j1, j2, P * 1.9, P * 0.55, 0, palm_col=s.shell)


eu.chelicerae = chelicerae


def extras(mb):
    s = SPEC
    P = s.pedipalp
    for k in (1, -1):   # slender, slightly swollen chela hands
        base = Vector((k * 0.06, s.y_front + 0.06, -0.01))
        j2 = base + Vector((k * P * 0.54, -P * 0.56, 0.04))
        mb.add(nh.uv_ellipsoid(tuple(j2 + Vector((0, -P * 0.16, 0))), (0.042, 0.085, 0.032), 14, 8),
               lambda co, n: nh.lerp(s.shell, s.rim, 0.35 * max(0.0, n.z)))


if __name__ == "__main__":
    nh.run(lambda: sx.with_extras(lambda: eu.build(SPEC), extras), SPEC.name, **eu.VIEWS)
