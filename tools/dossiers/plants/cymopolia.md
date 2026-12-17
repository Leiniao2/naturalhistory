# Cymopolia, plant id `cymopolia`

Game data: group Dasyclad, sciName Cymopolia, Cretaceous-living, layer under, form Grape, size 0.9, tint #B0C898.
Builder: UWDasyclad with UWDasyKinds["cymopolia"] (PlantShapesUnder.cs), shared parametric dasyclad builder.

## 1 Identity
- Cymopolia (Dasycladaceae), Dasycladales, Chlorophyta - green alga (AlgaeBase).
- Known vs inferred: fossil dasyclads are known from their calcified sleeves only (thin sections, etched/silicified tubes): outline, size and pore pattern are known; soft tissue (hairs, green living tips) and colour are inferred from living Neomeris, Dasycladus and Cymopolia.
## 2 Age
- Living; PBDB genus Hauterivian (132.6 Ma) onward. Game firstAge Cre correct; description said 'Late Cretaceous and Paleogene onward' -> fixed to 'Early Cretaceous onward' (+9 translations). PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Cymopolia&show=app,parent
## 3 Size
- C. barbata 10-20 cm tall, segments 2-4 mm wide, ~3-5 mm long (Littler & Littler).
## 5 Form
- Dichotomously forked chains of white, barrel-shaped calcified segments on short uncalcified joints; each branch ends in a conspicuous tuft of green hairs ('tufted joint alga').
## 7 Colour
- Known: white segments, green tufts (ref 01 shows a pale plant, 02 a green one).
## 10 References
- refs_dasy/cymopolia/01 (side, iNat, pale)
- 02 (side, greener)
- 03 Harvey 1858 plate (habit)
- 04/05 herbarium
## 11 Data problems
- GROUP Dasyclad: correct.
## Model log
- Before: the form's shared shape (green weed, no lime, no pores); specimen 10454 tris, tile 85960.
- After (5 rounds, UWDasyclad): forked chains of white barrel segments with pores, green hair tufts at every tip. Lime-white sleeve (Lime), green living top (inferred), pores drawn as dark dents in the genus's pattern on close-ups (≈3 vertices per pore; tiles colour only). Specimen 34774 tris (3 clumps), tile 29756.
- Unverified in-game (no Unity check).
