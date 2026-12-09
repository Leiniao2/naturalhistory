"""
Shared helpers for the batch-4 hemimetabolous / wingless insects (tools/newspecies/batch4,
lineage hemimetabola). Builds on nh_model and nh_b3_insects_living_kit (shade, body, leg,
antenna, compound_eye, wing, place_wing, ground_finish, flier_finish).

  * seg_col(): a segmented chitin colour fn (plate colour with paler/darker rear margins,
    darker underside, baked highlight).
  * six_legs(): three mirrored leg pairs from a compact spec, returning the feet for
    ik.ground_finish's thirds check.
  * filament(): a tapering tail filament / cercus along a bent path.
  * stub(): a small cone (styli, spines, horns).

Ground walkers follow MapFeatureFlap's stride: keep the body above the hip line and each
pair's feet in its own third of the body length.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

LIGHT_DIR = ik.LIGHT_DIR
shade = ik.shade
darker = ik.darker


def seg_col(base, edge, y0, y1, nseg, edge_frac=0.2, gloss=0.4, power=12, tail=None, mottle=0.0):
    """Plates between y0..y1 in nseg segments: base colour, the rear edge_frac of each plate in
    `edge`; optional tail colour grading toward y1; darker underneath; highlight."""
    def fn(co, n):
        t = max(0.0, min(1.0, (co.y - y0) / max(1e-6, y1 - y0)))
        c = base if tail is None else nh.lerp(base, tail, t)
        if mottle:
            c = darker(c, 1.0 + mottle * noise.noise(Vector(co) * 25.0))
        if y0 <= co.y <= y1 and (t * nseg) % 1.0 > 1.0 - edge_frac and n.z > -0.3:
            c = edge
        c = nh.lerp(c, darker(c, 0.5), max(0.0, -n.z) * 0.5)
        return nh.lerp(c, (1, 1, 1), max(0.0, n.dot(LIGHT_DIR)) ** power * gloss)
    return fn


def six_legs(mb, pairs, hip_z, col, radii=(0.02, 0.016, 0.01, 0.005), tarsi=3, spines=0, spine_col=None,
             joint=None, claw=True):
    """pairs: [(hip (x, y), knee (x, y, z), ankle (x, y, z), foot (x, y), pair index)] for the
    right side (+x); mirrored to the left. Feet sit at z = 0. Returns [(pair, foot)]."""
    feet = []
    for s in (-1, 1):
        for (hx, hy), (kx, ky, kz), (ax, ay, az), (fx, fy), pair, *rest in pairs:
            r = rest[0] if rest else radii
            hip = Vector((s * hx, hy, hip_z))
            knee = Vector((s * kx, ky, kz))
            ankle = Vector((s * ax, ay, az))
            foot = Vector((s * fx, fy, 0.0))
            ik.leg(mb, [hip, knee, ankle, foot], r, col, tarsi=tarsi, spines=spines, spine_col=spine_col,
                   joint=joint, claw=claw)
            feet.append((pair, foot))
    return feet


def filament(mb, pts, r0, r1, col, segs=12, sides=5):
    """A tapering, slightly beaded filament (tails, cerci) along a smooth path."""
    ik.antenna(mb, pts, r0, r1, col, segs=segs, sides=sides)


def stub(mb, base, tip, r, col, sides=5):
    mb.add(kit.cone(tuple(base), tuple(tip), r, sides=sides), col, smooth=False)
