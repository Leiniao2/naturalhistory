# Encyclopedia lore: brief for writers

Natural History is a 4X strategy game about animal evolution across 13 geological periods (Ediacaran to
Quaternary). Its in-game Encyclopedia has entries whose text is too thin. Your job: write a longer
natural-history account for each item in your input file, in English plus 9 translations.

## What to write (English, "en")
- Real science, accurate and specific, in plain readable prose. Third person, present tense for living
  things / timeless biology, past tense for extinct things. British spelling (colour, behaviour, defence, fertilise).
- No game mechanics, no numbers about the game, no "you"/"your", no markdown, no bullet lists, no headings,
  no line breaks inside a text. Do not repeat the existing short description word for word: it is shown
  right above your text.
- Mention concrete examples of real animals (living or fossil) and, where known, when it first appeared,
  using the period names (Cambrian, Jurassic...) exactly as spelt in period_names.txt: the game turns
  period names in text into links.
- Never invent facts. If something is uncertain or debated, say so briefly ("probably", "is thought to").

### Per kind
- function (a body feature / organ, "Functions" tree) and behavior ("Behaviors" tree): 3–4 sentences,
  about 300–450 characters. What it is and how it works, which animals have or had it, when it evolved,
  why it matters. "name", "branch", "from" (earliest period it can be had in the game) and "needs"
  (prerequisites) are context only.
- realm (a biogeographic realm of today, a past continent or an ancient ocean): 4–6 sentences, about
  500–750 characters: its geography and geological history (how it formed, what it joined or split from),
  its climate, its characteristic and endemic animals and plants. The abilities and iconic animals are
  listed in the game already; you may mention the animals but don't list the abilities.
- biowork (a structure animals build: reef, nest, web, mound...): 4–5 sentences, about 450–650 characters:
  how it is built, by whom, its record through time, and how it shapes the life around it.
- species: REPLACE the description entirely (the old one is shown nowhere afterwards): 4–6 sentences,
  about 400–650 characters, like the game's good animal entries. Open with what the animal is, then
  where and when it lived, size and body, how it lived/fed, and why it is famous or important. Keep
  every correct fact of the old description. Example of the house style:
  "A 'spider with a tail' preserved in amber from the rainforests of Myanmar, about 100 million years ago.
  Its body was only about 2.5 mm long, but behind it trailed a whip-like tail of about 3 mm. It had true
  spinnerets and the swollen palps of a male spider, yet kept a segmented abdomen and the tail of the
  ancient uraraneids, a mix of old and new features that gave it its name, from the chimera of Greek myth.
  It was probably a quick little hunter of mites and other tiny animals in bark and leaf litter."

## Translations
Keys zh (Simplified Chinese), ja, ko, de, fr, es, it, pt, ru. Faithful, fluent, natural for a popular-
science encyclopedia in that language; standard zoological terms. Use the period names exactly as in
period_names.txt for that language. Use straight ASCII double quotes nowhere inside texts (use the
language's own quotation marks, or single quotes in en).

## Output
Write JSON to tools/encyclopedia/lore/out/<your part>_NN.json (NN = 01, 02, ... ; about 10–12 items per
file, so no single file is huge), each:
  {"items": [{"kind": "...", "id": "<id from input>", "en": "...", "zh": "...", "ja": "...", "ko": "...",
              "de": "...", "fr": "...", "es": "...", "it": "...", "pt": "...", "ru": "..."}]}
Every input item exactly once, ids unchanged. After writing, validate with:
  python3 tools/encyclopedia/lore/check.py <your part>
and fix whatever it reports. Touch no other file in the repo. Do not commit.
