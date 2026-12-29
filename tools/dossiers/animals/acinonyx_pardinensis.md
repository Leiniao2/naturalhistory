# Acinonyx pardinensis (giant cheetah)

## 1. Identity
- Acinonyx pardinensis, giant cheetah; Felidae, Acinonychini ("Big cat" in game). A cheetah about twice the mass of the living one.
- Closest living look-alike: cheetah, Acinonyx jubatus (used for all soft-tissue/colour inference).

## 2. Age
- Late Pliocene to Middle Pleistocene, ~3.0-0.5 Ma (Villafranca d'Asti ~3 Ma; Mosbach, Germany ~0.5 Ma) [Wikipedia].
- Game: Neogene -> Quaternary. Matches (Piacenzian = Neogene).

## 3. Size
- Mass 60-121 kg, about twice A. jubatus (21-65 kg) [Wikipedia].
- Living cheetah: head-body 1.1-1.5 m, tail 0.60-0.80 m, shoulder 0.67-0.94 m [Wikipedia "Cheetah"].
- Giant: 2x mass -> ~1.26x linear: head-body ~1.4-1.9 m, shoulder ~0.85-1.0 m, tail ~0.8-1.0 m (inferred by scaling).
- sizeCm 180 (head-body scale, same convention as jaguar 185 / lion 200): consistent, unchanged.

## 4. Sexes and life stages
- Living cheetah only mildly dimorphic (males a bit larger, heavier head). Modelled: generic adult.

## 5. Body plan and proportions (living cheetah side photos c2/Male_cheetah_facing_left, scaled)
- Shoulder height : head-body ~0.60. Model: withers 0.895 / nose-rump ~1.6 = 0.56 (giant slightly less leggy).
- Belly clearance at the waist ~0.6-0.65 of shoulder height (tucked "greyhound" waist); chest bottom at the elbow ~0.5 of shoulder. Model: waist 0.63, chest keel 0.45 of 0.895.
- Head small, round, short muzzle; head length ~0.15-0.17 of head-body. Model 0.24/1.6 = 0.15.
- Neck moderately long; head carried at or below withers when walking (c2, c3). Model: head centre 0.875 vs withers 0.895.
- Back highest over shoulders and loins, slight dip behind shoulders; croup slopes to the tail.
- Limbs erect, digitigrade, very long and slender; small compact oval paws; 4 toes per foot showing (dew claw not modelled); claws semi-retractile, blunt, visible.
- Tail long (~0.55 of head-body), hangs low in a smooth curve, tip curls up.
- Eyes large, high, forward; ears small, rounded, set wide and low.
- Giant cheetah skull less short and domed than A. jubatus (more pantherine) [Wikipedia]: muzzle made slightly longer. Humerus more robust, fibula unfused: limbs a little sturdier than a living cheetah.

### Face (face rework 2026-12-14)
- Refs: head-on Australia_Zoo_cheetah_face_closeup.jpg (Commons, CC BY-SA 3.0); profiles Cheetah_Profile_4510528820.jpg and
  Cheetah_profile_39657507891.jpg (Commons, different photographers); 3/4 Cheetah_face_(14957875700).jpg. Living cheetah
  used for soft tissue (giant cheetah known from skulls only; its muzzle kept slightly longer).
- Landmarks (front photo): round head, width at cheekbones ~0.9 x crown-to-chin; eyes ~0.38 down from the crown, large,
  almond, half-lidded, black-rimmed, with pale fur above and below; narrow nose bridge, small black nose; tear lines
  from the inner eye corners beside the nose to the mouth corners; small rounded ears on the upper corners, black backs;
  small dense spots on crown and forehead. Profile: forehead slopes smoothly to the nose (shallow stop), short muzzle,
  nose at the tip, small receding chin, rounded ear set well back.
- Old model scored face 1/0: tall narrow "otter" head, wide white muzzle bulb, bead eyes, tube muzzle, spiky ears,
  tear lines wide and straight. Rework (species script only, body untouched): broader low-domed cranium + forehead
  sloping to a narrow bridge, cheekbones and lower cheeks blending into whisker pads, narrower jaw, eyes 2.8 cm with
  black-rimmed upper lids, squircle rounded ears 6 cm, tear lines laid on the skin by ray hits, finer head spots,
  head-on and profile close-up renders (`--render` writes `_headfront`/`_headside`). Face now 2 front and side.
  Body voxel 0.020 -> 0.0205 to pay for the head: LOD0 20508 -> 19936 tris.

## 6. Surface
- Short coarse fur, no mane (cub mantle only in juveniles). Geometry: smooth fused body; normal map "skin" (the "fur" bake gave coarse vertical streaks at 512 px).

## 7. Colour (inferred from A. jubatus)
- Tawny/buff upperparts, white belly, throat, inner legs and muzzle; ~2000 solid round black spots 3-5 cm (model ~5 cm, coarser because of vertex-colour density); black tear lines eye->mouth; black ear backs; 4-6 dark rings on the last third of the tail and white tip; amber eyes; black nose.

## 8. Posture and movement
- Walk / trot; sprints to ~100 km/h (living); giant probably slower but cursorial. Solitary or small groups. mapStyle Ground, mapGait Run, colonySize 1: fine.
- mapHip: model belly/height = 0.59 -> set 0.58 (was 0.49, from the old stocky sabretooth-rig model).

## 9. Physiology and ecology
- Open-country hunter of antelopes, deer, horses; Pliocene-Pleistocene Europe, Asia and Africa.

## 10. References
- c2 Namibia_Otjiwarongo_Cheetah_Conservation_Fund_Cheetah_Walking.jpg - side, walking (best side profile).
- Male_cheetah_facing_left_in_South_Africa.jpg - side, standing (2nd source).
- c3 Cheetah_walking_and_looking_at_the_camera.jpg - three-quarter front.
- c4 Namibia ... Cheetah_Standing.jpg - front-quarter; c9 Cheetah_Botswana.jpg - standing, front three-quarter with tail rings.
- refs_front/01-02 (Masai Mara, female after chase) - other angles.
- Cheetah_portrait_Whipsnade_Zoo.jpg - head three-quarter (tear lines, ears).
- c6 Cheetah "Acinonyx jubatus".jpg - mounted skeleton, lateral; c7 Description iconographique ... (Acinonyx jubatus) - skeletal plate, lateral; c8 Steinhardt Museum IZE-010 - suspended skeleton, oblique ventral (second angle).
- Acinonyx_pardinensis_2.JPG - giant cheetah skull (fossil).
- Wikipedia: Acinonyx pardinensis; Cheetah.
- No top view found (Commons searches "cheetah from above" via API and fetch_refs; only side/zoo photos); top inferred from the skeletons and front photos (narrow chest, waist narrower than chest and haunch).

## 11. Data problems
- mapHip 0.49 -> 0.58 (fixed). Everything else consistent.

## Re-audit (2026-12-28)
- **Refs**: iNaturalist research-grade A. jubatus photos (scratch inat_cheetah):
  - obs 36979517: lying, side and front, dense spotting;
  - obs 333606292: side-face close-up;
  - obs 97428886: running, high side;
  - obs 18029584: three-quarter.
- **r0 problem**: the spots were vertex-colour smudges on the 2 cm body voxel grid, so they rendered as blurry squares and crosses, about 0.06 apart. This was the crudest part of the model. The photos show ~2000 small solid round spots, evenly spread.
- **Tries**:
  - r1-r2: cutting the mesh along the spot outlines gave jagged polygon shards at this density (rejected).
- **Fix (r3-r5)**: spots are thin 8-segment discs laid on the surface. Their rims are snapped to the body with a BVH, so they hug the legs.
  - Jittered Poisson spread at 0.037 spacing, radius 0.0095-0.0155, with fewer and smaller spots on the white underside.
  - Skipped on the paws and the ringed tail tip.
  - Also laid down the neck stub of the head shell.
  - 497 discs in all.
  - The body voxel goes 0.0205 → 0.0235 to pay for them.
  - The head keeps its painted fine spots and tear lines; the face already scored 2.
- Tris 19,936 → 20,456. Unverified in-game.
