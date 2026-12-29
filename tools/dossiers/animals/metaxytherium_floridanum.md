# Metaxytherium floridanum (dossier)

## 1. Identity
- *Metaxytherium floridanum* Hay, 1922; Sirenia, Dugongidae, Halitheriinae. An extinct dugong-like sea cow.
- Closest living look-alike: the dugong (*Dugong dugon*): fluked tail, strongly down-turned muzzle.

## 2. Age
- Florida Museum / Wikipedia: late Barstovian to early Hemphillian, about 14-7 Ma (Middle-Late Miocene).
- PBDB: Serravallian (13.82 Ma) to Zanclean (genus-level records). Game: Neogene-Neogene. OK.

## 3. Size
- About 3-3.5 m long, from several complete Florida skeletons (Florida Museum); Wikipedia "approximately 3 m".
- Mass not published; dugong of 3 m is ~400-500 kg; dense (pachyostotic) ribs make it heavy.
- Game sizeCm 300: OK (lower end of range), unchanged.

## 4. Sexes and life stages
- No known sexual dimorphism in body shape; tusks very small and subconical (Florida Museum), hidden in life.
  Modelled: adult.

## 5. Body plan and proportions (dugong photos + dugongid silhouettes, Velez-Juarbe et al. figure on Commons)
- Max body depth / total length ~0.21-0.23; body width slightly greater than depth (~0.24 of length).
- Deepest/widest just behind mid-body; back highest around 45-50 %.
- Small head (head width ~0.4 of max body width), no distinct neck.
- Muzzle strongly deflected (M. floridanum "a strong downturn similar to the dugong", Wikipedia; deflected rostrum
  for bottom feeding, Florida Museum) ending in a broad, flat, bristly oral disc facing down; crescent nostrils on top
  of the muzzle near the tip; short chin below.
- Eyes small, high on the side of the head.
- Pectoral flippers: short tapering paddles (~13-15 % of length) just behind the head, hanging down/back.
- No hind limbs (vestigial pelvis only), no dorsal fin.
- Fluke: dugong-type crescent with pointed tips and median notch, span ~0.3 of body length (inferred from dugong;
  all post-Eocene dugongids have flukes).

## 6. Surface
- Thick smooth-ish skin with fine creases and sparse short hairs (dugong). Normal-map detail only ("hide").

## 7. Colour (inferred from dugong)
- Grey-brown back, paler cream-grey belly, pale scratch scars; darker bristly oral disc.

## 8. Posture and movement
- Slow fluke-driven swimming, grazes seagrass on the bottom with head down. mapStyle Swim, colonySize 1: OK.

## 9. Physiology and ecology
- Seagrass specialist in warm shallow seas of Florida and the Caribbean; pachyostotic ribs for ballast.

## 10. References
- Side (best): iNaturalist dugong observations (research grade, Red Sea), photo d9 swimming side view; d7/d8 side/
  three-quarter. Sources: api.inaturalist.org observations taxon Dugong dugon, order_by=votes.
- Front: iNaturalist d19/d20/d22 (head-on grazing, muzzle and nostrils).
- Three-quarter: iNaturalist d5, d7.
- Ventral/whole-body from below: iNaturalist d1 (fluke and flipper outline). No true dorsal photo found on
  iNaturalist or Commons; top outline inferred from the ventral view and skeleton mounts.
- Skeleton lateral: Commons "Metaxytherium floridanum" mount (refs_m/03); second angle: Commons "Metaxytherium
  front" (M. medium mount, anterior-oblique) and "Metaxytherium medium" (lateral-ventral).
- Silhouettes/skulls: Commons "Contemporary sirenians" (Velez-Juarbe et al.), Metaxytherium side silhouette.
- Text: https://en.wikipedia.org/wiki/Metaxytherium ;
  https://www.floridamuseum.ufl.edu/florida-vertebrate-fossils/species/metaxytherium-floridanum/ ;
  https://paleobiodb.org/data1.2/taxa/single.json?name=Metaxytherium%20floridanum&show=app

## 11. Data problems
- None found: sizeCm 300, Neogene, Swim, description (3 m, spindle body, paddle flippers, fluke, down-turned snout,
  small tusks) all consistent.

## Face (2026-12-14 face rework)
- Face photos (dugong, closest living look-alike; two independent iNaturalist observers): front head-on grazing
  (obs. photo 118403xxx series, "d19": muzzle ~0.55-0.6 of head width, nostrils on top of the muzzle, eyes small at
  the head edges) and side profile (iNat obs 106760298: deep blunt muzzle, horseshoe upper-lip pad bulging below,
  chin tucked behind, eye ~1/3 head length back at mid-height); front-below view iNat obs 59671110 (two-lobed lip pad).
- Old head: a narrow (half-width 0.074 vs body 0.244) hose-like muzzle with a deep throat gap and a chin lump, box
  front with nostrils low, bead eyes. Face score front 1 / side 0.
- New head: muzzle half-width 0.095 (0.39 of body width), deeper (ht/hb 0.085/0.094 at q -0.93), shorter, steeper
  bend (Q_HEAD -0.71 -> -0.78, 78 -> 84 deg), two-lobed upper-lip pad + tucked chin filling the throat, mouth slit,
  nostrils moved up the muzzle, eyes moved forward (q -0.80) and sunk in sockets under a brow fold. Face 2/2.
  LOD0 14198 -> 14398 tris.

## Model review 2026-12-28 (b22), 3 rounds
Refs: en.wikipedia Metaxytherium media list (Commons): Metaxytherium_albifontanum (life restoration, side - best), M. medium mount (side-below), NMNH and M. subapenninum mounts (skeletons, oblique), Neogene dugong ecosystems (pone.0031294 g002, several dugongid restorations side/three-quarter); dugong (closest look-alike) iNaturalist research photos obs 70755223 (ventral/front-quarter, vertical), 37969999 (side, surface) and others.
Findings: the "hide" normal map made the whole body read as pebbly/scaly reptile skin (restorations and dugong photos: smooth skin); tail stock a round stalk (dugong: deeper than wide, keeled into the fluke).
Changes: quality.json detail hide -> none (smooth); tail stock depth x1.08-1.40 from q 0.40 to the fluke (TAIL_DEPTH, applied only inside this species' build() so nh_vg_sirenian's dugong/Halitherium/Hydrodamalis/Protosiren keep their shapes). 14398 tris unchanged.
Left: the fluke root is thin where it meets the deeper stock (fluke() is shared with nh_vg_sirenian, not changed). Unverified in-game.
