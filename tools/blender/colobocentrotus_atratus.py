"""
Procedural Colobocentrotus atratus (shingle / helmet urchin, Indo-Pacific surf zone, ~7 cm).

An oval, low, helmet-shaped urchin: instead of spikes its top is paved with short, blunt,
flat-topped hexagonal spines that fit together like tiles, so waves slide over it; a skirt of
longer, pointed, flattened spines rings the edge, and strong tube feet underneath clamp it
to the rock. Dark brown-black with paler tile edges and five faint radial lines. Faces -Y.

Output: Assets/Resources/Models/Species/ColobocentrotusAtratus.fbx
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa
import nh_echino_kit as k  # noqa
from mathutils import Vector  # noqa

NAME = "ColobocentrotusAtratus"
RX, RY, RZ = 0.26, 0.21, 0.13
TILE0 = (0.20, 0.12, 0.09)
TILE1 = (0.42, 0.26, 0.18)
EDGE = (0.10, 0.06, 0.05)
SKIRT0 = (0.30, 0.18, 0.12)
SKIRT1 = (0.62, 0.42, 0.30)
FOOT = (0.55, 0.45, 0.40)


def build():
    rng = random.Random(5)
    mb = nh.MeshBuilder()
    mb.add(nh.ellipsoid((0, 0, 0), (RX * 0.98, RY * 0.98, RZ * 0.98), subdivisions=3), EDGE)
    # paving: short hexagonal tile spines over the upper surface, flat topped
    for d in k.fib_dirs(420, rng, zmin=0.12, jitter=0.02):
        base = Vector((d.x * RX, d.y * RY, d.z * RZ))
        n = Vector((d.x / RX, d.y / RY, d.z / RZ)).normalized()
        phi = math.atan2(d.y, d.x)
        c = nh.lerp(TILE0, TILE1, rng.uniform(0.0, 0.7) + 0.3 * (1 - k.penta(phi)))
        L = 0.035
        top = base + n * L
        mb.add(nh.tube([base - n * 0.01, top], [0.021, 0.019], sides=6, cap_start=False), c, smooth=False)
    # skirt: longer, slightly flattened pointed spines splayed round the rim
    for i in range(46):
        a = i / 46 * math.tau
        d = Vector((math.cos(a), math.sin(a), 0.0))
        base = Vector((d.x * RX * 0.97, d.y * RY * 0.97, 0.0))
        out = Vector((d.x, d.y, 0.12)).normalized()
        k.spine(mb, base, out, 0.085, 0.013, SKIRT0, SKIRT1, sides=5, taper=0.3)
    # tube feet clamp to the rock below
    for d in k.fib_dirs(60, rng, zmin=-0.9):
        if d.z > -0.55:
            continue
        base = Vector((d.x * RX * 0.85, d.y * RY * 0.85, d.z * RZ))
        k.tube_foot(mb, base, Vector((d.x * 0.15, d.y * 0.15, -1)), 0.03, 0.006, FOOT)
    return k.finish(mb, NAME, 0.7)

if __name__ == "__main__":
    k.run(build, NAME)
