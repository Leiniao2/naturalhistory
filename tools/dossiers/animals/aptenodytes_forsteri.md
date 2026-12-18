# Aptenodytes forsteri — emperor penguin

1. **Identity**: largest living penguin (Sphenisciformes: Spheniscidae), Antarctic sea-ice breeder. Look-alike: king penguin.
2. **Age**: living; Aptenodytes fossils from the Pliocene, the species Pleistocene-Recent. Game firstAge Quaternary fits.
3. **Size**: standing height 1.0-1.3 m, mass 22-45 kg; bill (culmen) ~8 cm; flipper ~30-35 cm (Wikipedia "Emperor penguin", ADW). sizeCm 120 fits.
4. **Sexes, life stages**: sexes alike (male slightly larger). **Chick very different**: silver-grey down with a black head and white face mask (refs 04, 06 of refs_aptenodytes_forsteri_common). Not yet modelled as a form (chicks do not swim; the map model swims) -> missing form.
5. **Body plan** (porpoising photo w_birds/refs_aptenodytes_forsteri2/01 side-three-quarter, 03/05 standing side, 06 head close-up front-three-quarter; 04 group front):
   - swimming torpedo, length (bill tip to tail) : max depth ~3.3 (model 1.18/0.35 = 3.4);
   - small head, depth ~0.4 of body depth (model 0.145/0.36 = 0.40), no neck waist: head, neck and body one smooth taper;
   - forehead slopes straight into the culmen; bill long, slender, slightly decurved, ~0.1 of length (model 0.13 incl. gape);
   - flippers stiff, narrow, swept, ~0.25 of length (model 0.30/1.18); short stiff tail; feet trail behind under the tail.
6. **Surface**: short dense feathers, smooth; normal map only.
7. **Colour** (known): blue-black head, chin and back, slate-grey back sheen; white belly with a pale-yellow wash on the upper breast; golden-orange comma-shaped ear patch behind the eye running down the neck side; pink-orange plate on the lower mandible; black feet; dark-brown eye.
8. **Movement**: mapStyle Swim, colonySize 4: fine (dives, porpoises; huddles on the ice).
9. **Ecology**: fish, squid, krill; breeds in winter on fast ice.
10. **References**: w_birds/refs_aptenodytes_forsteri2/01 (porpoising, side/three-quarter), refs_aptenodytes_forsteri_common/03 (standing side), 05 (standing three-quarter, Adelie Land), 06 (head close-ups, front three-quarter), 04 (group front with chicks). No top view of a swimming bird: inferred from the side and front.
11. **Data problems**: none.

## Model rounds (2026-12-17, worker birds2)
- **r1** (10.2k tris): ellipsoid ball head on a faceted 18-sided tube, stick bill, rectangular yellow ear block, white chin.
- **r2**: rebuilt as one lofted shell (kit.loft, 14 stations, bill base -> tail, 32 sides) fused with the tail; decurved lofted bill with keeled culmen and lower plate; eyes seated on the loft surface; make_wing airfoil flippers; trailing webbed feet.
- **r3**: black chin and throat, comma-shaped ear patch fading into the yellow breast, black tail; flippers thinner (root 0.026) and narrower. LOD0 11.7k tris. Side, front, quarter and top checked against the photos. Missing form: chick. Unverified in-game.
