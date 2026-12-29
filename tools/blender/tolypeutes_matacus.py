"""
Procedural Tolypeutes matacus (southern three-banded armadillo; Gran Chaco,
South America) for map colonies.

Built in metres to the dossier (tools/dossiers/animals/tolypeutes_matacus.md):
head-body ~0.25 m, tail ~0.07 m, 1-1.6 kg. A tall, rounded dome of a
carapace: a large scapular and a large pelvic shield with only three movable
bands between them, the shell's sides hanging free of the body (room to roll
up into a closed ball); a covering of raised, rounded-hexagonal scutes; a small
head with a big, triangular, scaly head shield that plugs the front of the
ball, small rounded ears; a short, thick, knobbly tail that plugs the rear;
it trots on the tips of its long front claws (front feet raised), hind feet
flat. Yellowish-brown shell, dark skin with long pale hairs below.

Shares build_armadillo from dasypus_novemcinctus.py. Faces -Y, pivot on the
ground.

Usage:
  blender --background --python tools/blender/tolypeutes_matacus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TolypeutesMatacus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import dasypus_novemcinctus as d  # noqa: E402

P = dict(
    shell=[(-0.128, 0.095, 0.070, 0.045, 0.03), (-0.115, 0.130, 0.055, 0.072, 0.03), (-0.085, 0.160, 0.044, 0.090, 0.03),
           (-0.04, 0.175, 0.040, 0.098, 0.03), (0.02, 0.176, 0.040, 0.099, 0.03), (0.065, 0.162, 0.042, 0.092, 0.03),
           (0.098, 0.136, 0.048, 0.076, 0.03), (0.118, 0.100, 0.058, 0.048, 0.03)],
    shell_th=0.005, bands=(-0.025, 0.012, 3), band_step=0.004, band_scutes=40, scute_scale=75.0, dome=0.55,
    shell_ny=56, shell_na=34, scute_contrast=0.15, plate_lo=-0.3, plate_hi=0.25,
    body=[(-0.13, 0.09, 0.05, 0.03), (-0.10, 0.13, 0.04, 0.06), (-0.04, 0.15, 0.035, 0.075), (0.05, 0.15, 0.035, 0.075),
          (0.10, 0.125, 0.045, 0.06), (0.12, 0.095, 0.055, 0.035)],
    head0=(0, -0.120, 0.080), head_pitch=32.0,
    head=[(-0.015, 0.024, -0.022, 0.026), (0.012, 0.026, -0.022, 0.028), (0.034, 0.020, -0.018, 0.021),
          (0.055, 0.013, -0.013, 0.013), (0.070, 0.008, -0.009, 0.008), (0.075, 0.004, -0.004, 0.004)],
    eye=(0.026, 0.009, 0.003),
    ear=(0.018, 0.012, 0.0, 0.020, 0.6),
    legs=[(-0.075, 0.045, 0.07, 0.012, True), (0.065, 0.05, 0.07, 0.014, False)],
    front_toes=(0.006, 0.016, 0.014), hind_toes=(0.005, 0.007, 0.008, 0.007, 0.005), tiptoe=True,
    tail=[(0, 0.115, 0.07), (0, 0.145, 0.055), (0, 0.17, 0.04), (0, 0.185, 0.03)], tail_r=0.016, tail_rings=260.0,
    skin=(0.36, 0.30, 0.25), hair=(0.80, 0.74, 0.62),
    shell_col=(0.62, 0.48, 0.30), shell_pale=(0.80, 0.68, 0.48), seam=(0.30, 0.22, 0.14),
    voxel=0.003, body_tris=4000,
)

if __name__ == "__main__":
    nh.run(lambda: d.build_armadillo("TolypeutesMatacus", P), "TolypeutesMatacus", ground=(0.50, 0.44, 0.32))
