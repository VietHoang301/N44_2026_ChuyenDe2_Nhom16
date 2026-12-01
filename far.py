from ga import *
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
OUT = Path(__file__).parent / 'results'
rows = []
histories = {}
for s in range(5):
    xy = np.random.default_rng(8000 + s).uniform(0, 100, (30, 2))
    for method in ['Direct', 'LEACH-like', 'Greedy', 'GA', 'AGA', 'AGA-R']:
        z = simulate(xy, method, s, bs=(50, 180))
        rows.append([s, method] + [z[k] for k in ['FND', 'HND', 'LND', 'delivered', 'seconds']])
        histories.setdefault(method, []).append(z['alive'])
pd.DataFrame(rows, columns=['seed', 'method', 'FND', 'HND', 'LND', 'delivered', 'seconds']).to_csv(OUT / 'wsn_far.csv', index=False)
fig, ax = plt.subplots(figsize=(6.2, 3.3))
for m, z in histories.items():
    ax.plot(np.mean([np.pad(h, (0, 151 - len(h)), mode='edge') for h in z], 0), label=m)
ax.set(xlabel='Round', ylabel='Alive nodes', title='Base station (50, 180)')
ax.legend(fontsize=8, ncol=2)
ax.grid(alpha=0.2)
fig.tight_layout()
fig.savefig(OUT / 'wsn_far_alive.png', dpi=150)
