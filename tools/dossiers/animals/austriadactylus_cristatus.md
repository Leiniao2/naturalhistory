# Austriadactylus cristatus — dossier

## 1. Identity
Austriadactylus cristatus Dalla Vecchia, Wild, Hopf & Reitner 2002. Early non-pterodactyloid pterosaur
(Eopterosauria / near Eudimorphodon). Closest look-alike: Eudimorphodon, Rhamphorhynchus (long-tailed "rhamphorhynchoids").

## 2. Age
Middle Norian, Late Triassic, ~215 Ma (Seefeld Beds, Ankerschlag mine, Tyrol; referred skull from the Carnic Prealps, Italy) [Wikipedia; Dalla Vecchia 2002 JVP 22:196].
Game: Triassic–Triassic. OK.

## 3. Size
Wingspan ~120 cm (est.), skull 11 cm, crest up to 2 cm tall [Wikipedia, Dalla Vecchia et al. 2002].
Pterosaurs in species.json use wingspan as sizeCm (Rhamphorhynchus 120, Eudimorphodon 100): sizeCm 120 OK.

## 4. Sexes and life stages
Single crushed holotype (SMNS 56342) + one skull; no known dimorphism. Model: adult.

## 5. Body plan and proportions
- Skull 11 cm = 0.09 of wingspan; long, low, with large nares and antorbital fenestra; model skull 0.155 of span 1.70 = 0.09.
- Crest: thin bony premaxillary crest along the snout, tallest towards the snout tip ("widened as it descended towards the snout"), up to 2 cm = 0.18 skull length.
- Teeth heterodont: ~74 in all; five large recurved fangs at the front of the upper jaw, most others small, tri-cuspid.
- Neck short; trunk compact; wings on elongated 4th finger, membrane to ankle; three small clawed fingers at the wrist.
- Tail long (Eudimorphodon-like; ~0.3 of span) and FLEXIBLE: the caudal series lacks the rod-like bundle of elongate zygapophyses/chevrons of Jurassic long-tailed pterosaurs [Dalla Vecchia 2002 review; Wikipedia].
- Wing planform inferred from Eudimorphodon/Rhamphorhynchus: wrist most forward, wing finger swept back, concave trailing edge; span/length ~1.45 in model (Eudimorphodon ~1.6).

## 6. Surface
Pycnofibre fuzz (inferred from other pterosaurs; normal map). Membrane thin with aerofoil leading edge (geometry).

## 7. Colour
Unknown. Grey-brown body, pale throat/belly, brown membranes with dark leading edge, red crest and small tail vane — all inferred/speculative (restorations by Tamura show striped body).

## 8. Posture and movement
Active flapping flier; map mapStyle Soar, wingBeat 3, wingRoot 0.12 — consistent with a small flapping pterosaur. Model in flight pose, wings spread with slight dihedral, legs trailing.

## 9. Physiology and ecology
Coastal/lagoonal Norian carbonate platform; fish and small prey (fangs + cusped teeth). Likely endothermic, furry.

## 10. References
- Commons Austriadactylus_restoration.jpg — side/three-quarter life restoration (perched, wings folded) (Wikipedia).
- Commons Austriadactylus_cristatus_skull_and_lower_jaw_from_Carnic_Prealps.jpg — skull photo + line drawings, lateral (crest, fangs).
- Commons Eopterosaurs.jpg — palaeoart of Triassic pterosaurs in flight (quarter/side flight views; second artist).
- Commons Austriadactylus.jpg — holotype slab + interpretive drawing (skeleton).
- Rhamphorhynchus/Eudimorphodon wing planforms for the top view. No true top view of Austriadactylus found; inferred.
- https://en.wikipedia.org/wiki/Austriadactylus ; https://dipbsf.uninsubria.it/paleo/dvecchia.htm (Triassic pterosaur review).

## 11. Data problems
- Description said "long, stiff tail": the tail lacks the stiffening rods (Dalla Vecchia) -> fixed to "long, flexible tail" in species.json and all 9 Localization files.
- sizeCm (wingspan convention), ages, map fields OK.
- 2026-12-13: black crest/vane check. The new FBX (15:45 export) has 0 degenerate uv0 (MikkTSpace) tangents on all 7636 faces, incl. 208 red crest/vane faces and 858 +-X-facing faces. The black parts seen in Unity were the old, not yet reimported export.
