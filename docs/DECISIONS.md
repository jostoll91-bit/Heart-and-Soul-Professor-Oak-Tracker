# Decision log

| # | Date | Decision |
| --- | --- | --- |
| D1 | 2026-12-08 | Scope: the whole game up to and including **Red**. |
| D2 | 2026-12-08 | "All Pokémon" includes wild encounters, gifts, trades, fossils, statics, eggs (incl. Odd Egg) and **Game Corner** prizes. |
| D3 | 2026-12-08 | Target level = **highest level** in the next gym leader's team. |
| D4 | 2026-12-08 | Output: one self-contained HTML page, progress in the browser, export/import of progress. Everything in English first. |
| D5 | 2026-12-08 | Only **Day** and **Night** exist in Heart & Soul (no morning). |
| D6 | 2026-12-08 | Fishing rods, Surf, Rock Smash and Headbutt become **toggles**. Each shows the gym from which it should be available; dependent encounters are greyed out until ticked. |
| D7 | 2026-12-08 | Primary data source is the Heart & Soul **source code** (pinned commit); pokemonheartsoul.com is used for cross-checks and gaps. |

| D8 | 2026-12-08 | Levelling is **cumulative**: before each gym, every Pokémon that is not fully evolved must be at that gym's target level … |
| D9 | 2026-12-08 | … **unless its next evolution is blocked** by something not yet available (item, e.g. Leaf Stone or Metal Coat). Such a Pokémon is *parked*: no level requirement until the blocker becomes available, then it is evolved. Examples: Bellsprout (traded early) is levelled to 21 → Weepinbell, then parked until a Leaf Stone is obtainable. Onix (obtainable before Gym 1) is parked until the Metal Coat is obtainable. |
| D10 | 2026-12-08 | **Every evolution stage is its own checklist entry** (Pidgey, Pidgeotto and Pidgeot each count). |
| D11 | 2026-12-08 | **Baby Pokémon are required** as soon as breeding them is possible (Day Care + parent available); the Odd Egg is an additional source. |
| D12 | 2026-12-08 | (superseded by D41) Design: **dark "Pokégear" style** – calm dark UI, gold/silver accents, mobile first. |

| D13 | 2026-12-08 | Game version: **Heart & Soul 2.0.6**. |
| D14 | 2026-12-08 | Checklist entries are species (registered = caught or evolved into). Levelling applies to the Pokémon you own: a caught species needs levelling while one of its level/move evolutions is not registered yet. |
| D15 | 2026-12-08 | Friendship and other non-item evolutions count **as soon as possible** (same stage as the pre-evolution, no level requirement). |
| D16 | 2026-12-08 | The 2.0 source code is not public. Wild encounters, evolutions and trainer levels come from the public 1.2.1 source; the 2.0 changelog lists no encounter changes and spot checks against pokemonheartsoul.com (2.0) match. Gifts, trades and statics come from the 2.0 website. |
| D17 | 2026-12-08 | Field moves/rods are toggles. Encounters that need an unticked one are shown greyed in their expected stage and do not count until ticked. |
| D18 | 2026-12-08 | Anything only reachable after Red or with unclear access (Sinjoh Ruins, Alola islands, Paldean Wooper, Noibat) is listed as optional. Unpicked Hoenn starters are unobtainable. |
| D19 | 2026-12-08 | Evolution items also count as available from **wild Pokémon that hold them** (≥ 1 %). Engine roll: 45 % nothing, 45 % common item, 10 % rare item (Compound Eyes: 20/60/20); same item in both slots = 100 %. The tracker shows the best holders and fixed sources as a farming hint. |
| D20 | 2026-12-08 | Ruins of Alph fossils: only the Dome Fossil (Kabuto) is available at the start; Helix/Old Amber moved to "before Gym 5" (Cut or Surf gate) until the playtest confirms (issue #1). |
| D21 | 2026-12-09 | A ticked field move/rod stores the stop where it was ticked; its encounters count from there (issue #3). |
| D22 | 2026-12-09 | German translation: interface plus Pokémon, item, type and location names (PokeAPI); free texts in `data/i18n_de.json`. |
| D23 | 2026-12-09 | Ho-Oh/Lugia: the bird chosen in Setup counts before the Johto League (wing + 8 badges + Master Ball + Kimono Girls), the other in Kanto. |
| D24 | 2026-12-09 | Kingler block south of Fuchsia: no stage change. Routes 19–21, Cinnabar and Seafoam stay reachable from Pallet Town by surfing Route 21. |
| D25 | 2026-12-09 | Kanto wild levels: 1.2.1 values under 38 are shown as "~40" until 2.0 data is available. |
| D26 | 2026-12-09 | Playtest findings that differ from the v1.2.1 data go into `data/overrides_2_0.json` instead of editing extracted files. |
| D27 | 2026-12-09 | Held-item threshold stays at ≥ 1 % (rates confirmed: rare 10 %, common 45 %). |
| D28 | 2026-12-09 | Data source switched to the official 2.0.6 source (`pokehns-expansion`, tag `Release-v2.0.6`). Replaces D16. |
| D29 | 2026-12-09 | The game's obtainable dex (`OBTAINABLE_TO_NATIONAL`, 482 species) defines the checklist. Cosmetic forms count as their species; regional forms are separate entries. |
| D30 | 2026-12-09 | Maps without a night table count for day and night (engine fallback `OW_TIME_OF_DAY_FALLBACK = TIME_DAY`). Supersedes the issue #6 override. |
| D31 | 2026-12-09 | Mahogany shop items, the Rocket Hideout and Whirlpool areas depend on the position of Mahogany in the chosen gym 5–7 order. |
| D32 | 2026-12-09 | Map access questions are answered with a path search over the map data (`tools/reach.py`: walk, Cut, Surf, Rock Smash, Strength, ledges). |
| D33 | 2026-12-09 | Sinjoh bonus content, Alola islands and region-locked evolutions are optional. |
| D34 | 2026-12-09 | Access timings are split into *confirmed* (map path search or script) and *estimated*; only estimates carry the "check" mark. |
| D35 | 2026-12-09 | `tools/reach_world.py` follows the engine's elevation rules (IsElevationMismatchAt, surf mount from elevation 3, dismount onto elevation 3). Story NPCs only block when passed explicitly. |
| D36 | 2026-12-09 | Recommended Johto order Mahogany → Cianwood → Olivine is the default and shown as a recommendation; the order stays free (option, not a rule, #7). Saved orders are kept. |
| D37 | 2026-12-11 | Field moves and rods have a hard earliest stage (`min` in progression.json) from badge and story checks in the scripts; ticks before it are clamped (#9). Path checks before Gym 3 must block Sudowoodo (`--block FLAG_HIDE_SUDOWOODO`): it closes Route 36 west to the National Park/Route 35, not only Route 37. |
| D38 | 2026-12-13 | Odd Egg is an "open" choice: all seven babies count until one is caught, then only that one comes from the egg (#10). |
| D39 | 2026-12-13 | Kind filter uses the sources reaching the earliest stage (`kindsOf`), so ties list a Pokémon under each kind (#11). |
| D40 | 2026-12-30 | Path checks in the Ruins of Alph ignore the puzzle-chamber back passages to B1F (they open only after the puzzles). Extra method needs per map live in `methodNeeds` (#12). |
| D41 | 2026-12-31 | Design changes to the Heart & Soul look (cream menus, Pokédex red, HG gold, SS navy/silver, Poké Ball catch marks); supersedes D12. Numbers use Nunito because the pixel font's 5 reads like an S. |
| D42 | 2026-12-31 | Pixel font is Jersey 15, chosen by the player from four options (Fredoka, DotGothic16, Jersey 15, Nunito only); Pixelify Sans was hard to read, especially its digits. |

## Open questions

- Timing estimates marked **check** in the tracker (e.g. Route 36 before Sudowoodo,
  Route 42 / Mahogany before Gym 4, Ruins of Alph fossils, Tin Tower). Please report
  what you see in game so `data/progression.json` can be corrected.
