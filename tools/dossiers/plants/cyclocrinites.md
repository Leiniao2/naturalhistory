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

## Merged synonym: mastopora (2026-12-21, user decision)
PBDB: Mastopora Eichwald 1840 is an objective synonym of Cyclocrinites Eichwald 1840. The separate game entry `mastopora` was deleted and its references moved here (plants.py/plants.json, looks.json, its C# builder entry, localization, encyclopedia texts, ledger). Its former dossier, kept for reference:

## Mastopora, plant id `mastopora`

Game data: group Dasyclad, sciName Mastopora, Ordovician-Silurian, layer under, form Bubble, size 0.9, tint #7A9A60.
Builder: UWDasyclad with UWDasyKinds["mastopora"] (PlantShapesUnder.cs), shared parametric dasyclad builder.

### 1 Identity
- PBDB: Mastopora is an objective synonym of Cyclocrinites (Cyclocriniteae, Dasycladales). Older literature (Nitecki) keeps it apart as larger, thin-walled ovoid cyclocrinitids.
- Known vs inferred: fossil dasyclads are known from their calcified sleeves only (thin sections, etched/silicified tubes): outline, size and pore pattern are known; soft tissue (hairs, green living tips) and colour are inferred from living Neomeris, Dasycladus and Cymopolia.
### 2 Age
- Ordovician - Silurian. Game Ord-Sil correct. PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Mastopora&show=app,parent
### 3 Size
- Ovoid balls up to several cm (ref mastopora_b/01 Estonian museum, 1 cm scale).
### 5 Form
- KNOWN: hollow ovoid ball, surface a fine mosaic of hexagonal facets. INFERRED: rest.
### 7 Colour
- Fossil grey-buff; inferred.
### 10 References
- refs_dasy/mastopora_b/01, 02 (Estonian Museum of Natural History specimens, top)
### 11 Data problems
- GROUP Dasyclad: correct.
### Model log
- Before: the form's shared shape (green weed, no lime, no pores); specimen 5834 tris, tile 52380.
- After (5 rounds, UWDasyclad): large egg-shaped balls half sunk, fine hexagonal facet mosaic. Lime-white sleeve (Lime), green living top (inferred), pores drawn as dark dents in the genus's pattern on close-ups (≈3 vertices per pore; tiles colour only). Specimen 34020 tris (3 clumps), tile 7900.
- Unverified in-game (no Unity check).

### Synonymy note (coordinator)
PBDB lists Mastopora Eichwald 1840 as an objective synonym of Cyclocrinites Eichwald 1840; older literature (Nitecki) kept Mastopora separate as larger, thin-walled, egg-shaped heads. The game has BOTH entries (mastopora and cyclocrinites), so per the coordinator nothing is renamed or deleted here: removing or merging an organism is a design call for the user. Reported. If merged, the senior valid name is Cyclocrinites; mastopora's references are only plants.py, plants.json and looks.json (plus this dossier and the ledger).
