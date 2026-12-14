"""
Procedural Claraia clarai (earliest Triassic "paper pecten", one of the first animals to spread
again after the end-Permian extinction; China, the Alps, Greenland) for map colonies (Fixed).

Small, thin, almost flat, round scallop-like shells 3-5 cm across: a short straight hinge with
a small ear in front (the right valve notched beneath it for the byssus) and a low, rounded
wing behind, the beak barely raised, the surface covered in fine concentric growth ribs. Pale
buff-grey with darker grey-brown rings, the beak a little rosier. Many lie scattered flat (in life on a
dark, oxygen-poor black mud floor where little else lives), a few single valves among them
lying hollow side up. Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/claraia_clarai.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ClaraiaClarai.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "ClaraiaClarai"
BUFF = (0.80, 0.74, 0.62)
RING = (0.50, 0.44, 0.38)
ROSY = (0.74, 0.62, 0.56)
INSIDE = (0.88, 0.85, 0.80)

UMBO = (-0.04, 0.34)
# round, the hinge a short straight line on top, a little fuller behind (+u)
OUT = sh.outline_from_pts([(-0.04, 0.40), (-0.26, 0.36), (-0.44, 0.16), (-0.48, -0.10), (-0.34, -0.36),
                           (-0.06, -0.48), (0.24, -0.42), (0.44, -0.20), (0.50, 0.06), (0.40, 0.30),
                           (0.20, 0.40)])
RUGAE = 9          # strong concentric growth rugae, parallel to the margin (Werfen slabs show ~8-12)
N_R = 36           # radial rows: 4 per ruga so they don't alias into wavy folds


def tpar(u, v):
    """Growth parameter t (0 at the umbo, 1 at the margin) of a point, matching sh.valve's rows."""
    du, dv = u - UMBO[0], v - UMBO[1]
    th = math.atan2(dv, du)
    a = th
    for _ in range(4):
        R = OUT(a)
        a += th - math.atan2(R * math.sin(a) - UMBO[1], R * math.cos(a) - UMBO[0])
    R = OUT(a)
    return math.hypot(du, dv) / max(1e-6, math.hypot(R * math.cos(a) - UMBO[0], R * math.sin(a) - UMBO[1]))


def ring_t(t):
    return (0.5 + 0.5 * math.cos(t * RUGAE * math.tau)) ** 2


def ring(u, v):
    return ring_t(tpar(u, v))


def sculpt(u, v, t):
    return 0.007 * ring_t(t) * nh.smoothstep(0.08, 0.3, t)


def col(p, n):
    d = sh.dist(p.x, p.y, UMBO)
    c = nh.lerp(BUFF, (0.70, 0.66, 0.58), 0.5 + 0.5 * noise.noise(p * 7))
    c = nh.lerp(c, RING, 0.55 * nh.smoothstep(0.6, 0.95, 1.0 - ring(p.x, p.y)) * nh.smoothstep(0.08, 0.2, d))
    c = nh.lerp(c, RING, 0.35 * nh.smoothstep(0.55, 0.85, d))   # darker, older margin
    return nh.lerp(c, ROSY, 0.7 * nh.smoothstep(0.14, 0.03, d))


def ear_parts(m, colour):
    """The small front ear (with the byssal notch below it) and the low wing behind, as thin slabs
    at the hinge."""
    out = []
    front = [(-0.04, 0.40, 0), (-0.30, 0.41, 0), (-0.32, 0.33, 0), (-0.22, 0.27, 0), (-0.10, 0.28, 0)]
    back = [(0.36, 0.30, 0), (0.30, 0.40, 0), (0.08, 0.41, 0), (0.10, 0.32, 0)]
    for pts in (list(reversed(front)), list(reversed(back))):
        bm = nh.flat_panel(pts, thickness=0.02)
        nh.transform(bm, m @ Matrix.Translation((0, 0, 0.004)))
        out.append(bm)
    return out


def claraia(mb, m):
    """Both valves: the ribbed upper one finely meshed, the flat lower one (hidden in the mud) coarse."""
    inv = m.inverted()
    for side, infl, n_r, n_a in ((1, 0.045, N_R, 28), (-1, 0.02, 4, 14)):
        bm = sh.valve(OUT, infl, side, peak=UMBO, power=0.7, sculpt=sculpt if side > 0 else None,
                      kind="lay", n_r=n_r, n_a=n_a, inner=False)
        nh.transform(bm, m)
        mb.add(bm, lambda co, n, inv=inv: col(inv @ co, n))
    for bm in ear_parts(m, BUFF):
        mb.add(bm, lambda co, n, inv=inv: col(inv @ co, n))


def loose_valve(mb, m):
    """A single valve lying hollow side up: pale inside, ribbed outside."""
    inv = m.inverted()
    bm = sh.valve(OUT, 0.045, -1, peak=UMBO, power=0.7, sculpt=sculpt, kind="lay", n_r=N_R, n_a=24,
                  edge=0.008)
    nh.transform(bm, m)

    def c(co, n):
        p = inv @ co
        inside = (m.to_3x3().inverted() @ n).z > 0.3
        return nh.lerp(INSIDE, RING, 0.25 * nh.smoothstep(0.3, 0.5, sh.dist(p.x, p.y, UMBO))) if inside \
            else col(p, n)
    mb.add(bm, c)


def build():
    mb = nh.MeshBuilder()
    # (x, y, yaw, tilt, scale): scattered flat, a few overlapping
    spots = [(0.00, -0.05, 10, 0, 0.46), (0.42, 0.18, -60, 4, 0.40), (-0.40, 0.25, 75, -3, 0.42),
             (0.30, -0.45, 140, 2, 0.36), (-0.35, -0.38, -120, 3, 0.38), (0.20, 0.20, 100, 8, 0.32)]
    for x, y, yaw, tilt, k in spots:
        z = 0.028 + (0.02 if (x, y) == (0.20, 0.20) else 0.0)
        m = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Scale(k, 4))
        claraia(mb, m)
    for x, y, yaw, k in ((-0.12, -0.62, 40, 0.32),):
        m = (Matrix.Translation((x, y, 0.035)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Scale(k, 4))
        loose_valve(mb, m)
    return sh.finish_fixed(mb, NAME, roughness=0.55)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
