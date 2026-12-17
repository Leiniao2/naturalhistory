# Mermaid's wineglass, plant id `acetabularia`

Game data: group Dasyclad, sciName Acetabularia, Paleogene-living, layer under, form Wineglass, size 0.9, tint #90C890.
Builder: UWDasyclad with UWDasyKinds["acetabularia"] (PlantShapesUnder.cs), shared parametric dasyclad builder.

## 1 Identity
- Acetabularia (Polyphysaceae), Dasycladales, Ulvophyceae, Chlorophyta - green alga (AlgaeBase; PBDB parent Polyphysaceae). Living look-alike: itself; Polyphysa, Parvocaulis.
- Known vs inferred: fossil dasyclads are known from their calcified sleeves only (thin sections, etched/silicified tubes): outline, size and pore pattern are known; soft tissue (hairs, green living tips) and colour are inferred from living Neomeris, Dasycladus and Cymopolia.
## 2 Age
- Living. PBDB genus Danian (66 Ma) - Tortonian; game firstAge was Cre -> fixed to Pal (no Cretaceous Acetabularia; Cretaceous polyphysaceans are other genera such as Clypeina/Acicularia-type caps). PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Acetabularia&show=app,parent
## 3 Size
- A. acetabulum: stalk 3-6 cm, cap 0.5-1 cm across with ~30-80 fused gametangial rays (Wikipedia 'Acetabularia'; Berger & Kaever 1992 'Dasycladales').
## 5 Form
- Thin, lime-encrusted, pale stalk; one cupped, finely rayed cap, often tilted; a small corona at the cap centre; young stalks carry deciduous hair whorls. Grows in dense patches of tens on stones and shells (refs 01, 06).
## 7 Colour
- Known: pale grey-green to whitish (lime), caps paler green; stalks whitish.
## 10 References
- refs_dasy/acetabularia/01 (meadow, side/quarter, Commons Acetabularia_sp_20110530a.jpg)
- 06 (A. ryukyuensis, close quarter)
- 02, 04, 05 (caps, top/quarter)
## 11 Data problems
- GROUP Dasyclad: correct.
## Model log
- Before: the form's shared shape (green weed, no lime, no pores); specimen 4950 tris, tile 35448.
- After (5 rounds, UWDasyclad): caps paler limy green, deeper cups, scalloped rayed rim + corona; dense clumps of 11 on pale stalks. Lime-white sleeve (Lime), green living top (inferred), pores drawn as dark dents in the genus's pattern on close-ups (≈3 vertices per pore; tiles colour only). Specimen 29622 tris (3 clumps), tile 12230.
- Unverified in-game (no Unity check).
