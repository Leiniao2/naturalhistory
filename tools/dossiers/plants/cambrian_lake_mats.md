# Freshwater microbial mats, plant id `cambrian_lake_mats`

Game data: group Microbial mat, Ediacaran (was Cambrian)-present, layer under, form Mat, size 1.0, tint #4A6A3A. Terrain Lakebed.
Builder: UWLakeMat (PlantShapesUnder.cs); painted into the floor on lakebed tiles, 3D in the specimen.

## 1 Identity
- Benthic microbial mats of lakes, ponds and springs: cyanobacteria with purple sulphur bacteria and anaerobes, layered by light and oxygen (Stal 1995 New Phytol. 131; https://en.wikipedia.org/wiki/Microbial_mat). Look-alikes: Antarctic Dry Valley lake mats (pinnacles, lift-off mats), hot-spring and pond mats.
## 2 Age
- Freshwater/terrestrial microbial communities: ~1.0-1.2 Ga Torridonian lake beds, Scotland (Strother et al. 2011 Nature 473). So they existed at the game's start: firstAge changed Cambrian -> Ediacaran.
## 3 Size
- mm-cm thick carpets; Antarctic lake pinnacles mm to several cm tall (Andersen et al. 2011 Geobiology); patches cm to many m.
## 5 Body plan / 6 Surface
- Slimy, lumpy carpet; tufts and conical pinnacles; gas bubbles trapped under/in the mat; cut edge shows green / purple / grey-black layers (refs lakemat3/03).
## 7 Colour
- Top green to olive (or orange where carotenoid-rich, lakemat3/02); below purple-pink then black. Known (photos).
## 10 References
- refs/lakemat3/03 (Commons "Microbial mat 2", side section showing layers); 01 (Moscow State Univ. lab mat, oblique top); 02 (orange mat with bubbles, top); 04 (Grand Prismatic mats, landscape). Top and side covered.
## 11 Data problems
- firstAge Cambrian contradicted its own description (~1 Ga lake beds): fixed to Ediacaran (no description change needed).
## Model log
- Before: flat green blobs + bubbles (AddMats). After (r5): 1-2 lumpy green sheets with pinnacles/tufts, trapped oxygen bubbles and a layered (green/purple/black) edge. Specimen 4854 -> 5738 tris; lakebed tile painted (40 tris).
