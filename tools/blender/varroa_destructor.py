"""
Procedural Varroa mite (Varroa destructor), an adult female clinging to a honey bee, for
map colonies (the mite only, no bee).

A tiny, flattened, reddish-brown disc, noticeably broader than it is long (almost
crab-shaped), so it can wedge itself between the overlapping plates of a honey bee's
abdomen out of reach of grooming. Eight short, stout legs splay out from the front
half of the body; the first pair, held forward, carries sensory organs that pick up
the bee's scent. A short gnathosoma with piercing chelicerae at the front. It feeds
by sucking fat body tissue from bee pupae and adults and spreads deformed wing virus
through a colony as it moves from bee to bee and from cell to cell.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/varroa_destructor.py -- [--render out.png]

Output: Assets/Resources/Models/Species/VarroaMite.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_acari as acari  # noqa: E402

BODY = (0.56, 0.22, 0.12)          # reddish-brown sclerotised cuticle
BELLY = (0.42, 0.16, 0.09)
SHIELD = (0.62, 0.26, 0.14)
LEG = (0.54, 0.24, 0.13)
MOUTH = (0.40, 0.17, 0.10)
SETA = (0.70, 0.55, 0.40)

ROWS = ((-0.60, 4, 0.30), (-0.30, 4, 0.45), (0.0, 4, 0.5), (0.35, 4, 0.45), (0.70, 3, 0.3))

SPEC = acari.Spec(
    name="VarroaMite", kind="mite",
    # much broader than long, strongly flattened: the classic crab-like Varroa outline
    length=0.34, width=0.46, height=0.075, belly=0.03, rim=0.016, egg=0.10, hump=0.05, clearance=0.05,
    body_color=BODY, belly_color=BELLY, gloss=0.5,
    scutum=(0.0, 0.92, 0.80, 0.30), scutum_color=SHIELD, scutum_lift=0.003,
    basis_len=0.035, basis_w=0.06, basis_h=0.028, hypo_len=0.045, palp_len=0.05, palp_w=0.009,
    mouth_color=MOUTH,
    leg_y=(-0.58, -0.30, 0.0, 0.32), leg_angle=(30, 66, 108, 150), leg_len=(0.34, 0.30, 0.30, 0.32),
    leg_r=0.0105, knee=0.12, leg1_raised=0.08,
    leg_color=LEG, leg_joint=(0.70, 0.60, 0.46), claw_color=(0.30, 0.12, 0.07), leg_setae=0,
    setae=ROWS, seta_len=0.03, seta_r=0.0028, seta_color=SETA,
)


def build():
    mb, info = acari.build(SPEC, pose="walk")
    obj = mb.to_object("VarroaMite", roughness=0.35)
    zmin = min(v.co.z for v in obj.data.vertices)
    nh.ground_to_zero(obj)
    zs = [v.co.z for v in obj.data.vertices]
    hip = info["hip_z"] - zmin
    print(f"height {max(zs):.3f}, hip {hip:.3f} -> mapHip {hip / max(zs):.2f}")
    return obj


if __name__ == "__main__":
    nh.run(build, "VarroaMite", ground=(0.30, 0.26, 0.20), views=((35, 30), (0, 70), (-90, 10)))
