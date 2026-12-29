"""
Procedural Pseudaelurus quadridentatus (Middle - Late Miocene of Europe, ~16-9 Ma) for map colonies.

A cougar-sized early cat, about 30 kg (tools/dossiers/animals/pseudaelurus_quadridentatus.md):
lithe and long-bodied (head-body ~2.2x the shoulder height) on rather short, slender legs, a
long thick tail (~0.6 of head-body) carried low with an upturned tip, a smallish round cat head
with medium rounded ears, large forward eyes and only slightly enlarged upper canines just
showing below the lip. Plain tawny coat with a paler muzzle and belly (puma-like; real pattern
unknown). Built with nh_sabretooth.py (the shared cat body and head); the larger rounded ears and
bigger eyes are this script's own, added in this process only. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pseudaelurus_quadridentatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PseudaelurusQuadridentatus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import nh_sabretooth as st  # noqa: E402

_head = st.head


def head(b, L):
    """The shared cat head, plus large rounded upright ears set high on the crown (puma-like)."""
    _head(b, L)
    h, c = L.h, L.s.coat
    for sx in (-1, 1):
        # a cupped oval ear: base on the crown behind the eyes, rising up and a little out
        base = (sx * 0.105, 0.035, 0.115)
        b.add(nh.ellipsoid(h(sx * 0.118, 0.040, 0.158), (0.044, 0.014, 0.046),
                           rotation=Matrix.Rotation(-sx * 0.40, 3, "Y") @ Matrix.Rotation(sx * 0.25, 3, "Z")), c)
        b.add(nh.ellipsoid(h(*base), (0.042, 0.030, 0.035)), c)


_details = st.details


def details(mb, L, surf, eyes, normals):
    """The shared cat details (whiskers, canines, nose, claws), plus bigger, forward eyes: a
    small cat's eye is bigger in proportion to its head than a big cat's. The bigger eyeball and pupil are
    drawn over the shared ones from the same eye centres."""
    _details(mb, L, surf, eyes, normals)
    k = L.s.head
    for i, sx in enumerate((-1, 1)):
        e = eyes[i]
        look = (normals[i] * 0.4 + Vector((sx * 0.12, -1, 0.05))).normalized()
        mb.add(nh.ellipsoid(tuple(e - look * 0.012 * k), (0.031 * k, 0.031 * k, 0.024 * k), subdivisions=3), st.EYE)
        mb.add(nh.ellipsoid(tuple(e + look * 0.0105 * k), (0.014 * k, 0.014 * k, 0.011 * k), subdivisions=2), st.PUPIL)
        mb.add(nh.ellipsoid(tuple(e + look * 0.016 * k + Vector((0, 0, 0.012 * k))), (0.004 * k,) * 3, subdivisions=1),
               (0.95, 0.95, 0.92))


SPEC = st.Spec(
    name="PseudaelurusQuadridentatus",
    withers=0.70, croup=0.72, length=1.12, girth=0.78,
    fore=0.80, hind=0.80, paw=0.84, neck=0.78, head=0.78, head_z=0.02, muzzle=0.0,
    sabre=0.04, sabre_depth=0.013, sabre_flat=0.5,
    tail=((0, 0.0, 0.0), (0, 0.20, -0.08), (0, 0.38, -0.22), (0, 0.52, -0.38), (0, 0.62, -0.47), (0, 0.72, -0.44)),
    tail_r=(0.050, 0.045, 0.042, 0.040, 0.038, 0.030),
    coat=(0.64, 0.49, 0.32), coat_dark=(0.50, 0.37, 0.23), pale=(0.86, 0.79, 0.66),
    spots=0.0, tail_tip=0.45,
    voxel=0.011, max_tris=8400,
)

st.head = head
st.details = details
st.EYE = (0.62, 0.48, 0.20)   # hazel-amber

if __name__ == "__main__":
    st.main(SPEC, ground=(0.48, 0.47, 0.30))
