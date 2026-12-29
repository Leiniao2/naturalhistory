"""
Procedural Llanocetus denticrenatus (latest Eocene, ~34 Ma, La Meseta Formation, Seymour Island,
Antarctica) for map colonies. One of the oldest mysticetes and already huge: the juvenile holotype
was ~8 m long. A long (~0.25 of the body), broad, flat rostrum carrying widely spaced, palmate
(notched, crabeater-seal-like) teeth with thick enamel and wide gaps between them; probably a
suction feeder that also bit larger prey, without baleen (Fordyce & Marx 2018). Robust, minke-like
body, a small dorsal fin, short flippers and flukes (soft parts inferred from living mysticetes).

Built with the archaic-mysticete loft in aetiocetus_weltoni.py (MystiSpec / build).
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/llanocetus_denticrenatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LlanocetusDenticrenatus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aetiocetus_weltoni as aw  # noqa: E402

SPEC = aw.MystiSpec(
    name="LlanocetusDenticrenatus",
    # skull ~2 m on an ~8 m animal (0.25 TL), rostrum ~0.65 of the skull, broad and flat; depth ~0.2 TL
    half_w=[(-1.0, 0.030), (-0.985, 0.050), (-0.95, 0.066), (-0.88, 0.080), (-0.80, 0.090), (-0.72, 0.100),
            (-0.64, 0.110), (-0.56, 0.124), (-0.46, 0.142), (-0.30, 0.160), (-0.10, 0.166), (0.10, 0.150),
            (0.30, 0.112), (0.45, 0.078), (0.60, 0.046), (0.72, 0.029), (0.80, 0.023)],
    half_ht=[(-1.0, 0.012), (-0.985, 0.022), (-0.95, 0.030), (-0.88, 0.040), (-0.80, 0.052), (-0.72, 0.068),
             (-0.64, 0.088), (-0.56, 0.108), (-0.46, 0.132), (-0.30, 0.168), (-0.10, 0.180), (0.10, 0.166),
             (0.30, 0.132), (0.45, 0.098), (0.60, 0.066), (0.72, 0.046), (0.80, 0.030)],
    half_hb=[(-1.0, 0.014), (-0.985, 0.026), (-0.95, 0.036), (-0.88, 0.048), (-0.80, 0.062), (-0.72, 0.080),
             (-0.64, 0.100), (-0.56, 0.122), (-0.46, 0.150), (-0.30, 0.188), (-0.10, 0.190), (0.10, 0.166),
             (0.30, 0.122), (0.45, 0.084), (0.60, 0.054), (0.72, 0.037), (0.80, 0.026)],
    center_z=[(-1.0, -0.030), (-0.84, -0.026), (-0.64, -0.016), (-0.46, -0.006), (-0.2, 0.0), (0.8, 0.0)],
    head_y=-0.50, flat_top=1.3, flat_bot=0.4,
    gape=[(-1.0, -0.06), (-0.95, -0.18), (-0.86, -0.24), (-0.74, -0.26), (-0.66, -0.22), (-0.64, -0.14)],
    corner_y=-0.64, groove=0.18, lip_flare=0.02,
    eye=(-0.62, 0.0, 0.0115),
    blow=(-0.72, 0.012, 0.026),
    neck_dip=0.004,
    # 3 incisors + canine + 4 premolars + 2 molars per side, widely spaced, small palmate notched crowns
    teeth=[dict(n=4, y0=-0.985, y1=-0.88, len=0.020, taper=(0.9, 1.1), shape="cone", splay=0.08, rake=0.35, sink=0.15),
           dict(n=6, y0=-0.84, y1=-0.68, len=0.024, taper=(1.1, 0.8), shape="blade", cusps=4, width=0.011,
                splay=0.08, rake=0.05, sink=0.1),
           dict(n=4, y0=-0.98, y1=-0.875, len=0.017, taper=(0.9, 1.1), shape="cone", splay=0.08, rake=0.35, sink=0.15,
                lower=True),
           dict(n=6, y0=-0.83, y1=-0.67, len=0.020, taper=(1.1, 0.8), shape="blade", cusps=4, width=0.010,
                splay=-0.15, rake=0.05, sink=0.5, lower=True)],
    flipper=dict(y0=-0.48, y1=-0.39, tip=(-0.43, 0.21), droop=36, sweep=0.95, lead=0.12, trail=0.09, thick=0.036, root=0.72),
    fluke=dict(span=0.27, y0=0.71, tip_y=0.955, back_y=0.93, sweep=-0.04, trail=-0.07, thick=0.042),
    dorsal=dict(y0=0.16, y1=0.32, h=0.045, apex_y=0.29, hook=0.12),
    back=(0.20, 0.22, 0.26), flank=(0.40, 0.42, 0.46), belly=(0.76, 0.76, 0.74), mottle=0.3, cape=0.3, belly_line=-0.35,
    max_tris=14000,
)

if __name__ == "__main__":
    aw.main(SPEC)
