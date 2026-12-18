"""
Procedural blacklegged (deer) tick (Ixodes scapularis), an unfed adult female walking on its
eight legs, for map colonies.

(It used to be drawn questing on a grass blade, which it could not walk away from.)
Female: a glossy, dark brown-black
scutum covers the front third of an orange-red, egg-shaped body (alloscutum) with a
paler margin; long, slender capitulum (club-shaped palps either side of the hypostome)
pointing forward; eight black legs with paired claws. Like all Ixodes it has no eyes
and no festoons. The tick is scaled up from life so it reads on the
map. Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/ixodes_scapularis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BlackleggedTick.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_acari as acari  # noqa: E402

BODY = (0.66, 0.20, 0.07)        # orange-red alloscutum
BELLY = (0.36, 0.10, 0.04)
MARGIN = (0.78, 0.34, 0.14)
SCUTUM = (0.065, 0.040, 0.030)   # dark brown-black
LEG = (0.05, 0.035, 0.03)
MOUTH = (0.10, 0.06, 0.045)

SPEC = acari.Spec(
    name="BlackleggedTick", kind="tick",
    length=0.48, width=0.36, height=0.075, belly=0.025, egg=0.26, hump=0.2,
    body_color=BODY, belly_color=BELLY, margin_color=MARGIN, gloss=0.35,
    scutum=(-0.56, 0.48, 0.60, 0.15), scutum_color=SCUTUM,
    basis_len=0.075, basis_w=0.09, basis_h=0.04, hypo_len=0.13, palp_len=0.14, palp_w=0.017,
    mouth_color=MOUTH,
    leg_y=(-0.62, -0.42, -0.22, -0.02), leg_len=(0.40, 0.36, 0.38, 0.42), leg_r=0.0195, knee=0.055,
    leg_color=LEG, leg_joint=(0.09, 0.06, 0.05),
    grip=0.05,
)


def build():
    # walking on its eight legs (Ground style); the questing pose on a grass blade is still
    # available as acari.questing_perch(SPEC, pitch=16)
    mb, info = acari.build(SPEC, pose="walk")
    obj = mb.to_object("BlackleggedTick", roughness=0.4)
    zmin = min(v.co.z for v in obj.data.vertices)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"height {top:.3f}, hip {info['hip_z'] - zmin:.3f} -> mapHip {(info['hip_z'] - zmin) / top:.2f}")
    return obj


if __name__ == "__main__":
    nh.run(build, "BlackleggedTick", ground=(0.33, 0.30, 0.20), views=((35, 30), (0, 70), (-90, 10)))
