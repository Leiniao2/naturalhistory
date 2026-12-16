# Natural History mobile: shared rules and content

The mobile game has 100 evolution puzzle levels on a 4×5 hex board, an endless run, a sandbox, and
an encyclopedia. It is two native apps, kept as separate private repos and included here as
submodules:

- `mobile/ios`: Swift and SwiftUI ([naturalhistory-ios](https://github.com/Leiniao2/naturalhistory-ios));
- `mobile/android`: Kotlin and Jetpack Compose ([naturalhistory-android](https://github.com/Leiniao2/naturalhistory-android)).

This folder holds what both apps share:

- `RULES.md`: the rules, the state key and the pack format;
- `APP_SPEC.md`: the screens, strings and colours;
- `engine.js`: the reference rules, which both apps port line for line;
- `generate.js`: builds the pack (about 20 minutes). It takes the species, abilities and evolution
  links from the main game's data (via `tools/balance-sim/data.js`). For each level slot it makes
  candidates and solves them (par = the fewest turns to win). It keeps the candidate whose
  careless-play loss rate is closest to the slot's target difficulty, and records test games.
- `i18n.js`: writes `pack/i18n/<lang>.json`, the pack's text (species names, groups and
  descriptions, period names, ability names and descriptions) in the 8 languages beyond the
  English and Chinese in `pack.json`: ja, ko, de, es, fr, it, pt, ru. It reads the existing
  `pack.json` and the main game's `Assets/Resources/Localization/<lang>.json`, so it takes a second
  and never regenerates levels. Missing translations are left out (the apps fall back to English);
  it prints the coverage per language.
- `sync.sh`: runs `i18n.js`, then copies `pack/pack.json`, `pack/i18n/`, the models and the 256 px
  portraits into both apps, and `vectors.json` and `pack.json` into both test suites.

Both apps speak the main game's 10 languages (en, zh, ja, ko, de, es, fr, it, pt, ru): UI strings
are translated in each app, the pack's text comes from `pack.json` and `pack/i18n/`
(`APP_SPEC.md`, "Strings").

```sh
node tools/balance-sim/... # only if species data changed: python3 tools/balance-sim/export_data.py
node tools/mobile/generate.js        # → tools/mobile/pack (git-ignored)
tools/mobile/sync.sh                 # runs i18n.js too
cd mobile/android && ./gradlew :app:testDebugUnitTest
cd mobile/ios && scripts/test.sh
```

To change a rule, change `RULES.md`, `engine.js`, the Kotlin `nh.core.Game` and the Swift
`NHCore` together. Then regenerate the pack and run both test suites.

After a translation changes in the main game (no rule or level change), `tools/mobile/sync.sh`
alone is enough: it rebuilds `pack/i18n/` from the current `pack.json`.
