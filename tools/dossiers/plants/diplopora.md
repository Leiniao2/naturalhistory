# Diplopora, plant id `diplopora`

Game data: group Dasyclad, sciName Diplopora annulata, Triassic-Triassic, layer under, form Whorl, size 1.0, tint #7A9A50.
Builder: UWDasyclad with UWDasyKinds["diplopora"] (PlantShapesUnder.cs), shared parametric dasyclad builder.

## 1 Identity
- Diplopora (Diploporaceae), Dasycladales, Chlorophyta - fossil green alga.
- Known vs inferred: fossil dasyclads are known from their calcified sleeves only (thin sections, etched/silicified tubes): outline, size and pore pattern are known; soft tissue (hairs, green living tips) and colour are inferred from living Neomeris, Dasycladus and Cymopolia.
## 2 Age
- D. annulata: Anisian-Ladinian (Middle Triassic). Game Tri-Tri correct. (PBDB genus Homerian-Ypresian lumps many loosely assigned species.) PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Diplopora&show=app,parent
## 3 Size
- Tubes 2-8 mm across, several cm long (Pia 1920; refs 01, 02).
## 5 Form
- KNOWN: long, straight to slightly curved cylinders, ringed (annulated) with a pair of pore rows per ring; rock-forming (ref 02 slab packed with tubes). INFERRED: green living top.
## 7 Colour
- Inferred.
## 10 References
- refs_dasy/diplopora/01 (slab, tubes in section)
- 02 (slab, tubes, side)
- 03 (Pia 1920 plate, ringed tubes)
## 11 Data problems
- GROUP Dasyclad: correct.
## Model log
- Before: the form's shared shape (green weed, no lime, no pores); specimen 8694 tris, tile 97520.
- After (5 rounds, UWDasyclad): annulated lime cylinders, two pore rows per ring, packed stands. Lime-white sleeve (Lime), green living top (inferred), pores drawn as dark dents in the genus's pattern on close-ups (≈3 vertices per pore; tiles colour only). Specimen 35819 tris (3 clumps), tile 13001.
- Unverified in-game (no Unity check).
