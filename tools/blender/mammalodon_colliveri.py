"""
Procedural Mammalodon colliveri (late Oligocene, ~25.7-23.9 Ma, Jan Juc Formation, Victoria,
Australia) for map colonies. A ~3 m toothed stem mysticete (Mammalodontidae), close to Janjucetus:
a very short, blunt, rounded snout (the rostrum under half of the skull; Commons skull drawing),
a long braincase, small spaced, serrated, double-rooted teeth along the front, and a robust body.
Proposed as a bottom suction feeder sucking up small animals from the sea floor (Fitzgerald 2010).
Body, fins and colour inferred from Janjucetus restorations and living mysticetes.

Built with the archaic-mysticete loft in aetiocetus_weltoni.py (MystiSpec / build).
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/mammalodon_colliveri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MammalodonColliveri.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aetiocetus_weltoni as aw  # noqa: E402

SPEC = aw.MystiSpec(
    name="MammalodonColliveri",
    # skull ~0.18 TL with the blunt rostrum <0.45 of it: eye ~0.09 TL behind the snout; depth ~0.21 TL
    half_w=[(-1.0, 0.040), (-0.99, 0.056), (-0.97, 0.068), (-0.93, 0.080), (-0.88, 0.092), (-0.82, 0.104),
            (-0.74, 0.116), (-0.64, 0.126), (-0.50, 0.148), (-0.30, 0.166), (-0.08, 0.168), (0.12, 0.148),
            (0.30, 0.112), (0.45, 0.076), (0.60, 0.045), (0.72, 0.028), (0.80, 0.022)],
    half_ht=[(-1.0, 0.026), (-0.99, 0.038), (-0.97, 0.048), (-0.93, 0.060), (-0.88, 0.072), (-0.82, 0.086),
             (-0.74, 0.102), (-0.64, 0.120), (-0.50, 0.150), (-0.30, 0.184), (-0.08, 0.194), (0.12, 0.176),
             (0.30, 0.138), (0.45, 0.100), (0.60, 0.066), (0.72, 0.046), (0.80, 0.030)],
    half_hb=[(-1.0, 0.028), (-0.99, 0.042), (-0.97, 0.054), (-0.93, 0.068), (-0.88, 0.080), (-0.82, 0.094),
             (-0.74, 0.110), (-0.64, 0.130), (-0.50, 0.168), (-0.30, 0.214), (-0.08, 0.210), (0.12, 0.172),
             (0.30, 0.122), (0.45, 0.082), (0.60, 0.052), (0.72, 0.036), (0.80, 0.026)],
    center_z=[(-1.0, -0.040), (-0.88, -0.034), (-0.74, -0.024), (-0.50, -0.010), (-0.2, 0.0), (0.8, 0.0)],
    head_y=-0.64, flat_top=0.5, flat_bot=0.3,
    gape=[(-1.0, -0.12), (-0.97, -0.24), (-0.92, -0.28), (-0.86, -0.26), (-0.83, -0.18)],
    corner_y=-0.83, groove=0.18, lip_flare=0.03,
    eye=(-0.81, 0.10, 0.0145),
    brow=0.005,
    blow=(-0.88, 0.011, 0.022),
    neck_dip=0.004,
    # small, spaced, serrated cheek teeth and short front teeth, just showing at the lips
    teeth=[dict(n=3, y0=-0.99, y1=-0.95, len=0.016, taper=(1.0, 1.1), shape="cone", splay=0.05, rake=0.3, sink=0.2),
           dict(n=4, y0=-0.925, y1=-0.85, len=0.016, taper=(1.0, 0.8), shape="blade", cusps=3, width=0.008,
                splay=0.05, rake=0.05, sink=0.2),
           dict(n=3, y0=-0.985, y1=-0.945, len=0.014, taper=(1.0, 1.1), shape="cone", splay=0.05, rake=0.3, sink=0.2,
                lower=True)],
    flipper=dict(y0=-0.50, y1=-0.40, tip=(-0.44, 0.22), droop=38, sweep=0.95, lead=0.13, trail=0.10, thick=0.038, root=0.72),
    fluke=dict(span=0.27, y0=0.71, tip_y=0.955, back_y=0.93, sweep=-0.04, trail=-0.07, thick=0.042),
    dorsal=dict(y0=0.12, y1=0.30, h=0.070, apex_y=0.26, hook=0.13),
    back=(0.32, 0.32, 0.33), flank=(0.52, 0.52, 0.53), belly=(0.80, 0.80, 0.78), mottle=0.3, cape=0.25, belly_line=-0.3,
    max_tris=12000,
)

if __name__ == "__main__":
    aw.main(SPEC)
