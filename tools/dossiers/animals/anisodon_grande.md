# Anisodon grande (= Anisodon grande)

## 1. Identity
- *Anisodon grande* (de Blainville 1849), now usually *Anisodon grande*; game name "Chalicotherium". Perissodactyla, Chalicotheriidae, Chalicotheriinae.
- A clawed, knuckle-walking browsing odd-toed ungulate with a gorilla-like sloping back and a horse-like head.
- Closest living look-alikes: none; head ~ horse/tapir, stance ~ gorilla, body bulk ~ large bear.

## 2. Age
- Middle Miocene of Europe (Astaracian, MN6, ~14-12 Ma): Sansan (France), Devinska Nova Ves / Neudorf (Slovakia) (Anquetin et al. 2007; Zapfe 1979; Plazi treatment). Game: Neogene-Neogene. OK.

## 3. Size
- Shoulder height ~1.5 m, mass ~600 kg (Wikipedia, Anisodon). The larger *C. goldfussi* is the one given as 2.6 m / 1500 kg (Wikipedia, Chalicotherium) - the old game description used that number by mistake.
- Length nose to rump inferred ~2.2 m (1.45 x shoulder height, from the Bogdanov restorations' proportions). No sourced total length found.
- Game sizeCm = longest side of the model (here its length): 300 -> 220 (shoulder 1.5 m at the model's proportions).

## 4. Sexes and life stages
- No clear dimorphism documented; adult modelled. Adults lose incisors/upper canines (lips + gum pad) - not visible at map size.

## 5. Body plan and proportions (DB24 side restoration of C. brevirostris, 40 cm scale bar; DB1 C. goldfussi)
- Height (withers) : body length (nose-rump) ~ 1 : 1.3; height incl. head : length ~0.77-0.85.
- Rump top ~0.56 of withers height: steep back slope (long forelimbs, short hind limbs - Zapfe 1979).
- Belly clearance ~0.28 of withers height; chest bottom at elbow ~0.40.
- Forelimbs long and massive, slanting a little forward; hand rests on the backs of the curled digits (knuckle-walking, dorsal phalangeal pads), 3 large hooked claws folded in.
- Hind limbs short, stout, heavy thigh; semi-plantigrade foot, 3 clawed toes.
- Neck moderate and thick, rising ~35-45 deg from the front of the withers; head long (~0.22-0.27 of body length), deep, horse/tapir-like, held at or above withers height.
- Ears upright, medium-large; tail tiny.
- Width: no top view found (searched Wikimedia Commons and web for dorsal/front views of chalicotheriine mounts). Inferred from skeletons (Sansan composite skeleton, Moropus mounts): ungulate thorax, deep and moderately narrow; trunk width ~0.65-0.7 of trunk depth.

## 6. Surface
- Hair coat (inferred), short; short dark mane in most restorations. Skin detail style "skin" (normal map).

## 7. Colour (inferred)
- Brown to olive-brown, paler belly and face; restorations differ (DB24 olive, DB1 tan with pale flecks). Model: mid brown, countershaded.

## 8. Posture and movement
- Slow quadrupedal walk on knuckles; bipedal reaching / sitting to browse. Solitary or small groups. mapStyle Ground, mapLegs 2 OK; mapHip 0.38 -> 0.27 (new model belly/height).

## 9. Physiology and ecology
- Browser of leaves/branches in forests and wooded areas; low-crowned molars.

## 10. References
- refs_side/02 Chalicotherium brevirostris DB24 (Dmitry Bogdanov, Commons) - SIDE, best profile, 40 cm scale bar.
- refs_extra/ChalicotheriumDB1 (Bogdanov, C. goldfussi, Commons) - side/slight three-quarter.
- refs_extra/Macrotherium sansaniense composite skeleton (Commons; Sansan = A. grande) - skeleton, lateral (lying).
- refs_more/Agate Fossil Beds Moropus (Commons) - front three-quarter skeleton mount of a related chalicothere (schizotheriine; level back, so only for thorax/head shape).
- refs_more/Moropus NHM, Moropus Elatus (Commons) - side mounts of related chalicotheres.
- https://en.wikipedia.org/wiki/Anisodon ; https://en.wikipedia.org/wiki/Chalicotherium
- https://link.springer.com/article/10.1007/s12542-024-00685-x ; Anquetin et al. 2007 (Sansan chalicotheriines); Zapfe 1979.
- Missing: true top view and front view of a chalicotheriine (inferred, see 5).

## 11. Data problems
- Fixed: description "about 2.6 m tall at the shoulder" (C. goldfussi figure) -> "about 1.5 m" (+9 translations).
- Fixed: sizeCm 300 -> 220; mapHip 0.38 -> 0.27.
- Open: scientificName could be updated to *Anisodon grande* (current usage); left as is.

## Face (2026-12-14 face rework)
- References: front = Anisodon grande museum models (Commons "Anisodon grande models", left animal, face raised head-on); side = Bogdanov DB24 (C. brevirostris) head, plus the right museum model (three-quarter side) and Bogdanov DB1 (C. goldfussi). Skull: Sansan cranium MNHN Sa 15670 described as orbit more anterior than in horses (Anquetin et al. 2007); A. grande maxilla/mandible photos on Commons.
- Landmarks (all three restorations agree): short, deep head (ear-to-nose : depth at the eye ~1.15-1.3, DB24); blunt, tall, squared muzzle ending in a broad dark nose pad with large nostrils facing forward-out; fleshy upper lip over a small lower lip, short mouth line (corner ~3/4 along the head); deep rounded cheeks over the massive jaw; smallish eye about mid-head under a brow ridge; upright, oval, cupped ears behind the eyes; pale face/muzzle, darker forehead.
- Old model: long tapering horse tube (ear-to-nose : depth ~1.75) pitched 40 deg down, no nostrils, lips or mouth line, bead eyes high on the head, horn-like spike ears. Face score 0.
- New: custom lofted head (head_len 0.48 -> 0.40 m, depth +40%, neck_len 0.40 -> 0.44 to keep the total length), ratio ~1.3; head pitch 40 -> 30 deg; masseter cheeks, zygomatic + brow ridges, nose pad, alar folds, overhanging upper lip, set-back lower lip; nostril pits and mouth crease sculpted into the fused skin; pale muzzle, dark nose pad/nostrils/mouth line; cupped oval ears (0.34 head lengths) with dark insides. The decimation now spares the face (~3k of the 17.7k fused tris). Face score 2 front and side (lips the weakest item). LOD0 18960 -> 19600 tris.

## Body rework 2026-12-28 (model-iterate)
Measured on Bogdanov DB24 (side, 40 cm bar): belly 0.36 of height mid-trunk (model was 0.26: a sagging bear
barrel), head centre ~0.27 of height in front of the chest (model 0.09: head sat on the chest with no neck
visible), forearm tapering strongly from elbow to a slim wrist. Changes: trunk sections raised and the belly
ellipsoid lifted (belly 0.457 -> 0.59 m, mapHip 0.27 -> 0.34); hip raised 6 cm; neck lengthened 0.44 -> 0.68 m
and lowered 42 -> 20 deg so the head is held forward at withers height on a visible thick neck; lower forearm
radius 0.082 -> 0.068 m; dark mane lumps removed (read as holes). Head/face (2026-12-14 rework) kept.
LOD0 19600 tris (hero). Left: face from the front still a little long/horse-like vs the museum models; small dark
patches at the ear bases.
