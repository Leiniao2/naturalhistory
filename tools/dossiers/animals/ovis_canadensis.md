# Ovis canadensis — bighorn sheep

## 1. Identity
- *Ovis canadensis* Shaw, 1804; Bovidae, Caprinae. Group "Bovid".
- Wild mountain sheep of western North America; rams fight by head-on clashes of their massive curled horns.
- Look-alikes: argali, mouflon, thinhorn (Dall) sheep.

## 2. Age
- Arrived in North America from Asia in the Pleistocene (Ovis crossed Beringia ~ Illinoian); living. Game: Quaternary, living: OK.

## 3. Size
- Rams: head-body ~160–185 cm, shoulder ~90–105 cm, 58–143 kg; ewes: ~130–160 cm (smaller), 34–91 kg (en.wikipedia "Bighorn sheep", general field-guide values).
- Game sizeCm 170: OK.

## 4. Sexes and life stages
- Strongly dimorphic horns: rams' massive spiral curl (up to 14 kg, a full curl in old rams), ewes' short, slender, slightly curved horns; ewes smaller and slimmer-necked.
- Main model: ram. **femaleModel OvisCanadensisFemale** (ewe) added, femaleMapHip 0.45. Lambs look like small ewes (not modelled).

## 5. Body plan and proportions
- Stocky, deep-chested, muscular, legs fairly short and strong; thick neck in rams; short tail.
- Head: broad between the horn bases, prominent lateral orbits, slightly convex face, blunt muzzle; small pointed ears behind the horn bases.
- Ram horn: from the top of the skull behind the orbits up and back, down round behind and below the ear, forward beside the jaw, tip flaring outward; massive base (~40 cm circumference), transverse growth ridges, slightly triangular section; yellow-brown.
- Model: height/length 0.76, mapHip 0.43 (was 0.49).

## 6. Surface
- Short, coarse coat (normal map "hide"); horn ridges in the geometry.

## 7. Colour (known)
- Grey-brown to chocolate brown; big white rump patch round the short dark tail; white muzzle; white belly edge and backs of the legs; darker fronts of the legs. Horns yellow-brown. Eyes golden-brown.

## 8. Posture and movement
- Sure-footed climber; walk, bound; rams rear and clash. Ground, mapAttack Ram, mapDefense Brace: OK.

## 9. Physiology/ecology
- Grazer of alpine meadows, foothills and desert mountains; double-layered skull for clashes (description correct).

## 10. References
- Text: https://en.wikipedia.org/wiki/Bighorn_sheep
- Repo portrait tools/portraits/raw/ovis_canadensis.jpg (a painting, three-quarter ram): curl, white muzzle and rump agree.
- Ram photos: Commons `Rocky Mountain Bighorn Sheep (Ovis canadensis canadensis)` (lying, side - curl round the ear, tip beside the eye), `Bighorn ram animal ovis canadensis` (three-quarter front, white muzzle and rump), `Desert Bighorn Ram (Ovis canadensis nelsoni)` (rear three-quarter, head high on an upright neck), more nelsoni rams.
- Ewe photos: `Ewe in canyon` (side: slender, short back-curved horns), `Bighorn sheep (Ovis canadensis)`, `Bighorn sheep lambs and ewe`.
- No top view: inferred.

## 11. Data problems
- mapHip 0.49 -> 0.43 (model); femaleModel and femaleMapHip added.

## Model history
- 2026-12-28 (model-iterate, 4 rounds): builder head with a single bent-tube horn replaced by a lofted sheep head (broad poll, orbits, convex face, blunt white muzzle, nostrils, mouth line), small leaf ears, a ridged spiral ram horn along a measured path; thicker neck and deeper chest, thicker legs; neck raised 30->42 deg after the photo check; white rump/belly/leg backs; new ewe femaleModel with short curved horns. 13.4k -> 14.0k tris (ewe 11.5k). Unverified in-game.
