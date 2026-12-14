# Pentacrinites fossilis (pentacrinites_fossilis)

Model not yet through the model-iterate loop; this file holds data notes only.

## Classification note (2026-12-13)
- Group "Echinoderm" -> "Crinoid". Prey lists of contemporaneous predators that took it under the old group were given the new token (prey_tool apply).

## Model-iterate pass (2026-12-13)
1. **Identity**: Pentacrinites fossilis, Pentacrinitidae, Isocrinida (Crinoid). Pseudoplanktonic sea lily hanging from driftwood. Living look-alike: isocrinid sea lilies / feather stars (Comatulida).
2. **Age**: Hettangian-Bathonian (Wikipedia); P. fossilis Sinemurian of Dorset (~195 Ma). Game Jurassic-Jurassic: OK.
3. **Size**: no figures in Wikipedia; Simms 1986 (Palaeontology 29:475) describes short stems with abundant long cirri and large, densely branched crowns. Game sizeCm 60 (colony span) kept; no clear source to change it.
4. **Sexes/stages**: none visible. Adults modelled.
5. **Body plan**: pentagonal/stellate stem, nodals with whorls of 5 long unbranched cirri, longest distally; very small cup; 5 primary arms dividing into >50 branches with thin pinnules (Wikipedia). Crown dense, bushy, bell/feather-duster when hanging (fossil slabs refs 02, 04-07; hanging-from-wood slab ref 08 = Seirocrinus/Pentacrinus subangularis, same lifestyle).
6. **Surface**: calcite plates (columnals) - normal map; arms and pinnules geometry.
7. **Colour**: unknown (inferred): buff stems, reddish arms with pale tips, after living isocrinids.
8. **Posture**: hanging stem-up from floating wood; mapStyle Drift, colonySize 2 fits.
9. **Ecology**: passive suspension feeder, pinnules with tube feet.
10. **References** (Commons): 04 Pentacrinites_1.JPG (museum slab, side); 06/07 Tu - Pentacrinites dichotomus (crowns, front); 08 Pentacrinus_subangularis_8745 (Holzmaden colony hanging from driftwood, three-quarter of lifestyle); 02 Pentacrinites crinoid fossil arms (arm branching, top-ish); 03 stem with cirri; skeleton: 19th-c. plates (An introduction to geology; Pictorial atlas of fossil remains). No true top view of a living-pose crown found: inferred radial 5-fold from the cup. Text: https://en.wikipedia.org/wiki/Pentacrinites ; Simms 1986 https://palass.org/publications/palaeontology-journal/archive/29/3/article_pp475-493
11. **Data problems**: none found.

### Model result
r0: 7 crinoids, broom-like crowns of 10 bare sticks with sparse spikes, few short cirri - did not read as bushy feathery crinoids. r3: 5 crinoids, shorter stems (0.22-0.38) with dense nodal whorls of 5 curved cirri (7.5 -> 3.5 cm, longer toward attachment), cup, 5 arms -> 10 -> 20 feathery branches (pinnule fringes as aerofoil ribbons with serrated edges) forming a bell. Tris 7.5k -> 16.4k.
