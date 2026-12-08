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
| D12 | 2026-12-08 | Design: **dark "Pokégear" style** – calm dark UI, gold/silver accents, mobile first. |

## Open questions

- **Q4 – Game version:** which Heart & Soul release is being played (website and
  source may differ)?
- **Q6 – Entries vs. team:** checklist entries are species (registered = caught or
  evolved into). Levelling applies to the Pokémon you actually own, i.e. one
  representative per evolution line. Confirm.
- **Q7 – Friendship / special evolutions** (Golbat → Crobat, Eevee → Espeon/Umbreon,
  Pichu, Togepi …): treat like "parked" (no level requirement, evolve when possible)?
