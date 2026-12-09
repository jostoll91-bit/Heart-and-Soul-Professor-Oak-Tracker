# Heart & Soul – Professor Oak Challenge Tracker

A mobile-friendly checklist for a **modified Professor Oak Challenge** in
[Pokémon Heart & Soul](https://github.com/PokemonHnS-Development/pokehns-expansion) 2.0.6
(a GBA decomp remake of HeartGold/SoulSilver).

**Use it:** open [`dist/index.html`](dist/index.html) in a browser (single self-contained file,
works offline). Progress is saved in the browser; use *Setup → Copy progress* to back it up.

## The challenge

1. Before each boss, catch **every Pokémon obtainable at that point** (wild, gifts,
   trades, fossils, statics, roamers, eggs incl. Odd Egg, Game Corner, breeding, evolutions).
2. Every owned Pokémon that can still evolve by levelling is raised to the
   **level of the next boss's strongest Pokémon** – cumulative, every gym.
3. Fully evolved Pokémon, and Pokémon whose next evolution needs an item that is not
   available yet (*parked*), only have to be caught.
4. The run goes through Kanto up to **Red** (19 stages).

## Features

- **Stage rail** – Gym 1–8, Johto League, Kanto gyms 1–8, Kanto League, Red with target levels.
- **Checklist** – grouped by the stage a Pokémon becomes obtainable, with location,
  method, Day/Night, level and rate. Search, open/all and Day/Night filters, skip button.
- **Field-move toggles** – Old/Good/Super Rod, Headbutt, Rock Smash, Surf. Each shows the
  stage it is expected from (highlighted when due); dependent encounters stay greyed until ticked.
- **Levelling** – per gym list of Pokémon to raise, plus parked Pokémon and what they wait for.
- **Gym levels** – choose your order for Johto gyms 5–7 (their teams scale with badges)
  and for Kanto; targets update everywhere.
- **Setup** – starter and legendary choices, toggles, progress backup/restore.
- **English / German** – switch in the header; German uses the official names.

## Feedback

Playtest findings go into [GitHub Issues](../../issues), one per topic.

## How the data is built

```
python3 tools/extract.py /path/to/pokehns-expansion   # tag Release-v2.0.6, needs gcc; writes data/raw/*.json
python3 tools/reach.py /path/to/pokehns-expansion MapDir x,y   # path search on one map
python3 tools/reach_world.py /path/to/pokehns-expansion --from MAP_X_HNS:x,y --moves surf --show MAP_Y_HNS   # path search across maps
python3 tools/build.py [/path/to/pokeapi/csv]  # writes dist/index.html (csv folder refreshes German names)
```

| File | Content |
| --- | --- |
| `data/raw/*.json` | Extracted from the Heart & Soul 2.0.6 source (encounters, species, evolutions, held items, trainer levels, obtainable dex) |
| `data/progression.json` | Hand-made: earliest stage per location, field-move/item availability, timing estimates |
| `data/specials.json` | Gifts, trades, statics, roamers, Game Corner, eggs (checked against the 2.0.6 scripts) |
| `data/overrides_2_0.json` | Playtest corrections for 2.0 (e.g. day-only encounters) |
| `data/i18n_de.json` | German texts for locations and free-text data |
| `data/raw/names_de.json` | German Pokémon/item/type/location names from PokeAPI |
| `src/index.template.html` | The tracker UI; `build.py` inlines the data |

See [`docs/PLAN.md`](docs/PLAN.md) and [`docs/DECISIONS.md`](docs/DECISIONS.md) for the
reasoning and the decision log.

## Disclaimer

Fan project, not affiliated with Nintendo, Game Freak, The Pokémon Company or the
Heart & Soul team. No official artwork or sprites are included.
