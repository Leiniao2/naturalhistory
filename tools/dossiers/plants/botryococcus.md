# Botryococcus, plant id `botryococcus`

Game data: group Green alga, Carboniferous (was Ordovician)-present, layer under, form Plankton, size 0.8, tint #7A9A40. Terrain Lakebed.
Builder: UWBotryococcus (PlantShapesUnder.cs).

## 1 Identity
- Botryococcus braunii: colonial green alga (Trebouxiophyceae, Chlorophyta), cells pear-shaped, 6-10 x 3-6 um, embedded in a cup-like oily hydrocarbon matrix; colonies botryoidal, lobed, up to ~0.5 mm (https://en.wikipedia.org/wiki/Botryococcus_braunii; Metzger & Largeau 2005 Appl. Microbiol. Biotechnol.).
## 2 Age
- PBDB genus Botryococcus: Moscovian (Late Carboniferous, ~313 Ma) onward. Ordovician claims rest on Gloeocapsomorpha prisca (a separate taxon/entry). Torbanite (Carboniferous) matches. firstAge Ordovician -> Carboniferous; description ("far back into the Paleozoic... Carboniferous oil shale") still true.
## 3 Size
- Colonies 30-500 um; blooms colour lakes green to orange-red (race and hydrocarbon content).
## 5/7 Form and colour
- Grape-like clusters of lobes joined by matrix strands; golden-brown to orange oily matrix, green cells at the surface (refs botr3/01); or wholly green (botr3/02, B. terribilis). Known.
## 10 References
- refs/botr3/01 (Commons Botryococcus braunii, DIC micrograph, colony edge); botr3/02 (B. terribilis colony, micrograph, top). Micrographs are effectively the top view; no other view exists for a colony.
## 11 Data problems
- firstAge Ordovician -> Carboniferous (PBDB). Group "Green alga" correct (Trebouxiophyceae).
## Model log
- Before: drifting angular specks (AddPlankton) - no colony form; tile 29020.
- After (r4): drifting lobed colonies: 3-5 golden matrix lobes in a chain, each studded with small green pear-shaped cells, joined by strands (close-up only); tile colonies simpler. Specimen 4054 -> 6174 tris; tile 29020 -> 19460. Close-up vs tile detail via UWCloseUp (maxBlobDetail > 0).
