# Purgatorius unio

## 1. Identity
- Purgatorius unio Van Valen & Sloan 1965; Purgatoriidae, Plesiadapiformes (stem primates).
  Look-alike: a treeshrew (Tupaia) or small squirrel.

## 2. Age
- Earliest Paleocene (Puercan), Tullock Fm., Montana; genus ~65.9-63 Ma (Wikipedia; Wilson
  Mantilla et al. 2021). Game Paleogene: OK.

## 3. Size
- ~15 cm long, ~37 g (Wikipedia "rat-sized"; Chester et al. 2015 PNAS body-mass estimate).
  Game sizeCm 15: OK (head+body; tail extra, not in sizeCm).

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions
- Known only from teeth, jaws and tarsals (astragalus, calcaneus): arboreal ankle with
  great mobility (Chester et al. 2015). Rest inferred from treeshrews / later plesiadapiforms.
- Restorations (Nobu Tamura "Purgatorius_BW"; Chester/PNAS 2015 magnolia restoration): long
  pointed snout (~0.25-0.3 of head+body), low crouched body, short legs (belly clearance
  ~0.15 of height), tail about head+body length, furred, slightly fuller at the tip.
- Eyes lateral, small rounded ears; plantigrade grasping five-toed hands and feet.
- **Face landmarks:** pointed shrew-like snout, large lateral-forward eyes, small rounded ears, nose leather; living analog treeshrew (Tupaia belangeri); refs: BW restoration, treeshrew photos

## 6. Surface
- Fur; normal map only.

## 7. Colour
- Unknown. Restorations: tan/red-brown back, paler cream underside. Kept red-brown + pale belly.

## 8. Posture and movement
- Scansorial climber; quadrupedal bounding on ground and branches. mapStyle Ground, mapLegs 2
  (hop/bound gait) OK; mapHip 0.22 kept.

## 9. Physiology and ecology
- Insects and fruit (bunodont-ish molars). Forests of the earliest Paleocene.

## 10. References
- refs/01_Purgatorius_BW.jpg (Commons, Nobu Tamura): side restoration (best side).
- refs/02_Purgatorius_PNAS.jpg (Commons, from Chester et al. 2015): three-quarter restoration on a trunk.
- refs/03 jaw, refs/04 teeth plate (fossil material).
- refs_common: Tupaia belangeri (front-ish, Kaeng Krachan), Madras treeshrew (from above on log),
  common treeshrew on branch: living look-alike for front/top views.
- No top view or skeleton exists (taxon known from teeth and ankles); top inferred from treeshrew.
- https://en.wikipedia.org/wiki/Purgatorius

## 11. Data problems
- None.

## Model log
- r0: squirrel-like, legs stilty (height/length 0.45), short blunt snout, thick sausage tail.
- r2: shoulder 0.3->0.245, hip 0.36->0.285 (h/l 0.45->0.34, clearance 0.23->0.18); snout
  0.58->0.85 head units, tip r 0.12->0.08; tail len 0.8->0.6, r 0.045->0.038, bush 0.9->0.6 +
  tip tuft. Tris 10280 both.
- 2026-12-13 face rework: treeshrew-like face (analog Tupaia): large dark eyes set in carved orbits with lids, low brow, nose leather with side nostrils, fine mouth line, cupped round ears; face 1/0 -> 2/2; tris 8.5k -> 12.9k

## Model iterate 2026-12-28 (b27 re-audit)
- Refs (Wikipedia media list): Tamura "Purgatorius BW" (side/three-quarter life restoration), PNAS 2025
  "Purgatorius" climbing restoration (side face, head-on-ish), Willow Creek jaw. Tree shrew as the
  living face analogue.
- r0 scored proportions 1: long low weasel trunk with the belly near the ground and a long thin rope
  tail held up then trailing level; goggle eyes (0.10).
- r1-r2: compact trunk (length 0.42 -> 0.38, depth 0.095 -> 0.105, arch 0.05), legs a little longer
  (shoulder 0.245 -> 0.265, hip 0.285 -> 0.305), tail shorter and rising (0.6 -> 0.5, angle 30,
  curl +20) as Tamura; eyes 0.10 -> 0.085, less sunk. Tris 12.9k -> 12.7k. Unverified in-game.
- Still differs: no pale throat/chest bib (nh_pal_quad paints only the belly pale).
