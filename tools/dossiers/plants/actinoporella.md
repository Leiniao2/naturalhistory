# Actinoporella, plant id `actinoporella`

Game data: group Dasyclad, sciName Actinoporella podolica, Jurassic-Cretaceous, layer under, form Whorl, size 0.9, tint #A0B878.
Builder: UWDasyclad with UWDasyKinds["actinoporella"] (PlantShapesUnder.cs), shared parametric dasyclad builder.

## 1 Identity
- Actinoporella (PBDB parent Dasycladales), Dasycladales - fossil green alga.
- Known vs inferred: fossil dasyclads are known from their calcified sleeves only (thin sections, etched/silicified tubes): outline, size and pore pattern are known; soft tissue (hairs, green living tips) and colour are inferred from living Neomeris, Dasycladus and Cymopolia.
## 2 Age
- A. podolica: Kimmeridgian-Berriasian. Game Jur-Cre correct. PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Actinoporella&show=app,parent
## 3 Size
- Whorls a few mm across.
## 5 Form
- KNOWN: separate star-like whorls of radiating, inflated rays (gametangia) round a thin axis. INFERRED: rest.
## 7 Colour
- Inferred.
## 10 References
- No Commons photo found ('Actinoporella', 'Actinoporella podolica').
- Pass 2 photos ($S/p2refs/actinoporella_elliott/, 1 images): Elliott 1968 Pl.1 fig.2: A. podolica section through stem and one verticil. Files: 01_actinoporella_pl1.png; sources.txt there.
- Pass 2 photos ($S/p2refs/clypeina_pe/, 5 images): Granier & Lethiers 2019 Fig.13 (verticil 3D) and Fig.8 sections of Aloisalthella sulcata (ex Actinoporella sulcata). Files: 01_aloisalthella_sulcata_fig4.png, 02_clypeina_fig6.png, 03_clypeina_3d_fig7.png, 04_aloisalthella_3d_fig13.png, 05_aloisalthella_sections_fig8.png; sources.txt there.

## 11 Data problems
- GROUP Dasyclad: correct.
## Model log
- Before: the form's shared shape (green weed, no lime, no pores); specimen 8694 tris, tile 97520.
- After (5 rounds, UWDasyclad): thin stem with spaced star whorls of radiating club-shaped rays (tile: star-rimmed discs). Lime-white sleeve (Lime), green living top (inferred), pores drawn as dark dents in the genus's pattern on close-ups (≈3 vertices per pore; tiles colour only). Specimen 36918 tris (3 clumps), tile 9494.
- Unverified in-game (no Unity check).

### B pass 2 (2026-12-14, re-scored vs real photos/plates)
Scores vs plates: Spaced star whorls of radiating club rays on a thin stem agree with Elliott Pl.1 fig.2 (stem cell with two branches of a verticil) and the ampulla whorl of Granier Fig.13. Proportions 2, silhouette 2, anatomy 1-2. No change. Fossil: verdict capped at improved.
Sheet: $S/actinoporella/actinoporella_before_after.png (top = photos, middle = old r1, bottom = new).
