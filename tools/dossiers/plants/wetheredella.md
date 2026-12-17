# Wetheredella, plant id `wetheredella`

Game data: Problematicum, now Ordovician-Devonian (was Silurian-Devonian), form Calcareous, size 0.8, layer under, terrain Seabed.
Builder: UW9Crust (shell + small crust tubes) in PlantShapesUnder.cs (batch 9 block). Known only from fossils (thin sections and slabs), so the reference images are paper plates and specimen photos.

## 1 Identity
- Wetheredella Wood 1948: debated; read as a foraminifer, a cyanobacterium or an Algospongia (Vachard & Cozar 2010); possibly a junior synonym of Allonema. Game Problematicum: OK.
## 2 Age
- Very rare Cambrian (Botoman) to Carboniferous; common Ordovician-Silurian (Riding 2001; Feng 2010; Liu et al. 2016a). FIXED: first age Sil -> Ord. The Cambrian records are too rare to start the range there. (PBDB https://paleobiodb.org/data1.2/taxa/single.json?name=Wetheredella&show=app)
## 3 Size
- Tubes 45-243 um high, up to 750 um wide.
## 5 Form
- Encrusting tubes, half-moon to kidney-shaped in section, forming thin crusts on shells and corals.
## 7 Colour
- Fossil.
## Map scale (what is drawn; known vs inferred)
- A pale ribbed brachiopod valve crusted by patches of small, flattened, winding tubes.
- Known: the growth form, branching or chamber shape and the proportions, all from thin sections. Inferred: the 3D shape from 2D sections, the living colour, the magnification (sub-mm structures drawn at clump size) and the host rock (generic pale reef limestone, shell or pebble).
## 10 References
- refs9w_wetheredella/wetheredella_rothpletzella_ordovician_tarim_liu2016_fig9.jpg (E-F)
- refs9w_wetheredella/wetheredella_rothpletzella_devonian_feng2010_fig13.jpg
- Sources: JM 2026 = J. Micropalaeontology 45:513 (2026), https://jm.copernicus.org/articles/45/513/2026/ (CC BY); Liu et al. 2016a, J. Syst. Palaeontol. 14:183-210, https://www.robertriding.com/pdf/liu-etal-2016-tarim.pdf; Liu, Wu, Jiang & Riding 2016b, Palaeo3 448:371-381, https://www.robertriding.com/pdf/liu-etal-2016-rivularia.pdf; Riding 2001, in Zhuravlev & Riding (eds) Ecology of the Cambrian Radiation, fig. 20.1, https://www.robertriding.com/pdf/riding2001.pdf; Riding & Fan 2001, Palaeontology 44:783-810, https://www.robertriding.com/pdf/riding-fan2001.pdf; Feng, Chen, Li & Riding 2010, J. Paleontol. 84:569-587, https://www.robertriding.com/pdf/fengetal2010.pdf; Krainer, Vachard & Schaffhauser 2019, Palaeontologia Electronica 22.3.67, doi 10.26879/931; Schlagintweit & Bover-Arnal 2013, Facies 59:59-73, https://diposit.ub.edu/dspace/handle/2445/160981.
## 11 Data problems
- firstAge -> Ordovician (plants.py + description + 9 translations).
## Model log
- Before: shared form shape (Calcareous fingers); specimen 7454, tile 66760.
- After (batch 9 r12): specimen 35766, tile 11780. Verdict capped at "improved" (only fossil references). Unverified in-game.
