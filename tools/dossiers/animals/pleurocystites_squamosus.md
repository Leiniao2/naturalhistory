# Pleurocystites squamosus - dossier

1. **Identity**: Pleurocystites squamosus Billings, pleurocystitid rhombiferan "cystoid" (Glyptocystitida), free-living, recumbent on the sea floor. Living look-alike: none.
2. **Age**: Late Ordovician (Sandbian-Katian; Trenton Gp, Ontario/New York; Britain), ~455-450 Ma. Game Ordovician: OK.
3. **Size**: theca ~1.5-3 cm long; stem ~2-2.5x theca length; brachioles ~1.2-1.5x theca (ref 01, ref 02). sizeCm 3 = theca-scale; whole animal with stem ~8 cm (open question, not changed).
4. **Sexes/stages**: none known.
5. **Body plan**: flattened oval theca (width/length ~0.7-0.75, thickness ~1/3 width), oral end narrower; one face with large plates bordered by a marginal frame, other with many small plates (Haeckel 2a/2b); three pore rhombs on the plated side; two long, slender, uniserial-biserial brachioles from the oral end reaching forward; stem inserted at the broad aboral end: proximal third wide with telescoping rings, distal part long and thin, flexible (often curved/coiled).
6. **Surface**: plate sutures and rhomb slits (colour), stem rings and brachiole joints (geometry segments).
7. **Colour**: fossils pale grey/cream; life colour unknown (cream-tan inferred).
8. **Posture/movement**: lay flat on the substrate, possibly moved by stem flexing; map Swim (crawler) style kept.
9. **Ecology**: suspension feeder with brachioles; rhombs respiratory.
10. **References** (Commons): 01 "Pleurocystites squamosus.jpg" (fossil, top view, stem + brachioles) - best; 02/03 Haeckel Kunstformen "Amphoridea" fig 2a/2b (Pleurocystites, both faces, top views; second source); 04 full Haeckel plate. Side view inferred (flattened theca, recumbent, from fossil relief and Haeckel outline).
11. **Data problems**: sizeCm 3 likely refers to the theca; the model (theca+stem+brachioles) is ~4x the theca length, so on the map the theca draws ~0.8 cm. Left for the user (open question).

## Map size check (2026-12-13, coordinator)
The game scales the model by MeshSpan = longest side x body share (ModelVisibility.Body: middle 80% of surface area per axis, /0.8). The stored share 0.62 is from the old model; on the new FBX the same algorithm gives 0.408, so MeshSpan = 0.408 x 3.41 = 1.39 units, while the theca is 0.80 units. The thick proximal stem and brachiole bases count as body, so with sizeCm 3 the theca would draw ~1.7 cm. sizeCm 3 -> 5 so the theca draws at ~3 cm (5 x 0.80/1.39 = 2.9). The description ("a few centimetres long") still fits. The share refreshes on the next Unity Model Visibility scan.
Reverted (coordinator): sizeCm stays 3 (real typical size; it also drives combat and the encyclopedia). The small on-map theca is a map-code issue, see tools/dossiers/notes/map_size_body_share.md.
