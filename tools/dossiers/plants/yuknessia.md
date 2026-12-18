# yuknessia - Yuknessia simplex

## 1. Identity
- Game group: Hemichordate. Current classification: Animal: colonial pterobranch (Hemichordata) - LoDuca, Wu, Zhao et al. 2015, J. Paleont. 89:82; kept in flora table by coordinator decision..
- PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Yuknessia&show=app,class

## 2. Age
Cambrian Series 2-Wuliuan (Burgess, Spence, Chengjiang); PBDB 538.8-497. Game Cam-Cam: OK.

## 3. Size
Tufts a few cm tall of tubes <1 mm wide.

## 4. Sexes and life stages
Not applicable (alga/colony); the mature thallus/colony is drawn.

## 5. Body plan
Long unbranched tubes from a central holdfast-like body covered in small conical plates (Wikipedia after LoDuca et al. 2015).

## 6-7. Surface and colour
Pterobranch tube (collagen-like); drawn pale tan with growth bands (inferred from living Rhabdopleura).
Known: only what the fossil shows (outline, branching, widths, holdfast where preserved). Inferred: the upright living habit (carbon films are flattened), the cross-section (tubes drawn round), and the colour.

## 8. Posture
Sessile on the bed (upright unless stated); no movement.

## 9. Ecology
Shallow to moderately deep marine sea floor of its period (see description).

## 10. References
- LoDuca et al. 2015 figures (no Commons image found)
- Wikipedia 'Yuknessia'
- Photo fallback: fossil-only taxon; references are slab photos, plates, paper figures or reconstructions; verdict capped at 'improved'.

## Model (batch 10, PlantShapesUnder.cs)
UW10Tuft Simple: 14 banded open tubes from a basal bulb studded with small cones.

## 11. Data problems
FIXED tint #5A8A48 -> #A09070 (tan tube).

## Model-iterate 2026-12-17
- Refs: Commons "Yuknessia simplex" museum slab (two pieces; the fossil is too faint to measure). Walcott 1919/1924 plate (Commons, Smithsonian Misc. Coll. 1924, 14740828896) figs 1, 1a, 1b: a central bulb studded with small knobs, the tubes radiating from it over 120-180 deg like a pom-pom, slightly curved, length c. 2-3x the bulb's diameter. LoDuca et al. 2015 (Palaeontology) reinterpret it as a pterobranch colony with tubes radiating from a central bulb covered in cones.
- r0: 14 straight tubes in a near-vertical tuft (spread c. 40 deg) on a small bulb. Proportions 1, silhouette 0 (vase, not radial pom-pom), anatomy 2.
- r1: lean 0.95 - still a vase. r2: 22 tubes, len 0.62, lean 1.7, wander 0.35, droop 0.12, bulb radius 0.12 s: tubes radiate 120-160 deg, slightly curved; top view a starburst round the bulb. Proportions 2, silhouette 2, anatomy 2; colour 1 (inferred tan).
- Tris: specimen 16530 -> 22254; seabed tile 8180 -> 14104 (within the 8-25k range of neighbours).
- Unverified in-game. Plate caption not in the image: figure identification is inferred.
