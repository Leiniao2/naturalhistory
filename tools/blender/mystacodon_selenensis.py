"""
Procedural Mystacodon selenensis (late Eocene, ~36.4 Ma, Yumaque Member of the Paracas Formation,
Pisco Basin, Peru) for map colonies. The oldest known mysticete (Lambert et al. 2017): a ~3.75-4 m
toothed whale with a dorsoventrally flattened, broad rostrum (a bigger mouth for suction feeding on
small sea-floor prey; glossowear on the teeth), basilosaurid-like serrated cheek teeth and conical
front teeth, the nostrils set further back than in archaeocetes, and a pelvis that still had a hip
socket - so tiny external hind limbs are shown as small nubs behind the navel (inferred). Body,
flippers, flukes and dorsal fin inferred from basilosaurids and early mysticete restorations.

Built with the archaic-mysticete loft in aetiocetus_weltoni.py (MystiSpec / build).
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/mystacodon_selenensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MystacodonSelenensis.fbx
"""

import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import aetiocetus_weltoni as aw  # noqa: E402


def hind_nubs(s, B, parts):
    """Vestigial hind limbs: two small flattened flipper nubs low on the belly behind the navel (the
    pelvis kept a hip socket, Lambert et al. 2017; external size inferred, ~3% of the body)."""
    y = 0.30
    for sx in (-1, 1):
        root = Vector((sx * B.w(y) * 0.35, y, B.zc(y) - B.hb(y) * 0.88))
        tip = root + Vector((sx * 0.018, 0.045, -0.012))
        parts.add(nh.tube([tuple(root), tuple(root.lerp(tip, 0.5)), tuple(tip)], [0.012, 0.010, 0.004], sides=8,
                          scale_xy=(1.0, 0.45)), (0.5, 0.5, 0.5))


SPEC = aw.MystiSpec(
    name="MystacodonSelenensis",
    # skull ~0.21 TL with a long, flat, broad rostrum; dolphin-like body, depth ~0.18 TL
    half_w=[(-1.0, 0.022), (-0.985, 0.040), (-0.95, 0.054), (-0.88, 0.066), (-0.80, 0.078), (-0.72, 0.092),
            (-0.64, 0.104), (-0.56, 0.114), (-0.45, 0.132), (-0.30, 0.148), (-0.10, 0.152), (0.10, 0.138),
            (0.30, 0.106), (0.45, 0.074), (0.60, 0.044), (0.72, 0.028), (0.80, 0.022)],
    half_ht=[(-1.0, 0.012), (-0.985, 0.021), (-0.95, 0.029), (-0.88, 0.039), (-0.80, 0.051), (-0.72, 0.066),
             (-0.64, 0.082), (-0.56, 0.100), (-0.45, 0.124), (-0.30, 0.152), (-0.10, 0.162), (0.10, 0.152),
             (0.30, 0.122), (0.45, 0.090), (0.60, 0.062), (0.72, 0.044), (0.80, 0.030)],
    half_hb=[(-1.0, 0.014), (-0.985, 0.025), (-0.95, 0.034), (-0.88, 0.045), (-0.80, 0.057), (-0.72, 0.073),
             (-0.64, 0.088), (-0.56, 0.110), (-0.45, 0.138), (-0.30, 0.168), (-0.10, 0.170), (0.10, 0.152),
             (0.30, 0.114), (0.45, 0.080), (0.60, 0.050), (0.72, 0.036), (0.80, 0.026)],
    center_z=[(-1.0, -0.036), (-0.88, -0.032), (-0.72, -0.022), (-0.5, -0.008), (-0.2, 0.0), (0.8, 0.0)],
    head_y=-0.58, flat_top=1.6, flat_bot=0.6,
    gape=[(-1.0, -0.04), (-0.95, -0.12), (-0.86, -0.18), (-0.78, -0.20), (-0.74, -0.14)],
    corner_y=-0.74, groove=0.18, lip_flare=0.0,
    eye=(-0.715, 0.10, 0.0125),
    blow=(-0.80, 0.011, 0.024),
    neck_dip=0.004,
    teeth=[dict(n=4, y0=-0.985, y1=-0.90, len=0.020, taper=(1.0, 1.1), shape="cone", splay=0.06, rake=0.35, sink=0.12),
           dict(n=5, y0=-0.87, y1=-0.76, len=0.024, taper=(1.1, 0.8), shape="blade", cusps=5, width=0.012,
                splay=0.06, rake=0.0, sink=0.1),
           dict(n=4, y0=-0.98, y1=-0.895, len=0.017, taper=(1.0, 1.1), shape="cone", splay=0.06, rake=0.35, sink=0.12,
                lower=True)],
    flipper=dict(y0=-0.54, y1=-0.45, tip=(-0.49, 0.21), droop=36, sweep=0.95, lead=0.13, trail=0.10, thick=0.036, root=0.72),
    fluke=dict(span=0.25, y0=0.71, tip_y=0.955, back_y=0.93, sweep=-0.04, trail=-0.07, thick=0.040),
    dorsal=dict(y0=0.10, y1=0.28, h=0.060, apex_y=0.25, hook=0.12),
    back=(0.28, 0.29, 0.32), flank=(0.48, 0.49, 0.52), belly=(0.80, 0.80, 0.78), mottle=0.35, cape=0.3, belly_line=-0.3,
    max_tris=12000,
    extra_parts=hind_nubs,
)

if __name__ == "__main__":
    aw.main(SPEC)
