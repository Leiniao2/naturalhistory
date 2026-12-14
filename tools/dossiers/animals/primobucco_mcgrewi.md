# Primobucco mcgrewi

## 1. Identity
- Primobucco mcgrewi Brodkorb 1970; Primobucconidae, Coraciiformes (stem rollers). First
  described as a puffbird from one wing; 12 more skeletons (Ksepka & Clarke 2010) showed it is
  an early roller. Look-alike: European roller (Coracias garrulus), smaller.

## 2. Age
- Early Eocene (Ypresian, ~52 Ma), Green River Formation, Wyoming (Wikipedia; Ksepka &
  Clarke 2010). Game Paleogene: OK.

## 3. Size
- Small roller, ~15-20 cm long (skeleton slabs; Ksepka & Clarke 2010). Game sizeCm 18: OK.
- Wingspan inferred from Coracias proportions (span/length ~1.8-1.9): model span/length 1.88.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions
- Large head, short neck, stout slightly hooked bill ~0.8 head length, broad rounded wings,
  fairly long square tail (~1/3 of length), short perching legs tucked in flight.
- Model r3: body 0.11 x 0.20, head r 0.045, bill 0.065, wing half-span 0.45 with chord 0.15-0.16
  and rounded tips, tail 0.16 long x 0.11 wide; wingRoot 0.055/0.45 = 0.12 (species.json OK).

## 6. Surface
- Feathers; wing/tail as thin aerofoil plates (nh_flight.make_wing), plumage in normal map.

## 7. Colour
- Unknown (inferred from Coracias): turquoise-green head, cinnamon back, lilac-blue underparts,
  turquoise coverts, dark blue flight feathers and tail.

## 8. Posture and movement
- Perch-and-pounce hunter, shown in flight. mapStyle Soar, wingBeat 4, mapAttack Dive: OK.

## 9. Physiology and ecology
- Insects and small animals; pollen in the gut of one specimen (foraged among flowering trees);
  relative P. frugilegus had seeds (Wikipedia) -> more omnivorous than modern rollers.

## 10. References
- https://en.wikipedia.org/wiki/Primobucco
- Ksepka & Clarke 2010, J. Vert. Paleontol. / Am. Mus. Novit. (skeletons, dorsal slabs)
- Coracias garrulus / C. caudatus in-flight photos (Commons) for top, front, three-quarter.
- Fossil slabs give the dorsal/ventral view only; no side view of Primobucco itself.

## 11. Data problems
- None.

## Model log
- 2026-12-13: nh_neo_soar flat slab wings (box panels, wavy trailing edge) and slab tail
  replaced by an own build: fused body/neck/head/bill, aerofoil rounded wings (nh_flight),
  thin square tail plate, roller colours. Tris 5336 -> ~5900.
