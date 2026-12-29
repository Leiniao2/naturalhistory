# Arctodus simus - giant short-faced bear

## 1. Identity
Arctodus simus (giant short-faced bear), Ursidae: Tremarctinae. Game group "Bear" (correct).
Largest Pleistocene North American bear. Closest living look-alike: spectacled bear (Tremarctos ornatus),
its closest living relative; overall bulk like a large grizzly.

## 2. Age
~1.9 Ma to ~12,800 cal yr BP (Wikipedia "Arctodus"); game Quaternary-Quaternary: correct.
Description says "died out about 11,000 years ago": that is the uncalibrated radiocarbon age (~11,000 14C BP
= ~12,800 cal BP); left as is (not a clear error), flagged to the user.

## 3. Size
Shoulder height on all fours 1.0-1.67 m (typ. ~1.6 m large males); standing 2.4-3.4 m. Body length ~2.4-3.0 m
(Illinois State Museum / a-z-animals). Mass mean ~625 kg, max 957 kg; males ~800 kg, females <=500 kg
(Figueirido et al. 2010 via Wikipedia). sizeCm 300 = upper typical total length: kept.

## 4. Sexes
Strongly dimorphic (males up to 2x mass). Modelled the adult male.

## 5. Body plan and proportions (measured)
Measured on the FMNH P 24880 skeletal (side, scaled) and Sergio De la Rosa's restoration (side), checked on the
Page Museum and FMNH mounts (three-quarter, front-quarter):
- shoulder height : snout-rump length = 0.66 (skeletal 250/380 px; restoration 310/470 px).
- hip height ~0.88-0.9 of shoulder height; back slopes from a shoulder hump down to the hips.
- shoulder-hip joint spacing ~0.5 of length (short back).
- belly clearance ~0.34 (restoration, with fur) - 0.5 (bone) of shoulder height.
- head (fleshed) ~0.2-0.22 of length; skull broad, short deep rostrum; head carried about level with the back.
- neck short and thick; tail a stub. Plantigrade, 5 toes, non-retractile claws.
- eyes small, forward-set; ears small and round.
Front view: no Arctodus front photo; used Tremarctos (Duisburg zoo, front) and Ursus arctos (Kuterevo, front):
broad round face, muzzle ~half head width, body wider than head, legs set apart.
Top view: no top view found (searched Commons and web); inferred from bears: oval trunk, width ~0.35-0.4 of length.

## 6. Surface
Shaggy fur; recovered hair black, curly, coarse, ~5 cm (Wikipedia). Fur in normal map (detail "fur"),
shag displacement in geometry.

## 7. Colour
Dark brown-black (hair black: known for at least some individuals); paler tan muzzle inferred from
tremarctine relatives and restorations. Black nose pad, dark claws.

## 8. Posture and movement
Efficient moderate-speed pacing gait, top speed estimates 40-45 km/h. Solitary. mapStyle Ground, mapLegs 2 (pairs),
colonySize 1: fine. mapHip 0.5 left (model belly/height 0.34, hip joint ~0.5).

## 9. Physiology and ecology
Omnivore with much plant matter plus scavenging/predation (Wikipedia; isotopes). Open and wooded habitats.

## 10. References
- refs_dl/01.png - Commons "Arctodus simus skeletal.png" (FMNH P 24880, side, scaled) - best side.
- refs_dl/03.png - Commons "Arctodus on a white background Sergiodlarosa.png" (life restoration, side).
- refs_dl/07.jpg, 08.jpg, 13.jpg - Commons "ArctodusSimusSkeleton.jpg", "Arctodus simus.jpg", Page Museum mount (three-quarter/front-quarter).
- refs_dl/05.jpg, 06.jpg - FMNH mount (rearing; skull).
- refs_dl/04.jpg - Commons "Arctodus simus model.jpg" (museum diorama, front-quarter).
- refs_dl/11.jpg, 12.jpg, 14.jpg - Mammoth Site / Cleveland mounts and skull.
- refs_dl2/01-05 - Tremarctos ornatus, Duisburg zoo and Houston zoo (front, three-quarter).
- refs_dl2/06-10 - Ursus arctos, Kuterevo and Yellowstone (side, front, three-quarter).
- https://en.wikipedia.org/wiki/Arctodus ; https://iceage.museum.state.il.us/node/39
- Top view: none found (two sources searched), inferred.

## 11. Data problems
- quality.json detail "skin" -> "fur" (furred bear).
- Description "died out about 11,000 years ago" = radiocarbon years; calibrated ~12,800 yr. Not changed (open question).
- mainDiet Carnivore vs isotopic evidence of a largely omnivorous/herbivorous diet: not changed (diet fields off-limits).

## Face
Face rework (2026-12-14, 8 rounds). Photos: front = Tremarctos ornatus, Duisburg zoo (Commons, head-on) and
Ursus arctos, Kuterevo (Commons, front); side = Sergio De la Rosa restoration (Commons) checked on the Royal
Tyrrell / Cleveland / Page Museum skulls (lateral). Old head: builder ellipsoid + cone snout, long tapering
dog/tapir-like muzzle in profile, bead eyes on the sides, peg-like ears (face 1 front / 0-1 side).
New head: own lofted head in the species script (13 rows, egg / flat-topped sections): broad round face
widest over the furred cheeks (cheek width ~1.28 head_len), flat forehead with brow and steep rise behind a clear
stop, short deep blunt muzzle (eye to nose ~0.43 of ear-back-to-nose, as on the restoration; muzzle width
~0.43 of cheek width, as on the Tremarctos front photo), big black nose pad with comma nostrils at the top of
the blunt muzzle front, thin dark mouth line from under the nose to below the eye, small forward-looking eyes
(r 0.020 -> 0.026) set at the corners of the forehead beside the stop (the builder's sideways eye ray is
redirected forward-out in the species script), round cupped ears high on the back corners; tan muzzle paint.
head_len 0.28 -> 0.30. Body, size and proportions unchanged. LOD0 19600 -> 20840 tris.

## Re-audit (2026-12-28)
- **Refs this round**:
  - side: Commons "Arctodus on a white background Sergiodlarosa.png" (restoration) and "Arctodus simus skeletal.png" (FMNH P 24880), fetched directly;
  - face: iNaturalist Tremarctos ornatus research-grade photos (obs 05 head-on, obs 12 side three-quarter, in scratch inat_trem).
- **r0 problems**:
  - The legs were stubby and thick under a sagging belly: belly clearance about 0.24 of shoulder height in the side render. On the restoration and skeletal the chest bottom is at ~0.47-0.54 of shoulder height.
  - The head was carried level.
  - The forehead was a flat-topped box from the front.
- **Fixes (species script only)**:
  - leg_f 0.44 → 0.64, leg_h 0.36 → 0.56;
  - leg_r (0.105, 0.115) → (0.092, 0.100);
  - girth (0.27, 0.28) → (0.31, 0.27), so the trunk is broader and less deep; belly 1.08 → 1.0;
  - hump 0.30 → 0.12;
  - neck_angle 18 → 6 and head_pitch 20 → 24, so the head is carried low, below the withers as on the restoration;
  - forehead superellipse exponent from 2/3.2 to 2/2.55, so the forehead is domed;
  - eye_r 0.026 → 0.030, moved lower and forward (eye_t 0.53, eye_u 0.48);
  - the occiput row now tapers into the neck;
  - neck_r (0.26, 0.21) → (0.20, 0.19): the short fat neck tube's flat rim had stood up as a box on the withers once the head was lowered.
- **Measured**: belly clearance / height 0.02 → 0.37 (measure.py); height / length 0.68 → 0.74; width / length 0.38.
- Tris 20,840 (unchanged). Unverified in-game. The face is from Tremarctos, since no Arctodus face exists: it scores about 1.5, with the eyes still small.
