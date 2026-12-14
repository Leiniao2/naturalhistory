"""
Procedural Hoplophoneus primaevus (a nimravid "false sabre-tooth", North America,
early Oligocene, ~33-30 Ma) for map colonies. Built with nh_sabretooth.py.

Nimravids were cat-like carnivores that evolved sabre teeth independently of the
true cats. Hoplophoneus was leopard-sized but lower and longer-bodied, with short
powerful legs, a long tail, a short face, long flattened upper canines and a
bony flange on the lower jaw that sheathed them. Coat: tawny with faint dark spots
(unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hoplophoneus_primaevus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HoplophoneusPrimaevus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_face_post as fp  # noqa: E402
import nh_sabretooth as st  # noqa: E402

SPEC = st.Spec(
    name="HoplophoneusPrimaevus",
    withers=0.70, croup=0.68, length=1.18, girth=0.82,
    fore=0.95, hind=0.88, paw=0.85, neck=0.85, head=1.0,
    sabre=0.17, sabre_depth=0.022, sabre_flat=0.36,
    tail=((0, 0.0, 0.0), (0, 0.16, -0.07), (0, 0.32, -0.2), (0, 0.44, -0.38), (0, 0.5, -0.52)),
    tail_r=(0.045, 0.04, 0.036, 0.032, 0.028),
    coat=(0.62, 0.47, 0.30), coat_dark=(0.44, 0.32, 0.19), pale=(0.86, 0.79, 0.64),
    spot=(0.32, 0.23, 0.14), spots=0.35, tail_tip=0.5,
)


# Face (2026-12 face rework, nh_face_post; nh_sabretooth is untouched), model units after the
# build (head origin ~ (0, -0.857, 0.716)). Restorations (Knight; Hoplophoneus mentalis head) and
# the closest living look-alike, a clouded leopard / cougar: a cat face with forward-set amber
# eyes in orbits under a brow, modest whisker pads (the builder's balloon pads are pushed in), a
# triangular nose leather with side nostrils at the end of the muzzle, and rounded cupped ears
# set low on the skull. The bead eyes and the old nose blob are dropped.
FACE = dict(
    drop=[((0.079, -0.969, 0.741), 0.045), ((0.0, -1.106, 0.719), 0.04)],
    sculpt=[((0.05, -1.065, 0.62), (0.065, 0.065, 0.075), -0.04),                 # slimmer whisker pads
            ((0.112, -0.827, 0.816), (0.05, 0.04, 0.045), -0.03),               # old round ear blobs
            ((0.115, -0.92, 0.66), (0.085, 0.095, 0.07), -0.045),                # bulbous cheek balls -> zygomatic line
            ((0.0, -1.1, 0.705), (0.03, 0.016, 0.022), 0.006)],                 # nose leather mound
    eye=dict(at=(0.075, -0.975, 0.745), out=(0.6, -1, 0.15), r=0.027, sink=0.45, lid=0.12, upper=0.45, brow=0.5, bulge=0.2,
             iris=(0.62, 0.46, 0.16), pupil=0.32, skin=(0.62, 0.47, 0.30)),
    nostrils=dict(at=(0.013, -1.108, 0.698), out=(0.6, -1, -0.1), r=0.0075, depth=0.8),
    paint=[((0.0, -1.105, 0.705), (0.032, 0.022, 0.024), (0.24, 0.14, 0.13)),
           ((0.045, -1.06, 0.66), (0.05, 0.05, 0.03), (0.62, 0.47, 0.30), 0.6)],   # tan upper pads
    ears=[dict(base=(0.1, -0.84, 0.80), up=(0.5, 0.2, 1), open=(1, -0.6, 0.1), length=0.07, width=0.028,
               cup=0.55, shape="round", coat=(0.44, 0.32, 0.19), inner=(0.85, 0.75, 0.60))],
)
fp.hook(FACE)

if __name__ == "__main__":
    st.main(SPEC, ground=(0.40, 0.44, 0.28))
