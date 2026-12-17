# Macroporella, plant id `macroporella`

Game data: group Dasyclad, sciName Macroporella, Permian-Triassic, layer under, form Fingers, size 0.9, tint #9AB068.
Builder: UWDasyclad with UWDasyKinds["macroporella"] (PlantShapesUnder.cs), shared parametric dasyclad builder.

## 1 Identity
- Macroporella (Dasycladaceae per PBDB), Dasycladales - fossil green alga.
- Known vs inferred: fossil dasyclads are known from their calcified sleeves only (thin sections, etched/silicified tubes): outline, size and pore pattern are known; soft tissue (hairs, green living tips) and colour are inferred from living Neomeris, Dasycladus and Cymopolia.
## 2 Age
- Game Per-Tri; PBDB Gzhelian - Aptian (later records doubtful). Left. PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Macroporella&show=app,parent
## 3 Size
- Cylinders ~1-4 mm across.
## 5 Form
- KNOWN: finger-like hollow cylinders with relatively few, large pores. INFERRED: rest.
## 7 Colour
- Inferred.
## 10 References
- No Commons photo found ('Macroporella', 'Macroporella alpina'); shape from description and Pia 1920 (text).
- Pass 2 photos ($S/p2refs/macroporella_pe/, 2 images): Krainer, Vachard & Schaffhauser 2019, Palaeontologia Electronica, Fig.23.1-2: Macroporella cf. siamensis long./transverse sections. Files: 01_macroporella_fig23.png, 02_macroporella_fig23_1-2.png; sources.txt there.

## 11 Data problems
- GROUP Dasyclad: correct.
## Model log
- Before: the form's shared shape (green weed, no lime, no pores); specimen 19166 tris, tile 168772.
- After (5 rounds, UWDasyclad): finger-like cylinders with few large pores. Lime-white sleeve (Lime), green living top (inferred), pores drawn as dark dents in the genus's pattern on close-ups (≈3 vertices per pore; tiles colour only). Specimen 35466 tris (3 clumps), tile 11197.
- Unverified in-game (no Unity check).

### B pass 2 (2026-12-14, re-scored vs real photos/plates)
Scores vs plates: Cylinders with a few large pores per whorl agree with Fig.23.1-2 (thick wall, ~8-10 large pores in transverse section). Proportions 2, silhouette 2, anatomy 2; green tip inferred. No change. Fossil: verdict capped at improved.
Sheet: $S/macroporella/macroporella_before_after.png (top = photos, middle = old r1, bottom = new).
