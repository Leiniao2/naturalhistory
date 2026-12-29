"""
Procedural Proailurus lemanensis (Late Oligocene - Early Miocene of Europe, ~25-18 Ma), the
oldest known true cat (Felidae), for map colonies.

Built like a fossa (Cryptoprocta ferox), its closest living look-alike in body plan
(tools/dossiers/animals/proailurus_lemanensis.md): ~9 kg, a long, lithe, low trunk on fairly
short but slender legs, broad paws with partly retractile claws, a long, thick tail about as long
as the head and body, carried low with the end lifted, and a small cat head - a short muzzle,
forward-looking eyes, whisker pads, small upper canines - with large, rounded, upright ears (the
shared big-cat head has small low ears; this script adds fossa-like cupped ears). Warm brown
coat with faint darker spots (coat unknown; fossa / genet-like inferred).
Built with nh_sabretooth.py (the shared cat body and head); the ears are this script's own,
added in this process only. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/proailurus_lemanensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProailurusLemanensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import nh_sabretooth as st  # noqa: E402

_head = st.head


def head(b, L):
    """The shared cat head, plus large rounded upright ears set high on the crown (fossa)."""
    _head(b, L)
    h, c = L.h, L.s.coat
    for sx in (-1, 1):
        # a cupped oval ear: base on the crown behind the eyes, rising up and a little out
        base = (sx * 0.105, 0.035, 0.115)
        b.add(nh.ellipsoid(h(sx * 0.122, 0.040, 0.160), (0.046, 0.015, 0.046),
                           rotation=Matrix.Rotation(-sx * 0.40, 3, "Y") @ Matrix.Rotation(sx * 0.25, 3, "Z")), c)
        b.add(nh.ellipsoid(h(*base), (0.042, 0.030, 0.035)), c)


_details = st.details


def details(mb, L, surf, eyes, normals):
    """The shared cat details (whiskers, canines, nose, claws), plus bigger, forward eyes: a
    fossa's eye is ~1.4x a big cat's in proportion to the head. The bigger eyeball and pupil are
    drawn over the shared ones from the same eye centres."""
    _details(mb, L, surf, eyes, normals)
    k = L.s.head
    for i, sx in enumerate((-1, 1)):
        e = eyes[i]
        look = (normals[i] * 0.4 + Vector((sx * 0.12, -1, 0.05))).normalized()
        mb.add(nh.ellipsoid(tuple(e - look * 0.012 * k), (0.034 * k, 0.034 * k, 0.026 * k), subdivisions=3), st.EYE)
        mb.add(nh.ellipsoid(tuple(e + look * 0.0105 * k), (0.016 * k, 0.016 * k, 0.012 * k), subdivisions=2), st.PUPIL)
        mb.add(nh.ellipsoid(tuple(e + look * 0.016 * k + Vector((0, 0, 0.012 * k))), (0.004 * k,) * 3, subdivisions=1),
               (0.95, 0.95, 0.92))


SPEC = st.Spec(
    name="ProailurusLemanensis",
    withers=0.68, croup=0.70, length=1.25, girth=0.74,
    fore=0.72, hind=0.74, paw=0.82, neck=0.66, head=0.86, head_z=0.0, muzzle=0.0,
    sabre=0.025, sabre_depth=0.010, sabre_flat=0.5,
    tail=((0, 0.0, 0.0), (0, 0.18, -0.08), (0, 0.36, -0.18), (0, 0.54, -0.25), (0, 0.72, -0.27), (0, 0.88, -0.22)),
    tail_r=(0.044, 0.042, 0.040, 0.037, 0.033, 0.024),
    coat=(0.50, 0.36, 0.22), coat_dark=(0.38, 0.27, 0.17), pale=(0.74, 0.62, 0.48),
    spot=(0.30, 0.21, 0.13), spots=0.3, tail_tip=0.35,
    voxel=0.011, max_tris=8200,
)

st.head = head
st.details = details
st.EYE = (0.30, 0.19, 0.08)   # dark amber-brown eyes, as in the fossa (the shared cat eye is yellow)

if __name__ == "__main__":
    st.main(SPEC, ground=(0.48, 0.47, 0.30))
