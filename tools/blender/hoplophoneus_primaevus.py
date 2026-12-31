"""
Procedural Hoplophoneus primaevus (a nimravid "false sabre-tooth", North America,
early Oligocene, ~33-30 Ma) for map colonies. Built with nh_sabretooth.py.

Nimravids were cat-like carnivores that evolved sabre teeth independently of the
true cats. Hoplophoneus was leopard-sized but lower and longer-bodied, with short
powerful legs, a long tail, a short face, long flattened upper canines and a
bony flange on the lower jaw that sheathed them. Coat: tawny with faint dark spots
(unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hoplophoneus_primaevus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HoplophoneusPrimaevus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_face_post as fp  # noqa: E402
import nh_sabretooth as st  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Matrix  # noqa: E402


def head(b, L):
    """Hoplophoneus head (2026-12-28, after the H. mentalis head restoration and the skulls): a
    longer, lower cat skull than the shared one - a smooth forehead sloping straight into the
    nasal bridge (no brow step), a moderately long muzzle ending in a squarish nose, slim
    zygomatic cheeks, a deep chin flange that sheathes the sabre tips, and upright ears with a
    broad base set high on the back of the crown."""
    s, h, m = L.s, L.h, L.s.muzzle
    c = s.coat
    E = nh.ellipsoid
    b.add(E(h(0, 0.015, 0.0), (0.14, 0.16, 0.125), subdivisions=4), c)                 # cranium
    b.add(E(h(0, 0.06, 0.05), (0.075, 0.11, 0.09)), c)                                  # temporalis
    b.add(nh.tube([h(0, -0.05, 0.075), h(0, -0.15 - m * 0.5, 0.05), h(0, -0.225 - m, -0.01)],
                  [0.08, 0.062, 0.05], sides=14, scale_xy=(1.15, 0.8)), c)              # forehead -> nasal bridge
    b.add(nh.tube([h(0, -0.07, -0.03), h(0, -0.2 - m, -0.055)], [0.085, 0.056], sides=14,
                  scale_xy=(1.15, 0.9)), c)                                              # maxilla / upper jaw
    for sx in (-1, 1):
        b.add(E(h(sx * 0.112, -0.05, -0.03), (0.062, 0.09, 0.052)), c)              # zygomatic arch
        b.add(E(h(sx * 0.046, -0.205 - m, -0.072), (0.046, 0.048, 0.042)), c)             # upper lip / pads
    b.add(nh.tube([h(0, -0.02, -0.11), h(0, -0.2 - m, -0.14)], [0.072, 0.045], sides=12), c)   # mandible
    b.add(E(h(0, -0.205 - m, -0.162), (0.036, 0.03, 0.04)), c)                       # chin flange
    for sx in (-1, 1):
        b.add(E(h(sx * 0.105, 0.04, 0.1), (0.04, 0.03, 0.035)), c)                  # ear bases


st.head = head

SPEC = st.Spec(
    name="HoplophoneusPrimaevus",
    withers=0.70, croup=0.68, length=1.18, girth=0.82,
    fore=0.95, hind=0.88, paw=0.85, neck=0.85, head=1.0,
    muzzle=0.03, sabre=0.17, sabre_depth=0.022, sabre_flat=0.36,
    tail=((0, 0.0, 0.0), (0, 0.16, -0.07), (0, 0.32, -0.2), (0, 0.44, -0.38), (0, 0.5, -0.52)),
    tail_r=(0.045, 0.04, 0.036, 0.032, 0.028),
    max_tris=16000,
    coat=(0.62, 0.47, 0.30), coat_dark=(0.44, 0.32, 0.19), pale=(0.86, 0.79, 0.64),
    spot=(0.32, 0.23, 0.14), spots=0.35, tail_tip=0.5,
)


# Face (2026-12 face rework, nh_face_post; nh_sabretooth is untouched), model units after the
# build (head origin ~ (0, -0.857, 0.716)). Restorations (Knight; Hoplophoneus mentalis head) and
# the closest living look-alike, a clouded leopard / cougar: a cat face with forward-set amber
# eyes in orbits under a brow, modest whisker pads (the builder's balloon pads are pushed in), a
# triangular nose leather with side nostrils at the end of the muzzle, and rounded cupped ears
# set low on the skull. The bead eyes and the old nose blob are dropped.
FACE = dict(
    drop=[((0.077, -0.942, 0.739), 0.04), ((0.0, -1.086, 0.697), 0.03)],
    sculpt=[((0.042, -1.085, 0.63), (0.05, 0.055, 0.05), -0.012),                 # pads a touch slimmer
            ((0.0, -1.1, 0.703), (0.03, 0.025, 0.022), 0.008),                  # nose leather mound
            ((0.0, -0.98, 0.79), (0.05, 0.08, 0.03), -0.008)],                   # flat nasal bridge between the eyes
    eye=dict(at=(0.074, -0.958, 0.745), out=(0.5, -1, 0.12), r=0.026, sink=0.35, lid=0.14, upper=0.45, brow=0.35, bulge=0.15,
             iris=(0.62, 0.46, 0.16), pupil=0.3, skin=(0.62, 0.47, 0.30)),
    nostrils=dict(at=(0.012, -1.112, 0.693), out=(0.6, -1, -0.1), r=0.007, depth=0.8),
    paint=[((0.0, -1.108, 0.70), (0.03, 0.025, 0.02), (0.24, 0.14, 0.13)),
           ((0.04, -1.085, 0.64), (0.045, 0.05, 0.03), (0.62, 0.47, 0.30), 0.6),   # tan upper pads
           ((0.0, -1.06, 0.56), (0.04, 0.04, 0.04), (0.70, 0.58, 0.42), 0.55)],   # chin flange: coat, not white
    ears=[dict(base=(0.098, -0.805, 0.825), up=(0.35, 0.15, 1), open=(0.9, -0.7, 0.05), length=0.078, width=0.032,
               cup=0.55, shape="round", coat=(0.44, 0.32, 0.19), inner=(0.85, 0.75, 0.60))],
)


def _shift_face_z(F, dz):
    """A deep copy of F with every position's z shifted by dz; direction vectors (eye / nostrils
    "out", ear "up" / "open") are left alone. nh_face_post.apply() paints and carves the face by
    absolute (post-build, ground-zeroed) coordinates tuned against the walking pose; --rest builds
    the head dz lower (st.rest_spec lowers withers/croup and raises head_z, so the net head shift
    isn't the same as the body's - see rest_spec's docstring), so FACE needs its own shifted copy
    rather than reuse."""
    import copy

    def pz(p):
        p = list(p)
        p[2] += dz
        return tuple(p)

    G = copy.deepcopy(F)
    G["drop"] = [(pz(c), r) for c, r in F.get("drop", [])]
    G["sculpt"] = [(pz(it[0]),) + tuple(it[1:]) for it in F.get("sculpt", [])]
    if F.get("eye"):
        G["eye"]["at"] = pz(F["eye"]["at"])
    if F.get("nostrils"):
        G["nostrils"]["at"] = pz(F["nostrils"]["at"])
    G["paint"] = [(pz(it[0]),) + tuple(it[1:]) for it in F.get("paint", [])]
    for e, e0 in zip(G.get("ears", []), F.get("ears", [])):
        e["base"] = pz(e0["base"])
    return G


if "--rest" in sys.argv:
    _dz = st.Layout(st.rest_spec(SPEC)).head_origin.z - st.Layout(SPEC).head_origin.z
    FACE = _shift_face_z(FACE, _dz)
fp.hook(FACE)

if __name__ == "__main__":
    st.main(SPEC, ground=(0.40, 0.44, 0.28))
