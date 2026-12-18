# Sporogonites exuberans, plant id `sporogonites`

## 1 Identity
- Sporogonites exuberans Halle 1916 (Röragen, Norway); ?Bryophyta (moss-like sporophytes), Early Devonian. Look-alike: a moss turf in fruit
  (e.g. Funaria), but with a flat thalloid base.

## 2 Age
- Lower Devonian (Lochkovian-Pragian); also Australia and Newfoundland (Wikipedia). Game Dev-Dev: fine.

## 3 Size
- Many straight, parallel axes (setae) to ~5 cm tall from a planar basal sheet; each with one terminal elongate (club/obovoid) capsule,
  longitudinally ribbed, several mm long; trilete spores ~30 um (Wikipedia; Halle 1916; Andersson 1934 cited there). Game Moss size 1.0: fine.

## 4 Sexes / stages
- Only sporophytes on a presumed gametophytic base known; no separate forms modelled.

## 5 Body plan
- Flat, thin basal sheet (thallus) bearing 10-20 straight, unbranched, near-parallel stalks; capsule ~1/7 of stalk length.

## 6 Surface / 7 Colour
- Inferred: green thallus, straw-coloured stalks, orange-brown capsules (plants.py fruit #D08030).

## 8 Posture / 9 Ecology
- Damp ground, Early Devonian floodplains. Terrains fine.

## 10 References
- refs_sporogonites/01 Commons "Sporogonites Frenguelli capsule" (S. excellens capsule, flat compression). Only one image; no whole-plant
  photo or restoration on Commons. Form from Halle 1916's description as summarised on Wikipedia.

## 11 Data problems
- None.

## Model log (mi-g2, 2026-12-17)
- r1 shared Moss/Capsule: a smooth green dome with 4-7 stalks and squat capsules. Scores: proportions 1, silhouette 1, anatomy 1 (dome
  not a flat sheet, too few stalks), colour 2. Specimen 795, tile 7398 tris.
- r4 own AddSporogonites: flat forked thallus (3-4 lobes) with 8-13 straight parallel stalks from its centre, slightly leaning together,
  each with an elongate ribbed-looking capsule. Scores 2/2/2 so far as known; refinement 1 (ribbon thallus is liverwort-like). Specimen
  2274, tile 22300 tris (a first try hit 64756, cut back). Unverified in-game.
