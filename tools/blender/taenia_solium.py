"""
Procedural low-poly pork tapeworm (Taenia solium) for colony instancing.

The ribbon-like strobila (a few metres and up to about a thousand proglottids in
life; here ~130, the ribbon shortened to read at map scale) lies stretched out
as it does in the gut: long, gently S-waved runs folding back in broad, loose
loops, rippling softly, never a tight coil. Behind the slender neck the
proglottids are tiny and much wider than long, become squarish cream mature
segments, then longer, warmer gravid ones whose egg-filled, branched uterus
(fewer, coarser branches than in T. saginata) shows darker down the midline.
Each proglottid is narrower at the front than the back, so the margins are
finely saw-toothed. The front end lifts a little so the small (slightly
enlarged) scolex shows: a knob with four cup-shaped suckers and a rostellum
armed with a double crown of amber hooks. Pale ivory/cream vertex colours.

Drift style: pivot at the body centre.

Usage:
  blender --background --python tools/blender/taenia_solium.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PorkTapeworm.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_tapeworm as tw  # noqa: E402

SEED = 4
COUNT = 130
NECK_LEN, NECK_W = 0.18, 0.02
SCOLEX_R = 0.032
# (length, width) of the first, first mature and first gravid proglottid
START, MATURE, GRAVID = (0.007, 0.026), (0.05, 0.068), (0.1, 0.058)


def rings(stage):
    # more cross-sections in the long proglottids, so the ribbon bends smoothly through the folds
    if stage < 1.0:
        return (0.0, 0.94)
    if stage < 1.6:
        return (0.0, 0.5, 0.94)
    return (0.0, 0.33, 0.66, 0.94)


def build():
    progs = tw.chain(COUNT, START, MATURE, GRAVID, mature_at=0.35, gravid_at=0.7, end_shrink=0.1)
    width, total = tw.width_lookup(progs, NECK_LEN, NECK_W)
    pts = tw.serpentine_path(total, width, span=1.5, spacing=0.17, amp=0.5, waves=1.5, seed=SEED)
    pts = tw.warp(pts, amount=0.2, freq=1.2, seed=SEED)
    pts = tw.undulate(pts, amount=0.01, wavelength=0.4, seed=SEED)
    pts = tw.lift_front(pts, height=0.05, over=0.25)
    path = tw.Path(pts)

    mb = nh.MeshBuilder()
    mb.add(tw.strobila(path, progs, NECK_LEN, NECK_W, tw.taenia_paint(seed=SEED),
                       thickness=0.12, stage_rings=rings, sides=6, bank=0.2))
    p, t = path.at(0.0)
    for bm, c in tw.scolex_taenia(p - t * SCOLEX_R * 0.6, -t, SCOLEX_R, hooks=13):
        mb.add(bm, c)
    obj = mb.to_object("PorkTapeworm", roughness=0.45)
    tw.center_object(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "PorkTapeworm", views=((35, 45), (0, 85), (-60, 15)))
