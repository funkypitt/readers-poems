# Reader’s Poems

One public-domain poem a day, 365 days a year, in English, French, German, Spanish, Portuguese or Russian. Each language carries its own canon of 365 complete poems written originally in that language, ordered so eras, authors and poetic forms alternate from day to day. Text-only reading page, home-screen widgets, no network permission: nothing leaves the phone.

## Key points

- Opens straight onto today’s poem on a warm laid-paper book page in Literata serif (sans and mono optional), with a discreet `◐` theme button in the top bar to switch between **paper**, **white on black**, **black on white**, and the eight Plume colour palettes.
- Six independent 365-poem anthologies (`en`, `fr`, `de`, `es`, `pt`, `ru`) checked against cached public-domain editions (poems first published by 1930, authors deceased by 1945; see `docs/CORPUS_RULES.md` and each `tools/corpus/<lang>/SOURCES.md` for what is checked and what is not; poems capped at 140 lines for daily reading, with Jorge Manrique’s complete *Coplas* as sole monumental exception, and pre-1931 editions used for authors such as Emily Dickinson and Wilfred Owen); one or several languages can be ticked, with a discreet inline switcher (`fr · en`) when more than one is active.
- Tapping the date or `⋯` → *previous days* opens up to the last seven past days without unveiling upcoming days.
- `⋯` → *share text* and *share as PDF* (`readers-poems-<author>-<title>.pdf`, typeset in Literata on A4) hand the poem to the system share sheet.
- Long verses wrap with a hanging indent so lineation and stanza breaks remain legible on narrow screens.
- Ships a built-in tile for **Reader’s Launcher** (`content://com.freedomfighter.readerspoems/today`), a standard Android home-screen widget, and iOS **WidgetKit** home-screen and lock-screen widgets showing today’s poem title and author.
- No `INTERNET` permission, no account, no analytics; preferences live locally on the device.

## Build

- Android: `python3 tools/strings.py && python3 tools/validate_corpus.py && JAVA_HOME=~/jdk-21 ./gradlew assembleRelease testDebugUnitTest`
- iOS (XcodeGen): `cd ios && xcodegen generate && ./scripts/shots.sh --build-only`

## Licences

- Code: GNU General Public License v3.0 (`LICENSE`).
- Poems: Public domain worldwide.
- Fonts: Literata (SIL Open Font License 1.1, `docs/Literata-OFL.txt`), Roboto and Roboto Mono (Apache License 2.0).
