"""
Procedural dire wolf (Aenocyon dirus, Pleistocene of the Americas) for map
colonies.

A wolf-like dog about as long as a large grey wolf but heavier (60-70 kg), with
a broader head, bigger teeth and stouter legs; DNA shows it was a separate
lineage from true wolves. Thick reddish-tawny coat (the ancient DNA points to a
warm-coloured coat), paler below, with pointed ears and a bushy tail.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--rest: the resting pose (AenocyonDirusRest.fbx, species.json restModel) - a sprawled lie, free
from canis_lupus.py's canid kit (install() always wires in kit_front_leg_rest/kit_hind_leg_rest/
kit_tail_rest alongside the walking parts, and canis_lupus.py's own REST/DROP read sys.argv at
import time, so they pick up this script's own --rest too): just this script's own rest=REST.

Usage:
  blender --background --python tools/blender/aenocyon_dirus.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/AenocyonDirus.fbx (--rest: AenocyonDirusRest.fbx)
"""

import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
import canis_lupus as cl  # noqa: E402  (canid kit; importing it changes nothing until install())

REST = "--rest" in sys.argv   # sprawled lying pose (…Rest.fbx), opt-in: default behaviour unchanged


def _dire():
    """The grey wolf kit (canis_lupus.WOLF) reshaped to the dire wolf: about the same withers
    height (0.80 m) but 60-68 kg; the trunk 5% longer and a little deeper, stouter limbs with
    relatively shorter carpus/metapodials (Anyonge & Roman 2006; the Wikipedia grey wolf vs dire
    wolf skeleton plate), and a bigger, broader skull (skull 0.29-0.31 m vs 0.25-0.27 m) with a
    deeper, wider muzzle, wider zygomatic arches and a higher sagittal crest (Commons
    "Canis dirus skull": lateral, dorsal, ventral)."""
    P = copy.deepcopy(cl.WOLF)
    P["trunk"] = [(round(y * 1.05, 3), zt, zb - (0.015 if y < 0.05 else 0.0), hw * 1.08, kb)
                  for y, zt, zb, hw, kb in P["trunk"]]
    f, h = P["front"], P["hind"]
    f.update(shoulder=(-0.40, 0.58), elbow=(-0.295, 0.395), carpus=(-0.315, 0.125), fet=(-0.33, 0.045),
             paw=(-0.365, 0.0), r=[v * 1.15 for v in f["r"]], paw_r=0.038, x=0.092)
    h.update(hip=(0.35, 0.68), stifle=(0.225, 0.465), hock=(0.44, 0.19), fet=(0.41, 0.045), paw=(0.38, 0.0),
             r=[v * 1.15 for v in h["r"]], paw_r=0.036, x=0.088, thigh=(0.085, 0.17, 0.21))
    P["neck"].update(root=(-0.38, 0.66), head=(-0.58, 0.87), r0=(0.165, 0.13), r1=(0.125, 0.10))
    P["head_len"] = HEAD_LEN
    P["skull"] = [(t, top * 1.04, bot * 1.06, w * (1.10 if t < 0.5 else 1.12), n, kt, kb)
                  for t, top, bot, w, n, kt, kb in P["skull"]]
    P["skull"][2] = (0.18, 0.31, -0.27, 0.33, 2.0, 0.40, 0.20)      # sagittal crest, broad arches
    P["jaw"] = [(t, top, bot * 1.10, w * 1.12, n, kt, kb) for t, top, bot, w, n, kt, kb in P["jaw"]]
    P["ears"] = dict(P["ears"], H=0.31, W=0.15, side=0.22)            # ears smaller on the bigger head
    P["tail"] = dict(root=(0.50, 0.70), pts=[(0.545, 0.64), (0.585, 0.53), (0.61, 0.43), (0.625, 0.33), (0.625, 0.26)],
                     r=[0.048, 0.06, 0.068, 0.066, 0.052, 0.024])
    P["iris"] = (0.55, 0.36, 0.10)
    P["ear_col"], P["ear_in"] = (0.30, 0.18, 0.09), (0.70, 0.58, 0.44)
    return P


HEAD_LEN = 0.31
SPEC = q.Spec(
    name="AenocyonDirusRest" if REST else "AenocyonDirus",
    rest=REST,
    leg_f=0.48, leg_h=0.50, length=0.74, girth=(0.15, 0.21), belly=0.9,
    foot="paw", stride=0.11,
    neck_len=0.25, neck_angle=40, neck_r=(0.165, 0.125),
    head_len=HEAD_LEN, head_r=(0.13, 0.12), snout_r=(0.05, 0.056), head_pitch=12,
    eye_t=0.465, eye_u=0.105 * HEAD_LEN / 0.12, eye_r=0.0135,
    ears="none", tail_len=0.0,
    # reddish brown (inferred from its separate, warm-climate lineage: Perri et al. 2021), linear values
    coat=(0.44, 0.27, 0.14), dark=(0.26, 0.15, 0.07), pale=(0.66, 0.52, 0.36),
    mane_col=(0.22, 0.12, 0.06), countershade=0.6,
    pattern=q.combine(q.lower_legs((0.30, 0.18, 0.09), z1=0.40, amount=0.5),
                      cl.wolf_marks((0.20, 0.11, 0.05), (0.76, 0.64, 0.48), (0.52, 0.34, 0.18), amount=0.85),
                      cl.tail_tip((0.08, 0.05, 0.03))),
    extra_details=cl.kit_details,
    shag=0.004, voxel=0.012, max_tris=3400,
)

if __name__ == "__main__":
    cl.install(_dire())
    q.main(SPEC)
