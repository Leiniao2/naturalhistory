"""
Procedural Dasyleptus lucasi (Monura, Late Carboniferous - Triassic) walking, for map colonies.

A slender wingless insect up to 3 cm long, related to the bristletails: a strongly arched,
cylindrical, scaly grey-brown body (highest over the thorax, the head low in front), a small
head with big eyes, big leg-like maxillary palps reaching down and forward and short antennae;
short thoracic legs bunched under the front; under every abdominal segment a pair of short
spike-like styli; no side cerci, only one long, segmented median tail filament about 1.2 times
the body length (Sharov's reconstruction; Bechly & Stockar 2011).
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/dasyleptus_lucasi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Dasyleptus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.42, 0.34, 0.24)
EDGE = (0.22, 0.17, 0.11)
LEG = (0.55, 0.46, 0.32)
BASE = 0.03
HIP = 0.07

# side profile after the Sharov reconstruction of Dasyleptus (Commons Dasyleptus_brongniarti.png):
# a strongly arched, cylindrical body highest over the thorax and first abdominal segments,
# head low at the front, abdomen sloping down to a tail filament longer than the body
ROWS = [  # (y, centre z, half width, half height)
    (-0.40, 0.046, 0.000, 0.000), (-0.39, 0.048, 0.034, 0.032), (-0.35, 0.060, 0.054, 0.050),
    (-0.30, 0.090, 0.068, 0.070), (-0.22, 0.118, 0.080, 0.088), (-0.12, 0.128, 0.085, 0.092),
    (-0.02, 0.122, 0.082, 0.086), (0.08, 0.108, 0.074, 0.076), (0.17, 0.090, 0.062, 0.062),
    (0.25, 0.070, 0.048, 0.046), (0.31, 0.056, 0.033, 0.032), (0.35, 0.050, 0.018, 0.018),
    (0.37, 0.049, 0.000, 0.000)]


def prof(y):
    for (y0, z0, w0, h0), (y1, z1, w1, h1) in zip(ROWS, ROWS[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return z0 + (z1 - z0) * t, w0 + (w1 - w0) * t, h0 + (h1 - h0) * t
    return ROWS[-1][1:]


def build():
    mb = nh.MeshBuilder()
    col = hk.seg_col(BODY, EDGE, -0.30, 0.35, 11, edge_frac=0.22, gloss=0.35, mottle=0.12, tail=(0.50, 0.42, 0.30))
    mb.add(ik.body([(0, y, z, w, h) for y, z, w, h in ROWS], sides=18, steps=8), col)
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.030, -0.365, 0.075), (0.016, 0.020, 0.018), (0.08, 0.06, 0.04))
        # short antennae
        ik.antenna(mb, [(s * 0.012, -0.385, 0.075), (s * 0.03, -0.44, 0.095), (s * 0.05, -0.49, 0.10)],
                   0.005, 0.002, LEG, segs=14)
        # big leg-like maxillary palps reaching down and forward to the ground
        ik.antenna(mb, [(s * 0.024, -0.385, 0.036), (s * 0.06, -0.45, 0.042), (s * 0.075, -0.52, 0.008)],
                   0.014, 0.009, LEG, segs=5)
        # abdominal styli: short spikes under each segment, pointing back and down
        for k in range(9):
            y = -0.06 + k * 0.045
            z, w, h = prof(y)
            hk.stub(mb, (s * w * 0.45, y, z - h * 0.85), (s * w * 0.55, y + 0.035, z - h - 0.03), 0.006, EDGE)
    # one long, segmented median tail filament (about 1.2x the body), curving down to the ground
    hk.filament(mb, [(0, 0.36, 0.046), (0, 0.48, 0.055), (0, 0.66, 0.045), (0, 0.84, 0.022), (0, 1.02, 0.006)],
                0.009, 0.002, LEG, segs=30)
    # short thoracic legs bunched under the front of the body
    feet = hk.six_legs(mb, [
        ((0.035, -0.30), (0.08, -0.33, 0.075), (0.10, -0.36, 0.035), (0.11, -0.39), 0),
        ((0.040, -0.23), (0.10, -0.22, 0.080), (0.13, -0.19, 0.035), (0.14, -0.16), 1),
        ((0.040, -0.16), (0.10, -0.10, 0.080), (0.12, -0.04, 0.035), (0.13, -0.01), 2),
    ], HIP, LEG, radii=(0.012, 0.010, 0.007, 0.004), tarsi=3)
    return ik.ground_finish(mb, "Dasyleptus", HIP, roughness=0.5, feet=feet)


if __name__ == "__main__":
    nh.run(build, "Dasyleptus", **ik.GROUND_VIEWS)
