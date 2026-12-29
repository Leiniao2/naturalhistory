# Bos primigenius — aurochs

## 1. Identity
- *Bos primigenius* Bojanus, 1827; Bovidae, Bovinae. Group "Bovid".
- The wild ox, ancestor of all domestic cattle; extinct 1627 (Jaktorów forest, Poland).
- Closest look-alikes: primitive cattle bred back toward the aurochs (Tauros, Heck, Sayaguesa, Maremmana), and the gaur for build.

## 2. Age
- Middle Pleistocene (~0.65 Ma in Europe; older in India) to 1627 (en.wikipedia "Aurochs").
- Game: Quaternary–Quaternary: OK.

## 3. Size
- Bulls 155–180 cm at the shoulder (up to ~2 m, van Vuure 2005 average 170 cm), cows ~135–155 cm; mass ~700 kg, Middle Pleistocene bulls up to 1,500 kg (en.wikipedia).
- Head-body length 267–325 cm (dimensions.com "Auroch – Bos primigenius"; van Vuure).
- **Game sizeCm was 180 (the bull's shoulder height); species.json sizes are body lengths -> fixed to 280.**

## 4. Sexes and life stages
- Strong dimorphism: bulls pitch-black with a grey/white eel stripe along the back, massive neck and shoulder musculature, horns more strongly curved; cows smaller, reddish-brown, horns shorter and more upright; both with a light muzzle. Calves chestnut (not modelled: a calf form looks like a small cow).
- Main model: bull. **femaleModel BosPrimigeniusFemale** (cow) added; femaleMapHip 0.43.

## 5. Body plan and proportions
- Legs "considerably longer and more slender" than in domestic cattle; forehand larger than the rear; strong neck and shoulder muscles (high withers); head large and elongated; udder small (en.wikipedia).
- Shoulder height : head-body ≈ 1.7 : 2.9 ≈ 0.59. Model bull height/length 0.61 (length includes the horns' forward reach), belly clearance ≈ 0.45 of height (mapHip 0.45; was 0.50).
- Head ~0.55–0.6 m; flat broad forehead between the horn cores, orbits behind the middle of the head, deep cheeks, long face, broad muzzle (skull photos; Tauros/Heck heads).
- Horns ~80 cm long, 10–20 cm diameter at the base, growing at ~60° from the skull: "upwards and outwards at the base, then swinging forwards and inwards, then inwards and upwards"; light with dark tips.
- Ears leaf-shaped, held sideways under the horn bases; curly forelock between the horns.
- Tail long with a tuft reaching the hocks.

## 6. Surface
- Short sleek coat (normal map "hide"); curly forehead hair (geometry tuft, browner).

## 7. Colour (known from historical descriptions)
- Bull: black; pale eel stripe; light (whitish) muzzle ring; horns pale with black tips.
- Cow: reddish-brown, darker head and legs; light muzzle.
- Eyes dark brown.

## 8. Posture and movement
- Walk / trot / gallop; head carried low-ish on a thick neck. mapStyle Ground, mapLegs 2, mapAttack Ram, mapDefense Brace: OK.

## 9. Physiology/ecology
- Grazer/browser of floodplain forests and open woodland; herds of cows and calves, bulls solitary or in bachelor groups.

## 10. References
- Text: https://en.wikipedia.org/wiki/Aurochs ; https://dimensions.com/element/auroch-bos-primigenius ; van Vuure (2005) *Retracing the Aurochs* (cited there).
- Skeletal (side, 50 cm bar): Commons `Aurochs skeletal.png` (Ivan Iofrida 2022) - main proportion source: straight back with slightly raised withers, belly at ~0.5 of shoulder height, head low on a short thick neck, face sloping ~50 deg, horns forward with up-turned tips.
- Fleshed reconstruction (side/three-quarter, bull): Commons `Aurochs reconstruction.jpg` - massive deep body, thick neck flowing into the chest, black coat, pale eel stripe, pale-based horns with dark tips.
- Front view sketch with horns: Commons `An aurochs reconstruction.jpg`.
- Also `Aurochs and modern lion reconstruction, Greece`; `European Last Interglacial landscapes`.
- No top view found: inferred from cattle (barrel widest at the belly).
- Repo portrait tools/portraits/raw/bos_primigenius.jpg (a painting) agrees on the black bull, pale muzzle, forward lyre horns.

## 11. Data problems
- sizeCm 180 -> 280 (fixed; shoulder height had been entered as length).
- mapHip 0.50 -> 0.45 (model belly/height).
- Description: correct (shoulder height 1.8 m, colours, 1627). No translation change needed.

## Model history
- 2026-12-28 (model-iterate, 10 rounds): horse-like builder head with straight upright horns replaced by a lofted bovine head (flat poll and forehead, orbit bulges, deep cheek, long face, broad blunt muzzle with pale ring, comma nostrils, mouth line), leaf ears under the horns, curly forelock, horns along the measured out-forward-in-up path (pale, black tips); deeper brisket and barrel, shorter, thicker neck with a smooth withers mass (no builder hump), head 0.56->0.62, thicker legs; new cow femaleModel. Tris 16.0k -> 20.1k (bull), cow 18.2k. Unverified in-game.
