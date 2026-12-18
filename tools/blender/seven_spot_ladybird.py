"""
Procedural seven-spot ladybird (Coccinella septempunctata) for map colonies.

The beetle alone, standing on the ground: glossy domed red elytra
with seven crisp black spots (three per wing case plus one shared behind the
pronotum) built as thin caps that follow the dome, a black pronotum with white
front corners, small black head, short legs and antennae. The gloss is baked into
the vertex colours as a soft highlight, since the map shader is diffuse only.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/seven_spot_ladybird.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/SevenSpotLadybird.fbx
--flight: SevenSpotLadybirdFlight.fbx, the beetle alone in flight (nh_flight): the spotted red
elytra raised and held out to the sides, the thin translucent-brown hind wings spread far out
along X beyond them (these are what the map's wing beat swings), legs tucked; pivot at the body
centre.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_flight  # noqa: E402
import nh_model as nh  # noqa: E402
import apis_mellifera as bee  # noqa: E402  (the shared few-celled wing veins)
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

RED = (0.86, 0.07, 0.035)
RED_DARK = (0.45, 0.02, 0.02)
GLOSS = (1.0, 0.62, 0.55)
BLACK = (0.025, 0.022, 0.022)
WHITE = (0.93, 0.92, 0.88)
LIGHT_DIR = Vector((-0.45, -0.55, 0.70)).normalized()  # baked highlight direction


def dome_z(center, radii, x, y):
    dx, dy = (x - center.x) / radii[0], (y - center.y) / radii[1]
    return center.z + radii[2] * math.sqrt(max(0.0, 1.0 - dx * dx - dy * dy))


def cap(center, radii, cx, cy, r, lift=0.004, rings=3, sides=16):
    """Thin disc following the top of an ellipsoid dome, seen from above as a circle."""
    bm = bmesh.new()

    def pt(x, y):
        z = dome_z(center, radii, x, y)
        p = Vector((x, y, z))
        n = Vector(((x - center.x) / radii[0] ** 2, (y - center.y) / radii[1] ** 2,
                    (z - center.z) / radii[2] ** 2)).normalized()
        return p + n * lift
    c = bm.verts.new(pt(cx, cy))
    prev = None
    for k in range(1, rings + 1):
        rr = r * k / rings
        ring = [bm.verts.new(pt(cx + math.cos(a) * rr, cy + math.sin(a) * rr))
                for a in (i / sides * math.tau for i in range(sides))]
        for i in range(sides):
            j = (i + 1) % sides
            if prev is None:
                bm.faces.new([c, ring[i], ring[j]])
            else:
                bm.faces.new([prev[i], ring[i], ring[j], prev[j]])
        prev = ring
    return bm


def glossy(base, dark):
    def color(co, n):
        c = nh.lerp(dark, base, nh.smoothstep(-0.4, 0.5, n.z))
        h = max(0.0, n.dot(LIGHT_DIR)) ** 18
        return nh.lerp(c, GLOSS if base == RED else (0.5, 0.5, 0.5), h * 0.85)
    return color


def build_beetle(mb, z0):
    L = 0.40
    elytra_c = Vector((0.0, 0.03, z0))
    er = (0.165, 0.20, 0.15)

    def flatten(n):  # flatter belly
        return 1.0 if n.z >= 0 else 1.0 - 0.6 * min(1.0, -n.z)
    mb.add(nh.uv_ellipsoid(elytra_c, er, 32, 18, deform=flatten), glossy(RED, RED_DARK))
    # suture line between the wing cases
    pts = [Vector((0, y, dome_z(elytra_c, er, 0, y) + 0.002)) for y in (-0.16, -0.08, 0.0, 0.08, 0.16, 0.21)]
    mb.add(nh.tube(pts, [0.006, 0.006, 0.006, 0.006, 0.005, 0.003], sides=4), BLACK)
    # the seven spots
    spots = [(0.0, -0.135, 0.034)]   # spots ~15% smaller than r1 (photos)
    for s in (-1, 1):
        spots += [(s * 0.098, -0.075, 0.029), (s * 0.072, 0.045, 0.039), (s * 0.090, 0.150, 0.029)]
    for x, y, r in spots:
        mb.add(cap(elytra_c, er, x, y, r), BLACK)

    # pronotum with white front corners
    # wide, short, low shield tucked under the front of the elytra (photos: Luc Viatour, qtl1)
    pc = Vector((0.0, -0.165, z0 - 0.02))
    pr = (0.135, 0.062, 0.062)
    mb.add(nh.uv_ellipsoid(pc, pr, 20, 12), glossy(BLACK, BLACK))
    for s in (-1, 1):
        mb.add(cap(pc, pr, s * 0.092, -0.192, 0.026, lift=0.003), WHITE)
    # head
    hc = Vector((0.0, -0.228, z0 - 0.045))   # head half hidden under the pronotum
    mb.add(nh.uv_ellipsoid(hc, (0.058, 0.036, 0.038), 14, 10), BLACK)
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid(hc + Vector((s * 0.040, -0.012, 0.010)), (0.014, 0.012, 0.014), 8, 6),
               (0.10, 0.09, 0.08))
        mb.add(nh.uv_ellipsoid(hc + Vector((s * 0.022, -0.030, 0.018)), (0.010, 0.008, 0.006), 6, 4), WHITE)
        # short clubbed antennae
        a0 = hc + Vector((s * 0.030, -0.035, 0.008))
        mb.add(nh.tube([a0, a0 + Vector((s * 0.03, -0.04, 0.01)), a0 + Vector((s * 0.06, -0.06, 0.0))],
                       [0.004, 0.0035, 0.006], sides=4), BLACK)
        # legs reaching down to the ground
        for y, reach in ((-0.16, -0.05), (-0.06, 0.0), (0.05, 0.05)):
            hip = Vector((s * 0.08, y, z0 - 0.03))
            knee = Vector((s * 0.17, y + reach * 0.4, z0 - 0.02))
            foot = Vector((s * 0.20, y + reach, 0.0))
            mb.add(nh.tube([hip, knee, foot], [0.010, 0.008, 0.005], sides=5), BLACK)
    return L


def build():
    mb = nh.MeshBuilder()
    build_beetle(mb, 0.075)
    obj = mb.to_object("SevenSpotLadybird", roughness=0.35)
    nh.ground_to_zero(obj)
    return obj


MEMBRANE = (0.64, 0.52, 0.40)       # thin, light amber-brown: see-through (nh_model.WING_ALPHA)
MEMBRANE_ROOT = (0.48, 0.34, 0.22)
VEIN = (0.24, 0.15, 0.09)
VEIN_PALE = (0.40, 0.30, 0.22)

# A ladybird's hind wing veins in (u, v) (u root 0 .. tip 1, v leading 0 .. trailing edge 1):
# strong costal and radial veins along the front to the small radial cell at mid-span, only
# faint, broken ones beyond it (where the wing folds at rest), and the media, cubitus and
# anal veins fanning back to the trailing edge.
HIND_VEINS = [
    ([(0.0, 0.0), (0.40, 0.0), (0.54, 0.02)], 1.2),                               # C + Sc
    ([(0.01, 0.08), (0.28, 0.09), (0.50, 0.06)], 1.1),                            # R
    ([(0.50, 0.06), (0.57, 0.11), (0.53, 0.17), (0.45, 0.15)], 0.7),              # the radial cell
    ([(0.57, 0.08), (0.70, 0.08), (0.82, 0.12)], 0.3),                            # RA beyond the fold
    ([(0.53, 0.17), (0.72, 0.30), (0.90, 0.46)], 0.3),                            # RP
    ([(0.02, 0.20), (0.30, 0.40), (0.52, 0.62), (0.66, 0.86)], 0.6),              # MP
    ([(0.40, 0.10), (0.38, 0.22), (0.35, 0.36)], 0.5),                            # r-m
    ([(0.02, 0.30), (0.22, 0.60), (0.34, 0.92)], 0.55),                           # CuA
    ([(0.02, 0.40), (0.10, 0.68), (0.16, 0.95)], 0.45),                           # AA
]


def hind_wing_color(t, c, top):
    """Thin, see-through amber-brown membrane, darker toward the root."""
    return nh.lerp(MEMBRANE_ROOT, MEMBRANE, nh.smoothstep(0.0, 0.25, t))


def hind_wing(mb, side, seed):
    """One membranous hind wing spread far out beyond the wing cases (nh_flight loft, see-through),
    with its veins as fine ribbons on it (apis_mellifera.vein_parts)."""
    keys = dict(leading=((0.0, -0.06), (0.45, -0.08), (0.85, -0.03), (1.0, 0.06)),
                chord=((0.0, 0.16), (0.45, 0.2), (0.85, 0.16), (1.0, 0.05)),
                dihedral=((0.0, 0.0), (0.45, 0.04), (1.0, 0.06)),
                thickness=((0.0, 0.012), (1.0, 0.004)))
    half_span, root_x, y0, z0 = 0.56, 0.06, 0.02, 0.035
    bm, col = nh_flight.make_wing(side, half_span, hind_wing_color, root_x=root_x, y0=y0, z0=z0, **keys)
    mb.add(bm, col, alpha=nh.WING_ALPHA)

    def pos(u, v):
        t = u * 0.97
        c = 0.02 + 0.96 * v
        th = nh_flight.interp(keys["thickness"], t) * nh_flight.airfoil(c)
        z = z0 + nh_flight.interp(keys["dihedral"], t) + th * 0.32  # mid-way between the faces
        return Vector((side * (root_x + t * (half_span - root_x)),
                       y0 + nh_flight.interp(keys["leading"], t) + nh_flight.interp(keys["chord"], t) * c, z))
    for vbm, vcol in bee.vein_parts(pos, HIND_VEINS, seed, 0.0024, VEIN, VEIN_PALE, thickness=0.016):
        mb.add(vbm, vcol, smooth=False)


def elytron(mb, side):
    """One wing case with its spots, raised from the hinge along the back and held out to the side."""
    part = nh.MeshBuilder()
    ec = Vector((side * 0.082, 0.03, 0.0))
    er = (0.085, 0.20, 0.075)

    def flatten(n):
        return 1.0 if n.z >= 0 else 1.0 - 0.8 * min(1.0, -n.z)
    part.add(nh.uv_ellipsoid(ec, er, 24, 14, deform=flatten), glossy(RED, RED_DARK))
    # its three spots and half of the shared one behind the pronotum
    for x, y, r in ((side * 0.012, -0.135, 0.03), (side * 0.098, -0.075, 0.034), (side * 0.072, 0.045, 0.046),
                    (side * 0.090, 0.150, 0.034)):
        part.add(cap(ec, er, x, y, r), BLACK)
    # raise it about the hinge: the outer edge swings up and out
    hinge = Vector((side * 0.01, 0.0, 0.04))
    nh.transform(part.bm, Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(-side * 55), 4, "Y")
                 @ Matrix.Rotation(math.radians(-12), 4, "X") @ Matrix.Translation(-hinge))
    mb.add(part.bm)


def build_flight():
    mb = nh.MeshBuilder()
    # Dark abdomen and thorax under the open wing cases
    mb.add(nh.uv_ellipsoid((0.0, 0.03, -0.02), (0.12, 0.19, 0.08), 20, 12), glossy(BLACK, BLACK))
    for side in (-1, 1):
        elytron(mb, side)

    # Pronotum with white front corners, and the head, as on the resting beetle
    pc = Vector((0.0, -0.175, -0.015))
    pr = (0.115, 0.070, 0.085)
    mb.add(nh.uv_ellipsoid(pc, pr, 20, 12), glossy(BLACK, BLACK))
    for s in (-1, 1):
        mb.add(cap(pc, pr, s * 0.092, -0.192, 0.026, lift=0.003), WHITE)
    hc = Vector((0.0, -0.235, -0.035))
    mb.add(nh.uv_ellipsoid(hc, (0.060, 0.040, 0.045), 14, 10), BLACK)
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid(hc + Vector((s * 0.040, -0.012, 0.010)), (0.014, 0.012, 0.014), 8, 6), (0.10, 0.09, 0.08))
        mb.add(nh.uv_ellipsoid(hc + Vector((s * 0.022, -0.030, 0.018)), (0.010, 0.008, 0.006), 6, 4), WHITE)
        a0 = hc + Vector((s * 0.030, -0.035, 0.008))
        mb.add(nh.tube([a0, a0 + Vector((s * 0.03, -0.045, 0.012)), a0 + Vector((s * 0.05, -0.075, 0.01))],
                       [0.004, 0.0035, 0.006], sides=4), BLACK)
        # legs folded up under the body
        for y in (-0.15, -0.06, 0.04):
            hip = Vector((s * 0.07, y, -0.06))
            knee = Vector((s * 0.12, y + 0.03, -0.075))
            foot = Vector((s * 0.09, y + 0.08, -0.085))
            mb.add(nh.tube([hip, knee, foot], [0.010, 0.008, 0.005], sides=5), BLACK)

    # The membranous hind wings, spread far out beyond the wing cases (~1.1 across)
    for side in (1, -1):
        hind_wing(mb, side, 61 + side)

    return mb.to_object("SevenSpotLadybirdFlight", roughness=0.35)


# The larva (species.json forms "larva"): campodeiform, ~10-11 mm in the last instar (adult 7 mm),
# slate grey-black and tapering to the tail, every segment with rows of black spiny tubercles,
# bright orange patches at the sides of the pronotum and on abdominal segments 1 and 4, long
# black legs (photos: "7 spot Ladybird larva" geograph, "Coccinella septempunctata larva",
# "... larva on the leaf 1", "... larva eating aphids").
LARVA = dict(length=0.80, segs=13, half_w=0.085, height=0.62,
             width=((0.0, 0.62), (0.12, 0.88), (0.35, 1.0), (0.7, 0.75), (1.0, 0.22)),
             col=(0.30, 0.30, 0.35), band=(0.16, 0.16, 0.19), belly=(0.36, 0.34, 0.36),
             spots=((-0.85, (0.95, 0.45, 0.10), 0.26), (0.85, (0.95, 0.45, 0.10), 0.26)),
             spot_seg_list=(0, 3, 6),
             head_r=0.032, head_col=(0.07, 0.07, 0.08), antennae=0.03,
             legs=0.20, leg_col=(0.06, 0.06, 0.07),
             setae=4, seta_len=0.03, seta_col=(0.05, 0.05, 0.06), tubercles=True, gloss=0.25)


if __name__ == "__main__" and "--larva" in sys.argv:
    import nh_b3_insects_living_kit as lk
    nh.run(lambda: lk.larva(LARVA, "SevenSpotLadybirdLarva"), "SevenSpotLadybirdLarva", **lk.GROUND_VIEWS)
elif __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, "SevenSpotLadybirdFlight", views=((35, 25), (20, 70), (180, -35)))
    else:
        nh.run(build, "SevenSpotLadybird", ground=(0.33, 0.28, 0.20), views=((35, 35), (10, 70), (-90, 12)))
