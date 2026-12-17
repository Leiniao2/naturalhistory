# Filamentous algae (Spirogyra), plant id `spirogyra`

Game data: group Conjugating green alga, Carboniferous-present, layer under, form Algae, size 1.0, tint #A8E078. Terrain Lakebed.
Builder: UWSpirogyra (PlantShapesUnder.cs). Form "Algae" is painted into the lakebed floor (AlgalTurf) on tiles; the 3D skeins show in the specimen.

## 1 Identity
- Spirogyra (Zygnemataceae, Zygnematophyceae, Streptophyta): unbranched filamentous green alga with helical ribbon chloroplasts; conjugation; 'pond scum' (https://en.wikipedia.org/wiki/Spirogyra). Zygnematophytes are the sister group of land plants (Wickett et al. 2014 PNAS).
## 2 Age
- PBDB genus Spirogyra: Maastrichtian (72 Ma) onward. Zygnematacean zygospores (e.g. Ovoidites, Spirogyra-type) are reported from the late Palaeozoic/Mesozoic. Game Carboniferous follows the group; left unchanged (open question: Cretaceous if the genus itself is meant).
## 3 Size
- Filaments 10-100+ um wide, cm to tens of cm long; masses from cm to m across, floating or on the bed.
## 5 Body plan
- Unbranched threads, slippery (mucilage), lying combed in parallel skeins (refs spiro5/01), forming silky clouds and floating mats buoyed by oxygen bubbles.
## 7 Colour
- Bright yellow-green. Known.
## 10 References
- refs/spiro5/01 (parallel filaments, microscope, side); spiro3/02 (plate of cells and conjugation); spiro3/03 (filament close-up, stained); spiro3/04, spiro5/02-04 (conjugation, zygospores). No macroscopic Commons photo of a Spirogyra mass found ("Pond scum filamentous algae", "Algal bloom pond" returned nothing); mass form from descriptions.
## 11 Data problems
- None changed (group set by coordinator).
## Model log
- Before: AddFilamentCloud - tiny tangled tuft with bright green balls (the "slimy heart" beads read as berries).
- After (r2): 2-3 skeins of 34-44 long unbranched threads combed in parallel along a wavy course, billowing up off the bed in the middle with trapped oxygen bubbles; no balls. Specimen 7646 -> 10410 tris; lakebed tile painted (80 tris).
