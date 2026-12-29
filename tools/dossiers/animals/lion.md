# Panthera leo — lion

1. **Identity**: lion, a big cat (Felidae, Pantherinae) of sub-Saharan Africa and Gir, India. Look-alikes: lioness vs. puma; the extinct cave and American lions.
2. **Age**: Panthera leo appears ~1-2 Ma (Olduvai, Pleistocene). firstAge Quaternary is right.
3. **Size** (Wikipedia; ADW): males head-body 1.8-2.1 m, tail 0.9-1.05 m, shoulder 1.0-1.2 m, 150-250 kg; females head-body 1.6-1.8 m, 110-180 kg. sizeCm 200 fits a male's head-body (the tail extends the total length to ~3 m; left as is, since other big cats use head-body too).
4. **Sexes**: strongly dimorphic; adult males have the mane (golden to black, framing the face, covering the neck, shoulders and chest), females are maneless and smaller. Modelled: male (Lion) and the --female variant (LionFemale).
5. **Body plan** (Commons side photo 04 "roaring male", 01 male face-on lying, 08 stretching, 06 lioness face):
   - length : shoulder height about 1.8 : 1; deep chest, tucked loin; digitigrade, 4 toes behind + dewclaw in front.
   - head about 0.18-0.2 of head-body; long broad nose bridge, wide dark-pink to brown nose leather, pale muzzle and chin, amber eyes under a heavy brow, small round ears with dark backs.
   - mane: head-on the face is about half the mane's width; it starts at the cheeks and crown, runs continuously over the neck and shoulders and hangs down the chest; golden near the face, darker behind.
   - tail with a dark terminal tuft.
6. **Surface**: short coat; the mane and tail tuft are geometry (locks), coat fur in the normal map.
7. **Colour** (known): tawny to sandy buff, paler belly and inner legs; white chin and muzzle; mane golden-buff to dark brown/black; tuft black-brown.
8. **Movement**: walk, trot, short charges (mapGait Run fits). Prides on the map.
9. **Ecology**: hypercarnivore of savanna and open woodland.
10. **References** (Commons, scratch refs): 04 male standing side (best side), 01 male head-on lying (front face), 08 male stretching (three-quarter), 06 lioness face-on, 05 pride on a kill (top-ish). No pure top view; inferred.
11. **Data problems**: none certain (sizeCm is head-body, not total length).

## Model rounds (2026-12-17)
- **r1** (21,463 tris): mane a huge chocolate ball (ruff radii 0.30×0.27×0.35 plus 0.066 lock length): face only ~0.4 of the mane's width head-on and buried; mane in top view 1.6× body width; coat too pale. Silhouette 1, face 1.
- **r2**: ruff 0.25×0.23×0.29, lock length 0.016+0.05 → 0.012+0.036.
- **r3**: ruff moved forward (y -0.60 → -0.70) to frame the face; coat (0.78,0.58,0.31)→(0.70,0.50,0.27), pale belly darker; mane dark less chocolate.
- **r4** (21,463 tris; lioness re-exported): shoulder and chest parts of the mane enlarged and moved so they join the ruff. Remaining: the face is still a little cartoonish (short, wide, pale muzzle, round nose) and a groove remains between ruff and shoulder mane: face scores 1. Unverified in-game.
- **r5-r7** (after review; 21,464 tris, lioness re-exported): rendered with the exported "skin" detail. The torso is now one lofted barrel (no ribcage/loin/croup segments from above), coat noise removed and fuse smoothing 5→8; the mane is one continuous lofted collar from a rim round the face back over the shoulders, hanging low on the chest, with gentler clumping (0.45→0.15) and colour light at the face, darker behind and on the chest; muzzle less white. Remaining: forelegs a little slim, face still slightly cartoonish.
- **Female check (2026-12-17, "every form" rule)**: LionFemale (`--female`, already femaleModel) rendered against lioness refs: Commons "Okonjima Lioness" (front, sitting), "Lioness at Queen Elizabeth NP" 046/048 (face, lying three-quarter). It is maneless and tawny, with a lighter build and a black tail tuft, so it reads as a lioness. Small flaws: the paws are a little big and the coat surface is slightly lumpy. Kept; re-exported with the lion. 21,464 tris.

## Face re-audit (2026-12-28)
- **Refs**: iNaturalist research-grade photos (scratch inat_lion):
  - obs 11: male lying, head-on;
  - obs 10: male side-three-quarter face close-up;
  - obs 06: subadult head-on;
  - plus a lioness and cubs.
- **r0 problem**: a cartoon face.
  - The nose sat level with the bottom of the eyes on a short bridge. The big whisker-pad balls (r 0.058), the chin and a dark open-mouth band hung below it like a puppet's mouth.
  - The muzzle and bridge were washed pale.
  - Round eyes.
- **Photos**: a long, broad, straight bridge with the nose well below the eyes (eye-to-nose ~1.3× the eye spacing), compact pads with the lip line under them, a pale chin and lips only, almond amber eyes.
- **Fixes (shared head, so the lioness gets them too)**:
  - bridge end 0.955 → 0.915, nose z 0.952 → 0.905;
  - pads r 0.058 → 0.046, lowered 0.03; jaw and chin lowered and set behind the pads;
  - cheekbones blended inward;
  - a thin lip line on the sides only, and the pale wash only on the lips and chin;
  - almond eyes (0.025 × 0.016), slightly wider apart (x 0.073 → 0.080);
  - the nose is darker and narrower.
- Tris 21,464 (Lion and LionFemale re-exported). Face ~1.5: still a little soft and doll-like. Unverified in-game.
