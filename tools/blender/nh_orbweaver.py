"""
Shared builder for golden orb-weavers (Nephila / Trichonephila) standing on the ground for map
colonies: the animal itself, not its web.

A small, low cephalothorax with eye bumps, chelicerae and short pedipalps, a long
cylindrical abdomen held level behind it, and eight very long, thin, banded legs in the
orb-weaver stance: pairs I and II reach far forward, III is short and splayed sideways, IV
reaches back past the abdomen. The knees rise well above the body. Colour is baked into the
vertex colours (abdomen pattern, leg bands); the map shader is diffuse only.

Map walking (SpeciesColonies / MapFeatureFlap.cginc): everything below the hip line swings as
legs, in four pairs by quarters of the model's length (mapLegs 4); the body sits just above
the hip line. build() prints mapHip.

Faces -Y, pivot on the ground (feet at z = 0).

Usage from a species script:
  import nh_orbweaver
  nh_orbweaver.run(dict(...colours and proportions, see DEFAULTS...), "ModelName")
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_dev_arthro as ar  # noqa: E402
from mathutils import Vector  # noqa: E402

DEFAULTS = dict(
    base=0.10,                  # underside of the body above the ground
    ceph=(0.075, 0.095, 0.050),  # cephalothorax half-sizes (x, y, z)
    abd=(0.085, 0.30, 0.075),    # abdomen half-sizes; long and narrow
    abd_lift=0.02,              # abdomen centre above the cephalothorax centre
    leg_r=0.014,
    # per leg pair I..IV: hip y offset along the cephalothorax (-1 front .. 1 back),
    # foot reach (y, - = forward), foot splay (x), knee height
    legs=((-0.8, -0.95, 0.70, 0.26), (-0.3, -0.45, 0.82, 0.30),
          (0.2, 0.05, 0.55, 0.24), (0.7, 0.70, 0.66, 0.32)),
    leg_bands=(3, 4, 2),        # bands on femur, tibia, metatarsus
    # colours
    ceph_col=(0.12, 0.12, 0.14), abd_col=(0.95, 0.78, 0.12), abd_dark=(0.06, 0.08, 0.16),
    abd_stripes=3.0,            # dark cross bands along the abdomen (0 = none)
    abd_mid=None,               # pale/dark stripe down the middle of the back (colour or None)
    abd_tip=None,               # colour of the underside near the spinnerets (or None)
    leg_light=(0.95, 0.78, 0.12), leg_dark=(0.06, 0.08, 0.16), leg_light_frac=0.45,
    tufts=False,                # dark hair tufts on the tibiae (thickened rings)
    eye=(0.05, 0.05, 0.05),
    # opt-in refinements (defaults keep the original look)
    abd_dark_frac=0.38,         # share of each stripe period that is dark
    abd_tip_from=0.55,          # spinneret patch starts this far back (-1 front .. 1 tip)
    abd_tip_nz=-0.2,            # and below this normal z (higher = reaches up the flanks)
    abd_res=(14, 16),           # abdomen ellipsoid segments
    ceph_top=None,              # colour of the carapace top (silvery hair) or None
    leg_sides=5,                # sides of each leg tube
    scale=1.0,                  # uniform scale of the finished model (a small male at true size
                                # beside the female); 1.0 keeps the old output
)


def banded(p0, p1, light, dark, bands, light_frac):
    a, b = Vector(p0), Vector(p1)
    d = b - a
    L2 = max(d.length_squared, 1e-9)

    def color(co, n):
        t = max(0.0, min(1.0, (co - a).dot(d) / L2))
        f = (t * bands) % 1.0
        return light if f > 1.0 - light_frac else dark
    return color


def build_spider(p, name):
    mb = nh.MeshBuilder()
    base = p["base"]
    cx, cy, cz = p["ceph"]
    ax, ay, az = p["abd"]
    ceph_c = Vector((0.0, -ay * 0.55 - cy * 0.2, base + cz))
    abd_c = Vector((0.0, ceph_c.y + cy + ay * 0.92, base + cz + p["abd_lift"]))

    # cephalothorax: flattened, slightly narrower at the head
    ceph_paint = ar.glossy(p["ceph_col"])
    if p["ceph_top"] is not None:
        _cg = ceph_paint
        ceph_paint = lambda co, n: p["ceph_top"] if n.z > 0.45 else (_cg(co, n) if callable(_cg) else _cg)
    mb.add(nh.uv_ellipsoid(ceph_c, (cx, cy, cz), 14, 8,
                           deform=lambda n: (0.75 if n.z < 0 else 1.0) * (1.0 - 0.15 * max(0.0, -n.y))),
           ceph_paint)
    # eye group and chelicerae
    for s in (-1, 1):
        for k in range(2):
            mb.add(nh.ellipsoid(ceph_c + Vector((s * (0.012 + 0.016 * k), -cy * 0.85, cz * 0.65)), (0.008,) * 3, 1),
                   p["eye"])
        ch = ceph_c + Vector((s * cx * 0.32, -cy * 1.02, -cz * 0.25))
        mb.add(nh.uv_ellipsoid(ch, (cx * 0.28, cy * 0.30, cz * 0.55), 8, 5), ar.glossy(p["ceph_col"]))
        # pedipalps: short, forward
        root = ceph_c + Vector((s * cx * 0.55, -cy * 0.9, -cz * 0.3))
        ar.jointed(mb, [root, root + Vector((s * 0.03, -0.06, 0.03)), root + Vector((s * 0.035, -0.11, -0.01))],
                   [p["leg_r"] * 0.8, p["leg_r"] * 0.7, p["leg_r"] * 0.5], ar.glossy(p["ceph_col"]))

    # abdomen: long cylinder-ish, cross bands, optional midline stripe and spinneret patch
    def abd_color(co, n):
        v = (co.y - abd_c.y) / ay      # -1 front .. 1 rear tip
        c = p["abd_col"]
        if p["abd_stripes"] > 0:
            f = ((v + 1.0) * p["abd_stripes"] * 0.5) % 1.0
            c = p["abd_col"] if f < 1.0 - p["abd_dark_frac"] else p["abd_dark"]
        if p["abd_mid"] is not None and abs(co.x - abd_c.x) < ax * 0.22 and n.z > 0.3:
            c = nh.lerp(c, p["abd_mid"], 0.7)
        if p["abd_tip"] is not None and v > p["abd_tip_from"] and n.z < p["abd_tip_nz"]:
            c = p["abd_tip"]
        return c
    mb.add(nh.uv_ellipsoid(abd_c, (ax, ay, az), p["abd_res"][0], p["abd_res"][1],
                           deform=lambda n: 0.85 if n.z < 0 else 1.0), abd_color)
    # pedicel joining them
    mb.add(nh.tube([ceph_c + Vector((0, cy * 0.85, 0)), abd_c - Vector((0, ay * 0.9, 0))], [0.025, 0.025], sides=6),
           ar.glossy(p["ceph_col"]))

    # legs: hip on the cephalothorax rim, femur up to a high knee, tibia/metatarsus down to the foot
    r = p["leg_r"]
    nb = p["leg_bands"]
    for s in (-1, 1):
        for hy_f, reach, splay, knee_h in p["legs"]:
            hip = Vector((s * cx * 0.85, ceph_c.y + hy_f * cy * 0.8, base + cz * 0.55))
            foot = Vector((s * splay, hip.y + reach, 0.0))
            knee = Vector((s * (cx + (splay - cx) * 0.38), hip.y + reach * 0.35, base + knee_h))
            ankle = Vector((s * (cx + (splay - cx) * 0.80), hip.y + reach * 0.78, base + knee_h * 0.35))
            segs = ((hip, knee, r, r * 0.95, nb[0]), (knee, ankle, r * 0.95, r * 0.7, nb[1]),
                    (ankle, foot, r * 0.7, r * 0.3, nb[2]))
            for i, (a, b, r0, r1, bands) in enumerate(segs):
                mb.add(nh.tube([a, b], [r0, r1], sides=p["leg_sides"]),
                       banded(a, b, p["leg_light"], p["leg_dark"], bands, p["leg_light_frac"]))
                if i == 1 and p["tufts"]:
                    mid = a.lerp(b, 0.45)
                    d = (b - a).normalized()
                    mb.add(nh.tube([mid - d * 0.03, mid + d * 0.03], [r * 1.6, r * 1.6], sides=6), p["leg_dark"])
            mb.add(nh.ellipsoid(knee, (r * 1.05,) * 3, 1), p["leg_dark"])
    obj = ar.finish_ground(mb, name, base)
    if p.get("scale", 1.0) != 1.0:
        for v in obj.data.vertices:
            v.co *= p["scale"]
    return obj


def run(params, name):
    p = dict(DEFAULTS)
    p.update(params)
    nh.run(lambda: build_spider(p, name), name, **ar.GROUND_VIEWS)
