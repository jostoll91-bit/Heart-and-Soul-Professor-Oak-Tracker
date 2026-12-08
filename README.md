# Heart & Soul – Professor Oak Challenge Tracker

A mobile-friendly checklist for a **modified Professor Oak Challenge** in
[Pokémon Heart & Soul](https://github.com/PokemonHnS-Development/pokemonHnS)
(a GBA decomp remake of HeartGold/SoulSilver).

> **Status:** Planning / data extraction. No tracker build yet.
> See [`docs/PLAN.md`](docs/PLAN.md) for the full approach and
> [`docs/DECISIONS.md`](docs/DECISIONS.md) for what has been decided so far.

## The challenge

1. Before each gym leader, catch **every Pokémon that is obtainable at that point**
   (wild encounters, gifts, in-game trades, fossils, eggs, Game Corner prizes, statics).
2. Every Pokémon must be raised to the **level of the next gym leader's strongest Pokémon** (cumulative: also the ones caught earlier).
3. Pokémon in their **final evolution stage** – or whose next evolution needs an item that is not available yet ("parked") – only have to be caught,
   not levelled.
4. The run continues through Kanto up to **Red**.

## What the tracker will offer

- **Gym levels tab** – target level for every stage (Johto gyms 1–8, Johto League,
  Kanto gyms, Kanto League, Red). Gyms 5–7 scale with your badge count, so you pick
  your order and the targets update.
- **Encounter checklist** – grouped by stage, with location, method
  (grass / surf / rods / Rock Smash / Headbutt / gift / trade …), time of day
  (Day / Night) and target level. Two checkmarks per Pokémon: *caught* and
  *target level reached or fully evolved*.
- **Field-move toggles** – Old/Good/Super Rod, Surf, Rock Smash, Headbutt etc.
  Each one shows the gym from which it should be available; encounters that need
  it stay greyed out until you tick it.
- Progress saved in the browser, plus **export/import** of progress as a file.

## Data sources

| Data | Source |
| --- | --- |
| Wild encounters, trainer parties, evolutions | Heart & Soul source code (pinned commit, see `docs/PLAN.md`) |
| Cross-check, items, gifts, trades | [pokemonheartsoul.com](https://pokemonheartsoul.com) |
| Story progression / when areas open up | HGSS walkthroughs, adapted to Heart & Soul |

## Disclaimer

Fan project, not affiliated with Nintendo, Game Freak, The Pokémon Company or the
Heart & Soul team. No official artwork or sprites are included.
