"""
Procedural Hylonomus lyelli (Late Carboniferous Joggins, Nova Scotia; one of the earliest known
reptiles, 20-25 cm long) for map colonies (Ground style).

A small lizard-shaped protorothyridid: a long, low, pointed skull (~0.12 of the length) with a big
orbit and a row of small sharp teeth, a short neck, a slim but lizard-wide egg-sectioned trunk,
slender sprawling legs with equal-length upper and lower segments and five long clawed toes, and a
long tapering tail (~0.53 of the length) curving to one side. Warm brown back with darker broken
stripes down each side of the spine, lighter flanks, cream belly (colour inferred).

Built with nh_car_tetrapod; the sprawling legs are Anthracodromeus's (anthracodromeus_longipes._legs),
swapped in only while this script runs. (Earlier hand-built version replaced 2026-12: it was a
stick-thin body on spider-like legs.) Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hylonomus_lyelli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Hylonomus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402
import anthracodromeus_longipes as ac  # noqa: E402  (only its _legs; nothing runs on import)

# Carroll 1964; Wikipedia: 20-25 cm total; skull long and low with a large orbit; limb bones slender,
# fore and hind segments of similar length; tail a little over half the length.
SPEC = tp.Spec(
    name="Hylonomus",
    head_len=0.155, head_w=0.034, head_h=0.025, snout=0.30,
    neck_len=0.06, neck_r=0.024,
    trunk_len=0.38, trunk_r=0.054, trunk_h=0.80,
    tail_len=0.68, tail_r=0.030, tail_curve=0.24,
    leg_r=0.0100, front=(0.070, 0.066), hind=(0.080, 0.076), foot=0.058, body_z=0.060,
    back=(0.36, 0.25, 0.14), flank=(0.54, 0.41, 0.25), belly=(0.82, 0.74, 0.56),
    pattern="stripes", pattern_col=(0.17, 0.11, 0.07),
    head_col=(0.42, 0.30, 0.18), iris=(0.70, 0.46, 0.14), eye_r=0.0125, eye_at=0.6, teeth=9, tooth_len=0.0035,
    voxel=0.0036, max_tris=8000,
)

if __name__ == "__main__":
    tp.legs = ac._legs
    tp.run(SPEC)
