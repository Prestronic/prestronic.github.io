# The Neighbourhood as a Living Grid

*Featuring Dr. Elena Vasilescu — an imaginary expert in cellular automata. The expert is invented; the methods she discusses are real.*

## What Conway actually built

In 1970, John Horton Conway published the Game of Life: a grid of cells, each alive or dead, updated by three local rules. A live cell with two or three live neighbours survives. A dead cell with exactly three live neighbours becomes alive. Everything else dies — of loneliness (fewer than two neighbours) or overcrowding (more than three).

Nothing in the rules mentions gliders, oscillators or still lifes. Yet they appear. That is the whole point: **local rules, global patterns**. The pattern is not programmed in; it grows.

## Translating Life into objectives

Our inhabitants are not alive-or-dead cells. They are cells with an *objective*: HOME, WORK, LEISURE or SOCIAL. The translation is direct:

- **Birth:** if three or more of your neighbours are SOCIAL, a social intention is born in you. You join them at the square.
- **Survival:** if some neighbours share your objective, it survives — you are not alone in it.
- **Death by loneliness:** if nobody around you shares your objective, it fades. You drift, and a new intention takes its place.
- **Death by overcrowding:** if everyone piles into one objective, some leave — the square is full, the queue is long, the payoff drops.

Watch the grid over a day and you see the same families Conway saw. A **still life**: the night, everyone HOME, nothing moving. An **oscillator**: the morning commute, WORK by day, HOME by night, back and forth. A **glider**: the evening crowd, moving across the grid toward the square and the shops, holding its shape as it travels.

## Why this matters for our world

Two things follow. First, we do not need to script the day. We only need the rules and the clock — the pattern of the day *emerges*, and if it does not look like a real day, the rules are wrong, not the inhabitants. That is the grow-it test from our own research journal: if you cannot grow it, you have not explained it.

Second, the grid gives us something to measure. How many inhabitants are SOCIAL at 20:00? How fast does the evening crowd form? How long does it last? Those numbers are the benchmark — later, against real counts from the cameras and the PWA log.

## Real methods used

- Conway's Game of Life (1970): local neighbour-count rules on a grid.
- Cellular automata: the grid as the world, the rule as the physics.
- The grow-it test (Sugarscape, via "Simulating Reality at Scale") — research journal, entry 2.
- The waiting loop and the pulse (AI Village study) — research journal, entry 3: the schedule is what an intention meets when the old one fades.

*First article of the automata series, 2026-12-26. Companion notebook: `notebooks/circadian-automata.ipynb`.*
