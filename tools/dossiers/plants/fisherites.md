# fisherites - Fisherites reticulatus

## 1. Identity
- Game group: Receptaculitid. Current classification: Receptaculitid (PBDB: Chlorophyta, Receptaculitidae).
- PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Fisherites&show=app,class

## 2. Age
Late Ordovician (PBDB 457-443). Game Ord-Ord.

## 3. Size
Disc/bowl up to >25 cm.

## 4. Sexes and life stages
Not applicable (alga/colony); the mature thallus/colony is drawn.

## 5. Body plan
Broad shallow bowl paved with diamond plates in crossing spirals.

## 6-7. Surface and colour
Buff (fossil).
Known: only what the fossil shows (outline, branching, widths, holdfast where preserved). Inferred: the upright living habit (carbon films are flattened), the cross-section (tubes drawn round), and the colour.

## 8. Posture
Sessile on the bed (upright unless stated); no movement.

## 9. Ecology
Shallow to moderately deep marine sea floor of its period (see description).

## 10. References
- Commons Receptaculitid.JPG
- Photo fallback: fossil-only taxon; references are slab photos, plates, paper figures or reconstructions; verdict capped at 'improved'.

## Model (batch 10, PlantShapesUnder.cs)
Reuses UWReceptaculites (same body plan).

## 11. Data problems
None.

## Model-iterate 2026-12-17
- Refs: 4 Commons photos: Fisherites reticulatus, Kimmswick Formation (slab, top: rows of round dark pits in crossing spirals); "Fisherites fossil calcareous algae, Ordovician" 1-3 (a whole specimen, top: rounded plates with pits between them, finer toward a dark central area; side/three-quarter: a domed bun, H/W c. 0.4-0.5, plated all over the sides).
- r0: the shared Receptaculites builder - a low dish (H/W c. 0.12 visible), diamond plates on the top only, pale seams. Proportions 1, silhouette 1, anatomy 1 (no pits, bare sides).
- r1-r3: two opt-in parameters on UWReceptaculites (defaults keep Receptaculites unchanged): dome (H x dome, less sunk, shallower top hollow) and pitted (dark seams, slightly smaller raised plates, the spiral continued 30% further so plates cover the sides). Fisherites uses dome 1.9, pitted: a plated, pitted bun, H/W c. 0.25. Proportions 1-2 (still lower than the photos' 0.4: the profile keeps a flat top), silhouette 2 from above, anatomy 2, colour 2 (buff-grey).
- Tris: specimen 11206 -> 13430; seabed tile 10518 -> 13496.
- Left: a rounder, higher dome profile would need its own lathe profile. Unverified in-game.
