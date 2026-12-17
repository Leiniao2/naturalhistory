# Cyclocrinites, plant id `cyclocrinites`

Game data: group Dasyclad, sciName Cyclocrinites, Ordovician-Silurian, layer under, form Wineglass, size 1.1, tint #9AAA70.
Builder: UWDasyclad with UWDasyKinds["cyclocrinites"] (PlantShapesUnder.cs), shared parametric dasyclad builder.

## 1 Identity
- Cyclocrinites (Cyclocriniteae), Dasycladales - fossil green alga (Nitecki 1970; PBDB).
- Known vs inferred: fossil dasyclads are known from their calcified sleeves only (thin sections, etched/silicified tubes): outline, size and pore pattern are known; soft tissue (hairs, green living tips) and colour are inferred from living Neomeris, Dasycladus and Cymopolia.
## 2 Age
- Ordovician - Silurian (PBDB starts Dapingian; the Thanetian last record is an error). Game Ord-Sil correct. PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Cyclocrinites&show=app,parent
## 3 Size
- Head 1-4 cm across on a short stalk (refs cyclocrinites_c/01, 02).
## 5 Form
- KNOWN: ball-shaped head whose surface is a mosaic of small hexagonal facets (the branch tips), on a narrow stalk (ref 01 'in hand', 02 knobbly ball).
## 7 Colour
- Fossil buff; living colour inferred.
## 10 References
- refs_dasy/cyclocrinites_c/01 (in hand, quarter)
- 02 (C. dactioloides, Silurian Iowa, quarter)
## 11 Data problems
- GROUP Dasyclad: correct.
## Model log
- Before: the form's shared shape (green weed, no lime, no pores); specimen 4950 tris, tile 50436.
- After (5 rounds, UWDasyclad): round head with domed hexagonal facets on a short stalk. Lime-white sleeve (Lime), green living top (inferred), pores drawn as dark dents in the genus's pattern on close-ups (≈3 vertices per pore; tiles colour only). Specimen 34632 tris (3 clumps), tile 8864.
- Unverified in-game (no Unity check).

## Synonymy note (coordinator)
The separate game entry `mastopora` is, per PBDB, an objective synonym of Cyclocrinites. Both entries are kept pending a design decision (see mastopora.md).
