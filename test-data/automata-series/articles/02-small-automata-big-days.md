# Small Automata, Big Days

*Featuring Prof. Marcus Hale — an imaginary expert in state machines. The expert is invented; the methods he discusses are real.*

## Is this a state machine?

Yes. That is the short answer, and it is worth saying plainly, because it gives us the whole mathematics for free.

Each inhabitant is a **finite-state machine**: a small set of states, and rules for moving between them. The states are the objectives — HOME, WORK, LEISURE, SOCIAL. The transitions are the rules: *if it is evening and three neighbours are SOCIAL, move to SOCIAL; if your intention has faded below its strength, pick a new objective; if it is night, go HOME.*

A state machine has no memory beyond its current state and a few numbers — here, the strength of the current intention. That is exactly what we want: an inhabitant simple enough to understand, numerous enough to surprise us.

## The clock is the forcing

A plain state machine sits still until something happens. Ours is driven by the **circadian clock**: the tick is one hour, the day is the cycle. The clock changes the odds — WORK is likely at 09:00 and unlikely at 02:00 — so the same rules produce a morning, a midday and an evening. In the language of the field, this is a **timed automaton**: transitions guarded by the time of day.

Add one more ingredient and the machine comes alive: **chance**. When several transitions are possible, the inhabitant picks between them with weighted odds — the circadian preference, bent a little by what the neighbours are doing. That makes it a *stochastic* automaton: the same morning never repeats exactly, but the pattern of mornings stays recognizable. And because we fix the random seed, any run can be replayed exactly — the same numbers, every time.

## One automaton, a hundred automata

One inhabitant is a state machine. A hundred of them, each watching its neighbours, is a **cellular automaton** — Conway's grid again, with richer cells. The two views are the same system seen from different heights: from above, the neighbourhood; from inside, one person deciding what to do next.

This is also how Mesa — the engine we already chose — works in practice: agents with states, rules, and a schedule that steps them one tick at a time. Nothing in this design asks for a new framework. It asks for rules we can write down, a clock, and a seed.

## Real methods used

- Finite-state machines: states, transitions, guards.
- Timed automata: transitions guarded by the time of day.
- Stochastic automata: weighted choice, fixed seed, replayable runs.
- Cellular automata: the neighbourhood as a grid of interacting machines.
- Mesa agent-based modeling (research journal, entry 2): agents with state, rules and a schedule.

*Second article of the automata series, 2026-12-26. Companion notebook: `notebooks/circadian-automata.ipynb`.*
