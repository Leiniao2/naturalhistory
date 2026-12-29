# African bush elephant (Loxodonta africana) - dossier

## 1. Identity
Loxodonta africana, African bush/savanna elephant; Proboscidea, Elephantidae. Largest living land animal. Look-alike: African forest elephant (smaller, rounder ears, straighter downward tusks).

## 2. Age
Genus Loxodonta from late Miocene/Pliocene; L. africana Pleistocene-Recent. Game: Quaternary - present. OK.

## 3. Size (Wikipedia, African bush elephant)
- Bulls: shoulder 3.04-3.36 m, 5.2-6.9 t; record 3.96 m, 10.4 t (Angola 1974).
- Cows: shoulder 2.47-2.73 m, 2.6-3.5 t.
- Tusks to 3.51 m (record); ears up to 2 x 1.5 m.
- Game sizes the model by its longest mesh side (Y, tusk tip to rump; no body share in model_visibility.json).
  sizeCm = typical adult TOTAL length 6-7.5 m (trunk tip to tail), kept at 650 (user decision).
  Old model: trunk hung vertical, longest side 2.29 (tusk to rump), H/L 0.686 -> 4.41 m shoulder at 650 (too tall).
  Fixed in the model: trunk swung forward, tail swinging back -> length 2.95, H/L 0.533 -> shoulder 3.43 m.

## 4. Sexes
Bulls larger, heavier tusks, broader forehead; cows smaller, thinner tusks, more angular forehead. Model = adult bull.

## 5. Proportions (measured on San Diego Zoo cow side photo and Chobe/bull field photos)
- head-to-rump length : shoulder height ~1.16-1.17 (model 1.16).
- belly clearance / shoulder height 0.39-0.46 (model ~0.38-0.40).
- back highest at shoulders, saddle dip behind, hips nearly as high; head carried high, trunk hangs to near the ground.
- Pillar legs, graviportal, digitigrade on a fat pad; 4 nails front, 3 hind (model same).
- Ears huge, cover the shoulder, bottom ~ belly line (model same). Small eyes behind trunk base.

## 6-7. Surface and colour
Grey to grey-brown, often red-brown with dust/mud; deeply wrinkled, cracked skin; sparse hair; tail tuft black. Ivory tusks. Model: dusty grey-brown, geometry rings on trunk/legs, normal-map crack network ("wrinkle").

## 8. Posture/movement
Walk (amble), up to ~25 km/h; herds of related cows led by a matriarch, bulls solitary or in bachelor groups. mapStyle Ground fine.

## 9. Ecology
Herbivore (grazer/browser), savanna, woodland, semi-desert. Ear flapping for cooling.

## 10. References (viewpoints)
- side: https://commons.wikimedia.org/wiki/File:African_bush_elephant_in_San_Diego_Zoo.jpg (zoo, cow, best side)
- side: https://commons.wikimedia.org/wiki/File:Elefantes_africanos_de_sabana_(Loxodonta_africana),_parque_nacional_de_Chobe,_Botsuana,_2018-07-28,_DD_25.jpg (field)
- front: https://commons.wikimedia.org/wiki/File:African_Bush_Elephant_(cropped).jpg, https://commons.wikimedia.org/wiki/File:African_elephant_warning_raised_trunk.jpg
- three-quarter: https://commons.wikimedia.org/wiki/File:African_Bull_elephant_walking_towards_camera_in_August_2013.jpg (bull), Duisburg zoo series (Loxodonta_africana_Duisburg_DE_2023_*)
- top (high oblique drone): https://commons.wikimedia.org/wiki/File:%C3%89l%C3%A9phants_de_savane_africaine_%C3%A0_la_mare_Bali,_parc_de_la_pendjari_au_B%C3%A9nin_vue_de_drone.jpg and Pendjari Benin 1-4 series. No exactly vertical top view found (Commons, Mongabay aerial too small).
- size: https://en.wikipedia.org/wiki/African_bush_elephant

## 11. Data problems
- sizeCm 650 kept (total length); the model's proportions were fixed instead (see 3). Description "up to 4 metres at the shoulder" matches the 3.96 m record; left.

## Face (face rework, 2026-12-14)
Face photos: front bull close-up (Commons "Elephant portrait, Etosha National Park, Namibia"), side profile (Commons "Elephant Profile"), eye close-up (Commons "Elephant in Sauvti (close up) - Botswana"), front/three-quarter bulls (Commons "African Bush Elephant (cropped)", "African Bull elephant walking towards camera in August 2013").
Landmarks: forehead nearly vertical with two low bosses, running without a step into a wide, flat-fronted trunk root (trunk at the tusk lips ~40% of head width at the eyes); eyes small (~4 cm), on the head side ~45-50% down from crown to lip, at the level where the trunk root narrows, just behind the face plane, under a heavy wrinkled upper lid with a dark tear streak; temporal hollow above and behind the eye; ear root directly behind it, the ear top at crown level and the lobe to the belly line; tusks leave fleshy sheaths beside the trunk root, under the lip; short pointed lower lip.
Old model: trunk began as a cylinder cap stuck on the face (a ledge at eye level), bead eyes on the surface, a domed ball cranium, a big cheek ball, no temporal hollow. New model (loxodonta_africana.py head/carve_face/eyes): all of the above in the geometry; eyes snapped onto the fused skin and sunk into carved sockets; the face is spared from decimation. Front and side face now score 2.

## Re-audit 2026-12-28 (b20, 2 rounds)
- Refs: iNaturalist research-grade bush-elephant bulls (side grazing, trunk hanging to the ground; walking
  three-quarter; walking front-quarter bull with long tusks); note the iNat Loxodonta africana set also contains forest
  elephants, not used.
- Main error: the trunk was held out like a pole at knee height ahead of the face (a pose chosen earlier only to
  stretch the longest side to 650 cm). In every bull photo the trunk hangs almost straight down to the ground. Trunk
  now leaves the face steeply, falls in front of the forelegs and curls a little forward just above the ground (tip
  y -1.86 -> -1.40, z 0.49 -> 0.16; same length and ring detail). Ear outside darkened to the body grey-brown (was a
  pale pinkish panel). 19878 tris unchanged.
- Size consequence (not changed in data): longest side 2.95 -> 2.51 (tusk tip to tail), H/L 0.533 -> 0.625, so at
  sizeCm 650 the shoulder draws ~3.7 m (big bull; typical 3.0-3.4, record 3.96; description says "up to 4 m").
  If a typical bull is wanted, sizeCm ~570 would match; left for the user since sizeCm also feeds combat stats.
- Face unchanged (already scored 2 vs bull face photos). Unverified in-game.
