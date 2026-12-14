# Eudimorphodon ranzii — dossier

## 1. Identity
Eudimorphodon ranzii Zambelli 1973. Early non-pterodactyloid pterosaur (Eopterosauria, Campylognathoididae).
Small long-tailed flier with heterodont, multi-cusped teeth. Closest look-alikes: Austriadactylus, Carniadactylus,
Rhamphorhynchus; no living relative is close (wing membrane colours inferred from bats).

## 2. Age
Middle-late Norian, Late Triassic, ~219-210 Ma (Zorzino Limestone, Cene, Bergamo, northern Italy) [Wikipedia;
PBDB]. Game: Triassic–Triassic. OK. Description's "about 210 million years ago" is within the range.

## 3. Size
Wingspan ~100 cm (adult MCSNB 2888) [Wikipedia]; skull ~6 cm; mass well under 1 kg (Wikipedia's "no more than
10 kg" is an upper bound). Pterosaurs in species.json use wingspan as sizeCm: sizeCm 100 OK.
Juvenile wingspan ~24 cm (MCSNB 8950, now E. cromptonellus / separate genus).

## 4. Sexes and life stages
No known dimorphism. Model: adult in flight.

## 5. Body plan and proportions
- Skull ~6 cm = 0.06 of the wingspan; short, fairly deep at the orbit, triangular in side view, large orbit and
  antorbital fenestra, no crest (unlike Austriadactylus). Model: skull 0.105 on span 1.685 = 0.062.
- Teeth: ~110 in all; front 4 upper (2 per side) and 2 lower fangs, then 25 upper / 26 lower multi-cusped
  (3-5 cusps) cheek teeth; strongest occlusion among pterosaurs [Wikipedia]. Model: 2 fangs per side upper,
  1 per side lower, 9 small cusped teeth per row (3/5 cusps alternate).
- Neck short; trunk compact; three clawed fingers at the wrist; fourth (wing) finger long; membrane to ankle.
- Tail long (~half total length) and FLEXIBLE: lacks the long stiffening zygapophysis/chevron rods of Jurassic
  rhamphorhynchids [Wikipedia; Dalla Vecchia 2014 (scielo 0001-3765201520150307)]. Tail vane: not preserved;
  shown in restorations (speculative), modelled as a small diamond.
- Span : body length ~1.8-2 (restorations); model 1.80.

## 6. Surface
Pycnofibres (inferred from later pterosaurs) -> "skin" bake detail; membrane smooth with fine actinofibrils.

## 7. Colour
Unknown (inferred): grey-brown back, pale belly, faint dark tail rings, brown membranes with darker leading edge,
red-brown tail vane.

## 8. Posture and movement
Active flapping flier, probably caught fish over lagoons (Parapholidophorus scales in gut). Map: Soar, wingBeat 3,
wingRoot 0.12, colonySize 3 — fine.

## 9. Physiology and ecology
Piscivore/insectivore; coastal lagoon habitats (SaltWater, Wetland OK).

## 10. References
- Eudimorphodon_NT_small.jpg (N. Tamura restoration, side/quarter in flight) — best side view.
- Eudimorphodon_BW.jpg (pencil restoration, three-quarter from below/behind, wings raised).
- Eopterosaurs.jpg (group palaeoart, several eopterosaurs, quarter/top views of wings).
- Eudimorphodon.jpg (MCSNB 2888 fossil slab, Bergamo; skull with fangs and cusped teeth, lateral).
- No true front or top view found: top inferred from the spread-wing fossil slab and the Austriadactylus/
  Rhamphorhynchus planform (wrist the most forward point, swept wing finger, concave trailing edge to the ankle).
- Text: https://en.wikipedia.org/wiki/Eudimorphodon ; https://www.scielo.br/j/aabc/a/rdg4VQWGTH36SZXYtDCkBWt/

## 11. Data problems
- Description said "Like other early pterosaurs it had a long, stiffened tail" — wrong (flexible tail). Fixed in
  species.json + 9 localizations (2026-12-13).
- sizeCm (wingspan) 100 OK; ages OK; map fields OK.
