# Ichthyornis dispar (dossier)

1. **Identity**: *Ichthyornis dispar* Marsh, 1872; Ichthyornithes, toothed ornithurine bird close to crown birds
   (Avialan in game). Look-alike: tern/small gull with a long, toothed, albatross-like beak.
2. **Age**: ~93-83.5 Ma (Turonian-Campanian), Niobrara Fm., Greenhorn Fm., Pierre Shale; Kansas, Texas, Alberta,
   Saskatchewan etc. (Wikipedia). Game Cretaceous-Cretaceous OK. Description "95-83 Ma" close enough (kept).
3. **Size**: body ~24 cm (pigeon-sized; Wikipedia); skeletal wingspan ~43 cm, feathered wingspan ~60 cm
   (Field et al. 2018, Nature, press coverage: "size of a tern, 60 cm wingspan"). Mass not given.
   **sizeCm 30 -> 60** (wingspan rule for spread-winged birds). Description "about 30 cm long" -> "about 24 cm long".
4. **Sexes**: unknown; size variation among specimens.
5. **Body plan**: very large skull with long, pointed beak (skull roughly as long as the torso in the 2018 composite
   skeletal, refs/01); toothless hooked beak tip (horny, albatross-like) and small recurved teeth along mid-jaw; deep
   keel, long narrow wings, short pygostyle tail; short legs with webbed? (unknown) feet tucked in flight.
6. **Surface**: feathers; flight feathers modelled as separate primaries + secondary fan (geometry).
7. **Colour**: unknown (inferred seabird countershading: white below/head, grey mantle, dark primaries; one
   restoration (refs/06) shows a black cap - not adopted).
8. **Posture/movement**: strong flapping/soaring flier, plunge-diver for fish. mapStyle Soar, wingBeat 3 OK.
9. **Ecology**: marine piscivore over the Western Interior Seaway; colonies.
10. **References** ($S/ichthyornis_dispar/refs): 01 composite skeletal (Field et al. 2018; side); 08 Marsh 1880
    skeleton (side, independent source); 04/07 mounted skull+neck (three-quarter); 05 mount (front/three-quarter);
    06 life restoration (side); 02 restoration with Clidastes (flying, front/underside); 03 size chart dorsal
    silhouettes (top). No true dorsal photo; top inferred from silhouette + tern.
11. **Data problems**: sizeCm 30 -> 60 (fixed, wingspan); description body length 30 -> 24 cm (fixed en + 9 langs,
    prompts.json, newspecies copies). Ages fine.

## Model notes (2026-12-13)
r0: slab wing (single flat sheet), short beak, dark goggle smudge. r3: secondary feather fan + 9 separate primaries
closed into a pointed tern tip; longer skull (beak tip extended 0.385 -> 0.425), 7 teeth pairs mid-jaw, smudge removed,
tail fan + tucked legs/toes. Span/length 2.20 -> 2.20 (model incl. long beak); 10652 -> 11036 tris.
