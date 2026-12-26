# Circadian Automata — Test Data

Our inhabitants as small automata in a circadian mini-world, after Conway's Game of Life. Test data for experimenting — v0 model, uncalibrated; the benchmark comes later, against real camera and PWA counts.

## The model

100 inhabitants on a 10×10 grid. Each one is a finite-state machine with four states — HOME, WORK, LEISURE, SOCIAL. Transitions are guarded by the circadian clock (hour of day), the neighbours (Conway-style local field), and the strength of the current intention, which decays with a half-life of about 8 hours. On the evening of day 2 a festival in the square raises the SOCIAL payoff. One tick is one hour; the run is 48 hours; the seed is fixed (20261226), so every run replays exactly.

## What the run says

- HOME, mean 00:00–05:00: **81 of 100**
- WORK, mean 08:00–09:00: **37 of 100**
- SOCIAL, mean 18:00–21:00, day 1 (ordinary evening): **31 of 100**
- SOCIAL, mean 18:00–21:00, day 2 (festival evening): **40 of 100**
- Peak SOCIAL, any hour: **69**

## Contents

- `index.html` — this page, for the browser
- `articles/01-living-grid.md` — Dr. Elena Vasilescu (imaginary) on Conway
- `articles/02-small-automata-big-days.md` — Prof. Marcus Hale (imaginary) on state machines
- `articles/03-why-intentions-fade.md` — Dr. Ana-Maria Ionescu (imaginary) on emergence and incentives
- `notebooks/circadian-automata.ipynb` — the executed notebook
- `notebooks/build_circadian_automata.py` — the script that builds and runs it
- `charts/` — the two figures (SVG)
- `runs/2026-12-26-circadian-automata.json` — the run log

## Model notes — the grow-it test, applied twice

The first version failed its own test: the morning commute never happened (WORK at 08:00 was 3 of 100) and the evening crowd swallowed the grid (SOCIAL peaked at 97). Two fixes: the clock now knocks every hour (re-evaluate with probability 0.50) and contagion was weakened (four SOCIAL neighbours to join, not three). The numbers above are the fixed version.
