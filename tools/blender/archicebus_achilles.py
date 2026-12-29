"""
Procedural Archicebus achilles (Hubei, China, earliest Eocene, ~55 Ma) for map colonies.
See tools/dossiers/animals/archicebus_achilles.md.

The oldest known primate skeleton: a tiny (20-30 g, head-body ~7 cm, tail ~13 cm) tree-dwelling
leaper and grasping quadruped near the split of tarsiers and anthropoids. Shown crouched on all
fours: a round head with large forward-facing eyes (but smaller than a tarsier's: it was
diurnal), a short snout, small rounded ears; a slender body; long hind legs with moderately
long (not tarsier-like) ankles and monkey-like feet with long grasping toes; short arms with long
fingers; a long, furred tail about twice the head-body length. Coat colour unknown: brown above,
paler below (inferred from mouse lemurs and tarsiers).

Built with build_tarsiiform() from carlito_syrichta.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/archicebus_achilles.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArchicebusAchilles.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carlito_syrichta as CS  # noqa: E402

T = dict(CS.T)
T.update(
    name="ArchicebusAchilles",
    hip=(0.072, 0.160, 0.185), shoulder=(0.058, -0.150, 0.200),
    body_r=(0.088, 0.078),
    head_c=(0, -0.290, 0.290), head_r=(0.080, 0.084, 0.074),
    neck_r=0.052,
    eye_r=0.029, eye_at=(0.042, -0.338, 0.306), eye_out=(0.42, -1.0, 0.08),
    iris=(0.36, 0.22, 0.08), pupil=0.38,
    snout=(0.0, -0.384, 0.262), snout_r=(0.032, 0.034, 0.026),
    nose_col=(0.20, 0.14, 0.12),
    ear=dict(at=(0.062, -0.252, 0.346), h=0.058, w=0.040, tilt=35, turn=25, col=(0.52, 0.32, 0.19), inner=(0.62, 0.46, 0.38)),
    knee=(0.110, -0.010, 0.150), heel=(0.098, 0.200, 0.030), toe=(0.090, 0.010, 0.008),
    thigh_r=0.044, shin_r=0.024, tarsus_r=0.017,
    elbow=(0.090, -0.120, 0.100), wrist=(0.070, -0.240, 0.026), arm_r=0.021,
    finger_len=0.055, pad_r=0.008, toe_len=0.075,
    tail=[(0, 0.230, 0.160), (0.003, 0.330, 0.108), (0.012, 0.475, 0.052), (0.040, 0.705, 0.016), (0.100, 0.950, 0.012), (0.200, 1.180, 0.022)],  # relaxed: sags onto the ground, swings aside
    tail_r=(0.018, 0.011), tuft=0.0, tail_fur=True,
    coat=(0.56, 0.34, 0.20), back=(0.46, 0.27, 0.15), pale=(0.86, 0.80, 0.70), skin=(0.48, 0.34, 0.28),
    voxel=0.0060, tris=7000,
)

# the restoration's pale face round the eyes and cheeks (Ni et al. 2013 figure; colour inferred)
T["pale_face"] = True

if __name__ == "__main__":
    CS.run(T)
