# Pelagornis chilensis (Bony-toothed Bird)

## 1. Identity
- Pelagornis chilensis Mayr & Rubilar-Rogers 2010; Pelagornithidae (bony-toothed birds / pseudodontorns).
- A giant gliding seabird with bony tooth-like spikes on both jaws. Closest living look-alike in flight: wandering albatross (Diomedea exulans); the group is related to waterfowl (Odontoanserae), not to albatrosses.

## 2. Age
- Bahia Inglesa Formation, northern Chile, Late Miocene, ~10-5 Ma (ScienceDaily 2010). Game: Neogene-Neogene. OK.

## 3. Size
- Wingspan at least 5.2 m, the longest wing skeleton of any bird; mass 16-29 kg (Mayr & Rubilar-Rogers 2010, JVP 30:1313; Wikipedia).
- Bill-to-tail length not published; ~1.4-1.5 m inferred from span/length ~3.5 on Ksepka 2014's top silhouette (P. sandersi). sizeCm 150 matches the game's bird convention (body length: wandering albatross 120, condor 120). Kept.

## 4. Sexes and life stages
- Unknown; modelled as a generic adult.

## 5. Body plan and proportions (mount photos + Ksepka 2014 silhouette)
- Span : bill-to-tail ~3.5 (silhouette 820 px : 230 px). Model 4.64 : 1.29 = 3.6.
- Wing very long and narrow: root chord ~1/10 span, mean ~1/14; long straight arm, wrist ~half the half-span, swept-back hand with a pointed tip. Model root chord 0.36 / span 4.64.
- Skull (head + bill) ~30% of body length, as long as the neck; bill long, straight, laterally narrow, small downturned hook; pseudo-teeth on both jaws in a big/small/medium/small pattern (Wikipedia; Pelagornis sandersi skull drawing; P. mauretanicus skull photo). Model head+bill 0.44 / 1.29 = 34%.
- Small body, long neck held forward; short rounded tail; short legs, webbed feet trailing behind the tail (silhouette shows feet past the tail).
- Eye mid-side of the cranium behind the bill base.

## 6. Surface
- Smooth contour plumage (normal map only); feather-tip serration along the trailing edge in geometry.

## 7. Colour (inferred)
- Albatross-like, as in most restorations: white head/body, dusky smudge before the eye, grey-black upperwing, white underwing with black trailing margin and tip (pattern from wandering albatross photos), pale horn bill and teeth.

## 8. Posture and movement
- Dynamic/slope soaring close to the sea, very few wingbeats (Ksepka 2014 flight modelling). Game: mapStyle Soar, wingBeat 0.5, wingRoot 0.07 (body half-width / half-span on the model 0.06) - OK.

## 9. Physiology and ecology
- Fish and squid caught at the surface with the spiked bill; open ocean.

## 10. References
- refs_pc_skel/02 - P. chilensis skeleton mount, Museo Nacional de Historia Natural Chile (side/below three-quarter).
- refs_pc_skel/03 - Pelagornis cast mount (front three-quarter from below), second source.
- refs_pc/04 - Ksepka 2014 top-view silhouettes of P. sandersi, Argentavis, wandering albatross (top view, with 1 m scale).
- refs_pc/03 - P. sandersi skull drawing (lateral, open and closed): pseudo-teeth pattern.
- refs_pc/01 - P. mauretanicus skull photo (three-quarter).
- refs_pc_inat/06, 08, 02 - wandering albatross gliding (front three-quarter), from below (underwing pattern), head-on (iNaturalist research-grade photos) - closest living analogue.
- No front view of a Pelagornis restoration found (Wikimedia rate-limited, iNaturalist has none); front inferred from the albatross.
- https://en.wikipedia.org/wiki/Pelagornis ; https://www.sciencedaily.com/releases/2010/09/100918210719.htm ; https://www.tandfonline.com/doi/abs/10.1080/02724634.2010.501465

## 11. Data problems
- None found. Description ("about 5.2 m", Late Miocene of Chile, pseudo-teeth, albatross-like gliding) is consistent; "at least 5.2 m" would be more precise but not wrong.

## Model notes (2026-12-13)
- Rebuilt from nh_neo_soar (flat rectangular slab wings, short bill, lumpy body) to a custom species script: lofted aerofoil wings (from argentavis_magnificens.py), swept pointed hand, fused smooth body, long neck, 0.37 bill with hook, 19 upper + lower pseudo-teeth of alternating size, slight gape, short rounded tail, webbed feet. 6480 -> 15040 tris.
