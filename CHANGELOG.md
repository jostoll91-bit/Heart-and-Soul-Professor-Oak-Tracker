# Changelog

All notable changes to the tracker. Dates are YYYY-MM-DD.

## [0.8.2] – 2026-12-31

### Changed
- Font: **Jersey 15** replaces Pixelify Sans for headings, tabs, buttons and numbers. It keeps
  the pixel look but its digits read clearly. Text stays in Nunito.

## [0.8.1] – 2026-12-31

### Fixed
- Tabs: labels no longer spill out of their tab on phones; tabs keep their width, text is
  left-aligned, and on very narrow screens the tab bar scrolls sideways.

## [0.8.0] – 2026-12-31

### Changed
- New look in the style of Heart & Soul; content and logic unchanged:
  - Cream menu background, framed text boxes like the in-game menus.
  - Pokédex-red header with a badge route (gold badges for beaten stages, hopping cursor).
  - SoulSilver navy tabs; HeartGold gold for selections.
  - **Poké Balls instead of check marks** for caught Pokémon, with a short wobble.
  - Type tags in their game colours; EXP-style progress bar.
  - Fonts: Pixelify Sans for headings, Nunito for text and numbers.

## [0.7.1] – 2026-12-30

### Fixed
- Ruins of Alph: the Headbutt trees (Smeargle) need Surf as well (#12, confirmed in game).
  Encounters can now name extra methods per map (`methodNeeds` in progression.json); the card
  shows them as "+ Surf". Smeargle moves from Gym 3 to Gym 5.

## [0.7.0] – 2026-12-13

### Added
- Checklist filter by kind (#11): **Catch** (wild, fishing, Headbutt, static, roaming),
  **Evolve**, **Breed** and **Receive** (gifts, trades, fossils, Game Corner). Multi-select;
  no selection shows everything. Each button counts the open Pokémon of the current section.
  The filter uses the way(s) that make a Pokémon available earliest, so a Pokémon can appear
  under more than one. The choice is saved.

### Fixed
- Odd Egg (#10): only one baby hatches. All seven count until one is caught; that one becomes
  the Odd Egg choice (Setup → Your choices), and the others count only through other ways
  (breeding or wild). An already caught baby sets the choice automatically.

## [0.6.2] – 2026-12-11

### Fixed
- Old Rod: earliest stage is Gym 2, because the rod is only available after Gym 1
  (confirmed in game). A tick before that counts from Gym 2.

## [0.6.1] – 2026-12-11

### Fixed
- Field moves can no longer be ticked earlier than the game allows (#9). Ticking Headbutt
  before Gym 2 showed the Headbutt Pokémon too early. Each method now has an earliest stage
  taken from the 2.0.6 scripts; a tick before that counts from there (also for ticks you
  already saved):
  - Headbutt: from Gym 3. `FLAG_GET_HEADBUTT` comes from Bugsy; the Ilex tutor is behind the
    cut tree.
  - Rock Smash: from Gym 4. The HM is given only after Sudowoodo, which needs the
    SquirtBottle after Gym 3.
  - Good Rod: from Gym 4 (Olivine).
  - Surf: from Gym 5 (Badge 4).
  - Super Rod: from Kanto.

## [0.6.0] – 2026-12-09

### Added
- Gym levels → Johto gyms 5–7: recommended order **Mahogany → Cianwood → Olivine** with the
  reason and a button "Use recommended order" (#7). All six orders were computed: Mahogany
  first makes 250 Pokémon required before gym 5 instead of 232, because the Mahogany shop
  opens the item evolutions (Electivire, Gliscor, Weavile, Togekiss, …) that early.

### Changed
- New default order of gyms 5–7 is the recommended one. An order you already saved is kept;
  use the button to switch.
- Docs: Olivine can also come first. Jasmine only needs the Secret Potion from Cianwood,
  not Chuck's badge.

## [0.5.0] – 2026-12-09

### Added
- `tools/reach_world.py`: path search across all 2.0.6 maps (connections, warps, ledges,
  elevation levels, surf on/off rules, Waterfall tiles, Cut/Rock Smash/Strength/Whirlpool
  objects, optional story blockers such as Sudowoodo).
- Setup → Data now lists *confirmed* access rules (with the reason) separately from the
  remaining *estimates* (#8).

### Changed (checked against the 2.0.6 maps and scripts, #8)
- Route 42, Mt. Mortar 1F, Mahogany Town, Route 43 and Lake of Rage are reachable on foot
  once Sudowoodo is gone → before Gym 4 (e.g. Farfetch'd, Girafarig, Skarmory, Venomoth).
- Route 27 and Route 26 are directly connected in Heart & Soul; with Surf you reach Route 26
  without Waterfall → Kanto starters before Gym 5. Tohjo Falls (entrance part) also before Gym 5.
- Whirl Islands 1F, B1F, B2F and B1F (inner) need only Surf → before Gym 5.
- Mt. Mortar B1F needs Surf; Mt. Mortar 2F needs Waterfall (8th badge).
- Mew: the Old Sea Map is a hidden item in Vermilion City. Jirachi: white rock outside Mt. Moon
  at night, no item. Both confirmed for Kanto.
- Route 36 and Ruins of Alph confirmed (playtest + path search).

### Still estimated
- Slowpoke Well B2F, Whirl Islands B3F/Descent, Tin Tower floors, Johto Safari Zone areas,
  Celebi (GS Ball), roaming Lati, Battle Frontier trade, Baoba gifts.

## [0.4.1] – 2026-12-09

### Fixed
- Setup → Data still described the old 1.2.1 data source; it now names the 2.0.6 source.

## [0.4.0] – 2026-12-09

### Changed – data now comes from the Heart & Soul 2.0.6 source
- New extractor `tools/extract.py` reads the official 2.0 source
  ([pokehns-expansion](https://github.com/PokemonHnS-Development/pokehns-expansion),
  tag `Release-v2.0.6`). The 1.2.1 extractor moved to `tools/legacy/`.
- Wild encounters with the real 2.0 Day/Night tables and levels (Kanto ~40 estimate removed).
  A map without a night table uses its day table at night, as the game does.
- Species list = the game's own obtainable dex (482 Pokémon); cosmetic forms (Unown letters,
  Castform, Dudunsparce) count as their species, regional forms stay separate.
- Held items from 2.0.6: Slowpoke holds a Lagging Tail, not a King's Rock, so Slowking moves
  from "before Gym 2" to "before Gym 4" (King's Rock in Slowpoke Well B2F). Magikarp and
  Misdreavus no longer hold evolution items.
- Trade evolutions use the item directly (Onix + Metal Coat etc.).
- Mahogany shop sells most evolution items after the Rocket Hideout. The hideout must be
  cleared before Pryce, so these items, the hideout and the deep Whirl Islands (Whirlpool +
  Pryce's badge) follow your chosen order of gyms 5–7.
- Waterfall needs the 8th badge: Tohjo Falls, Route 26 (Kanto starters) and Mt. Mortar 2F
  move to "before the Johto League".
- Breeding uses Gen 9 rules: baby Pokémon hatch without incense (e.g. Azurill before Gym 3).
- Ditto (Routes 34/35) and Eevee (Johto Safari Zone) are now wild encounters.
- New gifts: Bagon, Beldum, Castform, Medicham from Baoba's Safari quest.
- Sinjoh area (Routes 49/50, Snowswept Cavern, Sinjoh Ruins) listed as optional bonus content.
- Leafeon and Glaceon only evolve at Hoenn locations in 2.0.6, so they are listed as optional.

### Fixed
- Fossils (#1): Kabuto on foot before Gym 1; Aerodactyl needs Surf, Omanyte needs Surf +
  Strength (via Union Cave B1F). Checked with the new path search `tools/reach.py`.
- Union Cave 1F: the day-only entry from 0.3.1 (#6) was removed again; the game falls back to
  the day table at night, so Sandshrew and Cubone also appear at night.

## [0.3.1] – 2026-12-09

### Added
- `data/overrides_2_0.json`: playtest corrections for Heart & Soul 2.0, applied on top
  of the extracted v1.2.1 data.

### Changed
- Ilex Forest is reachable before Gym 2 (grass, Surf, rods). Headbutt there still
  needs Cut first and stays expected from Gym 3 (#5). New before Gym 2: e.g. Paras,
  Venonat (night), Psyduck (night grass).
- Union Cave 1F: Sandshrew and Cubone only appear by day, as shown in the in-game
  Pokédex (#6).

### Confirmed
- Wild held item chances (10 % rare, 45 % common) match both the source code and
  pokemonheartsoul.com; Slowking via King's Rock from Slowpoke stays required before Gym 2.

## [0.3.0] – 2026-12-09

### Added
- English/German switch (EN/DE) in the header (#4). German covers the interface and
  Pokémon, item, type and location names (official names from PokeAPI); search finds
  both languages. Texts live in `data/i18n_de.json`.
- Setup choice "first legendary bird": the chosen one of Ho-Oh/Lugia is required before
  the Johto League, the other in Kanto (wing from Pewter City).
- Ditto and Eevee in the Johto Safari Zone (added in Heart & Soul 2.0.5).

### Changed
- Field moves and rods count from the stop where you tick them, not from the start (#3).
  Fishing encounters on Route 29/30 no longer jump into "before Gym 1". Old ticks are
  converted to the expected stage.
- Omanyte and Aerodactyl fossils moved to "before Gym 5" with a check mark; only Kabuto
  stays before Gym 1 (#1, waiting for playtest results).
- Kanto wild levels below 38 from the 1.2.1 data are shown as "~40" (2.0 change).
- "Levelling" renamed to "Leveling" (US spelling).

### Fixed
- The page no longer jumps to the top when you tick something lower down (#2).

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
