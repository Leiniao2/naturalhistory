# Hippopotamus amphibius (common hippopotamus)

## 1. Identity
- Common hippopotamus, *Hippopotamus amphibius* Linnaeus 1758; Artiodactyla, Hippopotamidae (game group Hippopotamid). Closest living relatives: whales.
- A barrel-bodied, short-legged, semi-aquatic grazer of African rivers and lakes. Look-alike: pygmy hippo (much smaller, longer legs, narrower head).

## 2. Age
- Oldest unambiguous modern *H. amphibius*: Middle Pleistocene; present today. In interglacials reached Britain (Stockton-on-Tees). (Wikipedia "Hippopotamus")
- Game: firstAge Quaternary, lastAge "" (extant). Matches.

## 3. Size (Wikipedia "Hippopotamus")
- Head-body 2.90-5.05 m (typical adult ~3.3-3.45 m); tail 35-56 cm.
- Shoulder height 1.30-1.65 m (males 1.40-1.65, females 1.30-1.45).
- Mass: males average ~1.5 t (to ~2.7 t+ exceptionally), females ~1.4 t.
- Game sizeCm 400: typical total length (~3.4 m + ~0.45 m tail) ~3.85-4 m. OK, no change.

## 4. Sexes and life stages
- Males larger and keep growing throughout life, with bigger canines and heavier jowls. Model = adult (male-ish) form. Calves proportionally longer-legged with smaller heads.

## 5. Body plan and proportions
Measured on the Khartoum Zoo true side photo (grazing, head down) and cross-checked on the Chobe three-quarter photo:
- Length (rump to muzzle, head lowered) : height = 1 : 0.53 (Khartoum); Chobe ~0.6 (foreshortened, head toward camera). Model: 0.516.
- Belly clearance / height: 0.27 (Khartoum), 0.23 (Chobe). Model: belly at 0.251 of 1.073 = 0.23.
- Head (ear to muzzle) ~0.33 of total length (Khartoum). Model ~0.33.
- Back: long, nearly level, highest over mid-back/loins, sloping to a rounded rump; no waist between chest and hips. Short, immensely thick neck flowing into a massive head.
- Head carriage: steeply down when grazing (~55 deg), ~30-40 deg when walking (Serengeti walking photo). Model 40 deg.
- Limbs: very short graviportal pillars, four webbed toes each, short and round feet.
- Eyes, ears and nostrils set high on the head (eye turrets, small round ears far back, nostril mounds on top of the muzzle).
- Muzzle: huge, broad and squared, upper-lip pads swelling down at the sides; lower canines (tusks) large, mostly hidden when the mouth is shut.
- Top view (drone photo "Hippo's", hippo pod photo): elongated sausage/egg-shaped barrel, width/length ~0.32-0.4; head narrower than the body (~0.6-0.7 body width), muzzle broader than the narrowing behind it. Model width/length 0.40.

## 6. Surface
- Almost hairless, 6 cm thick skin; fine creases and pores, deeper folds on neck and legs. Geometry: throat rolls, jowls; fine texture in the normal map ("skin").

## 7. Colour (known)
- Purplish-grey to blue-black on the back, brownish-pink on the underside and around eyes, ears and face; skin often looks reddish from the "blood sweat" secretion. Model: grey-purple with pink face, lips and belly.

## 8. Posture and movement
- Walks and trots on land (reports to ~30 km/h unconfirmed); in water bottom-walks and "porpoises". Rests in water by day in pods; grazes alone at night. mapStyle Ground, mapLegs 2, colonySize 2: fine.

## 9. Physiology and ecology
- Grazer (short grasses), rivers, lakes, wetlands, savanna nearby. Territorial males; dangerous.

## 10. References (Wikimedia Commons unless stated)
- SIDE: Hippopotamus at the Khartoum Zoo (Matson collection) - https://commons.wikimedia.org/wiki/File:Hippopotamus_at_the_Khartoum_Zoo,_Khartoum,_Sudan_17313u_original.jpg - true lateral, grazing.
- THREE-QUARTER: Hipopótamo, parque nacional de Chobe, 2018-07-28, DD_82 (Diego Delso) - https://commons.wikimedia.org/wiki/File:Hipop%C3%B3tamo_(Hippopotamus_amphibius),_parque_nacional_de_Chobe,_Botsuana,_2018-07-28,_DD_82.jpg
- THREE-QUARTER front: A hippopotamus walking in Serengeti (refs_walk 01), head carriage while walking.
- FRONT: Hippo pod edit - https://commons.wikimedia.org/wiki/File:Hippo_pod_edit.jpg - several heads head-on and backs from above.
- FRONT/low: Hippopotamus amphibius in Jardim Zoológico de Curitiba - head-on grazing (zoo).
- TOP: Hippo's (drone, vertical) - https://commons.wikimedia.org/wiki/File:Hippo%27s.jpg - dorsal outlines of several swimming hippos.
- Head close-ups: Whipsnade Zoo, Barcelona Zoo, Karlsruhe Zoo, Zambezi.
- Skeleton: Allenton Hippo display, Derby Museum (Pleistocene British hippo).
- Text: https://en.wikipedia.org/wiki/Hippopotamus
- No identification-guide plate fetched; covered by the photos above.

## 11. Data problems
- None found. sizeCm 400, ages, group and diet OK. mapHip 0.16 is lower than the measured belly height (0.23-0.27 of height); left unchanged as it is the animation's hip pivot setting, not a measured clearance.

## Model log
- 2026-12-13 (model-iterate, 5 rounds): removed the groove between barrel and rump and the saddle behind the withers (one lofted 24-sided egg-section back over the barrel), head pitch 50 -> 40 deg, LOD0 30072 -> 20452 tris (max_tris 7300).

## Face
- Photos (Wikimedia Commons): FRONT "Hippo (Hippopotamus amphibius) head in water" (head-on) and "Hippo Close up 2404529275" (front, resting); SIDE "Hippopotamus amphibius qtl1" (profile, head lowered) and "Hippopotamus amphibius im Kölner Zoo 2014" (side close-up of eye/ear).
- Landmarks: eyes on raised turrets at the top outer corners of the skull, eye spacing about equal to muzzle width; small upright rounded ears behind and slightly inside the eyes; a dip ("stop") between the eye turrets and the nostril mounds; wide-set nostril mounds on top of the muzzle front with slit nostrils; muzzle as wide as the head at the eyes, with big rounded upper-lip lobes at its lower corners; a long gape line from the muzzle front curving back and up toward below the eye; deep chin and broad jowls; pink rims round the eyes, ears and lips.
- 2026-12-14 face rework (7 rounds, head only; body unchanged): old face scored 1 (no visible nostrils, ear nubs, bead eyes on a ledge, no gape line). New: muzzle block 0.22 half-width with lip lobes at sd 0.30, narrower bridge and broad brow block, eye turrets (0.062 m) at the top corners with eyes moved forward onto them (eye_t 0.36->0.42, eye_u 0.6->0.8, eye_r 0.042->0.034), raised nostril mounds with dark slit nostrils, rounded upright ears 0.056x0.068 m, broad chin, gape line and pink eye/ear rims in the vertex colours. LOD0 20452 -> 20092 tris (max_tris 7300 -> 7100). Face now 2 front and side.

## Re-audit 2026-12-28 (refinement, "still too crude")
- New refs: iNaturalist research-grade photos (obs in $S/refs_hippo; front faces in water, three-quarter fighting
  males, aerial dorsal of a mother and calf, a calf face-on in water hyacinth). No new clean standing side photo
  (Commons search rate-limited); the dossier's Khartoum Zoo side photo still governs proportions.
- Found: plastic-smooth skin with no creases, mauve uniform colour, barrel parallel-sided from above, muzzle a
  little narrower than in the face-on photos, eyes large and heavy-lidded ("sad"), ears small knobs.
- Changed (species script only): barrel half width 1.10 -> 1.17 gy (bulges mid-body from above); muzzle half width
  .22 -> .25 head-lengths, lip pads .30 -> .33 out and larger; eye r .034 -> .029 and higher on the turret
  (eye_u .80 -> .84); ears ~25% larger and higher; grey-brown back over pink flanks/belly (countershade .5 -> .7);
  voxel .022 -> .019; normal-map detail skin -> wrinkle (creased hide, leg and neck folds). LOD0 20092 -> 21392 tris.
- mapHip 0.16 kept (builder reports belly ~0.23 of height; the field is the animation pivot, see section 11).
