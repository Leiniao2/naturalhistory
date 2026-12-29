"""
Procedural Palaeochiropteryx tupaiodon (middle Eocene, ~47 Ma, Messel pit,
Germany) in flight, wings spread, for map colonies.

A small bat with a wingspan of about 30 cm, among the commonest fossils at
Messel, where whole skeletons with wing membranes and stomach contents of moths
and caddisflies are preserved. Its short, broad wings suit slow, agile flight
low over the lake shore and under the forest canopy, and its ear bones show it
echolocated. Fossil melanosomes indicate a reddish-brown fur.
Built with the bat builder in pteropus_vampyrus.py (build_bat) and the Myotis-type face details
of icaronycteris_index.py (myotis_extra: tragus); short, broad, low-aspect wings with a wide chord,
a clawed index finger, and a moderate tail enclosed in the tail membrane (Messel fossils: the
uropatagium is preserved round the tail). Replaces the old nh_pal_bat + nh_face_post version.
Faces -Y, pivot at the body centre (Swarm).

Usage:
  blender --background --python tools/blender/palaeochiropteryx_tupaiodon.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PalaeochiropteryxTupaiodon.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import pteropus_vampyrus as pv  # noqa: E402
import icaronycteris_index as ica  # noqa: E402

SPEC = pv.BatSpec(
    name="PalaeochiropteryxTupaiodon",
    # reddish-brown fur (phaeomelanin-dominated melanosomes, Colleary et al. 2015), paler below
    body=(0.50, 0.29, 0.17), belly=(0.66, 0.46, 0.32), mantle=(0.50, 0.29, 0.17), mantle_amt=0.0,
    head=(0.52, 0.31, 0.18), membrane=(0.28, 0.18, 0.13), bone=(0.24, 0.15, 0.11), nose=(0.32, 0.20, 0.16),
    ear_col=(0.30, 0.19, 0.14), iris=(0.03, 0.02, 0.02),
    # simple-nosed, Myotis-like head (no nose leaf): short muzzle with lip glands, small eyes back
    # by the ear base, rounded ears of moderate size (enlarged cochlea: an echolocator)
    head_c=(0.0, -0.146, 0.016), head_r=(0.034, 0.035, 0.031),
    muzzle_len=0.026, muzzle_r=(0.018, 0.0065), muzzle_drop=0.009, lip_pads=0.75, cheeks=0.7,
    eye_r=0.0046, eye_at=(0.019, -0.022, 0.009), eye_out=(0.75, -0.55, 0.32),
    ear_len=0.044, ear_w=0.019, ear_at=(0.022, 0.000, 0.021), ear_lean=(0.55, 0.30, 1.0), ear_round=0.9,
    chest=(0.060, 0.088, 0.054), rump=(0.048, 0.084, 0.042),
    # short, broad wings (low aspect ratio, slow manoeuvring flight under the canopy): span/head-body
    # ~4.4, the chord deeper than Icaronycteris'
    edges=((0.085, -0.085), (0.27, -0.035), (0.42, -0.135), (0.80, -0.03), (0.68, 0.25), (0.48, 0.34), (0.13, 0.21)),
    tail=0.04, tail_membrane=True, finger_claws=1, leg_scale=1.05,
    extra=ica.myotis_extra(tail_len=0.0),
)

if __name__ == "__main__":
    nh.run(lambda: pv.build_bat(SPEC), SPEC.name, background=(0.10, 0.14, 0.20), views=((0, 70), (35, 25), (180, 40)))
