# Changelog

All notable changes to the tracker. Dates are YYYY-MM-DD.

## [0.2.1] – 2026-12-08

### Fixed
- Level targets stop where the level-evolution chain ends: a Caterpie only needs
  Lv 10 (fully evolved as Butterfree), a Bellsprout stops at Lv 21 (Weepinbell,
  then parked until a Leaf Stone) even if the gym level is higher.

## [0.2.0] – 2026-12-08

### Added
- Evolution items held by wild Pokémon count as available (≥ 1 % chance:
  45 % common / 10 % rare slot, 100 % when both slots match).
- Farming hints on item evolutions and parked Pokémon, e.g.
  "Metal Coat: wild Magnemite 10 % (Gym 4); Mahogany shop (Gym 8)".
- Version number shown under Setup → Data.

### Changed
- Earlier stages through held items: Slowking before Gym 2; Steelix, Scizor,
  Politoed, Sylveon, Mismagius before Gym 4; Kingdra, Magnezone before Gym 5.

## [0.1.0] – 2026-12-08

### Added
- First version of the tracker (`dist/index.html`), published as a private page.
- 19 stages: Johto gyms 1–8, Johto League, Kanto gyms 1–8, Kanto League, Red.
- Selectable order for Johto gyms 5–7 (badge-scaled teams) and Kanto gyms.
- Checklist with wild encounters (location, method, Day/Night, level, rate),
  gifts, trades, statics, roamers, eggs, Game Corner, evolutions and breeding.
- Toggles for Old/Good/Super Rod, Headbutt, Rock Smash and Surf; dependent
  encounters stay greyed until ticked.
- Levelling tab: cumulative level targets per gym, parked Pokémon.
- Progress saved in the browser, copy/paste backup.
- Data pipeline: `tools/extract.py`, `tools/build.py`, `data/progression.json`,
  `data/specials.json`.

### Known issues
- Ruins of Alph fossils: only the Dome Fossil is probably available at the
  start (Helix Fossil and Old Amber still listed as before Gym 1).
- Kanto wild levels come from v1.2.1; in 2.0 Kanto encounters are about Lv 40.
- Mt. Mortar, Route 42 and Mahogany Town were reworked in 2.0; timings there
  are estimates.
- Johto Safari Zone changes from 2.0.5 (Ditto, Eevee, earlier access) not included yet.
