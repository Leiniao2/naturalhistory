"""
Procedural Coronodon havensteini (early Oligocene, ~30-28 Ma, Ashley Formation, South Carolina)
for map colonies. A ~4.9 m toothed stem mysticete (Geisler et al. 2017): a long skull (~0.23 of
the body) with a wide, straight-sided rostrum, caniniform front teeth and huge, blade-like,
multi-cusped (crown-shaped, hence the name) cheek teeth with gaps between them, thought to sieve
small prey through the interlocking cusps as well as to bite. Deep body (~0.22 TL, highest just
behind mid-length), a small dorsal fin at ~0.58 TL, short flippers and flukes (Geisler 2017
skeletal reconstruction).

Built with the archaic-mysticete loft in aetiocetus_weltoni.py (MystiSpec / build).
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/coronodon_havensteini.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CoronodonHavensteini.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aetiocetus_weltoni as aw  # noqa: E402

SPEC = aw.MystiSpec(
    name="CoronodonHavensteini",
    # measured on the Geisler et al. 2017 skeletal (side): skull 0.23 TL, depth 0.22 TL at 0.44 TL, head depth
    # at the eye 0.13 TL, tail stock 0.07 TL before the flukes, dorsal at 0.58 TL, flipper 0.12 TL
    half_w=[(-1.0, 0.020), (-0.985, 0.036), (-0.95, 0.050), (-0.88, 0.062), (-0.80, 0.072), (-0.70, 0.084),
            (-0.60, 0.100), (-0.52, 0.120), (-0.40, 0.150), (-0.20, 0.172), (0.0, 0.166), (0.20, 0.140),
            (0.40, 0.100), (0.55, 0.066), (0.68, 0.040), (0.76, 0.028), (0.80, 0.024)],
    half_ht=[(-1.0, 0.010), (-0.985, 0.019), (-0.95, 0.027), (-0.88, 0.036), (-0.80, 0.046), (-0.70, 0.064),
             (-0.60, 0.090), (-0.52, 0.118), (-0.40, 0.160), (-0.20, 0.200), (0.0, 0.206), (0.20, 0.180),
             (0.40, 0.130), (0.55, 0.092), (0.68, 0.064), (0.76, 0.046), (0.80, 0.032)],
    half_hb=[(-1.0, 0.012), (-0.985, 0.023), (-0.95, 0.032), (-0.88, 0.042), (-0.80, 0.054), (-0.70, 0.074),
             (-0.60, 0.100), (-0.52, 0.130), (-0.40, 0.180), (-0.20, 0.220), (0.0, 0.210), (0.20, 0.170),
             (0.40, 0.112), (0.55, 0.074), (0.68, 0.050), (0.76, 0.038), (0.80, 0.028)],
    center_z=[(-1.0, -0.060), (-0.80, -0.058), (-0.60, -0.045), (-0.40, -0.020), (-0.2, 0.0), (0.8, 0.0)],
    head_y=-0.54, flat_top=1.2, flat_bot=0.5,
    gape=[(-1.0, -0.05), (-0.95, -0.16), (-0.86, -0.22), (-0.74, -0.24), (-0.64, -0.22), (-0.62, -0.14)],
    corner_y=-0.62, groove=0.18, lip_flare=0.0,
    eye=(-0.60, 0.05, 0.0130),
    blow=(-0.70, 0.011, 0.026),
    neck_dip=0.004,
    # caniniform incisors and canine spaced out at the front; five big crown-shaped (5-cusped) cheek blades
    teeth=[dict(n=3, y0=-0.99, y1=-0.90, len=0.028, taper=(0.9, 1.2), shape="cone", splay=0.15, rake=0.4, sink=0.1),
           dict(n=5, y0=-0.86, y1=-0.68, len=0.036, taper=(1.1, 0.7), shape="blade", cusps=5, width=0.018,
                splay=0.10, rake=0.0, sink=0.1),
           dict(n=3, y0=-0.985, y1=-0.895, len=0.024, taper=(0.9, 1.2), shape="cone", splay=0.15, rake=0.4, sink=0.1,
                lower=True),
           dict(n=5, y0=-0.84, y1=-0.67, len=0.030, taper=(1.1, 0.7), shape="blade", cusps=5, width=0.016,
                splay=-0.15, rake=0.0, sink=0.5, lower=True)],
    flipper=dict(y0=-0.42, y1=-0.33, tip=(-0.36, 0.23), droop=38, sweep=0.95, lead=0.12, trail=0.10, thick=0.038, root=0.72),
    fluke=dict(span=0.26, y0=0.72, tip_y=0.95, back_y=0.93, sweep=-0.04, trail=-0.06, thick=0.042),
    dorsal=dict(y0=0.06, y1=0.24, h=0.065, apex_y=0.20, hook=0.14),
    back=(0.24, 0.26, 0.30), flank=(0.46, 0.48, 0.52), belly=(0.78, 0.78, 0.76), mottle=0.35, cape=0.3, belly_line=-0.35,
    max_tris=12000,
)

if __name__ == "__main__":
    aw.main(SPEC)
