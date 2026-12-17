# Aloisalthella sulcata (formerly Clypeina jurassica), plant id `aloisalthella_sulcata`

Game data: group Dasyclad, sciName Clypeina jurassica, Jurassic-Cretaceous, layer under, form Whorl, size 0.9, tint #8AA060.
Builder: UWDasyclad with UWDasyKinds["clypeina"] (PlantShapesUnder.cs), shared parametric dasyclad builder.

## 1 Identity
- Clypeina (PBDB parent Polyphysaceae), Dasycladales - fossil green alga.
- Known vs inferred: fossil dasyclads are known from their calcified sleeves only (thin sections, etched/silicified tubes): outline, size and pore pattern are known; soft tissue (hairs, green living tips) and colour are inferred from living Neomeris, Dasycladus and Cymopolia.
## 2 Age
- C. jurassica: Kimmeridgian-Berriasian. Game Jur-Cre correct. PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Clypeina&show=app,parent
## 3 Size
- Whorls 1-3 mm across.
## 5 Form
- KNOWN (thin sections): a thin stem carrying separate calcified whorls of fused, club-shaped (fertile) branches, cup- or funnel-shaped, stacked. INFERRED: soft tissue, colour.
## 7 Colour
- Inferred.
## 10 References
- No Commons photo found ('Clypeina jurassica', 'Clypeina alga'); from thin-section descriptions (Bassoullet et al. 1978; Granier).
- Pass 2 photos ($S/p2refs/clypeina_pe/, 5 images): Granier & Lethiers 2019, Palaeontologia Electronica: SEM whorls (Fig.4, 6), 3D reconstructions (Fig.7, 13), thin sections (Fig.8). Files: 01_aloisalthella_sulcata_fig4.png, 02_clypeina_fig6.png, 03_clypeina_3d_fig7.png, 04_aloisalthella_3d_fig13.png, 05_aloisalthella_sections_fig8.png; sources.txt there.
- Pass 2 photos ($S/p2refs/clypeina_elliott/, 1 images): Elliott 1968, Bull. BM(NH) Geol. Suppl. 4, Pl.4 thin sections. Files: 01_clypeina_pl4.png; sources.txt there.

## 11 Data problems
- GROUP Dasyclad: correct.
## Model log
- Before: the form's shared shape (green weed, no lime, no pores); specimen 8694 tris, tile 97520.
- After (5 rounds, UWDasyclad): thin stem with stacked shallow calcified cups, rim scalloped by fused branches. Lime-white sleeve (Lime), green living top (inferred), pores drawn as dark dents in the genus's pattern on close-ups (≈3 vertices per pore; tiles colour only). Specimen 22422 tris (3 clumps), tile 14815.
- Unverified in-game (no Unity check).

### B pass 2 (2026-12-14, re-scored vs real photos/plates)
Scores vs plates: Stacked shallow calcified cups with scalloped rims on a thin stem agree with Granier & Lethiers Fig.6-7 (stacked fertile whorls) and Elliott Pl.4; cups are flatter/thinner than the SEM funnels and lack the apical hair tuft of the reconstruction. Proportions 1-2, silhouette 2, anatomy 1. Taxonomy note: Clypeina jurassica Favre 1927 is a junior synonym of Actinoporella sulcata (Alth 1882), transferred to Aloisalthella sulcata by Granier & Lethiers 2019 (open question for the coordinator). No change. Fossil: verdict capped at improved.
Sheet: $S/clypeina/clypeina_before_after.png (top = photos, middle = old r1, bottom = new).

## Rename (coordinator)
id clypeina -> aloisalthella_sulcata; Clypeina jurassica Favre 1927 is a junior synonym of Actinoporella sulcata Alth 1882, moved to Aloisalthella sulcata by Granier & Lethiers 2019 (adopted by PBDB). Renamed in plants.py/plants.json, looks.json, PlantShapesUnder.cs, ledger and this dossier; description now says "long known as Clypeina jurassica" (9 translations). The separate actinoporella entry (A. podolica) is a different species and is unchanged. Plants are not in frozen_ids; no task/region references existed.
