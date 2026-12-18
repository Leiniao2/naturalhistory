"""
Procedural Teredo navalis (naval shipworm, a worm-like boring clam of temperate seas worldwide)
for map colonies (Fixed).

Two long, soft, pale pink-grey shipworms 20-60 cm long, shown on their own (no wood), each
lying in the chalky white lining it secretes around its tunnel, with the two tiny ridged
shell valves it uses as a drill at its front end and a pair of short siphons and
paddle-like pallets at the rear. Pivot on the ground (z = 0), facing -Y.

Usage:
  blender --background --python tools/blender/teredo_navalis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TeredoNavalis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "TeredoNavalis"
LINING = (0.92, 0.90, 0.84)
WORM = (0.88, 0.62, 0.58)
WORM_DARK = (0.72, 0.46, 0.44)
VALVE = (0.95, 0.93, 0.88)
SIPHON = (0.78, 0.56, 0.44)


def worm(mb, path, r):
    P = [Vector(p) for p in path]
    n = len(P)
    radii = [r * (0.75 + 0.35 * math.sin(math.pi * min(1.0, (i + 0.5) / n * 1.3))) for i in range(n)]
    radii[0] = r * 1.05
    # chalky lining of the tunnel, sunk so it shows as a white groove edge
    mb.add(nh.tube([p - Vector((0, 0, r * 0.45)) for p in P], [x * 1.35 for x in radii], sides=14), LINING)
    mb.add(nh.tube(P, radii, sides=14),
           lambda co, nn: nh.lerp(WORM, WORM_DARK, 0.2 + 0.2 * math.sin((co.x + co.y) * 120)))
    head, d = P[0], (P[0] - P[1]).normalized()
    side = d.cross(Vector((0, 0, 1))).normalized()
    for s in (-1, 1):   # the two small ridged drilling valves
        c = head + d * r * 0.3 + side * s * r * 0.55
        bm = nh.ellipsoid(tuple(c), (r * 0.9, r * 0.9, r * 1.0), subdivisions=2)
        mb.add(bm, lambda co, nn, c=c: nh.lerp(VALVE, (0.70, 0.66, 0.60),
                                               nh.smoothstep(0.6, 1.0, 0.5 + 0.5 * math.sin((co - c).length * 300))))
    mb.add(nh.ellipsoid(tuple(head + d * r * 0.9), (r * 0.5,) * 3, subdivisions=1), WORM_DARK)   # foot
    tail, dt = P[-1], (P[-1] - P[-2]).normalized()
    for s in (-1, 1):   # pallets
        c = tail + side * s * r * 0.4
        mb.add(nh.ellipsoid(tuple(c), (r * 0.45, r * 0.45, r * 0.25), subdivisions=1), (0.72, 0.62, 0.46))
    sh.siphons(mb, tail + dt * r * 0.3 + Vector((0, 0, r * 0.3)), dt + Vector((0, 0, 0.6)), r * 1.8, r * 0.38,
               SIPHON, gap=r * 0.7, fringe=False, sides=6)


def build():
    mb = nh.MeshBuilder()
    top = 0.0  # finish_fixed sets the lowest point (the tunnel linings) on the ground
    # worms are modelled straight (the map animates them); many path points keep the tube smooth
    worm(mb, [(-0.62 + 1.34 * i / 13, -0.07 + 0.03 * i / 13, top) for i in range(14)], 0.05)
    worm(mb, [(0.55 - 0.95 * i / 11, 0.12 - 0.02 * i / 11, top) for i in range(12)], 0.042)
    return sh.finish_fixed(mb, NAME, roughness=0.7)

if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
