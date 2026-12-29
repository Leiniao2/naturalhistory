# Osphranter rufus — red kangaroo

1. **Identity**: red kangaroo, the largest living marsupial (Macropodidae), of the dry interior of Australia. Look-alikes: grey kangaroos and wallaroos.
2. **Age**: the genus Osphranter appears in the Pliocene; the living species is Pleistocene to Recent. firstAge Quaternary is right.
3. **Size** (Wikipedia; Australian Museum): males head-body 1.3-1.6 m, tail 0.9-1.1 m, standing height to about 1.8 m, 55-90 kg; females much smaller (0.85-1.1 m, 18-40 kg). sizeCm 140 matches the head-body of an adult male (the tail is extra), kept.
4. **Sexes**: strongly dimorphic. Males ("boomers") are larger, muscular in the forearms and chest and brick-red to sandy rufous; females ("blue fliers") are blue-grey. Modelled: adult male.
5. **Body plan** (Commons side photo 03, front 02, drawing 08):
   - alert stance: the upper body leans about 20-30° forward of vertical over long hind feet, the tail as the third support; height of the head about 1.15× head-body length when upright.
   - hind foot about 0.25-0.3 of head-body length; thigh large but blended into the flank; long shank from the forward knee back to the heel.
   - tail about 0.7 of head-body, very thick at the root, tapering.
   - head deer-like with a deep, fairly broad muzzle, large dark nose pad; ears long (about 0.8 of head length), broad and pointed, upright and turned slightly back.
   - forearms short and muscular; 5 clawed fingers.
6. **Surface**: short dense woolly fur. Geometry smooth with light fur displacement; fur in the normal map.
7. **Colour** (known): males rufous to sandy red above, cream-white chest, belly and inner limbs; a black-and-white patch on each side of the muzzle; dark paws and toe tips.
8. **Movement**: bipedal hopping (mapGait Hop, mapHip 0.35, mapLegs 1 fit); slow "pentapedal" walk with tail and forelimbs when grazing. Mobs of a few to dozens.
9. **Ecology**: grazing herbivore of open grassland and scrub.
10. **References** (Wikimedia Commons, scratch refs): Osphranter_rufus side photo with joey (03, best side profile), front-on male (02), alert pair three-quarter (01), illustration (08, full upright side). No top view found; inferred from the front and side photos.
11. **Data problems**: none.

## Model rounds (2026-12-17)
- **r1** (16,944 tris): torso almost vertical (~8° lean) and pear-shaped; tube "anteater" muzzle (tip radius 0.03); thighs read as two balls in front view; ears narrow. Proportion 1, face 1.
- **r2**: soft forward shear of the upper body (LEAN 0.38, ~25° from vertical); muzzle deepened (tip 0.03→0.04-0.045); thighs moved in and slightly smaller; ears broader (0.042→0.052).
- **r3**: ears tilted back (the shear had tipped them forward); neck thickened; nose pad smaller and only at the tip.
- **r4** (16,944 tris): coat less orange (0.66,0.30,0.15 → 0.62,0.36,0.22). Remaining: tail still a little short (~0.65 of head-body), thighs still a little ball-like from the front. Unverified in-game.
- **Female form (2026-12-17, "every form" rule)**: the doe differs strongly: about 0.95 m head-body vs 1.4 m for big males and about a third of the weight. She is often blue-grey (the "blue flier"), with slim forearms and no muscular chest. References: Commons CSIRO 1878 (female cleaning her pouch), the male-and-female pair photo (refs/01) and a grey doe side view (refs/04). Added `--female` to kangaroo.py: KangarooFemale, scaled 0.74 against the male, coat (0.56,0.56,0.58), and chest and forearm bulk ×0.75. 16,942 tris. Exported, and `femaleModel` was added in species.json. Joeys in the pouch are not modelled (not a separate member).

## Re-audit 2026-12-28 (batch 18)
- Refs: iNaturalist research-grade Osphranter rufus (16 photos: inat_331789237 SIDE with tail, inat_244527103 male FRONT
  face, inat_53251710 3-4, inat_39739125 hopping side), Wikipedia media list (Rotes Riesenkaenguru Zoo Dresden FACE 3-4,
  Female Red Kangaroo side, MWNH skull). No top view (inferred).
- Found: long thin neck tube (radius 0.084 over 0.24 m) under a small head - read giraffe-like; muzzle front narrow
  (tip half-width 0.040), nose pad small; tail ~0.65 of head-body vs ~0.85-0.9 in side photos; cream front band too wide
  (pectoral shells painted cream); narrow face from the front.
- Changes: shoulders raised (0.73 -> 0.76, 0.84 -> 0.88) and the neck thickened (0.084 -> 0.098/0.086) so it is short and
  deep; muzzle front 0.040/0.045 -> 0.046/0.048, nose pad 0.030x0.022 -> 0.037x0.028; cheeks broader (x 0.058 -> 0.064);
  eye slightly larger; arms +3 cm with the shoulders; tail lengthened (tip y 1.05 -> 1.14); cream limited to the mid-chest
  and belly. Female (KangarooFemale, same script) rebuilt too. Tris 16.9k (same).
- Left: the pose is a low resting sit (hips near the ground); the alert stand in most photos has the hips higher and the
  shanks showing. Would need the legs and torso re-posed. Verdict improved.
