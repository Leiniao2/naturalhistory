# Aegyptopithecus zeuxis

## 1. Identity
- Aegyptopithecus zeuxis Simons 1965; Propliopithecidae, early Catarrhini. Close to the common
  ancestor of Old World monkeys and apes. Look-alike: a howler monkey / small macaque-like quadruped.

## 2. Age
- Jebel Qatrani Fm, Fayum, Egypt; early Oligocene ~30.2-29.5 Ma (Wikipedia). Game Paleogene: OK.

## 3. Size
- Head-body ~56-92 cm, "size of a howler monkey"; mass ~6.7 kg (Wikipedia, femur/dental estimates).
  Game sizeCm 60: within range, kept.

## 4. Sexes and life stages
- Strong dimorphism: males with larger canines, body and skull, sagittal crest in old males.
  Model: generic adult.

## 5. Body plan and proportions (AMNH/UMMNH skulls; NT life restoration)
- Arboreal quadruped: legs long (shoulder height ~0.9-1.0 of trunk length), digits grasping.
- Snout longer than later monkeys but short against other mammals; round braincase; forward
  orbits with postorbital closure; small round ears. Tail long, not prehensile (inferred).
- **Face landmarks:** large forward-facing orbits with raised rims and a postorbital closure, a supraorbital bar (sagittal crest behind), moderately projecting muzzle (more than later catarrhines), narrow nasal aperture with small close nostrils, lips; small rounded ears low on the side of the head (living analog: macaque/howler); bare face assumed (N. Tamura restoration). Photos: Paris skull (front), NT restoration (side).
## 6. Surface
- Fur (normal map only).

## 7. Colour
- Unknown; grey-brown coat, paler underside, bare pinkish face as in the N. Tamura restoration (inferred).

## 8. Posture and movement
- Slow arboreal quadruped (femur like quadrupedal anthropoids). mapStyle Ground, mapLegs 2.
  mapHip 0.41 -> 0.52 (belly clearance of the exported FBX after the longer legs); mapLegFront 0.16 / mapLegRear 0.55 added.

## 9. Physiology and ecology
- Frugivore; swampy tropical forest. Diet Herbivore: OK.

## 10. References
- https://en.wikipedia.org/wiki/Aegyptopithecus (figures: Aegyptopithecus_NT.jpg restoration,
  side/three-quarter; Aegyptopithecus_UMMNH.jpg skull; Aegyptopithecus_AMNH.jpg skulls front/side)
- Commons search via refs.sh (refs/). No top view found: inferred from monkeys.

## 11. Data problems
- None clear. Model log: 2026-12-13 rebuilt from a rodent/mustelid look to a monkey (legs +25 %,
  snout 0.6 -> 0.28 head units, forward eyes, round ears, hanging tail); good.

## Model log
- 2026-12-13 face rework: nh_pal_quad primate face (flat facial plate, short projecting muzzle, chin), eyes set in carved forward orbits with lid caps and rim under a supraorbital bar, small close forward nostrils, lip roll + mouth line, bare pinkish face, cupped C-shaped ears low on the head; face 0/0 -> 2/2; tris 8.6k -> 12.7k

## Model iterate 2026-12-28 (b27 re-audit)
- Refs (Wikipedia media list): Tamura "Aegyptopithecus NT" (side life restoration), UMMNH skull cast
  (three-quarter: long projecting muzzle, big forward orbits), AMNH skulls (lateral); iNaturalist
  Alouatta palliata research-grade photo (howler face, living size analogue).
- r0 scored face 1: goggle eyes (0.105) on a short flat muzzle; thin rope tail; stilt legs (belly
  clearance 0.52 vs Tamura ~0.4).
- r1-r2: muzzle more prognathic (snout 0.44 -> 0.55), eyes 0.105 -> 0.09 sunk deeper under the brow bar
  with heavier lids, darker face skin; furred tail (r 0.032 -> 0.042, bush 0.45); legs shorter
  (shoulder/hip 0.60 -> 0.56/0.57), trunk 0.50 -> 0.52 long. mapHip 0.52 -> 0.47 (measured belly/height).
  Tris 12.7k -> 12.5k. Unverified in-game.
- Still differs: bare face colour covers the whole head front (builder paints a round face disc).
