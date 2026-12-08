"""
Procedural Teredo navalis (naval shipworm, a worm-like boring clam of temperate seas worldwide)
for map colonies (Fixed).

A waterlogged log on the sea floor, split open along the top to show what lives inside: long,
soft, pale pink-grey shipworms 20-60 cm long lying in chalky white-lined tunnels, each with the
two tiny ridged shell valves it uses as a drill at its front end and a pair of short siphons
and paddle-like pallets at the rear, which reach out through a pinhole in the wood. More
siphon tips poke out of pinholes in the bark. Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/teredo_navalis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TeredoNavalis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "TeredoNavalis"
BARK = (0.24, 0.17, 0.11)
BARK_DARK = (0.14, 0.10, 0.07)
WOOD = (0.62, 0.48, 0.32)
WOOD_DARK = (0.46, 0.34, 0.22)
LINING = (0.92, 0.90, 0.84)
WORM = (0.88, 0.62, 0.58)
WORM_DARK = (0.72, 0.46, 0.44)
VALVE = (0.95, 0.93, 0.88)
SIPHON = (0.78, 0.56, 0.44)

R, HALF, CUT = 0.27, 0.85, 0.16


def log(mb):
    pts = [Vector((x, 0, R)) for x in [-HALF + i * (2 * HALF) / 10 for i in range(11)]]
    bm = nh.tube(pts, [R * (1 + 0.04 * math.sin(i * 1.7)) for i in range(11)], sides=18)
    for v in bm.verts:
        v.co.z = min(v.co.z, R + CUT)
        v.co.y *= 1.0 + 0.04 * noise.noise(v.co * 3)

    def col(co, n):
        if co.z > R + CUT - 0.003 and n.z > 0.7:   # the split top: pale wood with grain
            g = 0.5 + 0.5 * math.sin(co.y * 60 + noise.noise(co * 4) * 3)
            return nh.lerp(WOOD, WOOD_DARK, 0.5 * g)
        if abs(co.x) > HALF - 0.01:
            r = Vector((0, co.y, co.z - R)).length
            return nh.lerp(WOOD_DARK, WOOD, 0.5 + 0.5 * math.sin(r * 90))
        return nh.lerp(BARK, BARK_DARK, 0.5 + 0.5 * noise.noise(Vector((co.x * 3, co.y * 14, co.z * 14))))
    mb.add(bm, col, smooth=False)


def worm(mb, path, r):
    P = [Vector(p) for p in path]
    n = len(P)
    radii = [r * (0.75 + 0.35 * math.sin(math.pi * min(1.0, (i + 0.5) / n * 1.3))) for i in range(n)]
    radii[0] = r * 1.05
    # chalky lining of the tunnel, sunk so it shows as a white groove edge
    mb.add(nh.tube([p - Vector((0, 0, r * 0.45)) for p in P], [x * 1.35 for x in radii], sides=10), LINING)
    mb.add(nh.tube(P, radii, sides=10),
           lambda co, nn: nh.lerp(WORM, WORM_DARK, 0.5 + 0.5 * math.sin((co.x + co.y) * 120)))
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


def holes(mb, rnd, n=10):
    for _ in range(n):
        x = rnd.uniform(-HALF * 0.9, HALF * 0.9)
        a = rnd.uniform(-0.3, 1.0) * (1 if rnd.random() < 0.5 else -1)
        n_ = Vector((0, math.cos(a) * (1 if rnd.random() < 0.5 else -1), math.sin(abs(a)) * (1 if a > 0 else -1)))
        p = Vector((x, 0, R)) + n_ * R * 0.98
        if p.z > R + CUT - 0.02 or p.z < 0.08:
            continue
        mb.add(nh.ellipsoid(tuple(p), (0.022, 0.022, 0.022), subdivisions=1), (0.05, 0.04, 0.03))
        for s in (-1, 1):
            q = p + Vector((s * 0.008, 0, 0))
            mb.add(nh.tube([q, q + n_ * 0.05], [0.008, 0.006], sides=5), SIPHON)


def build():
    mb = nh.MeshBuilder()
    rnd = sh.seeded(3)
    sh.mud(mb, 1.05, ((0.32, 0.30, 0.25), (0.44, 0.41, 0.34)))
    log(mb)
    top = R + CUT + 0.012
    worm(mb, [(-0.62, -0.06, top), (-0.35, -0.11, top), (-0.05, -0.05, top), (0.25, -0.09, top), (0.55, -0.02, top),
              (0.72, 0.02, top)], 0.05)
    worm(mb, [(0.55, 0.10, top), (0.30, 0.13, top), (0.05, 0.09, top), (-0.20, 0.12, top), (-0.40, 0.08, top)], 0.042)
    holes(mb, rnd, 30)
    return sh.finish_fixed(mb, NAME, roughness=0.7)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
