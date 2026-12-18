# margaretia - Margaretia dorus

## 1. Identity
- Game group: Hemichordate. Current classification: Animal: perforated dwelling tube of the enteropneust (acorn worm) Oesia disjuncta - Nanglu, Caron, Conway Morris & Cameron 2016, BMC Biology 14:56. Kept in the flora table by coordinator decision; group 'Hemichordate'. (Brief said 'Nanglu et al. 2020'; the tube paper is 2016.).
- PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Margaretia&show=app,class

## 2. Age
Cambrian Wuliuan (Burgess Shale c. 508 Ma; also Kinzers Fm, Spence); PBDB 516-497. Game Cam-Cam: OK.

## 3. Size
Tubes up to tens of cm long (c. 45 cm reported), c. 1-2 cm wide (flattened), occasionally branching.

## 4. Sexes and life stages
Not applicable (alga/colony); the mature thallus/colony is drawn.

## 5. Body plan
Long organic tubes perforated by rows of oval holes; reconstructed as 'narrow chimneys reaching up from the sea bed' with a single worm inside.

## 6-7. Surface and colour
Organic tube; drawn pale olive-tan (inferred). Worm proboscis pinkish (inferred).
Known: only what the fossil shows (outline, branching, widths, holdfast where preserved). Inferred: the upright living habit (carbon films are flattened), the cross-section (tubes drawn round), and the colour.

## 8. Posture
Sessile on the bed (upright unless stated); no movement.

## 9. Ecology
Shallow to moderately deep marine sea floor of its period (see description).

## 10. References
- refs_Margaretia_dorus (Commons): Kinzers Fm fossil photos (top)
- Commons Oesia_disjuncta-tube.jpg / Margaretia dorus reconstruction (Nanglu et al.)
- U of Toronto news 2016 ('narrow chimneys')
- Photo fallback: fossil-only taxon; references are slab photos, plates, paper figures or reconstructions; verdict capped at 'improved'.

## Model (batch 10, PlantShapesUnder.cs)
UW10Tuft Fork depth 1: 4 tall tubes branching once, rows of dark perforations, open mouths, Oesia's proboscis peeping out of some.

## 11. Data problems
FIXED: description said 'a 2020 study' -> 'a 2016 study' (plants.py + 9 translations). FIXED tint #6A9A50 (seaweed green) -> #9A8A66 (tube tan).

## Model-iterate 2026-12-17
- Refs: no Commons image of Margaretia or Oesia found (searches "Margaretia", "Margaretia dorus", "Oesia disjuncta" all empty or timed out). Followed Nanglu et al. 2016 (BMC Biol 14:56) text and reconstruction as summarised above: tubes 1-2 cm wide (flattened), up to c. 45 cm long, rows of oval perforations in a staggered lattice, rising like chimneys, occasionally branched.
- r0: 4 stout tubes r 0.15 x len 1.25 - length/width c. 6, read as perforated logs. Proportions 0, silhouette 1, anatomy 2 (holes, open mouths, worm), colour 1 (inferred).
- r1/r2: 5 tubes r 0.07, len 1.55, forking once at 20 deg; length/width c. 15 (kept below the real 25-30 so the tubes stay visible at map size); 5 holes per row, row pitch 1.55 r. Proportions 1-2, silhouette 2, anatomy 2.
- Tris: specimen 24258 -> 41254 (more hole rows on longer, thinner tubes); seabed tile 12864 -> 10160.
- Unverified in-game. No top view exists (tubes are flattened in shale); top inferred from the upright habit.
