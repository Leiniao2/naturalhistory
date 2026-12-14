# Pterodactylus antiquus (Pterodactylus)

1. **Identity**: *Pterodactylus antiquus* (Soemmerring 1812), basal pterodactyloid (Euctenochasmatia). First pterosaur described (Collini 1784 specimen, named 1809/1812). Living look-alike: none (bat/heron mix).
2. **Age**: early Tithonian, Late Jurassic, 150.8-148.5 Ma, Solnhofen limestone, Bavaria (Wikipedia). Game Jurassic: OK.
3. **Size**: wingspan of the only adult ~1.04 m (Wikipedia; Vidovic & Martill 2014); most specimens juveniles 0.2-0.5 m span. sizeCm 100 (span): OK.
4. **Sexes/stages**: no clear dimorphism; adult modelled with the soft-tissue crest (BMMS 7: bony base 47.5 mm long, soft crest + occipital lappet).
5. **Body plan** (fossils refs, lateral skeletal Eichstaett/Pterosaurs book):
   - skull long, low, narrow, ~as long as the neck; ~90 small conical teeth at the front of the jaws;
   - neck long (elongate cervicals), body compact, tail a tiny stub;
   - hind legs long and slender; brachiopatagium to the ankle; propatagium in front of the forearm;
   - wing: wrist the most forward point at ~1/3 span, the wing finger swept back to a pointed tip, chord narrowing outboard (model chord 0.29 root -> 0.13 at 60% -> 0.03 tip).
6. **Surface**: pycnofibres on body/neck (Solnhofen and Chinese pterosaurs), membrane with actinofibrils (colour streaks, normal map).
7. **Colour**: unknown (inferred grey-brown, pale belly, red-brown crest).
8. **Posture/movement**: flapping/soaring flier, shoreline forager; mapStyle Soar, wingBeat 2.5: OK.
9. **Ecology**: small fish and invertebrates around Solnhofen lagoons.
10. **References**: commons Pterodactylus_antiquus_Eichstaett (Museo Civico) lateral skeleton (best side); holotype specimen (dorsal-ish, articulated); WDC slabs, AMNH, Painten fossils (various angles); "Pterosaurs: Flight in the Age of Dinosaurs" exhibit specimens; en.wikipedia.org/wiki/Pterodactylus. No life restorations fetched (Commons 429s); no front or top view in life: wing outline from rhamphorhynchid/pterodactyloid membrane conventions (Elgin et al. 2011).
11. **Data problems**: none found.

## Model log
r0: membrane built by a custom loft with a near-straight trailing edge from ankle to tip (trapezoid panel), tips curled up 0.08 span, script ignored --out/--views/--quality (own main()). r2: membrane via nh_cre_core.membrane with a trailing edge curving in from the ankle and narrowing to the tip; tip curl 0.03; main() -> nh.run so --bake/--out/--views/--quality work. Good.
