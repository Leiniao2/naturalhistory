# Rhabdoporella, plant id `rhabdoporella`

Game data: group Dasyclad, sciName Rhabdoporella, Ordovician-Devonian, layer under, form Whorl, size 0.8, tint #90B068.
Builder: UWDasyclad with UWDasyKinds["rhabdoporella"] (PlantShapesUnder.cs), shared parametric dasyclad builder.

## 1 Identity
- Rhabdoporella (PBDB parent Dasycladales), Dasycladales - fossil green alga.
- Known vs inferred: fossil dasyclads are known from their calcified sleeves only (thin sections, etched/silicified tubes): outline, size and pore pattern are known; soft tissue (hairs, green living tips) and colour are inferred from living Neomeris, Dasycladus and Cymopolia.
## 2 Age
- PBDB Katian (452.8 Ma) - Emsian (393.5 Ma). Game lastAge Car -> fixed to Dev. PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Rhabdoporella&show=app,parent
## 3 Size
- Small cylinders a few mm long (Rothpletz 1913).
## 5 Form
- KNOWN: small simple cylinders, pores scattered, not in whorls (aspondyl) (refs 01, 02).
## 7 Colour
- Inferred.
## 10 References
- refs_dasy/rhabdoporella/01, 02 (Rothpletz 1913 plates: sections)
## 11 Data problems
- GROUP Dasyclad: correct.
## Model log
- Before: the form's shared shape (green weed, no lime, no pores); specimen 8694 tris, tile 63360.
- After (5 rounds, UWDasyclad): small simple cylinders, pores scattered (aspondyl). Lime-white sleeve (Lime), green living top (inferred), pores drawn as dark dents in the genus's pattern on close-ups (≈3 vertices per pore; tiles colour only). Specimen 34802 tris (3 clumps), tile 11335.
- Unverified in-game (no Unity check).
