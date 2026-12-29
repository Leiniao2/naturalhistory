# Thalassocnus natans (Aquatic Sloth)

## 1. Identity
- *Thalassocnus natans* de Muizon & McDonald 1995; "aquatic / marine sloth". Xenarthra, Folivora, Nothrotheriidae (Thalassocninae).
- A ground sloth of the Pacific coast of Peru that grazed seagrass/seaweed in shallow water.
- Closest living look-alikes: none really; body like a long-tailed ground sloth, head tapir-like; for coat, living sloths / anteaters.

## 2. Age
- Late Miocene, ~6 Ma (Montemar horizon, Pisco Formation, Peru); cf. natans also Bahia Inglesa Fm, Chile (Wikipedia; Commons file 08).
- Game: firstAge/lastAge Neogene - OK.

## 3. Size
- Snout to tail 2.55 m (Wikipedia, Thalassocnus). Mass not published (a few hundred kg inferred).
- NHM LA size chart (Thalassocnus_size.png): natans ~2.5 m vs a 1.8 m human, between littoralis (2.1 m) and yuacensis (3.3 m).
- Game sizeCm 250 - OK.

## 4. Sexes and life stages
- No known dimorphism. Modelled adult.

## 5. Body plan and proportions
Measured on restoration 07 (T. carolomartini, Commons, standing) and NHM dorsal silhouette (natans); checked against the MNHN Paris mount (01) and Commons natans restoration (06).
- height/length (snout-tail) ~0.43 (07); model 0.42.
- trunk width/length ~0.27 (NHM dorsal silhouette, natans); model 0.24 (total width incl. legs 0.68 / 2.82).
- belly clearance ~0.40-0.45 of height (07, Boersma); model 0.42 (mapHip).
- head ~14% of total length; skull long and low with a deep jugal flange and deep mandible; premaxillae long, snout tip downturned and broadened (spatulate) for cropping (skull photos 02/04/05, 03).
- neck moderate (~ head length), carried forward and up ~20 deg; head at about back height.
- tail long and very thick at base, ~30-35% of total, tapering to a point (07, 06, mount 01).
- back highest over the broad hips, sloping down to the shoulders (07, mount 01).
- forelimbs strong, hands with 3 long curved claws, walking on knuckles/side of hand; hind feet large, pedolateral in early species, more plantigrade in later ones (Wikipedia; NHM LA).
- eyes small, high on the side of the skull; small round ears.

## 6. Surface
- Fur of unknown length; restorations vary from short hair (06, 07) to shaggy (Boersma). Modelled short coat (normal-map detail, low shag).

## 7. Colour (inferred)
- Medium grey-brown/brown; slightly paler belly. Claws dark horn.

## 8. Posture and movement
- Quadrupedal walker on land; bottom-walking and paddling in water (no high-power swimming adaptations; dense bones as ballast; long tail as ballast/rudder). mapStyle Ground, mapLegs 2, mapHip 0.42 OK.

## 9. Physiology and ecology
- Herbivore: seagrass and seaweed grazer on a desert coast; osteosclerotic bones (Amson et al. 2014).

## 10. References
- refs/01 Thalassocnus.jpg (Commons, CC BY-SA 3.0) - mounted skeleton, MNHN Paris, side (swimming pose). Skeleton, side.
- refs/07 Thalassocnus_carolomartini_Restoration.png (Commons, CC BY 4.0) - best side profile, standing.
- refs/06 Thalassocnus_natans.jpg (Commons, CC BY-SA 3.0) - three-quarter front, swimming.
- https://nhm.org/stories/dive-weird-miocene-world-aquatic-sloths - Alex Boersma painting (front/three-quarter standing, lying) and Thalassocnus_size.png (DORSAL silhouettes of three species incl. natans).
- refs/02, 04, 05 skull photos (Commons) - lateral skull.
- refs/03 Thalassocnus skeleton.jpg (Commons) - skull and forelimb close-up of the mount.
- https://en.wikipedia.org/wiki/Thalassocnus - size, age, locomotion.
- Viewpoints: side (07, 01), front/three-quarter (Boersma, 06), top (NHM dorsal silhouette), skeleton second angle: only lateral mount found; dorsal skeleton not found (Wikimedia rate-limited; Amson papers paywalled/blocked) - dorsal width taken from the NHM silhouette.

## 11. Data problems
- None found. sizeCm 250, Neogene, mapHip 0.42 and the description agree with the sources.

## Face
Face references: the Boersma/NHM painting (head-on face of the lying animal, three-quarter front of the standing one), the Commons restorations 07 (side) and 06 (three-quarter side), and the skull photos 02/04 (lateral). No head-on photo of a skull or mount was found.
Landmarks: a long, low head shaped like a tapir's, with a nearly straight top line. The snout tip turns down and is slightly broadened and rounded (the cropping pad), with the nostrils on its front. The lower jaw is long and deep and ends a little behind the upper tip, and a clear gape line runs back to below the front of the eye. A deep jugal cheek sits below and behind the eye. The eye is small, about 0.08 head lengths above the axis and 0.28 head lengths along it, or about 0.6 of the head length back from the tip. The ear is a small round pinna behind and above the eye. All of these are inferred from restorations and the skull.
Model (face rework 2026-12-14): the head is now lofted in the species script from egg-shaped rings, with a separate lower jaw and a dark recessed gape strip. The builder's skull is shrunk inside it. The rework also adds a deep cheek flange, a small eye (r 0.014) under a low orbital rim, small rounded ears and sunk nostrils. Before, the snout ended in a swollen bulb, the eye was a bead with a floating lid, the ears were spikes and there was no mouth line. The body is unchanged.

## Re-audit 2026-12-28 (body refinement, "still too crude")
- Refs re-fetched from Commons: restoration 07 (side), 06 (three-quarter), MNHN mount 01 (side), skulls 02/04/05,
  Bahia Inglesa humerus plate 08.
- Found: trunk of separate pelvis / rib-cage / waist ellipsoids read as three segments from above and boxy
  slab sides; thin legs; tiny claws; ears as spikes on the skull top; gape a wide dark slot.
- Changed (species script only): trunk replaced by one closed elliptical loft (body_loft) through 7 Catmull-
  resampled sections, rounded ends: half width up to 1.22 gy, depth 1.17 gz, slight belly sag, rising to the
  hips (an ellipsoid run gave rib-like scallops, rejected); legs leg_r .078/.085 -> .098/.105, taper .70 -> .76,
  leg_f/leg_h .46/.60 -> .53/.65 (more belly clearance as in restoration 07); fore claws 7.5-10 cm -> 11-14 cm,
  curled more; ears smaller and lower (ear_size .04 -> .028); gape strip half the thickness; voxel .017 -> .014.
- Model now: height/length 0.448 (restoration ~0.43), width/length 0.26 (NHM dorsal ~0.27). LOD0 19776 -> 21596 tris.
- Left: neck still short and partly buried in the shoulder (head grows straight out of the chest), elbow/knee knobs
  from the shared builder, uniform colour (inferred anyway).
