"""
Procedural Pakicetus attocki (Pakistan, early Eocene, ~50 Ma) for map colonies. Built with nh_pal_quad.py.

One of the earliest whales, a wolf-sized land mammal about 1-2 m long that
waded in shallow streams. It had long slender legs with small hooves, a long thick
tail and a long, narrow snout, with its eyes set high on top of the head like a
crocodile's; the ear bones already show the thick, whale-like shell. Coat: brown
with a darker back (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pakicetus_attocki.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/PakicetusAttocki.fbx (--rest: PakicetusAttockiRest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
import nh_pal_pillar as P  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (PakicetusAttockiRest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="PakicetusAttockiRest" if REST else "PakicetusAttocki",
    rest=REST,
    # Thewissen et al. 2001 skeleton / restorations: a deep, stocky trunk on fairly slender legs
    # (trunk depth ~ leg length), short thick neck, big long head carried low, thick tapering tail
    length=0.74, shoulder=0.70, hip=0.74, width=0.15, depth=0.18, belly=1.04,
    fore_r=0.05, hind_r=0.066, shin=0.55, foot="hoof", foot_r=0.03, hock=0.55, stride=0.07,
    neck_len=0.2, neck_angle=14, neck_r=0.1,
    head_len=0.33, head_w=0.32, head_h=0.34, snout=0.95, snout_r=(0.32, 0.13), snout_flat=0.85, snout_tilt=6,
    muzzle="carnivore", jaw=0.95, jaw_r=0.18,
    ear=0.11, ear_shape="round", ear_angle=45, eye=0.095, eye_pos=(0.2, -0.22, 0.24), eye_up=True, nose_col=(0.1, 0.08, 0.07),
    tail_len=0.75, tail_r=0.055, tail_angle=-28, tail_curl=-12,
    coat=(0.50, 0.38, 0.28), back=(0.36, 0.27, 0.20), pale=(0.85, 0.80, 0.70), pale_amt=0.9,
    muzzle_col=(0.40, 0.31, 0.23),   # only a little darker than the coat (the dark tip read as a pig disc)
    voxel=0.0105, max_tris=12000, ground=(0.50, 0.46, 0.30),
    # face rework 2026-12-14 (nh_pal_quad opt-in face fields + teeth() below): archaeocete face (Pakicetus
    # skull, Thewissen restorations / models): a long narrow toothed snout, eyes high and close on top of the
    # head (set, under a brow), small cupped ears, a small dark nose at the tip, long gape
    eye_style="set", eye_sink=0.35, lid=0.15, iris=(0.1, 0.07, 0.05), brow=0.6,
    nose_pad=0.15, nostrils=0.2, nostril_style="slit", nostril_z=0.2, nostril_spread=0.9,
    lip=0.008, lip_corner=-0.2, lip_col=(0.35, 0.27, 0.2), face_res=1, ear_cup=0.5, ear_turn=5,
)


def extra(b, L):
    """Fuller chest and neck base (the trunk read too narrow)."""
    P.brisket(b, L, drop=0.15, size=0.85)
    P.neck_fill(b, L)


def teeth(mb, L, surf, n=7, size=0.045, f0=0.25):
    """A row of conical teeth along each side of the mouth line (archaeocete snout): cones hanging
    from the upper lip edge, placed on the skin by casting inward from the side."""
    s, k = L.s, L.s.head_len
    lp = q.lip_points(L)
    for i in range(n):
        f = f0 + (0.97 - f0) * i / (n - 1)
        p = q.Vector(L.snout_pt(f)) + q.Vector((0, 0, -q._snout_r_at(s, f) * s.lip_z))
        for sx in (-1, 1):
            out = L.hv(sx, 0, -0.25)
            tgt = q.Vector(L.h(sx * q._snout_r_at(s, f) * s.snout_flat * 0.5, p.y, p.z))
            hit, n_ = surf.hit(tgt + out * 1.0, -out)
            ln = size * k * (1.25 if i in (n - 2,) else 1.0)
            base = hit - n_ * ln * 0.25 + L.hv(0, 0, 1) * ln * 0.1
            tip = base + L.hv(sx * 0.15, 0, -1) * ln
            mb.add(q.nh.tube([tuple(base), tuple(tip)], [ln * 0.32, 0.0], sides=6), (0.9, 0.86, 0.75))


def more(mb, L, surf):
    teeth(mb, L, surf, 7, 0.065, 0.3)   # skull: big conical front teeth, triangular cheek teeth


if __name__ == "__main__":
    q.main(SPEC, extra=extra, more=more)
