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
