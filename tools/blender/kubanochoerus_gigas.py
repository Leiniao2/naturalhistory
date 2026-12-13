"""
Procedural Kubanochoerus gigas (Middle Miocene of Eurasia) for map colonies:
a giant, long-legged forest pig.

A pig the size of a small horse, with long legs, a long head and snout, big
outward-flaring tusks and, in males, a single horn on the forehead used in
head-butting fights. Bristly dark brown coat with a mane along the back.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/kubanochoerus_gigas.py -- [--render out.png]

Output: Assets/Resources/Models/Species/KubanochoerusGigas.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402

SPEC = q.Spec(
    name="KubanochoerusGigas",
    # adult male; shoulder ~1.0 m, head+body ~2.1 m, belly clearance ~0.47 of shoulder height
    leg_f=0.46, leg_h=0.47, length=0.92, girth=(0.235, 0.27), belly=1.18,
    hump=0.04, hump_y=-0.42,
    leg_r=(0.068, 0.071), leg_taper=0.50, foot="hoof", foot_r=1.1, stride=0.12,
    neck_len=0.10, neck_angle=8, neck_r=(0.22, 0.20),
    # long wedge-shaped pig skull (~0.27 of head+body), carried low
    head_len=0.56, head_r=(0.13, 0.19), snout_r=(0.068, 0.062), head_pitch=24, jaw=1.35, cranium=1.1,
    eye_t=0.36, eye_u=0.32, eye_r=0.021, lips=0.022,
    ears="point", ear_size=0.10,
    tail_len=0.30, tail_r=0.020, tail_tuft=0.03, tail_droop=0.80,
    mane=0.0,
    horns=[
        # the male's frontal horn: on the forehead just in front of the orbits, aimed forward-up
        dict(t=0.33, s=0, u=0.30, len=0.17, r=0.042, dir=(0, -1.0, 0.42), bend=(0, 0, 0.18), tip=0.012,
             material="bone", color=(0.56, 0.50, 0.42)),
    ] + [
        # small supraorbital horns above each eye
        dict(t=0.30, s=sx * 0.13, u=0.24, len=0.045, r=0.018, dir=(sx * 0.7, -0.3, 0.7), tip=0.006,
             material="bone", color=(0.56, 0.50, 0.42))
        for sx in (-1, 1)],
    # upper canines flaring out and up from the sides of the snout
    tusks=[dict(t=0.80, s=sx * 0.10, u=-0.05, dir=(sx * 1.0, -0.25, 0.45), len=0.12, r=0.019, tip=0.005,
                bend=(0, 0, 0.6)) for sx in (-1, 1)],
    coat=(0.40, 0.34, 0.28), dark=(0.24, 0.19, 0.15), pale=(0.56, 0.49, 0.41), mane_col=(0.17, 0.13, 0.10),
    skin=(0.46, 0.36, 0.33), leg_col=(0.30, 0.25, 0.21),
    shag=0.008, voxel=0.017, max_tris=6800,
)

if __name__ == "__main__":
    q.main(SPEC)
