# Bacinella, plant id `bacinella`

Game data: Alga, Jurassic-Cretaceous, form Mat, size 1.0, layer under, terrain Seabed.
Builder: UW9Crust (bubbly nodules) in PlantShapesUnder.cs (batch 9 block). Known only from fossils (thin sections and slabs), so the reference images are paper plates and specimen photos.

## 1 Identity
- Bacinella irregularis Radoicic 1959: a boring ulvophycean green alga living in Lithocodium crusts (Schlagintweit & Bover-Arnal 2013). Most published "Bacinella" is a microbial vesicular ("bacinellid") fabric. GROUP: Alga -> Green alga.
## 2 Age
- Late Jurassic-Early Cretaceous (holotype Barremian-Aptian). Game Jur-Cre: OK. (PBDB https://paleobiodb.org/data1.2/taxa/single.json?name=Bacinella&show=app)
## 3 Size
- Cells 50-220 um; swollen cells up to 500 um.
## 5 Form
- Networks of branching septate filaments; the "bacinellid" fabric is a bubbly network of rounded vesicles.
## 7 Colour
- Fossil.
## Map scale (what is drawn; known vs inferred)
- Bubbly nodules: a network of pale walls round dark chambers, with half-sunk vesicles close up (the bacinellid fabric as usually pictured).
- Known: the growth form, branching or chamber shape and the proportions, all from thin sections. Inferred: the 3D shape from 2D sections, the living colour, the magnification (sub-mm structures drawn at clump size) and the host rock (generic pale reef limestone, shell or pebble).
## 10 References
- refs9w_bacinella/bacinella_irregularis_schlagintweit2013_fig3.jpg
- refs9w_bacinella/bacinella_in_lithocodium_schlagintweit2013_fig4.jpg
- Sources: JM 2026 = J. Micropalaeontology 45:513 (2026), https://jm.copernicus.org/articles/45/513/2026/ (CC BY); Liu et al. 2016a, J. Syst. Palaeontol. 14:183-210, https://www.robertriding.com/pdf/liu-etal-2016-tarim.pdf; Liu, Wu, Jiang & Riding 2016b, Palaeo3 448:371-381, https://www.robertriding.com/pdf/liu-etal-2016-rivularia.pdf; Riding 2001, in Zhuravlev & Riding (eds) Ecology of the Cambrian Radiation, fig. 20.1, https://www.robertriding.com/pdf/riding2001.pdf; Riding & Fan 2001, Palaeontology 44:783-810, https://www.robertriding.com/pdf/riding-fan2001.pdf; Feng, Chen, Li & Riding 2010, J. Paleontol. 84:569-587, https://www.robertriding.com/pdf/fengetal2010.pdf; Krainer, Vachard & Schaffhauser 2019, Palaeontologia Electronica 22.3.67, doi 10.26879/931; Schlagintweit & Bover-Arnal 2013, Facies 59:59-73, https://diposit.ub.edu/dspace/handle/2445/160981.
## 11 Data problems
- FORM: "Mat" is painted on water tiles; suggest Coralline so the 3D nodules show. The description reads it as mats/crusts ("no one is sure"); Schlagintweit & Bover-Arnal 2013 say the true Bacinella is a boring alga. Coordinator.
## Model log
- Before: shared form shape (Mat); specimen 4854, tile 340.
- After (batch 9 r12): specimen 28422, tile 340. Verdict capped at "improved" (only fossil references). Unverified in-game.

## Form fix (coordinator)
form Mat -> Coralline: "Mat" is painted into water-bed floors, so the nodules never showed on tiles. Tile now draws them in 3D (8.1k tris).

## Group fix (coordinator)
Alga -> Green alga: a boring (euendolithic) ulvophycean green alga per Schlagintweit et al. 2010 and Schlagintweit & Bover-Arnal 2013 (Facies 59). Description updated.
