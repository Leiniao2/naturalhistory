"""
Procedural Westlothiana lizziae (Early Carboniferous of East Kirkton, Scotland; long thought the
oldest reptile, now an amphibious stem tetrapod near the aistopods, Igielman et al. 2026; under
20 cm long) for map colonies (Ground style).

A long-bodied, salamander-like animal: a broad, blunt, flat triangular head as wide as the neck, a
long egg-sectioned trunk (36 presacrals) in a gentle walking S-bend, short sprawling legs (forelimb
about half the hindlimb) and a long, slightly deepened tail; grey-brown with dark cross-bands
(inferred, after the 2026 restoration). Built with nh_car_tetrapod (spine replaced locally).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/westlothiana_lizziae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Westlothiana.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402

# Igielman et al. 2026 (Nature) / Smithson et al. 1994: <20 cm long, skull 1.7 cm (~0.09 of the
# length), broad, blunt and triangular in top view; 36 presacrals (long trunk), short neck; forelimb
# about half the hindlimb; amphibious (internal gills), so a slightly deepened tail.
SPEC = tp.Spec(
    name="Westlothiana",
    head_len=0.12, head_w=0.051, head_h=0.022, snout=0.5,
    neck_len=0.03, neck_r=0.040,
    trunk_len=0.52, trunk_r=0.045, trunk_h=0.78,
    tail_len=0.54, tail_r=0.033, tail_fin=1.45, tail_curve=0.22,
    leg_r=0.0092, front=(0.034, 0.030), hind=(0.056, 0.050), foot=0.038, body_z=0.040,
    back=(0.30, 0.28, 0.24), flank=(0.48, 0.45, 0.40), belly=(0.74, 0.70, 0.62),
    pattern="bands", pattern_col=(0.20, 0.18, 0.16), pattern_scale=0.9,
    head_col=(0.34, 0.32, 0.28), iris=(0.55, 0.45, 0.20), eye_r=0.0085, eye_at=0.52, eye_up=0.6,
    teeth=10, tooth_len=0.0022,
    voxel=0.0036, max_tris=8000,
)

class _WavySpine(tp.Spine):
    """Local: a gentle sideways S-bend through neck and trunk (a walking undulation, as in the
    National Museum of Scotland model), so the long body doesn't read as a straight sausage from above."""
    def __init__(self, sp):
        import math
        super().__init__(sp)
        for p, s in zip(self.pts, self.s):
            if s > self.s_head * 0.5:
                u = min(1.0, (s - self.s_head * 0.5) / (self.s_trunk - self.s_head * 0.5))
                p.x += 0.028 * math.sin(u * math.tau) * min(1.0, u * 4) + 0.012 * u


if __name__ == "__main__":
    tp.Spine = _WavySpine
    tp.run(SPEC)
