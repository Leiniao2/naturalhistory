"""
Procedural Ensis siliqua (pod razor, sandy beaches of the North Atlantic and Mediterranean) for
map colonies (Fixed).

Long, straight, narrow, parallel-sided shells 15-20 cm long and about seven times longer than
wide, like the handle of a cut-throat razor, both ends squarely rounded and the valves gaping a
little at each end: glossy olive-yellow, split by a diagonal line from the beak (near the front
end) to the far corner: above it brown-olive with dark transverse growth bands, below it pale
yellow with fine lines along the shell. Four stand upright as if half out of the sand (cut flat at
the sea-floor level, no sand modelled), the short, fused cream siphons with fringed brown tips
at their tops; one lies on its side beside them. Only the animals are modelled.
Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/ensis_siliqua.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EnsisSiliqua.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "EnsisSiliqua"
OLIVE = (0.42, 0.34, 0.16)
BROWN = (0.30, 0.17, 0.08)
YELLOW = (0.80, 0.70, 0.42)
LINE = (0.58, 0.46, 0.26)
EDGE = (0.20, 0.14, 0.08)
SIPHON = (0.86, 0.78, 0.62)
SIPHON_TIP = (0.48, 0.30, 0.18)

# a rounded square in a working space; v (height) is squeezed by SQUEEZE afterwards, so the
# shell is long and parallel-sided with squarish ends. Anterior (beak end) -u, dorsal +v.
OUT = sh.outline_from_pts([(0.63, 0.0), (0.61, 0.42), (0.52, 0.60), (0.20, 0.62), (-0.20, 0.62),
                           (-0.50, 0.60), (-0.62, 0.42), (-0.65, 0.0), (-0.62, -0.42), (-0.50, -0.60),
                           (-0.20, -0.62), (0.20, -0.62), (0.52, -0.60), (0.61, -0.42)])
SQUEEZE = 0.13
UMBO = (-0.56, 0.58)
CORNER = (0.62, -0.60)


def col(p, n):
    u, v = p.y, p.z
    du, dv = CORNER[0] - UMBO[0], CORNER[1] - UMBO[1]
    above = (u - UMBO[0]) * dv - (v - UMBO[1]) * du        # < 0: dorsal-posterior triangle
    wob = noise.noise(p * Vector((1, 4, 1)) * 3)
    if above < 0:
        band = 0.5 + 0.5 * math.sin(u * 46 + wob * 1.5)
        c = nh.lerp(OLIVE, BROWN, 0.75 * nh.smoothstep(0.55, 0.95, band))
    else:
        band = 0.5 + 0.5 * math.sin(v * 30 + u * 3 + wob)
        c = nh.lerp(YELLOW, LINE, 0.45 * nh.smoothstep(0.7, 1.0, band))
    c = nh.lerp(c, BROWN, 0.8 * nh.smoothstep(0.035, 0.0, abs(above)))      # the diagonal line
    c = nh.lerp(c, (0.86, 0.80, 0.66), 0.5 * nh.smoothstep(0.12, 0.0, sh.dist(u, v, UMBO)))
    return nh.lerp(c, EDGE, nh.smoothstep(0.012, 0.004, abs(p.x)))


def razor(mb, m, siphon=True):
    msq = m @ Matrix.Diagonal((1.0, 1.0, SQUEEZE, 1.0))
    sh.clam(mb, msq, OUT, 0.042, col, peak=(0.0, 0.0), power=0.28, n_r=8, n_a=56, inner=False)
    if siphon:
        k = m.to_scale().x
        rot = m.to_3x3().normalized()
        base = m @ Vector((0.0, 0.60, 0.0))
        sh.siphons(mb, base, rot @ Vector((0, 1, 0.12)), 0.12 * k, 0.026 * k, SIPHON, SIPHON_TIP, sides=8)
    # the foot end, pale and soft, peeping from the front gape
    mb.add(nh.ellipsoid(tuple(m @ Vector((0.0, -0.64, 0.0))),
                        (0.025 * m.to_scale().x,) * 3, subdivisions=1), (0.86, 0.72, 0.60))


def build():
    mb = nh.MeshBuilder()
    up = Matrix.Rotation(math.radians(90), 4, "X")      # posterior (+u) up
    for x, y, yaw, lean, k in ((-0.30, -0.20, 10, 4, 1.0), (0.10, 0.18, 70, -6, 0.9),
                               (-0.52, 0.36, -30, 8, 0.85), (0.40, -0.05, 120, 5, 0.8)):
        m = (Matrix.Translation((x, y, 0.06 * k)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(lean), 4, "Y") @ up @ Matrix.Scale(k, 4))
        razor(mb, m)
    # one dug out, lying on its side
    m = (Matrix.Translation((0.05, -0.55, 0.06)) @ Matrix.Rotation(math.radians(-75), 4, "Z") @
         Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Scale(0.85, 4))
    razor(mb, m, siphon=False)
    return sh.finish_buried(mb, NAME, roughness=0.3)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
