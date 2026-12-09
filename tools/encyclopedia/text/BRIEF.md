# Encyclopedia texts: scientific introductions, in 10 languages

The in-game encyclopedia (Assets/Scripts/UI/EncyclopediaPanel.cs) shows, for every entry, a
description. The animals' are proper short scientific introductions (median ~390 characters, see
`description` in Assets/Resources/Data/species.json for the style); the plants', bioworks', ground
and disasters' are one line. Write a new description for each entry you are given.

## The text (English)

- 300–550 characters, 2–4 sentences, plain encyclopedic English (British spelling, as the game).
- Scientific: what it is (its group in plain words, with the Latin where useful), when and where
  it lived or lives (the periods the entry spans; real fossil record or distribution), its
  build and size, how it lived (light, water, pollination/spores, symbiosis...), and one
  memorable, true fact (a famous fossil site, a record, a use, a descendant). For ground,
  landforms and disasters: how it forms, where and when on Earth, what lives there or how it
  affects life, a famous real example.
- Keep what the old description says if it is right, and build on it. Facts must be real and
  checked against what you know well; when unsure, leave the detail out rather than guess.
  Extinct plants known only from fossils: say so, and what the fossils are (leaves, spores,
  petrified wood...). A "plant" entry may be an alga, fungus, lichen or bacterium: say what it is.
- No game rules or numbers (the facts lines show those), no markdown, no line breaks, no
  double quotes inside the text (use ‘ ’ or rephrase).

## Translations

Give the text in every language: zh (Simplified Chinese), ja, ko, de, fr, es, it, pt (Brazilian),
ru. Natural, well-written prose in each, not word-for-word; Latin names stay Latin; period names
as the game says them (look up the localization file, e.g. Assets/Resources/Localization/zh.json:
"Cretaceous" -> its "v"). Common names: use the entry's name as it is already translated in that
language's file (search the file for `"k": "<commonName>"`).

## Output

Write `tools/encyclopedia/text/<your batch>_out.json`, valid JSON (check it with
`python3 -c "import json;json.load(open(PATH))"`):

```
{"<id>": {"en": "...", "zh": "...", "ja": "...", "ko": "...", "de": "...", "fr": "...",
          "es": "...", "it": "...", "pt": "...", "ru": "..."}, ...}
```

with the id given in your input. Every input entry must be there with all 10 languages. Write the
file in parts as you go (e.g. every 20 entries, re-reading and extending it) so no work is lost.
Don't edit any other file. Report only: how many entries done, and any you were unsure of.
