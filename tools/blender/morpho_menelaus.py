"""
Procedural blue morpho (Morpho menelaus) for map swarms, the male.

One of the largest butterflies of the Central and South American rainforests, 13-15 cm across,
whose upper wings are a brilliant metallic blue made by the structure of the scales, not by
pigment. Mid-flap, wings open in a shallow V so the blue shows from above: the broad forewings
with a narrow black costal edge and a black apex and outer margin with small white spots, the
rounded, gently scalloped hindwings with a narrow black margin, the blue brightest near the body
and deepening to the edges. The undersides are dull brown, the camouflage it flashes as it
flaps: rows of eye-spots (a tan ring, a black ring, a red-brown centre and a white pupil) parallel
to the outer margins, three on the forewing and four on the hindwing, cream streaks near the
leading edge and a darker, wavy submarginal band. Dark brown hairy body, big eyes and long
clubbed antennae. Wings are layered slabs (as in monarch_butterfly.py, whose helpers it uses), so
the top and underside patterns each show on their own side.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/morpho_menelaus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MorphoMenelaus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_co_land_quad as q  # noqa: E402
import monarch_butterfly as mo  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

FEMALE = "--female" in sys.argv   # femaleModel: the blue cut back by broad black borders with white and orange spots
NAME = "MorphoMenelausFemale" if FEMALE else "MorphoMenelaus"
ORANGE = q.srgb(0.92, 0.52, 0.12)
C = q.srgb
BLUE_DEEP = C(0.08, 0.40, 0.92)      # metallic blue at the wing edges
BLUE = C(0.18, 0.60, 1.00)           # the bright sheen mid-wing
BLUE_BRIGHT = C(0.10, 0.42, 0.88)    # darker again near the body
BORDER = C(0.04, 0.04, 0.06)
WHITE = C(0.95, 0.95, 0.92)
UNDER = C(0.55, 0.37, 0.18)          # brown underside
UNDER_DARK = C(0.36, 0.22, 0.11)
CREAM = C(0.88, 0.80, 0.62)
RING_TAN = C(0.88, 0.68, 0.30)
RING_BLACK = C(0.07, 0.05, 0.04)
RING_RED = C(0.55, 0.24, 0.14)
BODY = C(0.16, 0.11, 0.08)
BODY_DARK = C(0.07, 0.05, 0.04)
EYE = C(0.10, 0.08, 0.06)

T = 0.004    # slab thickness; top layers stack up, underside layers stack down


def scallop(outline, lo, hi, amp=0.010, waves=1.0):
    """Gently scalloped outer margin: push the margin points in and out alternately."""
    out = list(outline)
    for i in range(lo, hi + 1):
        k = 1.0 if (i - lo) % 2 == 0 else -0.4
        x, y = out[i]
        r = math.hypot(x, y) or 1.0
        out[i] = (x + x / r * amp * k * waves, y + y / r * amp * k * waves)
    return out


FOREWING = [(0.030, -0.060), (0.120, -0.135), (0.250, -0.215), (0.400, -0.285), (0.520, -0.325),
            (0.595, -0.320), (0.630, -0.270), (0.620, -0.190), (0.595, -0.105), (0.560, -0.025),
            (0.505, 0.045), (0.410, 0.090), (0.290, 0.105), (0.170, 0.090), (0.080, 0.050),
            (0.035, 0.010)]
FORE_ANCHOR = (0.06, -0.02)
HINDWING = scallop([(0.030, 0.000), (0.130, -0.020), (0.260, -0.010), (0.375, 0.040), (0.455, 0.115),
                    (0.490, 0.205), (0.475, 0.290), (0.420, 0.365), (0.340, 0.420), (0.245, 0.445),
                    (0.155, 0.425), (0.085, 0.360), (0.045, 0.240), (0.030, 0.110)], 4, 11)
HIND_ANCHOR = (0.06, 0.08)


def layer(outline, level, col, below=False):
    """A slab of the outline whose visible face sits `level` slab-steps above (or below) the wing."""
    bm = mo.slab(outline, T)
    dz = (level * 0.0012 + T * 0.5) * (-1 if below else 1)
    nh.transform(bm, Matrix.Translation((0, 0, dz)))
    return bm, col


def disc(c, r, level, col, below=False, sides=10):
    bm = mo.disc(c, r, T, sides)
    dz = (level * 0.0012 + T * 0.5) * (-1 if below else 1)
    nh.transform(bm, Matrix.Translation((0, 0, dz)))
    return bm, col


def eyespot(c, r, level0):
    """An underside eye-spot: tan ring, black ring, red-brown centre, white pupil."""
    return [disc(c, r, level0, RING_TAN, True, 12), disc(c, r * 0.78, level0 + 1, RING_BLACK, True, 12),
            disc(c, r * 0.58, level0 + 2, RING_RED, True, 10), disc((c[0] + r * 0.08, c[1] - r * 0.1), r * 0.22,
                                                                     level0 + 3, WHITE, True, 7)]


def forewing():
    parts = []
    # underside: brown, a darker submarginal band, cream streaks near the leading edge, eye-spots
    parts.append(layer(FOREWING, 0, UNDER, below=True))
    parts.append(layer(mo.inset(FOREWING, FORE_ANCHOR, 0.97), 1, UNDER_DARK, below=True))
    parts.append(layer(mo.inset(FOREWING, FORE_ANCHOR, 0.86), 2, UNDER, below=True))
    for c, r in (((0.30, -0.165), 0.028), ((0.40, -0.125), 0.036), ((0.47, -0.065), 0.030)):
        parts += eyespot(c, r, 3)
    for a, b, w in (((0.16, -0.135), (0.27, -0.205), 0.008), ((0.40, -0.255), (0.50, -0.285), 0.007),
                    ((0.53, -0.265), (0.57, -0.255), 0.006)):
        bm = mo.ribbon([a, b], w, w * 0.6, T)
        nh.transform(bm, Matrix.Translation((0, 0, -(3 * 0.0012 + T * 0.5))))
        parts.append((bm, CREAM))
    # upper side: black border (costa, apex, outer margin), metallic blue field, white apex dots
    parts.append(layer(FOREWING, 0, BORDER))
    k = 0.66 if FEMALE else 1.0
    blue = mo.inset(FOREWING, (0.03, 0.06), 0.90 * k)
    parts.append(layer(blue, 1, BLUE_DEEP))
    parts.append(layer(mo.inset(FOREWING, (0.03, 0.06), 0.72 * k), 2, BLUE))
    parts.append(layer(mo.inset(FOREWING, (0.03, 0.06), 0.45 * k), 3, BLUE_BRIGHT))
    for c, r in (((0.565, -0.290), 0.009), ((0.595, -0.245), 0.008), ((0.600, -0.195), 0.007),
                 ((0.540, -0.300), 0.007)):
        parts.append(disc(c, r, 4, WHITE))
    if FEMALE:  # a row of white spots across the broad black border, orange dots along the margin
        for c in ((0.45, -0.24), (0.50, -0.19), (0.52, -0.12), (0.50, -0.05), (0.45, 0.02)):
            parts.append(disc(c, 0.014, 4, WHITE))
        for c in ((0.58, -0.14), (0.56, -0.07), (0.52, 0.0), (0.46, 0.06)):
            parts.append(disc(c, 0.009, 4, ORANGE))
    return parts


def hindwing():
    parts = []
    parts.append(layer(HINDWING, 0, UNDER, below=True))
    parts.append(layer(mo.inset(HINDWING, HIND_ANCHOR, 0.96), 1, UNDER_DARK, below=True))
    parts.append(layer(mo.inset(HINDWING, HIND_ANCHOR, 0.84), 2, UNDER, below=True))
    for c, r in (((0.34, 0.075), 0.030), ((0.39, 0.165), 0.036), ((0.37, 0.265), 0.034), ((0.30, 0.345), 0.028)):
        parts += eyespot(c, r, 3)
    bm = mo.ribbon([(0.10, 0.05), (0.20, 0.08), (0.27, 0.15)], 0.010, 0.006, T)
    nh.transform(bm, Matrix.Translation((0, 0, -(3 * 0.0012 + T * 0.5))))
    parts.append((bm, CREAM))
    parts.append(layer(HINDWING, 0, BORDER))
    k = 0.68 if FEMALE else 1.0
    parts.append(layer(mo.inset(HINDWING, (0.03, 0.02), 0.93 * k), 1, BLUE_DEEP))
    parts.append(layer(mo.inset(HINDWING, (0.03, 0.02), 0.76 * k), 2, BLUE))
    parts.append(layer(mo.inset(HINDWING, (0.03, 0.02), 0.45 * k), 3, BLUE_BRIGHT))
    if FEMALE:
        for c in ((0.38, 0.10), (0.40, 0.20), (0.37, 0.29), (0.30, 0.36), (0.21, 0.39)):
            parts.append(disc(c, 0.012, 4, ORANGE))
    return parts


def body(mb):
    mb.add(nh.uv_ellipsoid((0, -0.090, 0.005), (0.030, 0.030, 0.030), 14, 10), BODY)            # head
    for x in (-0.022, 0.022):
        mb.add(nh.uv_ellipsoid((x, -0.104, 0.010), (0.017, 0.017, 0.019), 10, 8), EYE)
    mb.add(nh.uv_ellipsoid((0, -0.025, 0.010), (0.044, 0.070, 0.044), 16, 12), BODY_DARK)       # hairy thorax
    mb.add(nh.tube([(0, 0.035, 0.006), (0, 0.10, -0.004), (0, 0.17, -0.012), (0, 0.225, -0.018),
                    (0, 0.255, -0.022)], [0.030, 0.028, 0.022, 0.014, 0.0], sides=12), BODY)    # abdomen
    for s in (-1, 1):
        pts = [(s * 0.010, -0.112, 0.024), (s * 0.045, -0.210, 0.070), (s * 0.080, -0.305, 0.110)]
        mb.add(nh.tube(pts, [0.0035, 0.003, 0.003], sides=5), BODY_DARK)
        mb.add(nh.uv_ellipsoid((s * 0.084, -0.316, 0.115), (0.007, 0.016, 0.007), 8, 6), BODY_DARK)
        for y in (-0.055, -0.025, 0.008):
            pts = [(s * 0.018, y, -0.022), (s * 0.050, y - 0.004, -0.060), (s * 0.058, y + 0.040, -0.098)]
            mb.add(nh.tube(pts, [0.0045, 0.0035, 0.002], sides=4), BODY_DARK)
    mb.add(nh.tube([(0, -0.114, -0.012), (0, -0.124, -0.030), (0, -0.114, -0.040), (0, -0.106, -0.032)],
                   [0.003, 0.003, 0.003, 0.002], sides=4), BODY_DARK)


def place(parts, mb, mirror, lift_deg, hinge, sweep_deg=0.0):
    """monarch_butterfly.place with flat shading, so the thin slabs don't look puffy."""
    m = (Matrix.Translation(Vector(hinge)) @ Matrix.Rotation(math.radians(-lift_deg), 4, "Y")
         @ Matrix.Rotation(math.radians(sweep_deg), 4, "Z"))
    if mirror:
        m = Matrix.Scale(-1, 4, Vector((1, 0, 0))) @ m
    import bmesh
    for bm, col in parts:
        nh.transform(bm, m)
        if mirror:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        mb.add(bm, col, smooth=False)


def build():
    q.standard_view()
    mb = nh.MeshBuilder()
    body(mb)
    for mirror in (False, True):
        place(forewing(), mb, mirror, lift_deg=20, hinge=(0.025, -0.028, 0.020), sweep_deg=-4)
        place(hindwing(), mb, mirror, lift_deg=14, hinge=(0.025, 0.002, 0.010), sweep_deg=2)
    return mb.to_object(NAME, roughness=0.35)


# The caterpillar (species.json forms "caterpillar"): red-brown with bright yellow-green patches
# on the back, covered in irritant bristles (Wikipedia), final instar ~7-8 cm against the adult's
# ~13 cm span (the model's span is ~1.22 units, so ~0.70 units long); a forked tail; reddish
# hairy head.
RED_BROWN, LIME = (0.45, 0.16, 0.08), (0.62, 0.86, 0.18)
LARVA = dict(length=0.70, segs=12, rings_per_seg=4, half_w=0.048, height=0.9, groove=0.92,
             width=((0.0, 0.70), (0.12, 0.92), (0.5, 1.0), (0.85, 0.85), (1.0, 0.45)),
             col=RED_BROWN, band=(0.30, 0.10, 0.05), belly=(0.35, 0.22, 0.14),
             spots=((0.0, LIME, 0.75),), spot_seg_list=(3, 4, 7, 8),
             head_r=0.034, head_col=(0.50, 0.20, 0.10), antennae=0.006, legs=0.025, leg_col=(0.25, 0.10, 0.05),
             prolegs=(5, 6, 7, 8, 11), setae=5, seta_len=0.05, seta_col=(0.70, 0.40, 0.22), gloss=0.3,
             filaments=((11, 0.05, RED_BROWN),))


if __name__ == "__main__" and "--larva" in sys.argv:
    import nh_b3_insects_living_kit as lk
    nh.run(lambda: lk.larva(LARVA, "MorphoMenelausCaterpillar"), "MorphoMenelausCaterpillar", **lk.GROUND_VIEWS)
elif __name__ == "__main__":
    nh.run(build, NAME, background=(0.30, 0.42, 0.30), views=((35, 30), (0, 75), (-90, 10), (180, -35)))
