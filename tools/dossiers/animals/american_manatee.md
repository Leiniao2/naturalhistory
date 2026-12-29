# American (West Indian) manatee - Trichechus manatus

## 1. Identity
- Trichechus manatus Linnaeus 1758; West Indian / American manatee. Subspecies: Florida (T. m. latirostris), Antillean (T. m. manatus).
- Group: Sirenia, Trichechidae (game group "Sirenian": correct).
- Fully aquatic, slow herbivorous marine/freshwater mammal with a round spatulate tail paddle. Look-alikes: other Trichechus; the dugong has a fluked tail instead.

## 2. Age
- Genus Trichechus known from the Pleistocene (fossils Texas, Mississippi, Ohio River; Wikipedia). Game: firstAge Quaternary, lastAge "" (living). Matches.

## 3. Size
- Adults average 2.7-3.5 m long, 200-600 kg; record 4.6 m, 1655 kg (Wikipedia, West Indian manatee). Females slightly larger.
- Game sizeCm 350: upper end of the typical range; not a clear error, left unchanged.

## 4. Sexes and life stages
- Little dimorphism (females a bit larger). Calves ~1.2-1.4 m, darker. Modelled: generic adult.

## 5. Body plan and proportions (measured)
Top view, drone photos (Kayaking with Manatees, CC BY 2.0, two frames):
- max width / total length 0.34; widest just behind the flippers; head tapers smoothly to a narrow blunt snout (no neck pinch).
- tail stock narrowest ~0.44 of max width; paddle width ~0.27 of length (~0.8 of body width), paddle length ~0.24 of length; rounded spade outline.
Side (Manatee with calf PD; Manatee photo PD, NOAA):
- body depth / length ~0.27-0.30; back highest mid-body; head carried slightly downturned with large drooping muzzle (oral disk).
- flippers ~0.16-0.2 of length, broad paddles hanging down/back from the chest, flat face outward; 3-4 nails near the tip.
Front (Captiva Island 1 and 7, CC BY 2.0; Berlin zoo PD): round to egg-shaped cross-section, square bulbous snout with two large round nostrils on top of the tip; tiny eyes; no ear flaps.
Skeleton (Manatee skeleton display; manatee skeleton with calf): confirms short neck, long rib cage, flipper bones (5 digits inside a paddle).

## 6. Surface
- Thick wrinkled skin, fine transverse creases, sparse hairs over the body, stiff bristles on the lip pads. Creases and pebbling in normal map / slight displacement; lip pads as geometry.

## 7. Colour (known)
- Grey to grey-brown, often with green algae film on the back, white scar lines from boat propellers; slightly paler belly.

## 8. Posture and movement
- Slow swimming by up-down tail strokes (typ. 5-8 km/h), flippers for steering and "walking" on the bottom; rests near the surface or the bottom. mapStyle Swim, colonySize 1: fine (solitary, loose winter aggregations).

## 9. Physiology and ecology
- Herbivore (seagrass, freshwater plants), cold-intolerant (< ~20 C), warm springs/outflows in winter. Matches game diet/habitats (SaltWater, FreshWater).

## 10. References
- Side: Manatee_with_calf.PD (best side), Manatee_photo.jpg (PD), Trichechus_manatus,_NOAA.jpg (PD).
- Front: Trichechus manatus latirostris Captiva Island 1 and 7 (CC BY 2.0), Cleanerfish ... Berlin zoo (PD).
- Top: Kayaking_with_Manatees_-_54256368533.jpg and _54256565400.jpg (drone, CC BY 2.0).
- Three-quarter: Manatee.jpg (PD), Crystal River NWR photos.
- Skeleton: Manatee_skeleton_display.jpg, Manatee_skeleton_with_calf.jpg (Commons).
- Text: https://en.wikipedia.org/wiki/West_Indian_manatee

## 11. Data problems
- None clear-cut. sizeCm 350 is at the top of the 2.7-3.5 m adult range; a typical-length value would be ~300, flagged only.

## Model notes (2026-12-13)
- Round 1 problems: flippers stuck out sideways like arms (span ~1.4x body width in front view), neck pinch behind the head (seal look from above), tail paddle wider than body on a thin stalk (lollipop), long pale bristles. Fixed: smooth head taper, thicker tail stock (r 0.13 vs 0.10), paddle 0.56 wide (0.8 body width), broad aerofoil flippers hanging down/back, smaller grey bristles, large round nostrils, body depth up (z 0.82 -> 0.88).

## Face (2026-12-14)
- Face photos: front = underwater head-on (Manatee trichechus manatus latirostris close up underwater, PD) and Captiva Island 7 (CC BY 2.0, head-on from above); side = Trichechus manatus NOAA (PD) and Manatee animal close up head (PD).
- Landmarks: snout deflected DOWN (trichechid rostrum), broad deep muzzle ~0.75 of head width, horseshoe upper-lip pads hanging below it with a central cleft and radial folds, small lower lip set back underneath, two large nostrils on a raised pad at the top front of the snout, tiny eyes on the side of the head with puckered lids, no ear flaps, muzzle darker than the body.
- Old model: snout tilted up (underline rising to the tip), muzzle narrower and shelf-like, nostrils mid-face, a vertical dark "mouth" shard, rows of white bristle dots. Face scored 1 (front 1, side 0-1).
- Rework (head only): front profile rows dropped (z -0.05 -> -0.10 at the tip), muzzle 0.142 x 0.11 centred lower, bigger lip pads (0.078 x 0.082), lower lip, nostril pad with flush nostrils at its top front, forehead saddle, radial muzzle folds, darker muzzle, lid rings, mouth as a dark crescent under the pads, jittered darker bristles. Face now 2 front and side. LOD0 18.2k -> 19.9k tris.

## Model review 2026-12-28 (b22), 3 rounds
Refs added: iNaturalist research-grade Trichechus manatus photos (16): obs 4 (side, swimming), 12 and 13 (head-on underwater, full body with flippers), 14 (face close-up head-on, nostrils/lip pads/wrinkles), 6 (aggregation from above, top view), plus three-quarter shots.
Findings: muzzle barely stood out from the head in side view (photos: a distinct downturned block with a saddle behind the nostril pad); head as wide as the shoulders at the eyes; skin smooth where photos show broad transverse rolls over the nape and shoulders.
Changes: muzzle, lip pads, nostril pad, lower lip, nostrils, mouth crescent, bristles and lip-cleft/radial folds moved 2-2.5 cm forward and the muzzle body enlarged (0.142x0.10 -> 0.145x0.11); head rows behind the muzzle narrowed (r 0.185/0.22 -> 0.172/0.207) so the muzzle reads as a separate block from the front and above; deeper forehead saddle; broad transverse skin folds (~5 cm apart) over nape, shoulders and back. 19888 -> 20056 tris. Unverified in-game.
