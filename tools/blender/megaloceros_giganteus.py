"""
Procedural Irish elk (Megaloceros giganteus, Pleistocene - early Holocene of
Eurasia) for map colonies.

A giant deer about 2 m at the shoulder whose stags carried the largest antlers
of any deer, up to 3.6 m across. Proportions from the mounted skeletons (Dublin,
Paris MNHN, Munich, Cleveland) and the NHM restoration: trunk (point of shoulder
to buttock) about as long as the withers are high, chest bottom about half the
withers height, a strong shoulder hump, a thick muscular neck held up at ~45 deg,
a short tail. Antlers (custom here, not the builder's): a short round beam out
from the skull with a forward brow tine, then a vast palm tilted about 45 deg,
spreading outward and backward, with tines along its rear and outer rim (so the
palms show broad from the front, the side and from above, as on the mounts).
Coat reconstructed from cave paintings (Cougnac, Chauvet): pale fawn with a dark
collar band across the shoulders and throat and a dark hump.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--female: the hind (MegalocerosGiganteusFemale.fbx, species.json femaleModel), drawn at the
stag's scale beside him: no antlers, about 0.93x linear (80% of the mass), a slimmer neck
without the throat beard, a lower hump, the collar band fainter (as on the cave paintings of hinds).

Usage:
  blender --background --python tools/blender/megaloceros_giganteus.py -- [--female] [--render out.png]

Output: Assets/Resources/Models/Species/MegalocerosGiganteus.fbx (MegalocerosGiganteusFemale.fbx)
"""

import math
import sys
from dataclasses import replace
from pathlib import Path

from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

ANTLER_SPAN = 1.75   # scale of the antlers: ~2.15 tip to tip, withers ~1.5 -> ~2.9 m on a 2 m stag


def palm_antlers(mb, L, surf):
    """Megaloceros antlers: burr, short round beam out and a little back and up, a forward
    brow tine, then a broad palm (overlapping flat lobes fused into one piece) in a plane
    tilted ~45 deg, spreading outward and back, with tines along its rear and outer rim
    curling a little up."""
    A = ANTLER_SPAN
    s = L.s
    base = nh.contrast(q.ANTLER_BASE, s.coat)
    for sx in (-1, 1):
        root = Vector(L.h(0.14, sx * 0.12, 0.27))
        part = nh.MeshBuilder()
        beam_end = root + Vector((sx * A * 0.12, A * 0.03, A * 0.03))
        part.add(nh.tube([tuple(root - (beam_end - root) * 0.15), tuple(beam_end)], [A * 0.020, A * 0.017], sides=10), base)
        part.add(nh.ellipsoid(tuple(root), (A * 0.024,) * 3, subdivisions=2), base)   # burr
        # brow tine: forward and out, flattening and forking at the end
        bt0 = root + Vector((sx * A * 0.03, 0, A * 0.008))
        part.add(q.bent_tube(bt0, (sx * 0.45, -1, 0.25), A * 0.13, A * 0.014, bend=(sx * 0.3, 0, 0.5), tip_r=A * 0.005,
                             flat=0.7), base)
        part.add(q.bent_tube(bt0 + Vector((sx * A * 0.05, -A * 0.07, A * 0.03)), (sx * 0.2, -0.6, 1.0), A * 0.05,
                             A * 0.008, tip_r=A * 0.003), base)
        # palm frame: 'along' outward (a little up and back), its face turned forward, up and out,
        # so the palm shows broad from the front, the side and above (as on the mounts)
        along = Vector((sx, 0.24, 0.10)).normalized()
        nrm = Vector((-sx * 0.30, -0.45, 0.84))
        nrm = (nrm - along * nrm.dot(along)).normalized()
        back = nrm.cross(along).normalized()
        if back.y < 0:
            back = -back
        rot = Matrix((along, back, nrm)).transposed()
        PL = A * 0.40   # palm length along 'along'

        def at(u, v, w=0.0):
            # cupped: the rim lifts toward the face normal
            return beam_end + along * (u * PL) + back * (v * PL) + nrm * (w + PL * 0.22 * (v - 0.22) ** 2)

        # outline: front edge vf(u), rear edge vr(u) (in palm lengths) - broad from near the beam,
        # broadest past the middle, rounded at the end
        prof = [(0.00, -0.06, 0.16), (0.08, -0.08, 0.24), (0.16, -0.10, 0.32), (0.25, -0.11, 0.40), (0.35, -0.12, 0.48),
                (0.45, -0.12, 0.54), (0.55, -0.11, 0.58), (0.65, -0.10, 0.60), (0.75, -0.07, 0.58), (0.84, -0.04, 0.53),
                (0.92, 0.01, 0.44), (0.98, 0.08, 0.33)]
        fine = []
        for (u0, f0, r0), (u1, f1, r1) in zip(prof, prof[1:]):   # 3 lobes per step: a smooth rim
            for k in range(3):
                t = k / 3
                fine.append((u0 + (u1 - u0) * t, f0 + (f1 - f0) * t, r0 + (r1 - r0) * t))
        fine.append(prof[-1])
        for u, vf, vr in fine:
            hw = (vr - vf) * 0.5
            th = A * (0.012 - 0.004 * u)
            part.add(nh.ellipsoid(tuple(at(u, (vf + vr) * 0.5)), (PL * 0.10, PL * hw, th), rotation=rot), base)
        # tines: long snags off the rear rim pointing back and up, two or three round the tip
        c0 = at(0.45, 0.10)
        # (u, v, length, lift toward the face normal): long upcurved snags on the rear rim (Taylor 1904,
        # the Dublin and Paris mounts), shorter ones round the tip, two drop tines off the front edge
        tines = ((0.10, 0.20, 0.17, 0.9), (0.32, 0.45, 0.11, 0.5), (0.50, 0.56, 0.19, 0.6), (0.66, 0.62, 0.15, 0.5),
                 (0.81, 0.58, 0.20, 0.5), (0.94, 0.45, 0.13, 0.4), (1.02, 0.25, 0.14, 0.3), (1.03, 0.04, 0.09, 0.1),
                 (0.92, -0.06, 0.08, -0.6), (0.72, -0.12, 0.06, -0.7))
        for u, v, ln, lift in tines:
            p0 = at(u * 0.95, v * 0.9)
            d = (at(u, v) - c0).normalized()
            part.add(q.bent_tube(p0, d + nrm * lift * 0.5, A * ln, A * 0.019, bend=nrm * lift * 1.2 - d * 0.25, tip_r=A * 0.005,
                                 flat=0.65), base)
        fused = part.fuse(voxel=A * 0.0055, smooth=6, max_tris=2400)
        mb.add(fused, nh.horn_gradient(root, root + along * (A * 0.5), base, q.BONE, start=0.12), alpha=nh.IVORY_ALPHA)


def deer_ears(b, L):
    """Leaf-shaped deer ears set on the sides of the poll, angled out ~45 deg and a little back
    (the builder's 'point' ears stand straight up, like a horse's)."""
    s = L.s
    HL = s.head_len
    e = EAR[s.name]
    for sx in (-1, 1):
        base = Vector(L.h(0.10, sx * s.head_r[0] / HL * 0.8, s.head_r[1] / HL * 0.55))
        d = Vector((sx * 0.75, 0.35, 0.62)).normalized()
        tip = base + d * e
        mid = base.lerp(tip, 0.45)
        b.add(nh.tube([tuple(base), tuple(mid), tuple(tip)], [e * 0.20, e * 0.27, max(e * 0.05, s.voxel * 0.9)],
                      sides=10, scale_xy=(0.42, 1.0)), s.coat)


def cave_coat(amount):
    """Cave-painting coat (Cougnac, Chauvet; Naish 2018): the dark collar band round the neck base,
    a dark hump on the withers and a dark diagonal stripe from the shoulder down to the groin, on a
    pale fawn body."""
    collar = q.collar((0.28, 0.20, 0.13), -0.85, -0.45, amount=amount)
    dark = (0.30, 0.22, 0.14)

    def f(co, n, c, s):
        c = collar(co, n, c, s)
        gz = s.girth[1]
        top = s.leg_f + 2 * gz
        ys = -s.length / 2
        # hump: dark above the back line over the withers
        if co.z > top - gz * 0.25 and ys - 0.1 < co.y < ys + s.length * 0.35:
            k = min(1.0, (co.z - (top - gz * 0.25)) / (gz * 0.4))
            c = nh.lerp(c, dark, k * amount * 0.8)
        # flank stripe: from behind the shoulder high, down and back to the groin
        if abs(n.x) > 0.25 and s.leg_f * 0.95 < co.z < top:
            h = (top - co.z) / (2 * gz)   # 0 at the back, 1 at the belly
            ystripe = ys + s.length * (0.22 + 0.55 * h)
            d = abs(co.y - ystripe)
            if d < s.length * 0.05:
                c = nh.lerp(c, dark, amount * 0.75 * (1 - d / (s.length * 0.05)))
        return c
    return f


EAR = {"MegalocerosGiganteus": 0.15, "MegalocerosGiganteusFemale": 0.15}

SPEC = q.Spec(
    name="MegalocerosGiganteus",
    leg_f=0.80, leg_h=0.80, length=1.08, girth=(0.21, 0.28), belly=1.05,
    hump=0.45, hump_y=-0.36,
    leg_r=(0.066, 0.068), leg_taper=0.45, foot="hoof", stride=0.16,
    neck_len=0.58, neck_angle=55, neck_r=(0.21, 0.13),
    head_len=0.42, head_r=(0.088, 0.095), snout_r=(0.028, 0.036), head_pitch=55, eye_t=0.33,
    ears="none", extra=deer_ears, beard=0.0,
    tail_len=0.13, tail_r=0.035, tail_droop=0.85,
    antler=0.0, extra_details=palm_antlers,
    coat=(0.72, 0.58, 0.40), dark=(0.34, 0.25, 0.16), pale=(0.90, 0.85, 0.74),
    mane_col=(0.30, 0.22, 0.15),
    pattern=cave_coat(0.8), shag=0.006, voxel=0.018,
    max_tris=6400,
)

HIND = replace(
    SPEC, name="MegalocerosGiganteusFemale",
    leg_f=0.75, leg_h=0.75, length=1.00, girth=(0.19, 0.26),
    hump=0.30,
    leg_r=(0.060, 0.062),
    neck_len=0.38, neck_angle=55, neck_r=(0.17, 0.11),
    head_len=0.34, head_r=(0.088, 0.085), snout_r=(0.024, 0.030), head_pitch=58, cranium=1.12, beard=0.0, tail_len=0.12,
    extra_details=None,
    pattern=cave_coat(0.45),
)

if __name__ == "__main__":
    q.main(HIND if "--female" in sys.argv else SPEC)
