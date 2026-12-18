# medusaegraptus - Medusaegraptus mirabilis

## 1. Identity
- Game group: Dasyclad. Current classification: Non-calcified dasyclad (Dasycladales, Chlorophyta) - LoDuca 1990, J. Paleont. 64:363; LoDuca & Pratt 2002.
- PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Medusaegraptus&show=app,class

## 2. Age
Late Silurian (Lockport Gp, NY) to Early Devonian (Lochkovian, Indian Point Fm); PBDB 452.8-419.6. Game Sil-Dev: OK.

## 3. Size
Axes several cm to >10 cm; laterals cm-long.

## 4. Sexes and life stages
Not applicable (alga/colony); the mature thallus/colony is drawn.

## 5. Body plan
Unbranched cylindrical axis surrounded irregularly by numerous unbranched cylindrical laterals ('Medusa's hair').

## 6-7. Surface and colour
Drawn green (inferred).
Known: only what the fossil shows (outline, branching, widths, holdfast where preserved). Inferred: the upright living habit (carbon films are flattened), the cross-section (tubes drawn round), and the colour.

## 8. Posture
Sessile on the bed (upright unless stated); no movement.

## 9. Ecology
Shallow to moderately deep marine sea floor of its period (see description).

## 10. References
- LoDuca 1990 abstract
- Atlantic Geology 2013 (Indian Point Fm)
- Photo fallback: fossil-only taxon; references are slab photos, plates, paper figures or reconstructions; verdict capped at 'improved'.

## Model (batch 10, PlantShapesUnder.cs)
UW10Tuft Whorl irregular: 3 axes with 40 long laterals each.

## 11. Data problems
Description says 'North America and Europe'; M. mirabilis is North American only - other Medusaegraptus species may explain 'Europe'; left, flagged.

## Model-iterate 2026-12-17
- Refs: Commons "Medusaegraptus mirabilis fossil green algae, Goat Island Formation" (slab, lateral, flattened): one thick unbranched axis c. 15-20x as long as wide, bare in the middle, with a dense mop of fine, wavy laterals at the apex (laterals c. 1/4-1/3 axis length) and a second shaggy mass at the base (fallen laterals or holdfast region). Second search result was an unrelated jellyfish photo (discarded).
- r0: 3 axes, 90 laterals spread evenly from foot to tip, stiff, sticking out at 60 deg: a fir-like bottlebrush. Proportions 1, silhouette 0 (no bare stalk, no crown), anatomy 1.
- r1: new opt-in field `crown` in UW10Kind (Whorl irregular only; 0 keeps the old uniform placement) crowds laterals toward the top: t = lerp(0.08, 0.97, 1 - u^(1+crown)). 2 axes r 0.042, laterals too thin.
- r2: crown 2, 120 laterals, latLen 0.42, latR 0.27, 50 deg, droop 0.2, terminal tuft: bare lower stalk, shaggy crown. Proportions 2, silhouette 2, anatomy 2, colour 1 (inferred green).
- Tris: specimen 12066 -> 10254; seabed tile 17848 -> 12420.
- Unverified in-game. No top view exists.
