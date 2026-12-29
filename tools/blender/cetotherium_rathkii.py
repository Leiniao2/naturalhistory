"""
Procedural Cetotherium rathkii (middle-late Miocene, Sarmatian ~12-10 Ma, Paratethys: Crimea,
Kerch, Black Sea coasts) for map colonies. A small (~4 m) cetotheriid baleen whale, toothless,
with baleen hidden inside the closed mouth: a robust, rorqual-like body with a long head
(skull ~0.26 of the body), a narrow, long-triangular rostrum (Gol'din & Startsev skull plates),
a mouth line that sags a little mid-jaw and sweeps up to the corner under the eye, the eye at
the rostrum base, paired blowholes just in front of it, short flippers, broad flukes and only
a low dorsal hump (Tamura restoration; soft parts inferred from living mysticetes).

Built with the archaic-mysticete loft in aetiocetus_weltoni.py (MystiSpec / build).
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/cetotherium_rathkii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CetotheriumRathkii.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aetiocetus_weltoni as aw  # noqa: E402

SPEC = aw.MystiSpec(
    name="CetotheriumRathkii",
    # depth ~0.19 TL, width ~0.16 TL; skull ~0.26 TL, rostrum ~0.68 of it, narrow (base ~0.3 skull length wide)
    half_w=[(-1.0, 0.018), (-0.985, 0.033), (-0.95, 0.044), (-0.88, 0.055), (-0.80, 0.067), (-0.72, 0.080),
            (-0.64, 0.094), (-0.56, 0.112), (-0.46, 0.130), (-0.30, 0.152), (-0.10, 0.160), (0.10, 0.146),
            (0.30, 0.110), (0.45, 0.076), (0.60, 0.045), (0.72, 0.028), (0.80, 0.022)],
    half_ht=[(-1.0, 0.014), (-0.985, 0.026), (-0.95, 0.036), (-0.88, 0.050), (-0.80, 0.064), (-0.72, 0.080),
             (-0.64, 0.096), (-0.56, 0.112), (-0.46, 0.130), (-0.30, 0.160), (-0.10, 0.170), (0.10, 0.160),
             (0.30, 0.128), (0.45, 0.096), (0.60, 0.066), (0.72, 0.046), (0.80, 0.030)],
    half_hb=[(-1.0, 0.014), (-0.985, 0.027), (-0.95, 0.038), (-0.88, 0.054), (-0.80, 0.070), (-0.72, 0.088),
             (-0.64, 0.102), (-0.56, 0.124), (-0.46, 0.150), (-0.30, 0.180), (-0.10, 0.180), (0.10, 0.160),
             (0.30, 0.118), (0.45, 0.082), (0.60, 0.052), (0.72, 0.036), (0.80, 0.026)],
    center_z=[(-1.0, -0.020), (-0.88, -0.018), (-0.72, -0.014), (-0.5, -0.006), (-0.2, 0.0), (0.8, 0.0)],
    head_y=-0.48, flat_top=1.1,
    gape=[(-1.0, -0.10), (-0.94, -0.24), (-0.84, -0.32), (-0.74, -0.33), (-0.68, -0.24), (-0.655, -0.12)],
    corner_y=-0.655, lip_flare=0.06,
    eye=(-0.635, -0.02, 0.0125),
    blow=(-0.70, 0.011, 0.028),
    neck_dip=0.002,
    teeth=[],
    flipper=dict(y0=-0.47, y1=-0.39, tip=(-0.42, 0.20), droop=36, sweep=0.95, lead=0.12, trail=0.09, thick=0.034, root=0.72),
    fluke=dict(span=0.27, y0=0.70, tip_y=0.95, back_y=0.93, sweep=-0.04, trail=-0.06, thick=0.042),
    dorsal=dict(y0=0.20, y1=0.34, h=0.032, apex_y=0.31, hook=0.10),
    back=(0.30, 0.33, 0.38), flank=(0.50, 0.53, 0.58), belly=(0.80, 0.81, 0.80), mottle=0.45, cape=0.3, belly_line=-0.35,
    max_tris=12000,
)

if __name__ == "__main__":
    aw.main(SPEC)
