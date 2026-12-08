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

## Open questions

- **Q1 – Levelling rule:** must *all* non-final Pokémon caught so far be at the
  current gym's level (cumulative), or only the ones caught in the current stage?
- **Q2 – Evolutions as entries:** does each evolution stage count as its own entry
  (e.g. Pidgey, Pidgeotto and Pidgeot all needed), or is the evolution line one entry?
- **Q3 – Babies / Odd Egg:** count babies obtainable by breeding as required once
  both parents are available?
- **Q4 – Game version:** which Heart & Soul release is being played (website and
  source may differ)?
- **Q5 – Design:** see proposal in the chat / issue.
