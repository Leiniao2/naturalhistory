"""
Procedural Pachystruthio dmanisensis (Taurida Cave, Crimea, and Dmanisi, Georgia, early
Pleistocene, ~1.8-1.7 Ma) for map colonies.

A giant close relative of the ostrich, the largest bird known from the Northern
Hemisphere: standing an estimated 3.5 m tall and weighing up to 450 kg, about three times
the mass of a living ostrich. It shared the Black Sea steppe with Homo erectus, giant
hyenas, sabre-toothed cats and giant cheetahs. Like a living ostrich it had long bare legs
with only two toes, a small flat head on a long neck, and a short broad bill; far too heavy
and top-weighted to fly or to sprint at a true ostrich's pace, but with a kick heavy enough
to deter most of its Ice Age neighbours.
Reuses struthio_camelus.py's two-toed ostrich build() at giant scale. Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/pachystruthio_dmanisensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PachystruthioDmanisensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import struthio_camelus as st  # noqa: E402

SPEC = st.q.Spec(
    name="PachystruthioDmanisensis",
    hip=1.30, body=(0.47, 1.00, 0.52), body_tilt=6, leg_r=0.098,
    neck=((0, -0.78, 0.42), (0, -0.92, 1.12), (0, -0.96, 1.69)), neck_r=(0.165, 0.066, 0.058),
    head_r=0.100, beak_len=0.165, beak_h=0.044, hook=0.0, wing=0.42, tail=0.46,
    feather=(0.10, 0.095, 0.10), dark=(0.05, 0.05, 0.05), pale=(0.86, 0.84, 0.78),
    head_col=(0.70, 0.56, 0.52),
    beak_col=(0.72, 0.58, 0.48), leg_col=(0.74, 0.54, 0.50), eye_col=(0.36, 0.22, 0.10), stride=0.30,
    shag=0.03, beak_wide=2.1, eye_r=0.28, eye_lid=False, eye_ring=(0.46, 0.38, 0.38), lashes=10,
    voxel=0.022, max_tris=15000,
)

if __name__ == "__main__":
    nh.run(lambda: st.build(SPEC), SPEC.name, ground=(0.55, 0.52, 0.42))
