# Epimastopora, plant id `epimastopora`

Game data: group Dasyclad, sciName Epimastopora, Carboniferous-Permian, layer under, form Calcareous, size 0.9, tint #90A868.
Builder: UWDasyclad with UWDasyKinds["epimastopora"] (PlantShapesUnder.cs), shared parametric dasyclad builder.

## 1 Identity
- Epimastopora (PBDB parent Seletonellaceae), Dasycladales - fossil green alga.
- Known vs inferred: fossil dasyclads are known from their calcified sleeves only (thin sections, etched/silicified tubes): outline, size and pore pattern are known; soft tissue (hairs, green living tips) and colour are inferred from living Neomeris, Dasycladus and Cymopolia.
## 2 Age
- Game Car-Per; PBDB Serpukhovian - (Valanginian, doubtful). Correct for main range. PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Epimastopora&show=app,parent
## 3 Size
- Cylinders several mm wide with a thin wall.
## 5 Form
- KNOWN: thin, perforated calcareous sleeve, pores in a regular close pattern; mostly found as curved plate fragments. INFERRED: rest.
## 7 Colour
- Inferred.
## 10 References
- No Commons photo found.
- Pass 2 photos ($S/p2refs/epimastopora_pe/, 2 images): Krainer et al. 2019, Palaeontologia Electronica, Figs 19, 27: Epimastopora japonica/likana/alpina sections (pored sleeves, fragments). Files: 01_epimastopora_japonica_fig19.png, 02_epimastopora_likana_fig27.png; sources.txt there.

## 11 Data problems
- GROUP Dasyclad: correct.
## Model log
- Before: the form's shared shape (green weed, no lime, no pores); specimen 7454 tris, tile 66760.
- After (5 rounds, UWDasyclad): wide thin-walled pored sleeves plus broken sleeve pieces on the bed. Lime-white sleeve (Lime), green living top (inferred), pores drawn as dark dents in the genus's pattern on close-ups (≈3 vertices per pore; tiles colour only). Specimen 38577 tris (3 clumps), tile 9658.
- Unverified in-game (no Unity check).

### B pass 2 (2026-12-14, re-scored vs real photos/plates)
Scores vs plates: Wide thin-walled sleeves with single pore rows and broken sleeve pieces on the bed agree with Krainer et al. Figs 19, 27 (curved fragments of pored wall). Proportions 2, silhouette 2, anatomy 2. No change. Fossil: verdict capped at improved.
Sheet: $S/epimastopora/epimastopora_before_after.png (top = photos, middle = old r1, bottom = new).
