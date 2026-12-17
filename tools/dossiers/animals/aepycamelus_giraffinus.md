# Aepycamelus giraffinus (giraffe camel)

## 1. Identity
- *Aepycamelus giraffinus* (syn. *Alticamelus*, *Procamelus elrodi*), Camelidae, Camelinae (Aepycamelini).
- Humpless, very long-legged, long-necked browsing camel of the North American Miocene.
- Closest living look-alike: guanaco / llama (head, ears, feet, coat), with giraffe-like reach.

## 2. Age
- *A. giraffinus*: Barstovian (Middle Miocene, ~16-12 Ma); genus to Hemphillian/Blancan (~16-2 Ma or later per Wikipedia).
  PBDB genus record (taxa/single.json?name=Aepycamelus&show=app) gives first appearance from 23.04 Ma; ranges disagree, all Neogene.
- Game: firstAge Neogene, lastAge Neogene - OK.

## 3. Size
- Head top about 3 m above ground (Wikipedia, "Aepycamelus"). *A. major* (larger, later) ~1000 kg from humerus regression
  (MacFadden & Hulbert 1990, via Florida Museum page); metacarpal ~87 cm, metatarsal ~60 cm (FLMNH).
- *A. giraffinus* smaller than *A. major*; no reliable mass found (inferred several hundred kg).
- Game sizeCm 330 (nose-to-rump-ish length / head height scale); consistent with ~2.9-3 m head height. Not changed.
- Model: head top 2.86 m, length 2.76 m.

## 4. Sexes and life stages
- No known dimorphism in the fossils; modelled a generic adult.

## 5. Body plan and proportions (fractions of head-top height)
Measured on Heinrich Harder side restoration (Tierwanderungen in der Urwelt, fig. 14) and the N. Tamura life restoration (Wikipedia):

| ratio | Harder | Tamura | model r1 (old) | model final |
|---|---|---|---|---|
| withers height | 0.63 | 0.70 | 0.65 | 0.67 |
| belly (chest floor) height | 0.41 | 0.46 | 0.47 | 0.44 |
| trunk length (chest to rump) | 0.59 | 0.67 | ~0.38 | 0.66 |
| trunk depth | 0.22 | 0.24 | 0.17 | 0.24 |
| head length | 0.16 | 0.15 | 0.14 | 0.17 |

- Back nearly level (withers slightly higher than rump), no hump.
- Neck long (lengthened cervicals), rising ~55-65 deg, thick at the root, slight S toward the head.
- Head small relative to body, long llama-like, held near horizontal; short pointed ears.
- Legs stilt-like; elbow and knee (stifle) at the same level (Wikipedia); very long metapodials put carpus/hock low.
- Feet: digitigrade, two toes, cushioned pads like modern camels (Wikipedia), small nails.
- Tail thin, medium, hanging.

## 6. Surface
- Short fur (inferred), no geometry-level features; normal-map "skin" detail as for the other Neogene ungulates.

## 7. Colour (inferred)
- Tawny-fawn coat, rufous back, pale belly, inner legs and lower legs (guanaco pattern; Tamura restoration).

## 8. Posture and movement
- Walk/pace (camelids pace), not cursorial per Wikipedia; solitary or small groups browsing trees.
- mapStyle Ground, mapLegs 2, colonySize 2 OK. mapHip 0.46 -> 0.44 (new model belly 1.27 / height 2.86).

## 9. Physiology and ecology
- Herbivore browser, open woodland/savanna of Miocene North America.

## 10. References (viewpoints)
- Side: Heinrich Harder, "Alticamelus", Tierwanderungen in der Urwelt fig. 14 (Wikimedia Commons) - best side profile.
- Side/three-quarter: N. Tamura, "Aepycamelus_NT_small.jpg" (Wikimedia Commons).
- Head: R. B. Horsfall, "Procamelus elrodi" (= A. giraffinus) head and neck (Wikimedia Commons).
- Skeleton, oblique/three-quarter from front: AMNH mount "Aepycamelus giraffinus and Procamelus grandis" (Wikimedia Commons).
- Bones: Florida Museum display of A. major cannon bone and cervical vertebra (Wikimedia Commons; floridamuseum.ufl.edu page).
- Front-three-quarter (living relative): Guanaco, Leona Amarga (Wikimedia Commons, 3 photos).
- Top: no top view of Aepycamelus found (searched Wikimedia Commons and web). Only a distant aerial photo of dromedaries
  (Wikimedia Commons, "An aerial view of a group of camels on a road"); top outline inferred from camelids: narrow,
  long trunk, slightly wider at the ribs than the hips.
- https://en.wikipedia.org/wiki/Aepycamelus ; https://www.floridamuseum.ufl.edu/florida-vertebrate-fossils/species/aepycamelus-major/

## 11. Data problems
- mapHip 0.46 -> 0.44 to match the rebuilt model. No other data changes; description text is accurate.

## Face
Face rework (2026-12-14), against a head-on guanaco photo (Commons "Guanaco (4232012324)"), the guanaco profile
(Leona Amarga), Horsfall's *Procamelus elrodi* head and a llama close-up (Commons "Llama face closeup"). The old head was
the builder's tube snout: no brow, cheeks or lips, a blunt rounded end, beady eye under a flat lid bar, short ears and a
step where the neck stuck up behind the poll (face score 0-1). Now a custom lofted camelid head (head length 0.48 m):
depth 0.55 head length at the orbits, 0.32 mid-muzzle, 0.30 at the lips; forehead highest just behind the eyes with a
slight dish in front; skull 0.40 as wide as long across the bulging orbits, muzzle narrowing to 0.18 then swelling into
the lip pad; eyes (r 2.4 cm) a third of the way from the occiput, high, under a low bony rim; masseter cheeks over the
deep jaw angle; split upper lip (two lobes + cleft line), drooping rounded lower lip, gape to t~0.76; comma nostrils on
the top-front of the nose; leaf ears 0.19 m (0.4 head length), up and slightly out; smooth poll and throat latch into
the neck. Colour: grey-brown face and muzzle, whitish lips, chin and brow patch (guanaco pattern, inferred). Front and
side now score 2. LOD0 21000 -> 21196 tris. Ears are a little shorter than a guanaco's, following Horsfall.
