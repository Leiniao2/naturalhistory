"""
Procedural Proplebeia dominicana (Early Miocene Dominican amber, about 18 million years old; a
stingless bee) for map colonies (Swarm style).

A tiny, stocky stingless bee about 4 mm long: a broad dark head with large eyes and elbowed
antennae, a rounded, hairy, dark brown thorax, a short, rounded gaster with pale bands, and
broad hind legs carrying lumps of pollen or sticky tree resin in their baskets; clear, see-through
wings (nh_model.WING_ALPHA) with the weak, reduced venation of stingless bees (Meliponini, laid
by hand as apis_mellifera's): strong veins only in the basal half, a large stigma, the marginal
cell open at its end and the submarginal cells barely marked; the outer half of the wing bare.
Own geometry in this script (adapted from apis_mellifera: wings, legs, pile), finished with
nh_b3_insects_fossil_kit.finish_flier.
Faces -Y, pivot at the body centre.

Output: Assets/Resources/Models/Species/Proplebeia.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402
import apis_mellifera as bee  # noqa: E402

VEIN, VEIN_FINE = (0.30, 0.24, 0.16), (0.52, 0.48, 0.40)
# Stingless bee forewing (Meliponini), in wing lengths as apis_mellifera's: the costa and
# subcosta+radius strong to a large stigma; the marginal cell beyond weakly outlined and open at
# its end (Rs fades out); the basal, medial and cubital cells closed, the first submarginal and
# discal cells only faintly marked, M and Cu fading out at mid-wing.
FORE = [
    ([(0.0, 0.035), (0.15, 0.018), (0.30, 0.008), (0.40, 0.004)], 1.4),             # costa
    ([(0.01, 0.050), (0.15, 0.037), (0.30, 0.024), (0.40, 0.012), (0.43, 0.006)], 1.2),  # Sc + R
    ([(0.55, 0.004), (0.66, 0.008), (0.74, 0.020)], 0.45),                           # R1 (marginal cell, front)
    ([(0.47, 0.025), (0.56, 0.050), (0.66, 0.060), (0.74, 0.058)], 0.45),            # Rs
    ([(0.74, 0.058), (0.80, 0.050)], 0.2),                                           # Rs fading out: the cell open
    ([(0.015, 0.075), (0.12, 0.108), (0.24, 0.145)], 1.0),                           # M + Cu
    ([(0.24, 0.145), (0.27, 0.110), (0.30, 0.080)], 0.85),                           # basal vein
    ([(0.30, 0.080), (0.32, 0.048), (0.34, 0.022)], 0.7),                            # Rs, 1st part
    ([(0.30, 0.080), (0.40, 0.098), (0.48, 0.112)], 0.6),                            # Rs + M
    ([(0.48, 0.112), (0.58, 0.130), (0.66, 0.142)], 0.25),                           # M, faint
    ([(0.50, 0.033), (0.49, 0.075), (0.48, 0.112)], 0.25),                           # 1rs-m, faint
    ([(0.24, 0.145), (0.33, 0.190), (0.44, 0.214), (0.52, 0.226)], 0.6),             # Cu
    ([(0.52, 0.226), (0.62, 0.240)], 0.2),                                           # Cu fading out
    ([(0.52, 0.119), (0.52, 0.172), (0.52, 0.226)], 0.25),                           # 1m-cu, faint
    ([(0.03, 0.095), (0.15, 0.150), (0.27, 0.205)], 0.6),                            # anal vein
    ([(0.285, 0.170), (0.27, 0.205)], 0.5),                                          # cu-a
]
STIGMA = [(0.380, 0.008), (0.430, 0.001), (0.530, 0.002), (0.540, 0.010), (0.500, 0.024), (0.420, 0.020)]
HIND = [  # hindwing: barely any veins - the front margin, a short closed cell at the base
    ([(0.0, 0.034), (0.20, 0.024), (0.40, 0.012), (0.50, 0.005)], 0.9),              # C + Sc + R
    ([(0.36, 0.018), (0.48, 0.045), (0.58, 0.055)], 0.25),                           # Rs, faint
    ([(0.012, 0.068), (0.15, 0.098), (0.28, 0.125)], 0.7),                           # M + Cu
    ([(0.28, 0.125), (0.31, 0.070), (0.34, 0.020)], 0.4),                            # basal vein
    ([(0.28, 0.125), (0.42, 0.145)], 0.25),                                          # M, faint
    ([(0.28, 0.125), (0.38, 0.170)], 0.25),                                          # Cu, faint
    ([(0.03, 0.090), (0.13, 0.150)], 0.4),                                           # anal vein
]

# ---------------------------------------------------------------- body (own geometry)
# Scale: 1 mm = 0.2 units. Worker (Camargo, Grimaldi & Pedro 2000): body ~3.7 mm, head width
# 1.31 mm, forewing 2.75 mm. Stocky: head as wide as the thorax, a short, broad, blunt-tipped
# metasoma (no sting), integument black and shiny with sparse short pile; broad spoon-shaped hind
# tibiae (corbiculae) carrying resin lumps; elbowed antennae.
from mathutils import Vector  # noqa: E402
import math  # noqa: E402

BLACK = (0.045, 0.038, 0.032)
SHINE = (0.16, 0.13, 0.11)
PILE = (0.34, 0.27, 0.19)        # sparse greyish-brown pile on the thorax sides
PALE = (0.78, 0.66, 0.38)        # pale face marks (paraocular stripes, as in Plebeia: inferred)
MARGIN = (0.22, 0.14, 0.08)      # translucent brown hind margins of the tergites
LEG = (0.10, 0.075, 0.055)
LEG_JOINT = (0.06, 0.045, 0.035)
TARSUS = (0.28, 0.18, 0.10)
RESIN = (0.82, 0.50, 0.12)       # amber-coloured resin load in the corbicula
EYE, EYE_SHEEN = (0.07, 0.06, 0.055), (0.30, 0.26, 0.22)
WING_MEM = (0.68, 0.65, 0.59)    # faintly smoky (see-through in game)

HEAD = Vector((0.0, -0.315, 0.015))
THORAX = Vector((0.0, -0.13, 0.03))
ABD0 = Vector((0.0, -0.015, 0.02))
ABD_LEN = 0.265


def shiny(base, shine=SHINE):
    def col(co, n):
        return nh.lerp(base, shine, max(0.0, n.z) ** 3 * 0.8)
    return col


def build_head(mb):
    def shape(n):  # broad, flat-faced, slightly narrower toward the mouth
        return 1.0 - 0.20 * max(0.0, -n.z) * (1.0 - abs(n.x)) - 0.10 * max(0.0, -n.y) * max(0.0, n.z)
    head = nh.uv_ellipsoid(HEAD, (0.128, 0.072, 0.112), 18, 12, deform=shape)
    mb.add(head, shiny(BLACK))
    for s in (-1, 1):
        def eye_col(co, n):
            return nh.lerp(EYE, EYE_SHEEN, max(0.0, n.z) * 0.5 + max(0.0, -n.y) * 0.3)
        mb.add(nh.uv_ellipsoid(HEAD + Vector((s * 0.100, -0.004, 0.012)), (0.036, 0.052, 0.092), 10, 8), eye_col)
        # pale paraocular stripe along the inner eye margin (inferred from living Plebeia)
        mb.add(nh.uv_ellipsoid(HEAD + Vector((s * 0.056, -0.060, -0.004)), (0.011, 0.012, 0.058), 6, 8), PALE)
        # mandibles
        mb.add(nh.tube([HEAD + Vector((s * 0.045, -0.035, -0.090)), HEAD + Vector((s * 0.015, -0.058, -0.108))],
                       [0.012, 0.005], sides=5), MARGIN)
    # clypeus: a low pale-edged plate
    mb.add(nh.uv_ellipsoid(HEAD + Vector((0, -0.055, -0.045)), (0.045, 0.022, 0.035), 10, 6), shiny(BLACK))
    for x, y in ((0.0, -0.022), (-0.024, 0.0), (0.024, 0.0)):  # ocelli
        mb.add(nh.uv_ellipsoid(HEAD + Vector((x, y, 0.108)), (0.010, 0.010, 0.007), 6, 4), EYE_SHEEN)
    # elbowed antennae: scape up and forward from low on the face, flagellum bent forward and out
    for s in (-1, 1):
        base = HEAD + Vector((s * 0.022, -0.066, 0.010))
        elbow = base + Vector((s * 0.018, -0.040, 0.085))
        mid = elbow + Vector((s * 0.050, -0.075, 0.020))
        tip = elbow + Vector((s * 0.105, -0.150, -0.030))
        mb.add(nh.tube([base, elbow], [0.010, 0.009], sides=6), BLACK)
        mb.add(nh.tube([elbow, mid, tip], [0.0095, 0.010, 0.009], sides=6), (0.16, 0.10, 0.06))


def build_thorax(mb):
    fb = nh.MeshBuilder()
    fb.add(nh.uv_ellipsoid(THORAX, (0.122, 0.135, 0.118), 18, 12,
                           deform=lambda n: 1.0 + 0.05 * max(0.0, n.z)), BLACK)                 # domed scutum
    fb.add(nh.uv_ellipsoid(THORAX + Vector((0, 0.105, 0.055)), (0.085, 0.045, 0.040), 12, 8), BLACK)  # scutellum shelf
    fb.add(nh.uv_ellipsoid(HEAD.lerp(THORAX, 0.55), (0.045, 0.045, 0.045), 8, 6), BLACK)        # neck
    fb.add(nh.uv_ellipsoid(THORAX.lerp(ABD0, 0.85), (0.040, 0.035, 0.036), 8, 6), BLACK)        # petiole
    body = fb.fuse(voxel=0.016, smooth=4)
    bee.fuzz_displace(body, 0.004, 60.0, mask=lambda co: 0.3 + 0.7 * (1.0 - abs(co.z - THORAX.z) / 0.12))
    shine = shiny(BLACK)
    pile = bee.fuzz_col(PILE, (0.55, 0.47, 0.36), BLACK, 55.0)

    def col(co, n):
        side = abs(n.x)
        return nh.lerp(shine(co, n), pile(co, n), 0.55 * nh.smoothstep(0.55, 0.95, side))
    mb.add(body, col)


def build_abdomen(mb):
    """Short, broad, blunt metasoma: an egg, widest at its first third, rounded off at the end."""
    n_seg, steps = 5, 30
    pts, radii = [], []
    for i in range(steps + 1):
        t = i / steps
        pts.append(ABD0 + Vector((0.0, t * ABD_LEN, -0.06 * t * t)))
        phase = (t * n_seg) % 1.0
        step = 1.0 - 0.05 * nh.smoothstep(0.8, 1.0, phase)
        r = 0.130 * math.sin(math.pi * (0.10 + t * 0.90)) ** 0.42 * (1.0 - 0.06 * t)
        radii.append(r * step)
    radii[0] = 0.035
    radii[-1] = 0.0
    abd = nh.tube(pts, radii, sides=18, scale_xy=(1.0, 0.80))
    shine = shiny(BLACK)

    def col(co, n):
        t = max(0.0, min(0.999, (co.y - ABD0.y) / ABD_LEN))
        phase = (t * n_seg) % 1.0
        c = shine(co, n)
        if phase > 0.80 and t > 0.12:
            c = nh.lerp(c, MARGIN, 0.6)   # translucent tergite margins
        return c
    mb.add(abd, col)


def leg(mb, points, radii, col=LEG):
    bee.leg(mb, points, radii, col)


def build_legs(mb):
    for s in (-1, 1):
        hip = THORAX + Vector((s * 0.045, -0.075, -0.095))   # fore legs, tucked forward
        leg(mb, [hip, hip + Vector((s * 0.050, -0.020, -0.040)), hip + Vector((s * 0.045, -0.080, -0.045)),
                 hip + Vector((s * 0.035, -0.115, -0.065))], [0.013, 0.011, 0.009, 0.006])
        hip = THORAX + Vector((s * 0.055, -0.005, -0.105))   # middle legs
        leg(mb, [hip, hip + Vector((s * 0.070, 0.010, -0.040)), hip + Vector((s * 0.055, 0.080, -0.070)),
                 hip + Vector((s * 0.045, 0.125, -0.085))], [0.013, 0.011, 0.009, 0.006])
        # hind legs: femur, then the broad, flat, spoon-shaped tibia (corbicula) widening to its
        # end, a broad basitarsus, slender tarsus; resin lump packed on the tibia
        hip = THORAX + Vector((s * 0.060, 0.055, -0.100))
        knee = hip + Vector((s * 0.080, 0.045, -0.045))
        ankle = knee + Vector((s * 0.025, 0.150, -0.110))
        leg(mb, [hip, knee], [0.015, 0.013])
        tib = nh.tube([knee, knee.lerp(ankle, 0.5), ankle], [0.014, 0.030, 0.042], sides=10, scale_xy=(0.35, 1.0))
        mb.add(tib, shiny(BLACK))
        bt_end = ankle + Vector((s * 0.006, 0.050, -0.030))
        mb.add(nh.tube([ankle, bt_end], [0.026, 0.020], sides=8, scale_xy=(0.40, 1.0)), BLACK)
        mb.add(nh.tube([bt_end, bt_end + Vector((s * 0.004, 0.035, -0.020))], [0.008, 0.005], sides=5), TARSUS)
        basket = knee.lerp(ankle, 0.66) + Vector((s * 0.018, 0.0, 0.004))
        mb.add(nh.uv_ellipsoid(basket, (0.026, 0.044, 0.030), 10, 7,
                               deform=lambda n: 1.0 + 0.08 * math.sin(n.x * 9 + n.y * 7)), RESIN)


def build():
    mb = nh.MeshBuilder()
    build_head(mb)
    build_thorax(mb)
    build_abdomen(mb)
    build_legs(mb)
    for mirror in (False, True):  # forewing 2.75 mm = 0.55; hindwing about 0.7 of it
        bee.place(bee.build_wing(0.55, bee.APIS_FORE_OUTLINE, FORE, 21 + mirror, stigma=STIGMA, membrane=WING_MEM,
                                 vein=VEIN, vein_fine=VEIN_FINE, stigma_col=(0.20, 0.14, 0.08), vein_w=0.0045),
                  mb, mirror, hinge=(0.075, -0.16, 0.115), sweep_deg=26, lift_deg=24)
        bee.place(bee.build_wing(0.39, bee.APIS_HIND_OUTLINE, HIND, 23 + mirror, hamuli=(0.46, 0.56, 6),
                                 membrane=WING_MEM, vein=VEIN, vein_fine=VEIN_FINE, vein_w=0.0045),
                  mb, mirror, hinge=(0.075, -0.09, 0.105), sweep_deg=40, lift_deg=18)
    return k.finish_flier(mb, "Proplebeia", half_body=0.128)


if __name__ == "__main__":
    nh.run(build, "Proplebeia", background=(0.36, 0.26, 0.10),
           views=((35, 30), (0, 80), (-90, 8)))
