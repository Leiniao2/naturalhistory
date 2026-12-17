# Gryphaea arcuata (gryphaea_arcuata)

Model not yet through the model-iterate loop; this file holds data notes only.

## Classification note (2026-12-13)
- Group "Early bivalve" -> "Oyster" (Gryphaeidae, Ostreida). Prey lists of contemporaneous predators that took it under the old group were given the new token (prey_tool apply).

## Dossier (model-iterate, 2026-12-14)
1. **Identity**: Gryphaea arcuata Lamarck 1801, "Devil's toenail"; Gryphaeidae, Ostreida (oyster). Free-lying (recliner) oyster.
2. **Age**: Hettangian-Sinemurian, Early Jurassic (~200-190 Ma), Blue Lias of England/France (Wikipedia "Gryphaea"; PBDB). Game Jurassic-Jurassic: OK.
3. **Size**: 5-10 cm long (Wikipedia; Commons specimens with labels 5-8 cm). Game sizeCm 8: OK.
4. **Sexes**: none visible; adult.
5. **Body plan** (Commons multiview "Gryphaea_arcuata_01", France 1-5 series, Lyme Regis specimens):
   - left valve thick, deeply convex, strongly incurved: the umbo coils ~3/4-1 turn and hooks over the hinge; shell height ~0.5-0.6 of length.
   - outline of the commissure elongate oval, width ~0.6-0.7 of length, with a weak posterior radial sulcus.
   - right valve small, flat to slightly concave, sitting inside the mouth of the left valve like a lid.
   - surface: coarse concentric growth lamellae; no radial ribs.
6. **Surface**: lamellae in geometry (stepped growth rings), shell detail bake.
7. **Colour**: fossils grey/buff-brown; living colour inferred grey-buff, lid darker.
8. **Posture**: lay free on soft mud on its convex left valve, commissure tilted up (Hallam's recliner model). mapStyle Fixed, colony 3: OK.
9. **Ecology**: filter feeder.
10. **References** (Commons): Gryphaea_Fossil.jpg (side curl), Gryphaea_arcuata_01.jpg (multiview: side, front, back, lid), Gryphaea_arcuata_Lamarck,_1801_(France)_1-5.JPG (side, top, interior), Gryphaea arcuata Blue Lias Lyme Regis 15206675956 / 15043126208 (three-quarter, in matrix), Gryphaea_arcuata_98234.jpg. Wikipedia https://en.wikipedia.org/wiki/Gryphaea.
11. **Data problems**: none (group Oyster already fixed 2026-12-13).

## Model log (2026-12-14)
- r0 (11.7k): an ellipsoid blob with a tube "horn" fused on top and a flat disc lid floating above it: not a Gryphaea from any view.
- r1-r3: rebuilt as Raup's coiled cone: the commissure oval (L 0.62, W 0.38) swept 1.6 pi about the hinge axis, shrinking to 0.17 at the beak (exp. coiling), so the left valve curls under and its beak hooks over the hinge; stepped growth lamellae (26 steps); rim plus sunken right-valve lid; shell tilted 24 deg (recliner pose).
- r4 (17.7k, three shells): commissure width 0.38 -> 0.44 (W/L 0.71). quality.json Gryphaea detail -> shell.
