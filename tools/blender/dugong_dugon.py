"""
Procedural Dugong dugon (dugong: down-turned muzzle with small tusks, round-lobed crescent fluke); video-gap sirenian set.
Built with nh_vg_sirenian.py. Faces -Y, pivot at the body centre.

model-iterate 2026-12-28 (face from iNaturalist and Commons dugong photos, front and side):
the eyes sit low on the side of the head (about the muzzle's upper third, a head-height behind the
disc), not on top; the two nostrils are big, round, valved holes set close together on the top
front of the muzzle, on low mounds; the upper-lip lobes of the oral disc are broad and fleshy; the
fluke is a little wider (pointed tips, concave trailing edge). The face is patched onto the shared
builder from here (`sirenian_face`), so the builder and Metaxytherium keep their behaviour.

Usage:
  blender --background --python tools/blender/dugong_dugon.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DugongDugon.fbx
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_sirenian as vs  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402

M = vs.M

P = dict(name="DugongDugon",
    bend=84, back=(0.44,0.40,0.36), flank=(0.60,0.56,0.50), belly=(0.76,0.72,0.66), disc=(0.30,0.27,0.24), fluke=1.12, fluke_len=1.15, flip=0.9, tusk=(0.03,0.007),
    girth=lambda q: 0.86 + 0.14 * min(1.0, max(0.0, (q + 0.90) / 0.16)),   # narrower muzzle column than the head
)

FACE = dict(
    eye_q=-0.835,        # along the body (the muzzle bends at -0.78; disc at -1.0)
    eye_h=0.12,          # height on the head side, as a share of the upper half-height (0 = mid-side)
    eye_r=0.011,
    nostril_q=-0.965,    # close to the muzzle tip, on its upper (front) face
    nostril_dx=0.021,    # half spacing: the nostrils sit close together
    nostril_r=0.0125,
    lobe=(0.054, 0.058, 0.048), lobe_dx=0.037,
    chin=(0.052, 0.050, 0.044),
)


def sirenian_face(face, skin=None):
    """Patch nh_vg_sirenian's Metaxytherium face helpers (in this process only) with a face
    driven by `face` (see FACE). Other sirenian scripts import and call this."""
    f = dict(FACE, **face)

    def mouth_parts():
        c, fwd, up = M._disc_frame(-0.975)
        out = []
        lx, ly, lz = f["lobe"]
        for sx in (-1, 1):   # broad fleshy upper-lip lobes filling the oral disc
            at = c + fwd * 0.024 + Vector((sx * f["lobe_dx"], 0.0, 0.0)) - up * 0.016
            out.append(nh.ellipsoid(tuple(at), (lx, ly, lz), subdivisions=3))
        c2, fwd2, up2 = M._disc_frame(-0.95)
        out.append(nh.ellipsoid(tuple(c2 + fwd2 * 0.012 - up2 * 0.064), f["chin"], subdivisions=3))
        # low mounds round the nostrils on the top of the muzzle tip
        cn, fn, un = M._disc_frame(f["nostril_q"])
        for sx in (-1, 1):
            at = cn + Vector((sx * f["nostril_dx"], 0, 0)) + un * (M.ht(f["nostril_q"]) * 0.85)
            out.append(nh.ellipsoid(tuple(at), (f["nostril_r"] * 1.9, f["nostril_r"] * 2.0, f["nostril_r"] * 1.2),
                                    subdivisions=2))
        return out

    def eye_spots(tree):
        spots = []
        for sx in (-1, 1):
            q = f["eye_q"]
            c, a = M.spine(q)
            up = Vector((0.0, -math.sin(a), math.cos(a)))
            start = c + Vector((sx * 0.3, 0.0, 0.0)) + up * (M.ht(q) * f["eye_h"])
            hit = tree.ray_cast(start, Vector((-sx, 0.0, 0.0)), 0.5)
            if hit[0] is not None:
                spots.append((hit[0].copy(), hit[1].copy()))
        return spots

    def details(mb, tree):
        cn, fn, un = M._disc_frame(f["nostril_q"])
        r = f["nostril_r"]
        for sx in (-1, 1):   # round valved nostrils: a dark hole with a paler rim fold across it
            at = cn + Vector((sx * f["nostril_dx"], 0.0, 0.0)) + un * 0.3
            hit = tree.ray_cast(at, -un, 0.5)
            if hit[0] is not None:
                p, n = hit[0], hit[1]
                rot = n.to_track_quat("Z", "Y").to_matrix()   # thin axis along the skin normal
                mb.add(nh.ellipsoid(tuple(p - n * 0.0025), (r, r * 0.95, r * 0.25), subdivisions=2, rotation=rot),
                       (0.05, 0.045, 0.04))
                mb.add(nh.ellipsoid(tuple(p - n * 0.0015 + Vector((sx * r * 0.35, 0, 0))), (r * 0.55, r * 0.9, r * 0.2),
                                    subdivisions=2, rotation=rot), tuple(x * 0.8 for x in M.FLANK))
        c, fwd, up = M._disc_frame(-0.962)
        at = c + fwd * 0.3 - up * 0.034
        hit = tree.ray_cast(at, -fwd, 0.5)
        if hit[0] is not None:
            mb.add(nh.ellipsoid(tuple(hit[0] - hit[1] * 0.003), (0.050, 0.007, 0.005), subdivisions=2),
                   (0.06, 0.05, 0.05))
        for at, nrm in eye_spots(tree):
            nh.eye(mb, at - nrm * 0.003, nrm, f["eye_r"], M.FLANK, iris=(0.10, 0.07, 0.05), forward=(0, -1, 0))

    M.mouth_parts, M.eye_spots, M.details = mouth_parts, eye_spots, details


if __name__ == "__main__":
    sirenian_face({})
    vs.build_model(P)
