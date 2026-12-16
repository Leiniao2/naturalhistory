# Natural History mobile: shared rules and content

The mobile game has 100 evolution puzzle levels on a 5×6 hex board, an endless run, a sandbox, and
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
- `sync.sh`: copies `pack/pack.json` and the 256 px portraits into both apps, and `vectors.json`
  and `pack.json` into both test suites.

```sh
node tools/balance-sim/... # only if species data changed: python3 tools/balance-sim/export_data.py
node tools/mobile/generate.js        # → tools/mobile/pack (git-ignored)
tools/mobile/sync.sh
cd mobile/android && ./gradlew :app:testDebugUnitTest
cd mobile/ios && swift test
```

To change a rule, change `RULES.md`, `engine.js`, the Kotlin `nh.core.Game` and the Swift
`NHCore` together. Then regenerate the pack and run both test suites.
