# Coelodonta antiquitatis (woolly rhinoceros)

## 1. Identity
Woolly rhinoceros, Rhinocerotidae (game group Rhinocerotoid). A short-legged, shaggy, two-horned grazing rhino of the
Pleistocene mammoth steppe. Closest living look-alike: Sumatran rhino (hair, closest relative) / white rhino (grazer head).

## 2. Age
Early Middle Pleistocene (China) to ~14 ka (NE Siberia), Europe from ~450 ka (Wikipedia). Game: Quaternary-Quaternary. OK.

## 3. Size
Head+body 3.2-3.6 m, tail 45-50 cm, shoulder 1.45-1.6 m (some 1.9 m), mass 1.5-2 t (up to 2.9 t est.) (Wikipedia).
Total length ~3.7-4.1 m; sizeCm 380 is within range - kept.

## 4. Sexes and life stages
Little documented dimorphism; horns longest in adults 25-35 yr. Modelled: adult.

## 5. Body plan and proportions
- shoulder height : head-body length ~0.44-0.50 (Wikipedia numbers); skeleton mount (Skeleton_of_Coelodonta_antiquitatis.jpg, side)
  spine-tip height / rump-snout ~0.54 with head raised. Model r3: withers 1.26 / rump-snout ~2.4 = 0.52 (incl. coat).
- belly clearance ~0.38-0.44 of shoulder height (skeleton sternum line, minus hair); model 0.41/1.27 = 0.32 + fringe hair.
- back highest over the withers (fat hump, long withers spines); rump ~0.8 of withers. Model 0.99/1.26 = 0.79.
- head long, carried low and slanting down (long occiput); muzzle about knee height. Model muzzle z ~0.45 (0.36 of height).
- nasal horn 1-1.35 m (max 1.65 m), laterally flattened, sabre-curved forward then up; frontal horn up to 47.5 cm.
  Model nasal horn 0.76 of 2.4 body units (~0.32 of body length = ~1.1 m).
- ears small (<24 cm), tail short with a hair brush, legs short, 3 toes each foot, plantigrade-ish rhino unguligrade pads.

## 6. Surface
Long coarse guard hair, thickest on withers and neck, dense undercoat; skin 5-15 mm. Geometry: shag, belly/neck fringe, hump hair;
fine hair = baked fur normal map.

## 7. Colour
Brown (adults), lighter juveniles (Sasha mummy, Wikipedia). Darker legs/hump inferred. Horns dark grey-brown.

## 8. Posture and movement
Grazer, head low; walk/trot/charge. mapStyle Ground, mapLegs 2, mapHip 0.34 (model belly/height 0.32-0.34) OK. Solitary (colonySize 1).

## 9. Physiology
Grazer of steppe-tundra grasses; fat in the shoulder hump; horn wear from sweeping snow.

## 10. References (viewpoints)
- side, restoration: Commons File:Coelodonta_antiquitatis_by_Benjamin_Langlois.jpg (best side profile)
- side, skeleton mount: File:Skeleton_of_Coelodonta_antiquitatis.jpg; File:020210529_Coelodonta_antiquitatis_skeleton_Dzierżno.jpg
- three-quarter skeleton mount: File:Coelodonta_antiquitatis_skeleton_Paris.jpg
- front / head-on restoration: File:Charging_woolly_rhinoceros_by_Szymon_Górnicki.jpg (independent artist)
- side, Palaeolithic: File:Rhinocéros_grotte_Chauvet.jpg (hump, low head, long horn)
- skull three-quarter: File:Coelodonta_antiquitatis_Crane.jpg; Royal Tyrrell TMP 2019.003.0073
- text: https://en.wikipedia.org/wiki/Woolly_rhinoceros
- top view: no top view found (Wikimedia + web search); width inferred from skeleton 3/4 mount and Górnicki front view.

## 11. Data problems
None found (sizeCm 380, ages, map fields, description consistent).

## Face
Face refs: front = Szymon Górnicki restoration (Commons, head-on) + white rhino head-on (grazer lip, living analogue);
side = museum reconstruction (Commons Woolly_rhinoceros.JPG) + Sumatran rhino (closest living relative, Commons
Sumatran_Rhino_2.jpg); skulls (Crane, Royal Tyrrell) for orbit and horn-boss positions. The old face (shared nh_rhino
head) scored 0-1: bead eyes with a floating lid, bead nostrils, a dashed tube mouth, stub cone ears.
Face rework (2026-12-14, 5 rounds, face code adapted from teleoceras_major.py / elasmotherium_sibiricum.py): own head
loft (trapezoid section: narrow forehead, wide cheeks/jowls, broad flat-fronted grazer's lip), fused at full resolution
and sculpted before a weighted decimate (head ~5k tris): almond eye (r 0.021) in a shallow socket under a heavy brow
with a lid bag, comma nostrils on the muzzle corners, the lip line, nose wrinkles, the jaw crease, skin bosses round
both horn roots, shaggy locks on the jowls/cheeks (face, eyes and muzzle kept crisp), pointed cupped ears.
Body unchanged. LOD0 19832 -> 18918 tris. Unverified in-game (editor had not reimported).

## Round 2026-12-28 (batch re-audit, 2 rounds)
Refs viewed this round: Commons "Coelodonta antiquitatis by Benjamin Langlois.jpg" (side), "Coelodonta antiquitatis
Crane.jpg" (skull with both horn sheaths, side), Dzierżno and Paris skeleton mounts, Antón "Ice age fauna of northern
Spain" (3/4), NHM London model; Sumatran rhino iNaturalist obs 89274880 (side, closest living relative).
- Frontal horn too small (0.22 vs nasal 0.76; Crane skull ~0.5, Langlois ~0.3 of the nasal horn): len 0.22 -> 0.31,
  base 0.065 -> 0.08, a little straighter.
- Coat displacement shag 0.03 -> 0.02: the long locks dripped like melted wax; silhouette still shaggy with fringe.
Proportions (height/length 0.458), nasal horn, hump and low head carriage re-checked against Langlois and mounts: OK.
