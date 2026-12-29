# Delphinus delphis - short-beaked common dolphin

Model: `Models/Species/CommonDolphin` (only this species uses it), script `tools/blender/delphinus_delphis.py`
(the dolphin is built from the `D_*` tables and `d_*` functions; the older module-level helpers/tables stay
unchanged because orca, squalodon, livyatan, megaptera, balaenoptera, eschrichtius, metaxytherium and
toxotes import them). quality.json detail: `none` (smooth glossy skin; the "skin" wrinkle bake looked crumpled).

## 1. Identity
- Delphinus delphis Linnaeus 1758, short-beaked common dolphin; Delphinidae (game group "Oceanic dolphin" - correct).
- A slender, fast oceanic dolphin with a distinct beak, tall falcate dorsal fin and a criss-cross "hourglass"
  flank pattern. Look-alikes: long-beaked forms (D. delphis bairdii / "capensis"), striped dolphin.

## 2. Age
- Living; genus known from the Pliocene-Pleistocene. Game firstAge Quaternary, lastAge "" (extant) - fine (not changed).

## 3. Size
- Adults 1.6-2.3 m (males 1.7-2.3 m, females 1.6-2.2 m; Wikipedia "1.9-2.5 m"; Murphy & Rogan 2006 external
  morphology of 292 animals, NE Atlantic), mass 80-150 kg (max ~235 kg).
- Game sizeCm 200 = typical adult total length. **No change.**

## 4. Sexes and life stages
- Males a little longer and heavier, with taller dorsal fin and a post-anal hump in big males; colour the same.
  Model: generic adult. Calves paler with muted pattern.

## 5. Body plan and proportions (side photo i03, quarter i09/i10, top i38/i27, literature)
- Body depth : TL ~0.20 (i03: 80 px / 410 px); body width : TL ~0.17 (top views i38, girth ~50% TL);
  width/depth ~0.85 (laterally slightly compressed); elliptical sections.
- Beak ~0.075-0.08 TL (i03: 32/410), base depth ~0.03 TL, sharply set off from the melon by a crease; melon
  a smooth low dome; lower jaw a touch longer; mouth line slightly below beak mid-height, curving up at the
  corner just in front of the eye.
- Eye ~0.13 TL behind the beak tip, about level with/just above the mouth line, small, inside a dark eye patch.
- Blowhole above and slightly behind the eye (~0.17 TL from the tip).
- Dorsal fin at mid-body, tall and falcate, ~0.09-0.10 TL tall (i03 ~0.07 foreshortened by the arched pose;
  literature 18-20 cm in a 2 m animal), base ~0.13 TL.
- Flippers ~0.11 TL, tapering, pointed, swept back, inserted low ~0.25 TL behind the tip (i03 0.27).
- Flukes span ~0.22-0.26 TL, swept back, pointed tips, median notch. Narrow, laterally compressed tail stock.
- Mammal face (cetacean): no ears, no brow; landmarks are melon, crease, beak, mouth line, eye in dark patch,
  dark eye-to-beak line. Front face (i13): rounded melon, beak projecting, eyes at the sides.

## 6. Surface
- Smooth, glossy, hairless skin; nothing for the normal map beyond a very faint ripple. Geometry: beak crease,
  mouth groove.

## 7. Colour (known, field photos)
- Dark grey to charcoal cape on the back, dipping into a V under the dorsal fin.
- Thoracic patch in front of the V: buff / cream-tan (not olive-yellow), narrowing forward to below the eye.
- Rear flank patch behind the V: pale grey. Belly white.
- Dark eye patch joined to the beak base by a dark line; dark stripe from the lower jaw/mouth corner to the
  flipper; beak dark above, paler below, dark tip. Fins dark grey.

## 8. Posture and movement
- Fast swimmer (to ~60 km/h bursts), porpoising and bow-riding, schools of tens to thousands.
  mapStyle Swim, colonySize 4 - fine.

## 9. Physiology and ecology
- Small schooling fish and squid, herded by co-operative schools; echolocation. Warm-temperate seas worldwide.

## 10. References
Photos (iNaturalist research-grade observations; Wikimedia Commons rate-limited, 5 images fetched):
- i03 side (best side profile) - https://www.inaturalist.org/observations/95726738 (Corey Husic, CC BY-NC)
- i13 front / head-on - https://www.inaturalist.org/observations/379077347 (Alexey Trubin)
- i10 three-quarter head (face) - https://www.inaturalist.org/observations/82314296 (Leo)
- i09 three-quarter from above - https://www.inaturalist.org/observations/361320163 (Garrett Craig, CC BY-NC)
- i38 top (school from above) - https://www.inaturalist.org/observations/123126866 (mnwild, CC BY-NC)
- i27 top (pair from above) - https://www.inaturalist.org/observations/102900130 (Raphael Forns, CC BY-NC)
- i40 stranded, ventral/top view - https://www.inaturalist.org/observations/327195103 (RAD KI, CC BY-NC)
- i22 stranded, dorsal view - https://www.inaturalist.org/observations/73984096 (trschmidt, CC BY-NC)
- Wikimedia Commons: "Delphinus delphis 01/02", "Common dolphin(s) Delphinus delphis Sagres" (side, surfacing),
  skeleton photo (side).
Text: https://en.wikipedia.org/wiki/Common_dolphin ; Murphy & Rogan 2006, External morphology of the
short-beaked common dolphin (https://research.ucc.ie/en/publications/external-morphology-of-the-short-beaked-common-dolphin-delphinus/);
https://australian.museum/learn/animals/mammals/common-dolphin/ (170-230 cm males, 160-220 cm females).

## 11. Data problems
- None found: sizeCm 200, ages, group, diet, prey, mapStyle and description all agree with the sources.

## Model history
- 2026-12-14 model-iterate (5 rounds): old model had flukes ~0.35 TL wide (real ~0.25), dorsal fin ~0.12 TL,
  a body slightly too wide (0.19 TL), olive-yellow thoracic patch, near-black cape, a bead eye on grey with no
  eye patch, a thin tube beak (voxel too coarse) and a crumpled "skin" wrinkle bake on smooth dolphin skin,
  17.1k tris. New: own tables/fins, width 0.17 TL, fin 0.10 TL, flukes 0.25 TL, flippers moved back to 0.25 TL,
  finer remesh (voxel 0.011) with head-sparing decimation to 12.2k tris, mouth groove, sunk almond eye in a dark
  patch with eye-to-beak line, buff tan, charcoal cape, smooth skin (detail none).

## Re-audit (2026-12-28, batch 19)
- New refs (scratch b19/refs): iNaturalist research grade inat_dolph/ (inat_95726738 side leap, inat_82314296 head three-quarter, inat_406714851 and inat_414721298 others, stranded inat_251171973), Commons via Wikipedia media list: Common_dolphin_noaa (side pair), Black_Sea_common_dolphin_2026 (underwater side-below), Common_Dolphin_of_genus_Delphinus (side), Sagres adult+juvenile.
- Scores at r0: proportions 2 (beak ~0.075 TL, fin 0.10 TL, flukes 0.25 TL match the side photos), silhouette 2 (elliptical sections, falcate fin, swept flukes), anatomy 2, face 2 (sunk eye in a dark patch, eye-to-beak line, mouth line, dark beak), colour 2 (hourglass: buff thoracic patch, pale grey tail flank, dark V cape), refinement 1-2: the thin chin-to-flipper stripe and eye-beak line alias into a dotted pattern on the decimated head.
- Change: the two thin face lines widened (stripe 0.007-0.015 -> 0.008-0.022, eye-beak line 0.006-0.012 -> 0.007-0.017) so they stay continuous lines in vertex colour; tried D_MAX_TRIS 15000 (no visible gain, reverted to 12000). Shared helpers (used by 10 other scripts) untouched.
- Verdict good. LOD0 12178 tris (unchanged). Unverified in-game.
