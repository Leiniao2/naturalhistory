"""
Procedural Prionosuchus plummeri (Early Permian archegosaurid temnospondyl, ~5.5-9 m),
swimming, for map colonies.

The largest amphibian known, from the Pedra de Fogo lakes and rivers of north-eastern Brazil:
a gharial-like aquatic ambusher with an extremely long, narrow snout lined with many sharp,
conical teeth, a broad, flat head behind the eyes, small eyes set high on top, a long, low
body, small limbs tucked back against the flanks and a long, deep, sideways-flattened
swimming tail. Dark olive-green above with blackish blotches, a yellowish belly.
Built with nh_per_tetra. Faces -Y, pivot at the body centre (swimmer).

Usage:
  blender --background --python tools/blender/prionosuchus_plummeri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Prionosuchus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_per_tetra as pt  # noqa: E402

def _fused(b, spec):
    """The short tabular horns at the back corners of the skull table, pointing backwards."""
    for sx in (1, -1):
        b.add(pt.cone(pt.V((sx * 0.088, -0.465, 0.024)), pt.V((sx * 0.100, -0.405, 0.020)), 0.016, sides=8),
              spec.flank)


SPEC = pt.Spec(
    name="Prionosuchus",
    # long, low, slightly depressed trunk; a deep, sideways-flattened swimming tail
    torso=[
        (-0.42, 0.0, 0.080, 0.050),
        (-0.34, 0.0, 0.112, 0.070),
        (-0.15, 0.0, 0.130, 0.084),
        (0.05, 0.0, 0.120, 0.080),
        (0.20, 0.0, 0.082, 0.072),
        (0.40, 0.0, 0.036, 0.066),
        (0.65, 0.0, 0.018, 0.054),
        (0.85, 0.0, 0.008, 0.036),
        (0.97, 0.0, 0.0, 0.0),
    ],
    # flat triangular skull: broad table behind the eyes, tapering evenly to a long snout
    # with a small spatulate tip rosette (skull ~0.27 of total length)
    head=[
        (-0.42, 0.014, 0.088, 0.038),
        (-0.45, 0.014, 0.108, 0.036),
        (-0.52, 0.011, 0.092, 0.032),
        (-0.60, 0.008, 0.062, 0.027),
        (-0.70, 0.004, 0.042, 0.022),
        (-0.82, 0.0, 0.028, 0.018),
        (-0.93, -0.003, 0.021, 0.015),
        (-0.985, -0.004, 0.027, 0.015),
        (-1.010, -0.004, 0.022, 0.012),
        (-1.022, -0.004, 0.0, 0.0),
    ],
    head_power=2.3,
    teeth=[(-1.00, -0.50, 34, 0.014, 0.0032, True)],
    fangs=[(0.017, -0.99, -0.012, 0.013, 0.0040, -0.003)],
    tusk_col=(0.88, 0.84, 0.72), tusk_tip=(0.95, 0.93, 0.86),
    # small, stout limbs held back along the flanks while swimming (4 fingers, 5 toes)
    fore=pt.Limb(y=-0.30, z=-0.025, x=0.10, upper=0.055, lower=0.05, sprawl=0.7, swing=0.055, r=0.021,
                 grounded=False, foot=(0.022, 0.024, 0.007), toe_len=0.022, toe_r=0.0055, toe_fan=60,
                 claw=0.0, toes=4),
    hind=pt.Limb(y=0.17, z=-0.025, x=0.075, upper=0.065, lower=0.06, sprawl=0.7, swing=0.065, r=0.026,
                 grounded=False, foot=(0.026, 0.03, 0.007), toe_len=0.028, toe_r=0.006, toe_fan=70, claw=0.0),
    eye=(0.026, -0.60, 0.034, 0.011), brow=0.35, eye_sink=0.5, nostril=(0.014, -0.995, 0.006),
    fused=_fused,
    back=(0.28, 0.31, 0.18), flank=(0.44, 0.45, 0.28), belly=(0.74, 0.70, 0.42), mark=(0.12, 0.13, 0.08),
    pattern="spots", pattern_freq=11.0, pattern_amount=0.7,
    pivot="centre", voxel=0.0045, max_tris=12000,
)

if __name__ == "__main__":
    pt.main(SPEC)
