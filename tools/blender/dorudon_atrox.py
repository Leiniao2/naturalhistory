"""
Procedural Dorudon atrox (late Eocene, ~40-34 Ma, Tethys Sea, best
known from Egypt's Wadi Al-Hitan) for map colonies.

A dolphin-shaped archaeocete whale about 5 m long, with a long-snouted skull and
large shearing cheek teeth, short paddle flippers, a horizontal tail fluke and
tiny vestigial hind legs. Juveniles bitten by Basilosaurus are known from the
same rocks. Colour: dark grey above, pale below (unknown). Built with nh_pal_whale.py.
Dossier: tools/dossiers/animals/dorudon_atrox.md.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/dorudon_atrox.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DorudonAtrox.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_whale as w  # noqa: E402
import nh_face_post as fp  # noqa: E402
import basilosaurus_cetoides as bc  # noqa: E402  (heterodont_teeth)

SPEC = w.Spec(
    name="DorudonAtrox",
    length=2.0, flat=0.88, head_end=0.17, teeth=0, tooth_len=0.022,   # teeth: bc.heterodont_teeth below
    # skull 0.85 m of 5 m (0.17; Uhen 2004) with a long narrow rostrum; trunk deepest over the
    # thorax ~0.35 back, depth ~0.175 of length (1-2.2 t at 5 m; mounted skeletons), long tail
    # tapering to a narrow stock and a fluke (Uhen 2004: caudally propelled swimmer)
    profile=((0.0, 0.012), (0.05, 0.03), (0.10, 0.05), (0.17, 0.09), (0.25, 0.145), (0.35, 0.175),
             (0.48, 0.17), (0.65, 0.12), (0.80, 0.07), (0.92, 0.038), (1.0, 0.025)),
    flipper=(0.28, 0.25, 0.07), hind=(0.68, 0.05, 0.012), fluke=0.23, dorsal=0.0,
    back=(0.22, 0.25, 0.30), belly=(0.78, 0.77, 0.74), eye_r=0.016,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

# Face (2026-12 face rework, nh_face_post), model units (pivot at the body centre). Archaeocete
# skull (mounts and skulls; restorations): a long narrow toothed rostrum whose top rises behind
# the slit-like nostrils (set back about a third of the way to the eyes) to a broad forehead;
# eyes high on the side of the skull under a supraorbital shelf, just above the back of the long
# gape; a deep lower jaw at the back; no external ears.
FACE = dict(
    drop=[((0.059, -0.745, 0.0106), 0.025)],
    eye=dict(at=(0.062, -0.745, 0.03), out=(1, -0.1, 0.45), r=0.010, sink=0.45, lid=0.2, brow=0.55, bulge=0.1,
             iris=(0.10, 0.08, 0.06), skin=(0.30, 0.33, 0.38)),
    sculpt=[((0.0, -0.75, 0.075), (0.05, 0.11, 0.04), 0.007, (0, 0, 1)),        # forehead rising behind the nares
            ((0.03, -0.92, 0.008), (0.02, 0.09, 0.03), -0.004, (1, 0, 0)),     # narrow rostrum
            ((0.045, -0.72, -0.075), (0.04, 0.09, 0.03), 0.006, (0.3, 0, -1))],  # deep lower jaw
    nostrils=dict(at=(0.009, -0.875, 0.042), out=(0.3, -0.2, 1), r=0.005, depth=0.9, world=True, shape=(0.45, 1.7, 0.5)),
    lip=dict(path=[(-1.04, -0.004), (-0.93, -0.012), (-0.85, -0.02), (-0.77, -0.028), (-0.70, -0.036), (-0.665, -0.042)],
             width=0.004, depth=0.004, x_min=0.004, col=(0.12, 0.12, 0.13)),
)
fp.hook(FACE)

if __name__ == "__main__":
    # heterodont teeth (Abel 1919 skull, Senckenberg mount): 3 spaced conical front teeth, then
    # broad triangular serrated cheek teeth, upper and lower interlocking
    bc.teeth_hook(FACE["lip"]["path"], n_front=3, n_cheek=5, size=0.015)
    w.main(SPEC)
