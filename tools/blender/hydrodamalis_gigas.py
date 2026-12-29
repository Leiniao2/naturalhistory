"""
Procedural Hydrodamalis gigas (Steller's sea cow: huge barrel body, tiny head and flippers, bark-like dark skin); video-gap sirenian set.
Built with nh_vg_sirenian.py. Faces -Y, pivot at the body centre.

model-iterate 2026-12-28 (Helsinki and Bering Island skeletons, the Emanuel museum model, Pallas's
and Steller-era drawings, Wikipedia text): a smooth spindle-barrel (no step at the neck: the old
girth jumped from 0.8 to 1.35 within q -0.7..-0.35), small head with the snout only moderately
bent (40 deg), broad upper lip, small eyes halfway between nostrils and ears, a large forked
whale-like fluke (x1.3), stubby flippers, and pitted bark-like skin as real geometry.

Usage:
  blender --background --python tools/blender/hydrodamalis_gigas.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HydrodamalisGigas.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_sirenian as vs  # noqa: E402

import math  # noqa: E402
import dugong_dugon as dg  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402


def _barrel(q, head, mid, tail):
    """Smooth girth profile: `head` at the muzzle, rising through the neck to `mid` over the
    chest and belly, tapering to `tail` at the tail stock (no step at the neck)."""
    if q < -0.25:
        return head + (mid - head) * nh.smoothstep(-0.95, -0.25, q)
    if q < 0.10:
        return mid
    return mid + (tail - mid) * nh.smoothstep(0.10, 0.72, q)


P = dict(name="HydrodamalisGigas",
    bend=40,
    girth=lambda q: _barrel(q, 0.82, 1.32, 1.05),
    height=lambda q: _barrel(q, 0.86, 1.30, 1.18),   # thick tail stock (Em model, Pallas)
    back=(0.22,0.19,0.16), flank=(0.30,0.26,0.22), belly=(0.40,0.36,0.31), disc=(0.16,0.14,0.12), scar=(0.45,0.42,0.36),
    fluke=1.22, fluke_len=1.05, flip=0.55,
)

FACE = dict(eye_q=-0.84, eye_h=0.10, eye_r=0.008,          # small eyes halfway between nostrils and ears
            nostril_q=-0.955, nostril_dx=0.026, nostril_r=0.012,
            lobe=(0.064, 0.064, 0.050), lobe_dx=0.046)       # large, broad upper lip


def _bark_sculpt(base):
    """The builder's sculpt plus Steller's 'bark': rough, pitted skin on the flanks and back
    (crater-like depressions, smoother belly), as geometry the map's low sun can catch."""
    def sculpt(bm):
        base(bm)
        bm.normal_update()
        offs = []
        for v in bm.verts:
            p, n = v.co, v.normal
            if p.y > 0.75:
                continue
            side = 1.0 - nh.smoothstep(-0.6, -0.1, -n.z) * 0.7       # less on the belly
            dist, _pts = noise.voronoi(p * 34.0, distance_metric="DISTANCE")
            pit = -0.0028 * (1.0 - nh.smoothstep(0.0, 0.32, dist[0]))
            rough = 0.0016 * noise.noise(Vector((p.x * 60, p.y * 25, p.z * 60)))
            offs.append((v, n * (pit + rough) * side))
        for v, o in offs:
            v.co += o
        bm.normal_update()
    return sculpt


if __name__ == "__main__":
    dg.sirenian_face(FACE)
    vs.M.sculpt = _bark_sculpt(vs.M.sculpt)
    vs.build_model(P)
