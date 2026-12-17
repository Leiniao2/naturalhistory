# Bison priscus (steppe bison)

## 1. Identity
- *Bison priscus* Bojanus 1827, steppe bison. Group: Bovid (Bovidae, Bovini). Game group "Bovid" correct.
- Large wild bison of the Pleistocene mammoth steppe, Western Europe to Beringia (Alaska, Yukon).
- Closest living look-alikes: wood bison (*B. bison athabascae*) and wisent (*B. bonasus*).

## 2. Age
- 0.65-0.003 Ma (Middle Pleistocene to latest Pleistocene/earliest Holocene) [en.wikipedia Steppe bison]. Game: Quaternary-Quaternary. OK.

## 3. Size
- Shoulder height about 2 m in bulls [en/de Wikipedia]; mass 700-800 kg (de.wiki) to >1000 kg (en.wiki).
- Head-body length about 3 m+ (game sizeCm 300, description "up to 3 m long"). Kept.
- Horn-core span: early forms 1.4-2.1 m, later 0.9-1.36 m, last forms <0.9 m; largest measured horn span ~120 cm (de.wiki).

## 4. Sexes
- Bulls more robust, larger horns and hump (de.wiki). Model = adult bull.

## 5. Proportions (measured on photos of living bison as proxy + mounted skeletons)
- Total length : withers height: wisent side (Avesta photo) 1.37; wood/plains bison grazing (Hellabrunn) 1.43. Steppe bison: ~1.5 (3 m / 2 m).
- Belly clearance / withers height: 0.28-0.35 in photos (hair fringe included). Steppe bison relatively long-legged.
- Rump height / withers: ~0.8-0.87 (steep back-line, high hump above the forelegs; tall thoracic spines visible on the Azov and Gubernatorial Museum mounts).
- Head: long, narrow face hanging low; front view head width ~0.5 of chest width, eye ~0.6 of withers height, muzzle ~0.3 (wisent front photo).
- Horns: out sideways from the skull, curving up and forward, tips slightly back; span ~1.3-1.7x chest width (Azov skeleton front view).
- Unguligrade, 2 hooves, short tail with tuft.
- Top view: teardrop, widest at the maned shoulders, rump narrower, head narrow (helicopter herd photo, oblique from above). No true vertical top view found (searched Wikimedia "bison from above", "bison aerial"); inferred from the oblique aerial photo and the skeletons.

## 6. Surface
- Long shaggy mane over head, neck, hump and forelegs; beard; shorter hair on the barrel and hindquarters (Yukagir mummy body hair shorter than American bison). Mane volume in geometry, hair texture in the fur normal map.

## 7. Colour
- Yukagir mummy: head hair light brown to black, mane almost black, body light-brown underhair with black guard hairs (known). Cave art: reddish dark brown. Model: dark head/beard/forelegs, warmer brown cape, dark chocolate body.

## 8. Posture and movement
- Grazing herd animal, walks/trots/gallops; head carried low. mapStyle Ground, mapLegs 2, mapHip 0.37 (model belly ~0.38 of height). OK.

## 9. Ecology
- Grazer of the mammoth steppe; prey of cave lions (Blue Babe mummy shows lion claw marks) and wolves, hunted by humans.

## 10. References
- refs_front/01 Bison_bonasus_Avesta.jpg - wisent, side (best side profile). commons.wikimedia.org/wiki/File:Bison_bonasus_Avesta.jpg
- refs_wood/03 Bison bison Tierpark Hellabrunn - plains bison, side grazing.
- refs_head/01 Bison_bonasus_bonasus.jpg - wisent, front three-quarter.
- refs_skel/01,02 Azov Museum steppe bison skeleton - three-quarter and front (horn span, spines).
- refs_skel/03,04 Gubernatorial Museum ancient bison skeleton - three-quarter.
- refs_main/01 Steppe bison mummy (Blue Babe, Univ. Alaska Museum) - side, horns and long low head.
- refs_aerial/02 Bison herded by helicopter - oblique top views of a herd.
- en.wikipedia.org/wiki/Steppe_bison ; de.wikipedia.org/wiki/Steppenbison

## 11. Data problems
- None found. sizeCm 300, ages, group, map fields consistent.

## Face (face rework 2026-12-14)
- Refs: front face commons File:Bison_head.png (plains bison bull, head-on); side faces File:Portrait_of_a_Bison_(18998790694).jpg (plains bison) and File:European_Bison_portrait.png (wisent); restoration File:Steppe_Bison.jpg; skulls File:Bison_priscus_skull_MUSE.jpg; cave art File:Altamira,_bison.jpg (woolly head, beard, low head).
- Landmarks measured on the head-on photo (bonnet top to muzzle = 1): horn bases at 0.35, eyes at 0.58, forelock reaches ~0.50 between the eyes; bonnet width ~0.7 of that height, face at eye level ~0.52, muzzle pad ~0.33 of the bonnet width. Profile: face ~55-60 deg from horizontal, forehead wool bulging ahead of the face line, deep jaw, beard hanging from chin back along the throat; ears mostly hidden in the wool under the horns.
- Old model: a smooth tube face with a crease across the forehead, eyes right under the horns, muzzle as wide as the skull, beard a dangling stick, no forelock (face score 0-1).
- New (species script only, bison_head/nose/head_t): woolly bonnet + forelock ellipsoids in the head frame, orbit bulges, tapered face to a bare grey-brown nose pad (MUZZLE colour, no shag), slanted comma nostrils and mouth crease, straight deep jaw line, beard wedge, small leaf ears; snout_r 0.12x0.095 -> 0.07x0.085, eye_t 0.34 -> 0.46, eye_r 0.028, head_pitch 68 -> 60, horn roots moved in (s 0.42 -> 0.36) so they rise out of the wool. Body unchanged. LOD0 19830 -> 19910 tris.
