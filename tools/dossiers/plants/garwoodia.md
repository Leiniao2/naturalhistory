# Garwoodia, plant id `garwoodia`

Game data: Calcimicrobe, now Ordovician-Jurassic (was Ordovician-Carboniferous), form Tuft, size 0.9, layer under, terrain Seabed.
Builder: UW9Bush (thin, long tubes on a shell) in PlantShapesUnder.cs (batch 9 block). Known only from fossils (thin sections and slabs), so the reference images are paper plates and specimen photos.

## 1 Identity
- Garwoodia Wood 1941: affinity uncertain (cyanobacterium or green alga) (Liu et al. 2016b; Feng 2010). Game Calcimicrobe: acceptable.
## 2 Age
- Ordovician (Tarim) to Late Jurassic (Liu et al. 2016b, citing Flugel 1979). Lower Permian record (Krainer et al. 2019 fig. 12.5). PBDB 458-121 Ma. FIXED: last age Car -> Jur. (PBDB https://paleobiodb.org/data1.2/taxa/single.json?name=Garwoodia&show=app)
## 3 Size
- Thallus about 1.5 mm; filaments about 30 um wide, branching at up to 90 degrees.
## 5 Form
- Bushy tufts and crusts of fine, repeatedly forking radiating filaments, coating shells and pebbles.
## 7 Colour
- Pale (fossil).
## Map scale (what is drawn; known vs inferred)
- Loose, fine tufts of long thin forking tubes rising from a pebble or shell.
- Known: the growth form, branching or chamber shape and the proportions, all from thin sections. Inferred: the 3D shape from 2D sections, the living colour, the magnification (sub-mm structures drawn at clump size) and the host rock (generic pale reef limestone, shell or pebble).
## 10 References
- refs9w_garwoodia/garwoodia_cayeuxia_hedstroemia_ordovician_liu2016_fig5.jpg (D, K)
- Sources: JM 2026 = J. Micropalaeontology 45:513 (2026), https://jm.copernicus.org/articles/45/513/2026/ (CC BY); Liu et al. 2016a, J. Syst. Palaeontol. 14:183-210, https://www.robertriding.com/pdf/liu-etal-2016-tarim.pdf; Liu, Wu, Jiang & Riding 2016b, Palaeo3 448:371-381, https://www.robertriding.com/pdf/liu-etal-2016-rivularia.pdf; Riding 2001, in Zhuravlev & Riding (eds) Ecology of the Cambrian Radiation, fig. 20.1, https://www.robertriding.com/pdf/riding2001.pdf; Riding & Fan 2001, Palaeontology 44:783-810, https://www.robertriding.com/pdf/riding-fan2001.pdf; Feng, Chen, Li & Riding 2010, J. Paleontol. 84:569-587, https://www.robertriding.com/pdf/fengetal2010.pdf; Krainer, Vachard & Schaffhauser 2019, Palaeontologia Electronica 22.3.67, doi 10.26879/931; Schlagintweit & Bover-Arnal 2013, Facies 59:59-73, https://diposit.ub.edu/dspace/handle/2445/160981.
## 11 Data problems
- lastAge Carboniferous -> Jurassic (plants.py + description + 9 translations).
## Model log
- Before: shared form shape (Tuft); specimen 3606, tile 31996.
- After (batch 9 r12): specimen 32154, tile 15708. Verdict capped at "improved" (only fossil references). Unverified in-game.
