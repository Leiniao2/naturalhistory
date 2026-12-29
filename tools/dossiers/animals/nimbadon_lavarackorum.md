# Nimbadon lavarackorum (Nimbadon)

## 1. Identity
- *Nimbadon lavarackorum* Hand et al. 1993; Diprotodontidae, Zygomaturinae; Vombatiformes.
- A ~70 kg arboreal diprotodontid: koala-like climber with wombat-like heavy body.
- Closest living look-alikes: koala (*Phascolarctos cinereus*, limbs, hands, climbing) and wombat (*Vombatus*, head and body bulk).

## 2. Age
- Middle Miocene, AL90 cave deposit, Riversleigh WHA, Queensland, ~15 Ma (Black et al. 2012). Genus range given by Wikipedia as ~25-12 Ma.
- Game: Neogene-Neogene. OK.

## 3. Size
- Mass ~70 kg (Black et al. 2012, PLoS ONE 7:e48213).
- Skull ~21 cm long, ~10.5 cm zygomatic breadth (measured on Black & Hand 2010 Am. Mus. Novit. 3678 fig., 5 cm scale bar).
- Head-body ~1.0 m (composite skeleton Fig. 1, 10 cm scale bar: skull 21 cm + presacral column ~64 cm + pelvis). Tail a short stub.
- Game sizeCm 100: OK.

## 4. Sexes and life stages
- No documented dimorphism. Mass death assemblage includes pouch young and juveniles (Black et al. 2010 JVP cranial ontogeny). Model = adult.

## 5. Body plan and proportions (skeleton Fig. 1; indices from Black et al. 2012)
- Forelimb index (humerus+radius / vertebral column) 59.1, hindlimb index 49.8, intermembral 118.6: forelimbs long and powerful, hindlimbs proportionately shortened -> back highest at shoulders, sloping to a low rump.
- Shoulder-hip distance ~51 cm; forelimb ~38 cm + large manus.
- Belly clearance in a walking pose ~0.3-0.35 of height (koala-like, inferred).
- Head ~0.22-0.25 of head-body length; broad zygomatic arches (skull W/L ~0.5), narrow rostrum with an "anteriorly bulbous snout" (Black et al. 2012).
- Neck short; head carried near back level.
- Plantigrade; manus large with semi-opposable digit I; unguals ~4 cm + >=30% keratin sheath: very large recurved, laterally compressed claws. Pes grasping.
- Eyes small, lateral; ears round, koala/wombat-like (inferred from restoration).
- Tail very short (stub of ~15 small caudals).

## 6. Surface
- Dense fur (inferred). Geometry: bulky limbs, claws. Normal map: fur.

## 7. Colour (inferred; Schouten 2012 restoration)
- Rufous to dark brown coat, darker back/flanks and face, cream chest and belly, dark hands/feet, black nose pad, dark claws.

## 8. Posture and movement
- Arboreal climber, branch-hugging, probably suspensory (Black et al. 2012); slow quadrupedal walk on ground. Family groups (AL90). mapStyle Ground, mapLegs 2, mapHip 0.33 (model ~0.35): OK.

## 9. Physiology and ecology
- Herbivore of Miocene rainforest; originally interpreted as browser/folivore, later isotope work suggests C3 fruit eating (Wikipedia summary).

## 10. References
1. Composite skeleton, lateral (side) - Black et al. 2012 PLoS ONE Fig. 1 (Wikimedia, CC BY) - https://pmc.ncbi.nlm.nih.gov/articles/PMC3504027
2. Life restoration, three-quarter/front (climbing) - Peter Schouten, in Black et al. 2012 Fig. 2.
3. Adult skulls, lateral and DORSAL - Black & Hand 2010, Am. Mus. Novit. 3678 (Zenodo 5358287, CC BY) - top view of head.
4. Koala walking, front/three-quarter (living relative for limbs, ears, face) - Wikimedia "Koala in Zoo Duisburg".
- No whole-body top view and no head-on photo of a reconstruction found (searched Wikimedia, PMC figures, news pages); top/front inferred from the skull dorsal view, the skeleton and koala/wombat.

## 11. Data problems
- None clear-cut. Description says it browsed leaves; later isotope work suggests fruit too - disputed, left as is.

- User decision (2026-12-13): diet wording (leaf browser vs isotope evidence for fruit) is disputed; text kept as is.

## Face (mammal face rework, 2026-12-14)
- Refs: front = common wombat, Maria Island (Wikimedia, CC BY-SA 3.0) and "A beautiful Face, Australia Zoo" (CC BY-SA 2.0); side = Schouten's restoration (Black et al. 2012 Fig. 2) and a juvenile common wombat, Maria Island (CC BY-SA 4.0); skulls as in section 10.
- Landmarks: deep head with broad zygomatic cheeks (half-width ~0.47 head lengths), rostrum narrowing in front of the orbit and swelling into a bulbous snout; big bare black wombat-type nose pad with comma nostrils over a furred upper lip; small dark-amber eye at mid-side (t ~0.52), under a low brow; mouth line low on the muzzle; rounded, cupped ears with pale insides at the top back corners; blackish-brown face mask darkest over the muzzle (Schouten).
- Model: head rebuilt as one lofted skull-and-muzzle shape (the diprotodon_optatum.py approach), head_len 0.25 -> 0.27, face sculpted after fusing (pad, nostrils, philtrum, lips, sockets, brow, cheek arch, jaw edge), head faces split once for detail and decimated on their own budget (body 7.8k, head 4.6k). LOD0 10.7k -> 15.4k tris. Face scores 2 front and side.

## Re-audit 2026-12-28 (batch 18)
- Refs (Wikipedia media lists): Composite Nimbadon skeleton AL90 (Black et al. 2012, SIDE), Schouten restoration mother +
  juvenile (3-4, climbing), Koala_climbing_tree.jpg and iNat common wombat photos (FACE analogues). No top view.
- Found: back nearly level in the side render although the limb indices (FI 59 vs HI 50) give a back clearly highest at
  the shoulders.
- Changes: leg_f 0.34 -> 0.36, leg_h 0.26 -> 0.23 (shoulder-to-rump slope like the skeleton). mapHip 0.33 = model
  (0.33). Tris 15.4k (same). Face unchanged (bulbous dark-nosed wombat/koala face, scored 1-2: reads a little bear-like).
