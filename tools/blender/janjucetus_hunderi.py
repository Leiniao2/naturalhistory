"""
Procedural Janjucetus hunderi (late Oligocene, ~26-24 Ma, Jan Juc Formation, Victoria, Australia)
for map colonies. A ~3.5 m (bottlenose-dolphin-sized) toothed stem mysticete (Mammalodontidae): a
short, broad, triangular rostrum (not flattened or elongated like a modern baleen whale's),
unusually large eyes in huge orbits, and big, ridged, gripping teeth that get smaller toward the
back - a raptorial "grip-and-tear" hunter of large fish. Deep body (~0.22 TL), dorsal fin at ~0.62
TL, flippers ~0.12 TL, flukes (Fitzgerald 2006; J. dullardi restoration by J. Fitzgerald/Museums
Victoria; N. Tamura restoration; soft parts inferred).

Built with the archaic-mysticete loft in aetiocetus_weltoni.py (MystiSpec / build).
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/janjucetus_hunderi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/JanjucetusHunderi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aetiocetus_weltoni as aw  # noqa: E402

SPEC = aw.MystiSpec(
    name="JanjucetusHunderi",
    # measured on the J. dullardi restoration (side): eye 0.12-0.14 TL from the tip, skull ~0.18 TL, depth ~0.22 TL
    # at 0.4 TL, dorsal at 0.62 TL; short broad triangular rostrum (Melbourne holotype skull)
    half_w=[(-1.0, 0.030), (-0.985, 0.048), (-0.95, 0.063), (-0.90, 0.075), (-0.84, 0.084), (-0.76, 0.098),
            (-0.68, 0.110), (-0.60, 0.122), (-0.46, 0.150), (-0.25, 0.172), (-0.05, 0.172), (0.15, 0.150),
            (0.32, 0.112), (0.47, 0.074), (0.60, 0.044), (0.72, 0.028), (0.80, 0.022)],
    half_ht=[(-1.0, 0.020), (-0.985, 0.032), (-0.95, 0.044), (-0.90, 0.056), (-0.84, 0.068), (-0.76, 0.088),
             (-0.68, 0.106), (-0.60, 0.124), (-0.46, 0.168), (-0.25, 0.206), (-0.05, 0.210), (0.15, 0.186),
             (0.32, 0.140), (0.47, 0.100), (0.60, 0.066), (0.72, 0.046), (0.80, 0.030)],
    half_hb=[(-1.0, 0.022), (-0.985, 0.036), (-0.95, 0.050), (-0.90, 0.064), (-0.84, 0.076), (-0.76, 0.096),
             (-0.68, 0.114), (-0.60, 0.132), (-0.46, 0.190), (-0.25, 0.238), (-0.05, 0.230), (0.15, 0.180),
             (0.32, 0.122), (0.47, 0.082), (0.60, 0.052), (0.72, 0.036), (0.80, 0.026)],
    center_z=[(-1.0, -0.040), (-0.84, -0.034), (-0.68, -0.024), (-0.46, -0.010), (-0.2, 0.0), (0.8, 0.0)],
    head_y=-0.64, flat_top=0.7, flat_bot=0.3,
    gape=[(-1.0, -0.08), (-0.96, -0.20), (-0.90, -0.26), (-0.83, -0.26), (-0.785, -0.18)],
    corner_y=-0.785, groove=0.18, lip_flare=0.0,
    eye=(-0.755, 0.12, 0.0195),
    brow=0.006,
    blow=(-0.84, 0.010, 0.022),
    neck_dip=0.004,
    # large gripping teeth, biggest in front, decreasing backwards (Fitzgerald 2006)
    teeth=[dict(n=7, y0=-0.985, y1=-0.81, len=0.027, taper=(1.15, 0.55), shape="cone", splay=0.05, rake=0.25, sink=0.12),
           dict(n=7, y0=-0.978, y1=-0.80, len=0.022, taper=(1.15, 0.55), shape="cone", splay=0.05, rake=0.25, sink=0.12,
                lower=True)],
    flipper=dict(y0=-0.46, y1=-0.36, tip=(-0.40, 0.24), droop=38, sweep=0.95, lead=0.13, trail=0.10, thick=0.038, root=0.72),
    fluke=dict(span=0.27, y0=0.71, tip_y=0.955, back_y=0.93, sweep=-0.04, trail=-0.07, thick=0.042),
    dorsal=dict(y0=0.12, y1=0.32, h=0.085, apex_y=0.28, hook=0.14),
    back=(0.30, 0.31, 0.34), flank=(0.50, 0.51, 0.54), belly=(0.80, 0.80, 0.79), mottle=0.25, cape=0.25, belly_line=-0.3,
    max_tris=12000,
)

if __name__ == "__main__":
    aw.main(SPEC)
