# Orcinus orca (orca, killer whale)

## 1. Identity
Odontoceti, Delphinidae; the largest oceanic dolphin. Game group "Oceanic dolphin". The closest living look-alike is the false killer whale (Pseudorca), which is all dark and lacks the tall fin.

## 2. Age
Fossil record from the Pliocene/Pleistocene onward; living today. Game: firstAge Quaternary, lastAge "" (living). OK; ages untouched (user decision).

## 3. Size
Males are typically 6-8 m (up to 9-10 m) and over 6 t; large males exceed 10 t. Females are 5-7 m (up to 8.5 m) and 3-4 t (Wikipedia "Orca"). NOAA Fisheries gives up to 32 ft and 11 tons. A calf is 2.4 m long. sizeCm 800 matches (adult male), so it is unchanged.

## 4. Sexes
Strong dimorphism. The male's dorsal fin is about 1.8 m tall: a straight, near-triangular blade more than twice the size of the female's falcate fin. Male flippers are also proportionally larger (Clark & Odell 1999, J. Mammal. 80:777). **The model shows the adult male.**

## 5. Body plan
Proportions were measured on the NOAA ID plate (side view, male), checked against SR3/NOAA drone photos (top view) and a NOAA field photo:
- body depth (fin excluded) is about 0.21-0.22 L; the deepest point is under the dorsal fin;
- body width is about 0.21 L at its widest, just behind the flippers (drone);
- the head is a blunt rounded cone with only a hint of a beak. From above it tapers to a rounded point (drone);
- the eye is about 0.10 L from the snout tip, just above the mouth line;
- the dorsal fin sits at 0.35-0.52 L and stands 0.18 L (plate) to 0.22 L (1.8 m on 8 m) tall. It is near-triangular, with a convex leading edge and a straight trailing edge;
- the flippers are large rounded ovals about 0.2 L long and about 0.6 times as wide as long, at 0.17-0.35 L. They hang down and out;
- the fluke span is about 0.25-0.3 L. The flukes are swept back with rounded tips and a median notch;
- the tail stock is laterally compressed.

## 6. Surface
Smooth and glossy, with no folds. Fine detail belongs in neither the geometry nor the normal map, so the quality detail is set to "none".

## 7. Colour (known)
- Glossy black overall.
- The entire lower jaw and throat are white, running back as a belly band that narrows between the flippers.
- A white flank lobe rises behind the dorsal fin with an upturned rear tip.
- A white oval eye patch sits above and behind the eye and is visible from above as a stripe on each side of the head (drone).
- A grey saddle lies behind the dorsal fin and wraps both sides of the back.
- The underside of the flukes is white with a dark rim.

## 8. Posture and movement
Fast cruiser that surfaces in pods. mapStyle Swim, colonySize 3 and the Surfacer tag fit. Swims at up to 15 m/s.

## 9. Physiology and ecology
Apex predator. Ecotypes specialise on fish, pinnipeds, other cetaceans or sharks.

## 10. References
- Side view (best): NOAA Fisheries species ID plate, https://www.fisheries.noaa.gov/species/killer-whale (640x427-killer-whale.png).
- Side/three-quarter (field): NOAA Fisheries photo of a pod with three male fins (killer_whale.jpg, same page).
- Top: SR3/NOAA/OceanWise drone photos (J17 time series, SRGroup_Salmon), https://www.fisheries.noaa.gov/feature-story/body-condition-endangered-killer-whales-reflects-salmon-numbers-and-odds-survival.
- Front (zoo): Wikimedia Commons File:Orcinus_orca_-_Loro_Parque_01.jpg (spyhop, head-on).
- Field, oblique from above: Commons File:Killer_Whales_Hunting_a_Crabeater_Seal.jpg. This is a second, independent source for the top and three-quarter views.
- Field: Commons File:Killer_Whales_Hunting_a_Seal.jpg (front-quarter heads, eye patches).
- Morphometrics: Clark & Odell 1999, "Allometric relationships and sexual dimorphism in captive killer whales", J. Mammal. 80(3):777.
- No skeleton is needed (living species). Wikimedia was rate-limited (429), so further Commons searches were skipped.

## 11. Data problems
The description said males reach "6 tonnes". Males typically exceed 6 t and large males exceed 10 t (Wikipedia; NOAA gives up to 11 tons). It was changed to "6-10 tonnes" in species.json and the 9 translations. sizeCm 800 is unchanged.

## Face
Face photos: front = spyhop, Commons "Spyhop (Flickr, gailhampshire)" (full and cropped); side = Commons "Orca showing white belly and eye patch (Flickr, gailhampshire)" and "Killer Whales Hunting a Seal" (Antarctic type B, larger patch); measured on the NOAA Fisheries ID plate (side). Landmarks (plate, in body length L from the snout tip): eye 0.065 L, just above the corner of the mouth; eye patch a sharp-edged horizontal oval from 0.06 to 0.15 L (height ~0.3 of its length), blunt in front, narrowing and turning up slightly at the rear, its front-lower corner just above-behind the eye; a thin black lip line runs nearly level from the snout tip to the mouth corner, with the whole lower jaw white below it; the head is a cone ending in a blunt rounded snout (depth ~0.07 L at the eye, ~0.15 L at 0.17 L). Eye patches vary by ecotype (type B larger, type A as on the plate); the model follows the plate.
Face rework (2026-12-14, 5 rounds): head sections slimmed in front of y -0.5 (depth at the eye 0.13 -> ~0.105 L, width -10-15%) for a conical head; eye patch moved forward (-0.82..-0.60 -> -0.88..-0.71), lower and flatter; eye moved back onto the patch's front-lower corner (y -0.80 -> -0.872), set into the skin, smaller; lip line with a shallow groove and a white lower jaw up to it; upper snout tip dark; colour-edge refinement (edges split where the vertex colour jumps, 3 passes on the head, 1 on the body) so the markings are crisp instead of zig-zags. LOD0 19420 -> 19818 tris. Unity quarter shot shows the new mesh (head shot misframed for this whale).

## Re-audit (2026-12-28, batch 19)
- New refs (scratch b19/refs): iNaturalist research grade inat_orca/ (inat_116220392 underwater pair: falcate female fin vs male; inat_163442610 breach side; inat_177396357 spyhop head-on; inat_132037474 surfacing; inat_10149234 pod underwater incl. females/juveniles), Commons via Wikipedia media list: Antarctic_Killer_Whale_Types (side diagrams), Female_orca_scale (female silhouette with falcate fin), Killerwhales_jumping, 091201 South Georgia orca.
- Male r0: all items 2 (fin 0.22 L straight-edged, paddle flippers, eye patch, chin/belly white, saddle); no geometry change needed.
- Missing form fixed: strong sexual dimorphism (bull fin up to 1.8 m and straight, cow fin ~0.9 m and falcate; bull flippers much larger). Added `--female` to orcinus_orca.py -> OrcinusOrcaFemale.fbx: 0.85 of the bull's length (cows 5-7 m vs bulls 6-8 m), falcate dorsal fin 0.13 L (DORSAL_H 0.44 -> 0.27, concave trailing edge, tip swept back), flippers ~0.12 L (span 0.37 -> 0.23, narrower chord), same pattern. species.json femaleModel = Models/Species/OrcinusOrcaFemale; quality.json OrcinusOrcaFemale detail none, mapSize 1024. validate.py: no new errors (32 pre-existing, none for orca).
- Tris: male 19818 (unchanged), female 20062. Unverified in-game.
