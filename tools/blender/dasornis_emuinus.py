"""
Procedural Dasornis emuinus (London Clay, Isle of Sheppey, early Eocene, ~51-50 Ma) gliding,
wings spread flat: a giant pelagornithid ("bony-toothed bird") with a wingspan of about 5 m
(Mayr 2008; Wikipedia: "in excess of 5 m"), head and bill ~45 cm, eye socket 55 mm.

Known from a skull without the bill tip and isolated bones; the body, wing and bill shape follow
the better-known pelagornithids (Pelagornis mounts, Ksepka 2014 top-view silhouette): long,
very narrow albatross-like wings, small body, long neck, a big head with a long straight bill
lined with bony pseudo-teeth. Dasornis differs only in skull details, so the lofted aerofoil
wings, body and bill come from pelagornis_chilensis.py, with Dasornis' own (inferred) colours:
a dark grey-brown back and upperwing, pale head and underside and a yellowish bill.

Usage:
  blender --background --python tools/blender/dasornis_emuinus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DasornisEmuinus.fbx
Faces -Y, pivot at the body centre (flier).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import pelagornis_chilensis as P  # noqa: E402

# Dasornis' colours (inferred): browner darks than the Pelagornis model, a yellowish bill
P.WHITE = (0.86, 0.85, 0.81)
P.WHITE_SHADE = (0.74, 0.73, 0.69)
P.GREY = (0.40, 0.36, 0.32)
P.DARK = (0.17, 0.14, 0.12)
P.DARK_EDGE = (0.25, 0.21, 0.18)
P.BILL = (0.82, 0.68, 0.40)
P.BILL_TIP = (0.56, 0.44, 0.28)

NAME = "DasornisEmuinus"


def build():
    obj = P.build()
    obj.name = NAME
    obj.data.name = NAME
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.45, 0.58, 0.70),
           views=((35, 25), (20, 70), (0, 89), (180, -35)))
