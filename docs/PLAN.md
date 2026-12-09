# Implementation plan

## 0. Status (2026-12-09)

Since 0.4.0 all game data comes from the official 2.0.6 source (`pokehns-expansion`, tag
`Release-v2.0.6`); see CHANGELOG and D28–D33. The notes below describe the original
1.2.1-based approach and are kept for history.

### 0.1 Original status (2026-12-08)

First working version built: `dist/index.html`. Source pinned to v1.2.1
(commit `751823a`) because the 2.0 source is not public; see D16 in the decision log.
Wild data is filtered to maps reachable from New Bark Town (unused Hoenn maps from the
Emerald base are dropped) and placeholder `SPECIES_NONE` slots are removed. Headbutt and
Rock Smash share one table in the engine; maps with breakable rocks are labelled Rock Smash,
all others Headbutt.

## 1. Goal

One self-contained HTML page (no server, no build step needed to *use* it) that
tells the player, for every stage of the run:

- which Pokémon are obtainable right now and how,
- which level they need before the next gym,
- what is still missing.

## 2. Data sources and how they are used

### 2.1 Primary: Heart & Soul source code

The game is open source:
<https://github.com/PokemonHnS-Development/pokemonHnS>.
Reading the data straight from the source avoids transcription errors from websites.

Pinned commit used for the first extraction:
`751823abaf677020bcd72c45fe3e7cb2b8a576e4` (2026-02-24).

| File | Content |
| --- | --- |
| `src/data/wild_encounters.json` | All wild encounters: land, water (surf), Rock Smash, fishing. Day/Night are separate entries (label suffix `Night`). 577 encounter tables. |
| `src/data/trainer_parties.h` | All trainer teams incl. the three badge-dependent variants of Chuck, Jasmine and Pryce (`_2`, `_3`). |
| `src/data/pokemon/evolution.h` | Evolution methods (trade evolutions are replaced by level/item methods). |
| `data/maps/*/scripts.inc` | Gifts, trades, statics, HM/rod NPCs, item balls – to be checked where the website is incomplete. |

Note: the decomp reuses Emerald map IDs internally (e.g. `MAP_ROUTE101`), so
map IDs must be translated to Johto/Kanto location names. This mapping is part of
the extraction work.

### 2.2 Secondary: pokemonheartsoul.com

- [Wild encounters](https://pokemonheartsoul.com/pokemon-locations-wild-encounters/) – cross-check of the extracted data, readable location names, Headbutt data.
- [Trainer teams](https://pokemonheartsoul.com/trainer-teams/) – cross-check of gym levels.
- [Evolution & breeding](https://pokemonheartsoul.com/evolution-and-breeding/) – evolution methods and baby Pokémon / breeding.
- [Static, gift & trade Pokémon](https://pokemonheartsoul.com/static-gift-trade-pokemon/) – everything that is not a wild encounter.
- [Item locations](https://pokemonheartsoul.com/items-location/) – evolution items.
  **Gaps:** Dusk/Dawn/Shiny Stone, Electirizer, Magmarizer, Protector, Dubious Disc,
  Reaper Cloth, Razor Claw/Fang, Oval Stone, Prism Scale are not listed and have to be
  looked up in the source scripts.

### 2.3 Progression (which area opens when)

Heart & Soul follows the HGSS world. The order in which areas become reachable is
taken from HGSS walkthroughs and Nuzlocke route orders, then checked against Heart &
Soul specifics (new locations such as the Sinjoh house, Ula Ula house, Battle
Frontier lounge). Every location gets an *earliest stage* and optional
*requirements* (e.g. Surf, Whirlpool, Waterfall, Strength, Cut).

## 3. Stages and target levels

Target level = highest level in the gym leader's team (decision D3).
Values extracted from `trainer_parties.h` and identical to the website.

| Stage | Ends with | Target level |
| --- | --- | --- |
| S1 | Gym 1 | 11 |
| S2 | Gym 2 | 16 |
| S3 | Gym 3 | 21 |
| S4 | Gym 4 | 25 |
| S5–S7 | Gyms 5, 6, 7 (free order, see below) | 31–38 |
| S8 | Gym 8 | 45 |
| S9 | Johto League (Champion) | 56 |
| S10–S17 | Kanto gyms 1–8 (order chosen by player) | 60–69 |
| S18 | Kanto League (rematch, Champion) | 70 |
| S19 | Red | 93 |

### 3.1 Badge-dependent gyms

Chuck, Jasmine and Pryce each exist in three versions. Which one you face depends on
how many badges you already have (4, 5 or 6).

| Gym | 4 badges | 5 badges | 6 badges |
| --- | --- | --- | --- |
| Chuck | 31 | 36 | 38 |
| Jasmine | 36 | 36 | 38 |
| Pryce | 33 | 35 | 38 |

Jasmine only returns to her gym after the Secret Potion from the Cianwood pharmacy
(script `OlivineCity_Lighthouse`), so Cianwood is *visited* before Jasmine, but Chuck
does not have to be beaten first. All six orders are possible. The tracker lets the
player pick the order and recalculates targets.

**Recommended order (issue #7): Mahogany → Cianwood → Olivine** (the default since 0.6.0).
Computed for all six orders (expected field moves, data 0.5.0):

| Order (gym 5-6-7) | Targets | Required by gym 5 / 6 / 7 |
| --- | --- | --- |
| Cianwood-Olivine-Mahogany | 31 / 36 / 38 | 232 / 244 / 260 |
| Cianwood-Mahogany-Olivine | 31 / 35 / 38 | 232 / 251 / 260 |
| Olivine-Cianwood-Mahogany | 36 / 36 / 38 | 244 / 244 / 260 |
| Olivine-Mahogany-Cianwood | 36 / 35 / 38 | 244 / 255 / 260 |
| **Mahogany-Cianwood-Olivine** | 33 / 36 / 38 | 250 / 255 / 260 |
| Mahogany-Olivine-Cianwood | 33 / 36 / 38 | 250 / 255 / 260 |

Only 23 species move. 11 item evolutions follow the Mahogany shop. 12 level
evolutions follow the gym 5 target level; that is more leveling, not more access.
Mahogany first is best, and of the two tied orders Cianwood → Olivine follows the
Secret Potion story. It is an option, not a rule: the order stays free.

### 3.2 Kanto gyms

Kanto gym levels do not scale (Lt. Surge 60, Erika 62, Misty 63, Janine 64,
Brock 66, Sabrina 66, Blaine 67, Blue 69). The order is mostly free, so the
player picks it the same way.

## 4. Field moves and key items as toggles

Each method gets a toggle. The tracker shows from which stage it is expected
(HGSS defaults, **to be verified for Heart & Soul**):

| Method | Expected from | Source (HGSS) |
| --- | --- | --- |
| Old Rod | after Gym 1 | Fishing Guru, Route 32 |
| Rock Smash | after Gym 1 | Route 36 |
| Headbutt | after Gym 2 | Ilex Forest |
| Good Rod | during S4 | Olivine City |
| Surf | after Gym 4 | Ecruteak Dance Theater |
| Super Rod | after Johto League | Route 12 (Kanto) |

Area-gating moves (Cut, Strength, Whirlpool, Waterfall) are handled as location
requirements rather than method toggles.

Encounters whose method is not yet ticked are greyed out. Ticking a method early
(or late) is always allowed – the expected stage is only a hint.

## 5. Data model (draft)

```jsonc
// data/stages.json
{ "id": "S5", "label": "Gym 5", "target": { "byBadges": { "4": 31, "5": 36, "6": 38 } } }

// data/obtainables.json – one row per way to get a Pokémon
{
  "species": "Poliwag",
  "location": "Route 30",
  "method": "surf",            // grass | surf | old_rod | good_rod | super_rod |
                               // rock_smash | headbutt | gift | trade | static |
                               // egg | game_corner | fossil | evolution | breeding
  "time": "any",               // day | night | any
  "levels": [15, 24],
  "rate": 96,
  "stage": "S4",               // earliest stage, derived from location + method
  "requires": ["surf"]
}

// data/species.json
{ "name": "Poliwag", "family": "Poliwag", "isFinal": false,
  "evolutions": [{ "to": "Poliwhirl", "method": "level", "value": 25 }] }
```

## 6. Pipeline

1. `tools/extract.py` reads the pinned Heart & Soul source and writes `data/*.json`.
2. `data/progression.yaml` (hand-written) maps locations → earliest stage + requirements.
3. `tools/build.py` merges everything and inlines it into `dist/index.html`.
4. Cross-check script compares the extracted data with pokemonheartsoul.com and lists
   differences for manual review.

## 7. Tracker UI

- Tab **Gyms**: stage list with target levels, order pickers for Johto gyms 5–7 and
  Kanto, method toggles.
- Tab **Checklist**: grouped by stage, cards per species with all ways to obtain it,
  two checkmarks (*caught*, *level done / final*), filters (open only, Day/Night,
  method, search).
- Progress in `localStorage`, export/import as JSON file.
- Mobile first, works offline once loaded.

## 8. Known risks

- Location names: decomp map IDs must be mapped to real locations by hand.
- Progression order is partly judgement; Heart & Soul-specific locations need checking.
- Evolution items missing on the website need source lookups.
- The website's encounter list may lag behind the game version actually played.
