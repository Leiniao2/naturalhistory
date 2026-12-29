# Imagotaria downsi — dossier

## 1. Identity
- *Imagotaria downsi* Mitchell, 1968; Odobenidae (stem walrus, "imagotariine" grade). Pinniped.
- A sea-lion-shaped early walrus with enlarged canines but no tusks and no vaulted (suction) palate;
  a fish/squid catcher like sea lions, not a mollusc sucker.
- Closest living look-alike: California sea lion (*Zalophus californianus*) / Steller sea lion; body
  plan otariid-like (long fore-flippers used for swimming). Relatives: *Neotherium*, *Pelagiarctos*.

## 2. Age
- Early Late Miocene, ~10-12 Ma (Santa Margarita / Monterey Fm., California; also Mexico)
  (Wikipedia "Imagotaria"; Barnes 1971). Game: Neogene-Neogene: OK.

## 3. Size
- ~1.8 m long (Wikipedia; size of a female Steller sea lion). Mass not published; by sea lion
  analogy ~150-300 kg. Game sizeCm 180: OK.

## 4. Sexes, life stages
- Early walruses show strong dimorphism by the middle-late Miocene (males larger, bigger canines,
  heavier skulls). Imagotaria's females would differ in size only (the game normalises size), so
  no separate form is modelled; the model is a generic adult (male proportions moderated).
- Juveniles: unknown; inferred like sea lion pups (darker).

## 5. Body plan and proportions (from sea lion photos + skeleton; Imagotaria postcrania are otariid-like)
- Swimming sea lion: standard length : max depth ~ 4.5-5 : 1 (refs zal/03, zal_swim/02); model body
  (no flippers) 1.46 : 0.33 = 4.4. Deepest at the chest (~40% from the snout).
- Head ~14-15% of standard length (Zalophus condylobasal ~27 cm male in 2.2 m); model head 0.26/1.46 = 0.18
  incl. neck-skin transition; skull of Imagotaria (~28-30 cm) robust.
- Neck long, thick, in line with the body when swimming.
- Fore-flippers long (~25-30% SL), wing-like, held out and back; hind flippers trailing, toes with
  long cartilage flaps (near-equal digits), held together behind the short tail.
- Face (measured on zal_head/02 side and zal_swim/01 front): eye ~55% of the way from the nose tip to
  the ear; eye large, dark, set in a shallow socket under a soft brow; muzzle long, deep at the
  whisker pads, nose pad blunt with comma nostrils at the tip; small rolled pointed ear pinna
  behind and slightly above the eye, pointing back; 5-6 rows of long pale whiskers (to ~1/2 head length).
- Imagotaria-specific: robust snout, canines enlarged (mandible ref: canine crown ~2-3 cm), held
  inside the closed mouth: the upper lip is a little fuller over the canine root.

## 6. Surface
- Short sleek fur (normal map only); flippers naked dark skin. No geometry-level folds needed.

## 7. Colour (inferred from sea lions)
- Dark brown back, warm brown flanks, paler tan belly; dark flippers; paler muzzle/whisker pad;
  pale whiskers; black eyes and nose pad.

## 8. Posture and movement
- Swims by fore-flipper "flight" (otariid style). Game: mapStyle Swim with wingBeat 0.5 / wingRoot 0.35 (fore-flipper
  stroke): consistent. Hauls out on rocks (not shown on map).

## 9. Physiology / ecology
- Ate fish and squid (conical, sharp postcanines; no suction-feeding palate). Coastal North Pacific.

## 10. References
- side photo (living analogue): Commons "Zalophus californianus (Otarie de Californie) - 411" (refs zal/03), swimming side.
- side head: "California Sea Lion VA 03" (zal_head/02).
- front/three-quarter head in water: "Zalophus californianus Earth is Blue" (zal_swim/01).
- body standing: "California sea lion in La Jolla (70568)" (zal/01); skeleton mount "Zalophus californianus 01" (zal/02).
- top view: no true dorsal photo found; inferred from the skeleton (zal/02) and swimming views.
- Imagotaria: "Mandible of Imagotaria downsi" (CC BY 4.0) — canine size; "Walrus diversity" (skull outlines).
- Text: https://en.wikipedia.org/wiki/Imagotaria ; https://en.wikipedia.org/wiki/California_sea_lion
- No careful life restoration of Imagotaria found on Commons.

## 11. Data problems
- None found (sizeCm 180, Neogene, SaltWater, carnivore on fish/squid are right).

## Model history
- 2026-12-28 (batch b09): rebuilt from the generic `nh_vg_pinniped` tube into `build_fine` (in
  imagotaria_downsi.py): lofted egg-section body, face relief (pads, socket, brow, stop, cheeks,
  chin, canine-root lip), sunk eyes, comma nostrils, 30 scattered whiskers with pores, rolled ear
  pinnae, otariid wing fore-flippers, lobed hind flippers; tusk-like canine shells removed.
  16.1k -> 14.6k tris.
