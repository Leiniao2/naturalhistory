# Simbakubwa kutokaafrika (Simbakubwa)

## 1. Identity
- *Simbakubwa kutokaafrika* Borths & Stevens 2019; Hyaenodonta, Hyainailouridae, Hyainailourinae. Name = "big lion from Africa" (Swahili).
- A giant hypercarnivorous hyaenodont (creodont-grade predator, not a carnivoran).
- Closest look-alikes: other hyainailourines (Megistotherium, Hyainailouros), Hyaenodon; living analogue in build: a big bear/hyena with a long tail.

## 2. Age
- Meswa Bridge, Muhoroni Agglomerates, Kenya: earliest Miocene, ~23-22 Ma (Wikipedia; Borths & Stevens 2019).
- Game: Neogene-Neogene. OK.

## 3. Size
- Mass (from teeth): 280 kg (Van Valkenburgh m3), 1,308 kg (Morlo 1999), 1,554 kg (Borths & Stevens 2019, Table 3). "At least the size of the largest lions, possibly larger than a polar bear".
- Upper canine ~20 cm long (Smithsonian / CBC press, 2019).
- Size figure by Mauricio Anton (Borths & Stevens press release), measured against the 1.75 m human: head-body ~2.7 m,
  back height ~1.2 m at the shoulder / ~1.1 m at the rump, total incl. tail ~3.1 m, tail ~0.9 m.
- Game sizeCm 280 (head-body) matches. No change.

## 4. Sexes and life stages
- Unknown (one young adult individual: m3 just erupted). Model a generic adult.

## 5. Body plan and proportions (Anton silhouette, checked against Bogdanov's Megistotherium and Hyaenodon gigas restorations and Hyaenodon mounts)
- Back height : head-body ~0.45; back nearly level, shoulder slightly higher than rump.
- Belly clearance ~0.42 of back height; trunk depth ~0.57 of back height (deep chest).
- Head ~0.25 of head-body; skull deep, with tall sagittal crest and wide zygomatic arches.
  Megistotherium skull 66.4 cm long x 47.1 cm across the zygomata (width/length 0.71) (Wikipedia, Megistotherium).
- Muzzle deep and fairly blunt; large laterally compressed canines; long shearing carnassial row (three pairs of blades).
- Neck thick and fairly short; head carried at or above back level.
- Limbs robust; semidigitigrade (calcaneus, Borths & Stevens 2019: shorter tuber than Hyainailouros, not as plantigrade as Kerberos). 5 toes, claws (two ungual phalanges known).
- Tail long and heavy at the base, ~0.3 of head-body, hanging and curving up at the tip (all restorations).
- Eyes small, mid-side, in front of the crest; ears small and rounded.
- Known material: dentary, maxilla/rostrum with teeth, isolated teeth, calcaneus, 2 unguals. Body proportions are inferred from relatives.

## 6. Surface
- Fur (inferred): short coat; no geometry-level features except the head crest/cheek mass. Normal map "skin" as for other big furred carnivores.

## 7. Colour (inferred)
- Brown-grey with darker back, paler belly, dark lower legs; faint stripes like Bogdanov's hyaenodont restorations. All inferred.

## 8. Posture and movement
- Walking quadruped, semidigitigrade; solitary large predator. mapStyle Ground, mapLegs 2 (pairs), colonySize 1 OK.
- mapHip: model belly/height now 0.39 (was 0.35) -> updated.

## 9. Physiology and ecology
- Hypercarnivore in forest-woodland mosaic of early Miocene Kenya; prey could include proboscideans, anthracotheres, hominoids.

## 10. References
- refs_side/01 Simbakubwa_kutokaafrika.jpg (Commons; Mauricio Anton size figure) - SIDE, main proportions source.
- https://en.wikipedia.org/wiki/Simbakubwa - age, mass, material, semidigitigrade.
- Borths & Stevens 2019, JVP e1570222 (https://par.nsf.gov/servlets/purl/10094649) - masses, calcaneus, canines.
- https://www.smithsonianmag.com/smart-news/toothy-carnivore-was-bigger-polar-bear-180972008/ - 20 cm canines, rhino-size skull.
- https://en.wikipedia.org/wiki/Megistotherium - skull 66.4 x 47.1 cm (top-view head proportion).
- refs_megis/01 Megistotherium.jpg (Commons, D. Bogdanov) - side/3-4 life restoration of the closest giant relative (second artist).
- refs_hyaenodon/02 Hyaenodon_gigasDB24.jpg (Bogdanov) - side restoration, tail and head shape.
- refs_skel/01-04 Hyaenodon mounts (Commons; CC0/PD/CC BY) - skeletal side views, one oblique (01).
- No front view and no top view of Simbakubwa or a hyainailourine found (searched Wikimedia Commons and web search);
  dorsal head shape inferred from Megistotherium skull dimensions, trunk width from Hyaenodon mounts.

## 11. Data problems
- mapHip 0.35 -> 0.39 (model rebuilt).
- Description says "slow and heavy on its short legs": restorations give moderately long legs and the paper infers a semidigitigrade, more efficient gait. Interpretive, left unchanged (land_speed gene 0.25 agrees with "slow").

## Face (2026-12-14 face rework)
- Refs: Simbakubwa skull reconstruction (Commons, side), Bogdanov's Megistotherium and Hyaenodon gigas restorations (side),
  Hyaenodon horridus skulls (side/oblique); no front view of any hyainailourine found, so the front face follows the
  spotted hyena (Commons: Crocuta_crocuta_(Etosha,_2011).jpg, Crocuta_crocuta_-_front.jpg) and wolf front portraits as
  living analogues for soft tissue, with the wide zygomatic arches of Megistotherium (width/length 0.71).
- Landmarks modelled: long deep muzzle with a straight top line (carnivore wedge, snout 0.66 head units) ending in small
  dark nose leather with side nostrils; long dark lip line with the gape running back under the eye; upper canines just
  showing below the lip (~0.11 head units); eyes small, set in under a brow at mid-height over the muzzle root; heavy
  zygomatic cheeks flaring behind the eyes (wedge face from the front); sagittal crest; rounded, upright, cupped ears
  turned forward; darker muzzle.
- Old head: bulbous tube snout with a ball nose, bead eyes near the top line, stub/disc ears, no mouth line (face 0-1).
  New: face 2 from front and side. LOD0 16.5k -> 19.7k tris.

## Re-audit 2026-12-28 (batch 18)
- Refs (Wikipedia media lists, Commons files; earlier session downloads were gone): Simbakubwa_kutokaafrika.jpg (Anton size
  silhouette, SIDE), Simbakubwa_skull_reconstruction.png (skull SIDE), Megistotherium.jpg (Bogdanov, SIDE/3-4),
  Megistotherium_skull_recon.png, Hyaenodon_Heinrich_Harder.jpeg (3-4), Hyainailouros_sulzeri.jpg (mandible),
  Pterodon_Life_Reconstruction.png (front-3/4 of a smaller hyainailourid: wedge face, low small ears).
  Still no top view; front face inferred from Pterodon restoration + hyena.
- Found: baked "skin" detail read as warts over the whole coat; muzzle a narrow tube vs the deep rostrum in the skull
  (rostrum depth at the canine ~0.5 of skull height); legs slightly long (belly 0.48 of back height vs 0.42); thin rat tail
  vs thick-based tail in both restorations; body narrow from the front.
- Changes: detail skin -> fur; shoulder/hip 0.84/0.78 -> 0.80/0.75, depth 0.215 -> 0.225, width 0.18 -> 0.21; limb radii
  +10%; head_h 0.40 -> 0.46, snout_r (0.31,0.2) -> (0.35,0.2), snout_flat 0.8 -> 0.68 (narrower deep wedge from the front),
  jaw_r 0.2 -> 0.24 + masseter mass over the deep jaw angle, cheek 0.12 -> 0.16; ears 0.22 -> 0.17, set low on the
  cranium sides (ear_pos); tail_r 0.07 -> 0.09 with tail_bush 0.25.
- mapHip 0.39 -> 0.35 (model belly/height). LOD0 19.7k -> 19.6k tris.
- Verdict improved: no front/top reference of a hyainailourine exists; face matches the restorations only loosely.
