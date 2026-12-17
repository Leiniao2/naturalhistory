# Salpingoporella, plant id `salpingoporella`

Game data: group Dasyclad, sciName Salpingoporella, Jurassic-Cretaceous, layer under, form Fingers, size 0.8, tint #9AB070.
Builder: UWDasyclad with UWDasyKinds["salpingoporella"] (PlantShapesUnder.cs), shared parametric dasyclad builder.

## 1 Identity
- Salpingoporella (Dasycladaceae per PBDB; Triploporellaceae), Dasycladales - fossil green alga.
- Known vs inferred: fossil dasyclads are known from their calcified sleeves only (thin sections, etched/silicified tubes): outline, size and pore pattern are known; soft tissue (hairs, green living tips) and colour are inferred from living Neomeris, Dasycladus and Cymopolia.
## 2 Age
- Game Jur-Cre; PBDB Anisian - Cenomanian (Triassic records doubtful). Left. PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Salpingoporella&show=app,parent
## 3 Size
- Slender tubes ~0.3-1 mm across.
## 5 Form
- KNOWN: very slender tube with one row per whorl of a few trumpet-shaped branches (pores). INFERRED: rest.
## 7 Colour
- Inferred.
## 10 References
- No Commons photo found ('Salpingoporella', 'S. dinarica').
- Pass 2 photos ($S/p2refs/salpingoporella_elliott/, 1 images): Elliott 1968 Pl.20: S. apenninica sections and an isolated tube. Files: 01_salpingoporella_pl20.png; sources.txt there.
- Pass 2 photos ($S/p2refs/salpingoporella_senowbari/, 2 images): Senowbari-Daryan, Bucur & Abate 1994, Beitr. Palaeont. 19, Pl.2-3: S. pygmaea, S. ettaloni sections. Files: 01_salpingoporella_pygmaea_pl2.png, 02_salpingoporella_ettaloni_pl3.png; sources.txt there.

## 11 Data problems
- GROUP Dasyclad: correct.
## Model log
- Before: the form's shared shape (green weed, no lime, no pores); specimen 19166 tris, tile 230620.
- After (5 rounds, UWDasyclad): very slender tubes, one small pore row per whorl. Lime-white sleeve (Lime), green living top (inferred), pores drawn as dark dents in the genus's pattern on close-ups (≈3 vertices per pore; tiles colour only). Specimen 34853 tris (3 clumps), tile 13100.
- Unverified in-game (no Unity check).

### B pass 2 (2026-12-14, re-scored vs real photos/plates)
Scores vs plates: Very slender tubes with one small pore row per whorl agree with Elliott Pl.20 (ladder-like long sections, isolated tube) and Senowbari-Daryan Pl.2-3. Proportions 2, silhouette 2, anatomy 2; pointed tips are an artefact-ish taper (real tubes broken). No change. Fossil: verdict capped at improved.
Sheet: $S/salpingoporella/salpingoporella_before_after.png (top = photos, middle = old r1, bottom = new).
