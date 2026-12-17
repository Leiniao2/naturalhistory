# Rothpletzella, plant id `rothpletzella`

Game data: Calcimicrobe, now Ordovician-Devonian (was Silurian-Devonian), form Mat, size 1.0, layer under, terrain Seabed.
Builder: UW9Crust (nodules, skin Laminae; one broken open) in PlantShapesUnder.cs (batch 9 block). Known only from fossils (thin sections and slabs), so the reference images are paper plates and specimen photos.

## 1 Identity
- Rothpletzella Wood 1948: microproblematicum, maybe a cyanobacterium (Liu et al. 2016a). Game Calcimicrobe: OK.
## 2 Age
- Middle and Late Ordovician of Tarim, including R. longita (Riding & Fan 2001; Liu et al. 2016a), to Devonian (Feng 2010). Wikipedia gives a range to the Jurassic. FIXED: first age Sil -> Ord. (PBDB https://paleobiodb.org/data1.2/taxa/single.json?name=Rothpletzella&show=app)
## 3 Size
- Tube height 31-105 um. Masses about 1 mm. Oncoids mm to cm.
## 5 Form
- Sheets of prostrate, bifurcating tubes, "like strings of beads" in section, wrapping grains into wavy, layered crusts and oncoids. Often intergrown with Wetheredella (the old "Sphaerocodium").
## 7 Colour
- Fossil buff-grey.
## Map scale (what is drawn; known vs inferred)
- Buff oncoid nodules with wavy layer contours. Close up, one is broken open to show crinkled concentric laminae round a shell nucleus.
- Known: the growth form, branching or chamber shape and the proportions, all from thin sections. Inferred: the 3D shape from 2D sections, the living colour, the magnification (sub-mm structures drawn at clump size) and the host rock (generic pale reef limestone, shell or pebble).
## 10 References
- refs9w_rothpletzella/rothpletzella_wetheredella_ordovician_tarim_liu2016_fig9.jpg (G-H)
- refs9w_rothpletzella/rothpletzella_devonian_feng2010_fig13.jpg
- Sources: JM 2026 = J. Micropalaeontology 45:513 (2026), https://jm.copernicus.org/articles/45/513/2026/ (CC BY); Liu et al. 2016a, J. Syst. Palaeontol. 14:183-210, https://www.robertriding.com/pdf/liu-etal-2016-tarim.pdf; Liu, Wu, Jiang & Riding 2016b, Palaeo3 448:371-381, https://www.robertriding.com/pdf/liu-etal-2016-rivularia.pdf; Riding 2001, in Zhuravlev & Riding (eds) Ecology of the Cambrian Radiation, fig. 20.1, https://www.robertriding.com/pdf/riding2001.pdf; Riding & Fan 2001, Palaeontology 44:783-810, https://www.robertriding.com/pdf/riding-fan2001.pdf; Feng, Chen, Li & Riding 2010, J. Paleontol. 84:569-587, https://www.robertriding.com/pdf/fengetal2010.pdf; Krainer, Vachard & Schaffhauser 2019, Palaeontologia Electronica 22.3.67, doi 10.26879/931; Schlagintweit & Bover-Arnal 2013, Facies 59:59-73, https://diposit.ub.edu/dspace/handle/2445/160981.
## 11 Data problems
- firstAge -> Ordovician (plants.py + description + 9 translations). FORM: "Mat" is painted into the floor on water tiles, so the 3D nodules show only in the encyclopedia: suggest form Coralline (or Calcareous).
## Model log
- Before: shared form shape (Mat); specimen 4854, tile 680.
- After (batch 9 r12): specimen 10098, tile 680. Verdict capped at "improved" (only fossil references). Unverified in-game.

## Form fix (coordinator)
form Mat -> Coralline: "Mat" is painted into water-bed floors, so the nodules never showed on tiles. Tile now draws them in 3D (6.2k tris).
