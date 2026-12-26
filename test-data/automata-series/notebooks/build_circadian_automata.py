"""Build and execute the circadian-automata notebook.

Model: 100 inhabitants on a 10x10 grid (matching the personality sample size).
Each inhabitant is a small finite-state machine with states HOME / WORK /
LEISURE / SOCIAL. Transitions are guarded by the circadian clock (hour of
day), by neighbour counts (Conway-style local field), and by intention
strength, which decays with a half-life of ~8 hours. A festival on the
evening of day 2 raises the SOCIAL payoff (an incentive landscape).

Fixed seed 20261226: every run replays exactly.
"""
import json
import os
import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor

BASE = os.path.expanduser("~/workspace/proactivity/automata-series")
NB_DIR = os.path.join(BASE, "notebooks")
CHART_DIR = os.path.join(BASE, "charts")
RUN_DIR = os.path.join(BASE, "runs")
for d in (NB_DIR, CHART_DIR, RUN_DIR):
    os.makedirs(d, exist_ok=True)

nb = nbf.v4.new_notebook()
nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}}

cells = []

cells.append(nbf.v4.new_markdown_cell(
    "# Circadian automata — small state machines in a mini-world\n\n"
    "100 inhabitants on a 10×10 grid. Each inhabitant is a finite-state machine with four states "
    "(HOME, WORK, LEISURE, SOCIAL). Transitions are guarded by three things: the circadian clock "
    "(hour of day), the neighbours (Conway-style local field, Moore neighbourhood), and the strength "
    "of the current intention, which decays with a half-life of about 8 hours. On the evening of day 2 "
    "a festival in the square raises the SOCIAL payoff — an incentive landscape.\n\n"
    "Fixed seed 20261226: every run replays exactly. Companion articles: `articles/01-living-grid.md`, "
    "`articles/02-small-automata-big-days.md`, `articles/03-why-intentions-fade.md`."))

cells.append(nbf.v4.new_code_cell(
    "import json\n"
    "import numpy as np\n"
    "import pandas as pd\n"
    "import matplotlib.pyplot as plt\n"
    "from matplotlib.colors import ListedColormap\n\n"
    "SEED = 20261226\n"
    "rng = np.random.default_rng(SEED)\n"
    "N = 10            # 10x10 grid = 100 inhabitants (matches the personality sample)\n"
    "HOURS = 48        # two days, one tick = one hour\n"
    "STATES = ['HOME', 'WORK', 'LEISURE', 'SOCIAL']\n"
    "HALF_LIFE_H = 8.3          # intention strength half-life in hours\n"
    "DECAY = 0.5 ** (1.0 / HALF_LIFE_H)   # per-hour decay factor (~0.92)\n"
    "FADE_BELOW = 0.25          # intention fades below this strength\n"
    "FESTIVAL_HOURS = {42, 43, 44, 45}   # day 2, 18:00-21:00: festival in the square\n\n"
    "def circadian_weights(hour):\n"
    "    \"\"\"Preference over [HOME, WORK, LEISURE, SOCIAL] for an hour of day.\"\"\"\n"
    "    h = hour % 24\n"
    "    if h >= 22 or h < 7:    # night\n"
    "        return np.array([0.80, 0.02, 0.08, 0.10])\n"
    "    if 7 <= h < 10:         # morning\n"
    "        return np.array([0.15, 0.65, 0.05, 0.15])\n"
    "    if 10 <= h < 18:        # day\n"
    "        return np.array([0.10, 0.60, 0.15, 0.15])\n"
    "    return np.array([0.20, 0.05, 0.35, 0.40])   # evening 18-21\n\n"
    "print('seed', SEED, '| decay per hour', round(DECAY, 4), '| half-life', HALF_LIFE_H, 'h')"))

cells.append(nbf.v4.new_code_cell(
    "# --- state: grid of objectives (0..3) and intention strengths ---\n"
    "state = rng.choice(4, size=(N, N), p=circadian_weights(0))\n"
    "strength = rng.uniform(0.5, 1.0, size=(N, N))\n\n"
    "def neighbour_counts(grid):\n"
    "    \"\"\"Count of Moore neighbours (toroidal) in each state. Returns (N, N, 4).\"\"\"\n"
    "    counts = np.zeros((N, N, 4), dtype=int)\n"
    "    for s in range(4):\n"
    "        m = (grid == s).astype(int)\n"
    "        total = np.zeros((N, N), dtype=int)\n"
    "        for di in (-1, 0, 1):\n"
    "            for dj in (-1, 0, 1):\n"
    "                if di == 0 and dj == 0:\n"
    "                    continue\n"
    "                total += np.roll(np.roll(m, di, axis=0), dj, axis=1)\n"
    "        counts[:, :, s] = total\n"
    "    return counts\n\n"
    "def step(grid, strength, hour):\n"
    "    \"\"\"One hour: decay, loneliness, contagion, fading, festival.\"\"\"\n"
    "    counts = neighbour_counts(grid)\n"
    "    festival = hour in FESTIVAL_HOURS\n"
    "    new_grid = grid.copy()\n"
    "    new_strength = strength * DECAY\n"
    "    for i in range(N):\n"
    "        for j in range(N):\n"
    "            s = grid[i, j]\n"
    "            same = counts[i, j, s]\n"
    "            if same == 0:\n"
    "                new_strength[i, j] *= 0.85   # loneliness: fades faster\n"
    "            # contagion: three or more SOCIAL neighbours pull you to the square\n"
    "            social_n = counts[i, j, 3]\n"
    "            threshold = 3 if festival else 4\n"
    "            p_join = 0.30 if festival else 0.15\n"
    "            if s != 3 and social_n >= threshold and rng.random() < p_join:\n"
    "                new_grid[i, j] = 3\n"
    "                new_strength[i, j] = 0.8\n"
    "                continue\n"
    "            # fading intention: pick a new objective\n"
    "            if new_strength[i, j] < FADE_BELOW:\n"
    "                w = circadian_weights(hour).copy()\n"
    "                if festival:\n"
    "                    w[3] *= 2.0   # festival doubles the SOCIAL payoff\n"
    "                w = w * (1.0 + 0.3 * counts[i, j] / 8.0)  # neighbours bend the odds\n"
    "                w = w / w.sum()\n"
    "                new_grid[i, j] = rng.choice(4, p=w)\n"
    "                new_strength[i, j] = rng.uniform(0.6, 1.0)\n"
    "            # the clock knocks: each hour, some inhabitants re-evaluate\n"
    "            # against the time of day (else the morning commute never happens,\n"
    "            # because intentions outlive the night)\n"
    "            elif rng.random() < 0.50:\n"
    "                w = circadian_weights(hour).copy()\n"
    "                if festival:\n"
    "                    w[3] *= 2.0\n"
    "                w = w * (1.0 + 0.3 * counts[i, j] / 8.0)\n"
    "                w = w / w.sum()\n"
    "                new_grid[i, j] = rng.choice(4, p=w)\n"
    "                new_strength[i, j] = rng.uniform(0.6, 1.0)\n"
    "    return new_grid, new_strength\n\n"
    "print('model defined: states', STATES)"))

cells.append(nbf.v4.new_code_cell(
    "# --- run 48 hours, record the share of each objective + grid snapshots ---\n"
    "shares = []\n"
    "snapshots = {}\n"
    "for hour in range(HOURS):\n"
    "    if hour in (0, 8, 12, 20):\n"
    "        snapshots[hour] = state.copy()\n"
    "    vals, cnt = np.unique(state, return_counts=True)\n"
    "    share = {STATES[v]: int(c) for v, c in zip(vals, cnt)}\n"
    "    shares.append({'hour': hour, **{s: share.get(s, 0) for s in STATES}})\n"
    "    state, strength = step(state, strength, hour)\n"
    "snapshots[47] = state.copy()\n"
    "df = pd.DataFrame(shares)\n"
    "df.head(10)"))

cells.append(nbf.v4.new_code_cell(
    "# --- figure 1: shares over two days (festival band shaded) ---\n"
    "fig, ax = plt.subplots(figsize=(9, 4.5))\n"
    "for s in STATES:\n"
    "    ax.plot(df['hour'], df[s], label=s)\n"
    "ax.axvspan(42, 46, color='gold', alpha=0.25, label='festival (day 2, 18:00-21:00)')\n"
    "ax.set_xlabel('hour (0 = midnight, day 1)')\n"
    "ax.set_ylabel('inhabitants')\n"
    "ax.set_title('Objectives over two days — 100 inhabitants as small automata')\n"
    "ax.set_xlim(0, 47)\n"
    "ax.legend(ncol=5, loc='upper center', bbox_to_anchor=(0.5, -0.14))\n"
    "fig.tight_layout()\n"
    "fig.savefig('charts/shares-over-two-days.png', dpi=150)\n"
    "fig.savefig('charts/shares-over-two-days.svg')\n"
    "plt.show()"))

cells.append(nbf.v4.new_code_cell(
    "# --- figure 2: the grid at five moments ---\n"
    "cmap = ListedColormap(['#5b7fa6', '#e0a458', '#7fb069', '#c65d7b'])\n"
    "fig, axes = plt.subplots(1, 5, figsize=(11, 2.6))\n"
    "labels = {0: '00:00 day 1', 8: '08:00 day 1', 12: '12:00 day 1', 20: '20:00 day 1', 47: '23:00 day 2'}\n"
    "for ax, h in zip(axes, [0, 8, 12, 20, 47]):\n"
    "    ax.imshow(snapshots[h], cmap=cmap, vmin=0, vmax=3)\n"
    "    ax.set_title(labels[h], fontsize=9)\n"
    "    ax.set_xticks([]); ax.set_yticks([])\n"
    "fig.suptitle('Where everybody is — HOME blue, WORK amber, LEISURE green, SOCIAL rose')\n"
    "fig.tight_layout()\n"
    "fig.savefig('charts/grid-snapshots.png', dpi=150)\n"
    "fig.savefig('charts/grid-snapshots.svg')\n"
    "plt.show()"))

cells.append(nbf.v4.new_code_cell(
    "# --- what the run says ---\n"
    "evening_d1 = df[(df['hour'] >= 18) & (df['hour'] <= 21)]['SOCIAL'].mean()\n"
    "evening_d2 = df[(df['hour'] >= 42) & (df['hour'] <= 45)]['SOCIAL'].mean()\n"
    "night_home = df[(df['hour'] % 24 >= 0) & (df['hour'] % 24 <= 5)]['HOME'].mean()\n"
    "morning_work = df[(df['hour'] % 24 >= 8) & (df['hour'] % 24 <= 9)]['WORK'].mean()\n"
    "summary = {\n"
    "    'seed': SEED,\n"
    "    'inhabitants': N * N,\n"
    "    'hours': HOURS,\n"
    "    'mean SOCIAL 18:00-21:00 day 1 (no festival)': round(float(evening_d1), 1),\n"
    "    'mean SOCIAL 18:00-21:00 day 2 (festival)': round(float(evening_d2), 1),\n"
    "    'mean HOME 00:00-05:00': round(float(night_home), 1),\n"
    "    'mean WORK 08:00-09:00': round(float(morning_work), 1),\n"
    "    'peak SOCIAL (any hour)': int(df['SOCIAL'].max()),\n"
    "}\n"
    "for k, v in summary.items():\n"
    "    print(f'{k}: {v}')\n"
    "with open('runs/2026-12-26-circadian-automata.json', 'w') as f:\n"
    "    json.dump(summary, f, indent=2)\n"
    "print('run log written')"))

nb.cells = cells

ep = ExecutePreprocessor(timeout=300, kernel_name="python3")
ep.preprocess(nb, {"metadata": {"path": BASE}})
out_path = os.path.join(NB_DIR, "circadian-automata.ipynb")
with open(out_path, "w") as f:
    nbf.write(nb, f)
print("notebook written and executed:", out_path)
