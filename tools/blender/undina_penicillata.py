"""
Procedural Undina penicillata (Late Jurassic coelacanth, Solnhofen, Germany) for map colonies.

A Jurassic coelacanth about 50 cm long, a relative of the living Latimeria: a stout,
deep-bellied body with large rounded scales, a big head with a wide mouth, fleshy,
limb-like lobed pectoral, pelvic, second dorsal and anal fins on short stalks, a spiny
first dorsal fin, and the coelacanths' distinctive three-lobed tail with a small extra lobe
sticking out of the middle. Painted dark steel-blue with pale blotches (like the living
coelacanth) and a lighter belly. Built with nh_jur_fish. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/undina_penicillata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Undina.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_fish as fish  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_fish as jf  # noqa: E402
import nh_foil  # noqa: E402
from mathutils import noise, Vector  # noqa: E402

BACK = (0.14, 0.18, 0.26)
FLANK = (0.24, 0.30, 0.40)
BELLY = (0.56, 0.60, 0.64)
BLOTCH = (0.78, 0.80, 0.80)
FIN = (0.18, 0.22, 0.30)

OUT = jf.Outline([(-0.72, 0.02, -0.06, 0.03), (-0.68, 0.09, -0.12, 0.08), (-0.55, 0.16, -0.17, 0.12), (-0.4, 0.2, -0.2, 0.13),
                  (-0.15, 0.21, -0.21, 0.13), (0.1, 0.17, -0.17, 0.1), (0.3, 0.11, -0.11, 0.07), (0.45, 0.07, -0.07, 0.045),
                  (0.6, 0.05, -0.05, 0.03), (0.68, 0.04, -0.04, 0.02)])
# deeper body (depth ~0.3 of the total length on the Solnhofen slabs)
OUT = jf.Outline([(y, t * 1.12, b * 1.12, w * 1.04) for y, t, b, w in OUT.rows])


def skin(co):
    zt, zb = OUT.top(co.y), OUT.bot(co.y)
    z = (co.z - (zt + zb) * 0.5) / max(0.01, (zt - zb) * 0.5)
    c = nh.lerp(BELLY, FLANK, nh.smoothstep(-0.8, -0.2, z))
    c = nh.lerp(c, BACK, nh.smoothstep(0.3, 0.9, z))
    blot = nh.smoothstep(0.3, 0.5, noise.noise(Vector((co.x * 3.0, co.y, co.z)) * 16.0))
    c = nh.lerp(c, BLOTCH, 0.55 * blot * nh.smoothstep(-0.6, 0.0, z))
    # round scales
    s = math.sin(co.y * 60) * math.sin(co.z * 60)
    c = tuple(v * (0.9 + 0.1 * s) for v in c)
    return c


def fin_col(co, n):
    """Fins: steel blue, darkening toward the rims, with a few pale flecks."""
    c = nh.lerp(FIN, (0.10, 0.12, 0.18), nh.smoothstep(0.1, 0.25, abs(co.z) + abs(co.x)))
    fl = nh.smoothstep(0.42, 0.55, noise.noise(Vector((co.x, co.y, co.z)) * 22.0))
    return nh.lerp(c, BLOTCH, 0.4 * fl)


def lobe_fin(mb, base, tip, r, blade_len, blade_w, color, chord=(0, 1, 0)):
    """A lobed fin: a fleshy, scaled stalk running into the middle of a leaf-shaped fan of fin
    rays (an aerofoil paddle with a rounded tip, nh_foil), as in Latimeria."""
    b, t = Vector(base), Vector(tip)
    d = (t - b).normalized()
    mb.add(nh.tube([b, b.lerp(t, 0.5), t, t + d * blade_len * 0.35], [r * 1.3, r * 1.1, r * 0.75, r * 0.3], sides=10), FLANK)
    L, w = blade_len + (t - b).length * 0.5, blade_w * 1.15
    st = [(0.0, -w * 0.15, w * 0.2), (L * 0.3, -w * 0.32, w * 0.42), (L * 0.6, -w * 0.4, w * 0.5),
          (L * 0.85, -w * 0.28, w * 0.36), (L, -w * 0.05, w * 0.08)]
    mb.add(nh_foil.foil(b.lerp(t, 0.5), chord, d, st, 0.014, rows=10, nc=7), color)


def build():
    mb = nh.MeshBuilder()
    OUT.body(mb, skin, stations=120, ring=40)
    up, down = (0, 0, 1), (0, 0, -1)
    # first dorsal: a tall, rounded fan of stiff rays over the middle of the back
    mb.add(nh_foil.foil((0, -0.2, OUT.top(-0.16) - 0.02), (0, 1, 0), up,
                        [(0.0, 0.0, 0.16), (0.06, 0.03, 0.17), (0.12, 0.07, 0.16), (0.16, 0.11, 0.15), (0.18, 0.14, 0.15)],
                        0.016, rows=10, nc=7), fin_col)
    # lobed second dorsal and anal fins, opposite each other in front of the tail
    lobe_fin(mb, (0, 0.2, OUT.top(0.2) - 0.02), (0, 0.27, OUT.top(0.2) + 0.05), 0.022, 0.11, 0.1, fin_col)
    lobe_fin(mb, (0, 0.2, OUT.bot(0.2) + 0.02), (0, 0.27, OUT.bot(0.2) - 0.05), 0.022, 0.11, 0.1, fin_col)
    # diphycercal three-lobed tail: broad upper and lower lobes along the tail axis with rounded
    # tips, and the small extra lobe on the axis between them
    lobe = [(0.0, 0.0, 0.36), (0.05, 0.06, 0.37), (0.1, 0.13, 0.36), (0.15, 0.21, 0.34), (0.175, 0.27, 0.32)]
    mb.add(nh_foil.foil((0, 0.38, OUT.top(0.45) - 0.012), (0, 1, 0), up, lobe, 0.018, rows=10, nc=8), fin_col)
    mb.add(nh_foil.foil((0, 0.38, OUT.bot(0.45) + 0.012), (0, 1, 0), down, lobe, 0.018, rows=10, nc=8), fin_col)
    mb.add(nh.tube([(0, 0.62, 0.0), (0, 0.72, 0.0), (0, 0.8, 0.0)], [0.022, 0.014, 0.006], sides=8), FLANK)
    for d in (up, down):
        mb.add(nh_foil.foil((0, 0.74, 0.0), (0, 1, 0), d,
                            [(0.0, 0.0, 0.1), (0.025, 0.02, 0.11), (0.045, 0.06, 0.1), (0.05, 0.08, 0.095)], 0.008,
                            rows=6, nc=6), fin_col)
    # lobed pectoral (behind the gill cover) and pelvic fins (mid-belly), swept back
    for sx in (1, -1):
        lobe_fin(mb, (sx * 0.1, -0.36, -0.09), (sx * 0.16, -0.29, -0.14), 0.022, 0.12, 0.09, fin_col)
        lobe_fin(mb, (sx * 0.07, -0.02, -0.18), (sx * 0.11, 0.05, -0.23), 0.02, 0.1, 0.08, fin_col)
        pts = []
        for k in range(8):
            z = -0.17 + k * 0.047
            y = -0.43 + 0.03 * math.sin(k / 7 * math.pi)  # gill cover: head ~1/4 of the length
            pts.append((sx * (fish.surface_x(OUT.top, OUT.bot, OUT.width, y, z) + 0.002), y, z))
        mb.add(nh.tube(pts, [0.006] * len(pts), sides=4), (0.08, 0.10, 0.14))
    # eyes set in the head: a dark ring with a green-gold eyeshine, not a pale goggle
    fish.eyes(mb, -0.6, 0.05, fish.surface_x(OUT.top, OUT.bot, OUT.width, -0.6, 0.05) - 0.004, 0.021, (0.10, 0.13, 0.14),
              pupil=(0.12, 0.16, 0.08))
    return kit.finish(mb, "Undina", pivot="center", roughness=0.4)


if __name__ == "__main__":
    nh.run(build, "Undina", **fish.PREVIEW)
