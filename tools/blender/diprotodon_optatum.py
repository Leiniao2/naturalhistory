"""
Procedural Diprotodon optatum (Pleistocene of Australia) for map colonies: the
largest marsupial that ever lived, about the size of a hippopotamus.

A heavy, wombat-like quadruped with a deep barrel body, stout legs on broad
plantigrade feet turned slightly inward, a large head with a broad, blunt
muzzle and small eyes, small rounded ears and a stub tail. Brown coat with a
paler muzzle. Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/diprotodon_optatum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DiprotodonOptatum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402

import bmesh  # noqa: E402
import nh_neo_quad as q  # noqa: E402
from mathutils import Vector  # noqa: E402

NOSE = (0.30, 0.27, 0.26)


def dip_extra(b, L):
    """Diprotodon-specific fused parts: a barrel that is widest behind the shoulders (egg-shaped
    from above, like a wombat), heavy shoulders, flared cheek (zygomatic) bulges, a deep
    lower jaw and a broad, blunt nose pad."""
    s = L.s
    gy, gz = s.girth
    c = s.coat
    HL = s.head_len
    hr, sr = s.head_r, s.snout_r
    for sx in (-1, 1):
        # zygomatic flare below and in front of the eye
        b.add(q.nh.ellipsoid(L.h(0.45, sx * hr[0] / HL * 0.85, -hr[1] / HL * 0.35),
                             (hr[0] * 0.38, HL * 0.17, hr[1] * 0.42)), c)
    # deep, heavy lower jaw
    b.add(q.nh.ellipsoid(L.h(0.45, 0, -hr[1] / HL * 0.75), (hr[0] * 0.75, HL * 0.28, hr[1] * 0.45)), c)
    # deep chin and lower lips under the muzzle, so the snout reads deep and square-fronted, not as a trunk
    b.add(q.nh.ellipsoid(L.h(0.80, 0, -sr[1] / HL * 0.65), (sr[0] * 0.9, HL * 0.2, sr[1] * 0.6)), c)
    # broad blunt nose pad (a flat disc, not a ball)
    b.add(q.nh.ellipsoid(L.h(0.99, 0, 0.0), (sr[0] * 0.95, sr[1] * 0.18, sr[1] * 0.8)), NOSE)
    # fill the saddle between the withers and the back of the skull: the head sits straight on the shoulders
    nk = L.neck0.lerp(Vector(L.h(0.12)), 0.6)
    b.add(q.nh.ellipsoid(tuple(nk + Vector((0, 0, hr[1] * 0.3))), (hr[0] * 1.3, s.neck_len + hr[1] * 1.3, hr[1] * 1.1),
                         subdivisions=3), c)


# Trunk profile from the side and above (Bogdanov's restoration, the Stromer and Paris skeletons,
# wombat as the living model): t runs from the base of the neck (0) to the rump (1).
# (t, top z, belly z, half width); the back rises to the mid-thorax, the belly hangs deep and
# the barrel is widest over the ribs, so from above it is an egg, not a sausage.
PROFILE = (
    (0.00, 0.80, 0.52, 0.24), (0.10, 0.92, 0.41, 0.31), (0.25, 0.99, 0.34, 0.37),
    (0.42, 1.00, 0.31, 0.40), (0.58, 0.98, 0.31, 0.395), (0.72, 0.94, 0.33, 0.36),
    (0.84, 0.86, 0.38, 0.31), (0.93, 0.74, 0.44, 0.24), (0.985, 0.62, 0.50, 0.14), (1.0, 0.57, 0.53, 0.06),
)


def _lerp_profile(t):
    for (t0, *a), (t1, *b) in zip(PROFILE, PROFILE[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / (t1 - t0)
            k = k * k * (3 - 2 * k)
            return [x + (y - x) * k for x, y in zip(a, b)]
    return list(PROFILE[-1][1:])


def dip_torso(b, L):
    """One smooth trunk with egg-shaped cross-sections (fuller below, rounding into the back)."""
    s = L.s
    y0 = L.ys - 0.26
    y1 = L.yh + 0.27
    k = (L.s.leg_f + 2 * s.girth[1]) / 0.93  # profile heights are for leg_f 0.35 + girth 0.29 x 2
    bm = bmesh.new()
    rings, sides, n = [], 24, 26
    for i in range(n + 1):
        t = i / n
        top, bot, w = _lerp_profile(t)
        top, bot = top * k, bot * k
        cz, hz = (top + bot) / 2, (top - bot) / 2
        y = y0 + (y1 - y0) * t
        ring = []
        for j in range(sides):
            a = j / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            x = ca * w * (1.0 - 0.08 * sa)  # slightly narrower over the back than at the flanks/belly
            ring.append(bm.verts.new((x, y, cz + sa * hz)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(sides):
            jj = (j + 1) % sides
            bm.faces.new([r0[j], r0[jj], r1[jj], r1[j]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    b.add(bm, s.coat)


SPEC = q.Spec(
    name="DiprotodonOptatum",
    leg_f=0.35, leg_h=0.32, length=0.95, girth=(0.33, 0.29), belly=1.15,
    leg_r=(0.10, 0.105), leg_taper=0.8, foot="plantigrade", foot_r=1.1, stride=0.10,
    neck_len=0.05, neck_angle=-8, neck_r=(0.26, 0.24),
    head_len=0.54, head_r=(0.19, 0.23), snout_r=(0.16, 0.18), head_pitch=8, jaw=1.2, cranium=0.9, eye_t=0.40,
    ears="round", ear_size=0.10,
    tail_len=0.0,
    coat=(0.44, 0.34, 0.24), dark=(0.28, 0.21, 0.15), pale=(0.66, 0.57, 0.46),
    pattern=q.face(NOSE, t0=0.95, amount=0.85),
    shag=0.008, voxel=0.02, max_tris=7500, extra=dip_extra,
)

# species-specific trunk (this process only; the shared builder is unchanged)
q.torso = dip_torso

if __name__ == "__main__":
    q.main(SPEC)
