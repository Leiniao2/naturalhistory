# Bellerophon vasulites (bellerophon_vasulites)

Model-iterate 2026-12-13 (Devonian batch). Script `tools/blender/bellerophon_vasulites.py` (builder nh_b3_gastropods_shell untouched). Model `BellerophonVasulites`, detail `shell`.

## Classification note (2026-12-13)
- Kept in "Sea snail": bellerophontids are treated as gastropods by most authors but as untorted monoplacophoran-like molluscs by others; disputed.

## 1. Identity
- *Bellerophon vasulites* Montfort 1808, type species of *Bellerophon*, Bellerophontidae (Bellerophontida). Game group "Sea snail" (kept; see note above). Look-alike: no living equivalent; the globose planispiral shell resembles a small nautilus without septa; soft parts modelled on a crawling sea snail.

## 2. Age
- Genus (PBDB): Tremadocian (Ordovician, 487 Ma) to Olenekian (Early Triassic, 247 Ma); Wikipedia: Silurian-Early Triassic. *B. vasulites*: Middle Devonian, Eifel (Germany). Game Devonian-Devonian: OK. Bellerophontids as a group: Cambrian-Triassic (description OK).

## 3. Size
- Bellerophon shells are "a couple of centimetres" (Wikipedia); Eifel Bellerophon specimens 8-37 mm high, 6-31 mm wide (search summary of Eifel taxonomy papers). sizeCm 4 = total length of the crawling animal (shell ~3 cm + foot): kept; not clear-cut enough to change.

## 4. Sexes and life stages
- Unknown; adult modelled.

## 5. Body plan and proportions
- Shell globose, planispiral, bilaterally symmetrical, involute (last whorl hides the earlier ones; narrow umbilicus). Whorl expansion moderate (~2-2.5 per turn). Shell width / diameter ~0.8-0.9 (front and dorsal refs). Aperture broad, somewhat flared, with a median slit generating the selenizone, a low raised band along the dorsal midline.
- Life orientation (inferred, Harper & Rollins-type reconstructions): coil axis transverse, aperture facing forward-down over the foot, selenizone over the head, earlier whorls posterior.
- Model: shell diameter ~0.73 of total length, width/diameter ~0.9, umbilicus small.

## 6. Surface
- Smooth with fine growth lines (colour lines) and the raised selenizone (geometry ridge). Some specimens show a "waterline" where the mantle covered the shell.

## 7. Colour
- Unknown (inferred): buff shell with darker growth lines and band; grey-pink foot.

## 8. Posture and movement
- Benthic crawler/grazer, possibly fast for a gastropod. mapStyle Swim (as other sea snails in game), mapDefense Hide: OK.

## 9. Physiology and ecology
- Grazer of algal/microbial films (diet Herbivore OK). Slit/selenizone = exhalant water route.

## 10. References
- refs/Bellerophon_costatus.jpg (Commons, Carboniferous B. costatus): side (lateral/umbilical), best side profile.
- refs/Bellerophon_umbilicalis.jpg (Commons): front/apertural-dorsal oblique, selenizone visible.
- refs/estonian_186492.jpg (Commons, Estonian Museum of Natural History specimen 186492): three-quarter.
- refs/bell_35384383112.jpg (Commons "Bellerophon (35384383112).jpg"): dorsal views (top).
- refs/Bellerophon_sp.jpg, Bellerophon_Museum_Groeden.jpg, Bellerophon_sp_Passo_rolle_perm_sup.jpg: further lateral views.
- No photo of B. vasulites itself found on Commons; congeners used. No life restoration found; soft parts inferred.
- https://en.wikipedia.org/wiki/Bellerophon_(mollusc) ; PBDB taxa Bellerophon.

## 11. Data problems
- None clear. sizeCm 4 could be read as shell (~2-3 cm typical) + foot; left. Classification disputed (gastropod vs monoplacophoran): kept "Sea snail".

## Model log
- r0 (12044 tris): shell an umbrella/half-cone: W 5 per turn (fast expansion), tube flat, flared brim; foot projecting far in front; empty aperture. 1/0/1/1/1/1/1/2.
- r6 (10700 tris): involute globose coil (W 2.3, S 1.0, 3.5 turns), width/diameter ~0.9, smaller flare, aperture forward-down, soft body filling the aperture, shorter foot. 2/2/2/2/1/1/2/2.
