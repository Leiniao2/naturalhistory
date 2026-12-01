# Realm emblems (Google Flow prompts)

Output: one square PNG per realm, saved as `Assets/Resources/Emblems/<id>.png` (1024×1024).
Flow can't make transparent backgrounds, so every emblem is drawn on plain white and the white
is keyed out afterwards.

## Shared style (prepended to every prompt)

> Circular heraldic emblem for a natural-history strategy game faction. Flat vector style, bold
> simple silhouette readable at 64 px, thick outer ring, limited palette of {primary}, {secondary}
> and off-white, subtle engraved inner detail. Centered, symmetrical composition. No text, no
> letters, no numbers. Plain pure white background, no shadow.

## Realms

| id | primary | secondary | motif |
|---|---|---|---|
| palearctic | #6A5ACD | #F2E6C9 | a pair of curved mammoth tusks framing a rising sun over a wide flat steppe horizon |
| nearctic | #2F6DB5 | #E8D44D | layered badlands mesa with a fossil bone exposed in its cliff, a pole star above |
| oriental | #E08A1E | #1F6E43 | snow-capped Himalayan peaks above swirling monsoon clouds, a lotus at the base |
| afrotropic | #C8502A | #F1C232 | flat-topped acacia tree silhouetted against a huge setting sun over a rift valley |
| neotropic | #2EA34A | #F2D43D | a great river winding in an S-curve through layered rainforest leaves |
| australasia | #B3261E | #F4E3B5 | a red monolith rock with a dome-shaped stromatolite in front, the Southern Cross stars above |
| oceanian | #14A3A3 | #FFFFFF | a ring-shaped coral atoll seen from above around a turquoise lagoon, a small volcano at the centre |
| antarctic | #DCE6EF | #2C4A6B | towering ice-shelf cliffs under an aurora, a fossil tongue-shaped leaf frozen in the ice |
| laurentia | #8E3B46 | #E9C46A | a layered shale slab with a Cambrian fossil (five-eyed Opabinia) pressed into it, an equator line across |
| baltica | #1D3557 | #A8DADC | a long straight orthocone nautiloid shell crossed with a glowing drop of amber |
| avalonia | #6E2C8A | #F4A261 | a feather-like Charnia frond fossil rising from a dark deep-sea floor |
| siberia | #5C6B73 | #E63946 | stepped basalt plateau (Siberian Traps) with glowing lava seams, a north star above |
| cathaysia | #A4161A | #FFD23F | tall karst tower peaks rising behind a carved jade disc |
| gondwana | #5B7F1E | #3E2723 | a tongue-shaped Glossopteris leaf over interlocking jigsaw-piece continents |
| euramerica | #264653 | #E76F51 | a lobe-finned fish crawling from water onto a red sandstone shore |
| pangaea | #8D6E63 | #FFB74D | a single C-shaped supercontinent curled around a blazing sun, desert dunes inside |
| laurasia | #3A5A40 | #DAD7CD | crowns of northern conifers with one magnolia flower in front |
| tethys | #0077B6 | #90E0EF | a spiral ammonite shell inside a curling warm wave, branching coral below |
| panthalassa | #14213D | #FCA311 | an endless dark ocean ringed by a chain of erupting volcanoes, a sleek ichthyosaur silhouette |
| zealandia | #1B1B1B | #B8C4C2 | an unfurling silver fern frond over a mountain peak mostly sunk beneath waves |
| iapetus | #1F4E5F | #F2CC8F | two trilobites facing each other across a dividing ocean wave |
| rheic | #3D2C8D | #F9C74F | two mountain ranges closing in on a narrowing strip of ocean, an armoured fish jaw between |
| paleotethys | #7B2D26 | #9AD1D4 | an arc of small islands in a warm sea, a spindle-shaped fusulinid shell above |
| uralocean | #4A4E69 | #C9ADA7 | a spiral tooth-whorl (Helicoprion) above a long north–south mountain ridge |
| paratethys | #386641 | #BC4749 | an inland sea enclosed by mountains, a seal surfacing in the middle |

The last five are the planned ancient-ocean realms (not in factions.json yet). Their colours are
first proposals.
