"""
Procedural low-poly beef tapeworm (Taenia saginata) for colony instancing.

The longest of the human tapeworms (commonly 4-10 m, a thousand or more
proglottids; here ~150, the ribbon much shortened so it reads at map scale).
In the gut it does not coil: the long, flat, limp ribbon lies stretched out in
a few long runs with gentle S-waves, folding back on itself in broad, loose
loops, and ripples softly up and down. Behind the tiny scolex and the thin,
unsegmented neck the proglottids are minute and wider than long, become
squarish mature segments, and grow towards the end into long, fairly narrow
gravid ones (several times longer than wide), warmer in colour from the
egg-filled uterus with its many side branches. Margins are finely saw-toothed
where each proglottid's front edge is narrower than the back of the one
before. The scolex (only a little wider than the neck, slightly enlarged to
read) carries four cup-shaped suckers and NO rostellum or hooks (the "unarmed"
tapeworm), just a shallow apical dimple. Paler, whiter ivory than T. solium.

Drift style: pivot at the body centre.

Usage:
  blender --background --python tools/blender/taenia_saginata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BeefTapeworm.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_tapeworm as tw  # noqa: E402

SEED = 9
COUNT = 150
NECK_LEN, NECK_W = 0.2, 0.018
SCOLEX_R = 0.026
# (length, width) of the first, first mature and first gravid proglottid
START, MATURE, GRAVID = (0.006, 0.022), (0.045, 0.066), (0.12, 0.05)
BODY = (0.96, 0.94, 0.86)
GRAVID_COL = (0.93, 0.88, 0.72)


def rings(stage):
    # more cross-sections in the long proglottids, so the ribbon bends smoothly through the folds
    if stage < 1.0:
        return (0.0, 0.94)
    if stage < 1.6:
        return (0.0, 0.5, 0.94)
    return (0.0, 0.33, 0.66, 0.94)


def build():
    progs = tw.chain(COUNT, START, MATURE, GRAVID, mature_at=0.3, gravid_at=0.62, end_shrink=0.05)
    width, total = tw.width_lookup(progs, NECK_LEN, NECK_W)
    pts = tw.serpentine_path(total, width, span=1.7, spacing=0.17, amp=0.5, waves=1.5, seed=SEED)
    pts = tw.warp(pts, amount=0.2, freq=1.2, seed=SEED)
    pts = tw.undulate(pts, amount=0.01, wavelength=0.4, seed=SEED)
    pts = tw.lift_front(pts, height=0.04, over=0.25)
    path = tw.Path(pts)

    mb = nh.MeshBuilder()
    paint = tw.taenia_paint(seed=SEED, gravid=GRAVID_COL, cream=BODY)
    mb.add(tw.strobila(path, progs, NECK_LEN, NECK_W, paint, thickness=0.12, stage_rings=rings,
                       sides=6, bank=0.2))
    p, t = path.at(0.0)
    for bm, c in tw.scolex_taenia(p - t * SCOLEX_R * 0.6, -t, SCOLEX_R, hooks=0, color=BODY):
        mb.add(bm, c)
    obj = mb.to_object("BeefTapeworm", roughness=0.45)
    tw.center_object(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "BeefTapeworm", views=((35, 45), (0, 85), (-60, 15)))
