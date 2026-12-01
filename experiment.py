import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
from functools import lru_cache
from scipy.stats import wilcoxon
from ga import *
OUT = Path(__file__).parent / 'results'
OUT.mkdir(exist_ok=True)
METHODS = ['GA', 'AGA', 'AGA-R']

def exact_tsp(p):

    @lru_cache(None)
    def dp(mask, j):
        if mask == 1 << j:
            return p.dist[0, j]
        prev = mask ^ 1 << j
        return min((dp(prev, i) + p.dist[i, j] for i in range(1, p.n) if prev >> i & 1))
    return min((dp((1 << p.n) - 2, j) + p.dist[j, 0] for j in range(1, p.n)))

def pso(p, P, G, seed):
    r = np.random.default_rng(seed)
    t = perf_counter()
    x = p.init(P, r)
    v = np.zeros_like(x)
    b = x.copy()
    f = p.cost(x)
    g = b[f.argmin()].copy()
    h = [float(f.min())]
    for i in range(G):
        j = np.delete(np.arange(P), i % P)
        v[j] = 0.7 * v[j] + 1.4 * r.random(x[j].shape) * (b[j] - x[j]) + 1.4 * r.random(x[j].shape) * (g - x[j])
        x[j] = np.clip(x[j] + v[j], p.lo, p.hi)
        z = p.cost(x[j])
        ok = z < f[j]
        b[j[ok]] = x[j[ok]]
        f[j[ok]] = z[ok]
        g = b[f.argmin()].copy()
        h.append(float(f.min()))
    return (g, h[-1], np.array(h), perf_counter() - t)

def plot_history(name, hs):
    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    for m, h in hs.items():
        ax.plot(np.median(h, axis=0), label=m)
    if not name.startswith('TSP'):
        ax.set_yscale('symlog', linthresh=1e-06)
    ax.set(xlabel='Generation', ylabel='Median best objective', title=name)
    ax.legend()
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(OUT / f'{name}.png', dpi=150)
    plt.close(fig)

def run():
    rows = []
    for name in ['Sphere', 'Rastrigin', 'Ackley', 'Rosenbrock', 'TSP-12', 'TSP-30']:
        tsp = name.startswith('TSP')
        n = int(name.split('-')[1]) if tsp else 10
        p = TSP(np.random.default_rng(2026 + n).uniform(0, 100, (n, 2))) if tsp else Continuous(name, n)
        hs = {}
        for m in METHODS + ([] if tsp else ['PSO']):
            hs[m] = []
            for s in range(10):
                sol, val, h, t = pso(p, 32, 80, s) if m == 'PSO' else ga(p, 32, 80, m, s)
                rows.append([name, s, m, val, t])
                hs[m].append(h)
                if tsp and s == 0 and (m == 'AGA-R'):
                    np.savez(OUT / f'{name}.npz', xy=p.xy, tour=sol, reference=exact_tsp(p) if n == 12 else np.nan)
                    fig, ax = plt.subplots(figsize=(5, 3.4))
                    ax.plot(*p.xy[np.r_[sol, sol[0]]].T, 'o-')
                    ax.set(title=f'{name}: AGA-R, seed 0', xlabel='x', ylabel='y')
                    fig.tight_layout()
                    fig.savefig(OUT / f'{name}_tour.png', dpi=150)
                    plt.close(fig)
        if tsp:
            for m in ['NN', 'NN+2opt']:
                t = perf_counter()
                sol = p.nearest()
                sol = p.two_opt(sol) if m == 'NN+2opt' else sol
                rows.append([name, 0, m, p.cost(sol[None])[0], perf_counter() - t])
        plot_history(name, hs)
        print(name, flush=True)
    df = pd.DataFrame(rows, columns=['problem', 'seed', 'method', 'cost', 'seconds'])
    df.to_csv(OUT / 'optimization.csv', index=False)
    df.groupby(['problem', 'method']).agg(mean=('cost', 'mean'), std=('cost', 'std'), best=('cost', 'min'), seconds=('seconds', 'mean')).to_csv(OUT / 'summary.csv')
    tests = []
    for name, g in df[df.method.isin(METHODS)].groupby('problem'):
        tab = g.pivot(index='seed', columns='method', values='cost')
        a, b = (tab.GA, tab['AGA-R'])
        tests.append((name, 1.0 if np.allclose(a, b, atol=1e-12, rtol=0) else wilcoxon(a, b).pvalue))
    pd.DataFrame(tests, columns=['problem', 'p_raw']).to_csv(OUT / 'wilcoxon.csv', index=False)
    par = []
    for kind, vals in [('P', [16, 32, 64]), ('pc', [0.6, 0.9, 1]), ('pm', [0.05, 0.15, 0.4])]:
        for v in vals:
            for s in range(5):
                kw = dict(P=32, G=80, seed=s)
                kw[kind] = v
                _, f, _, t = ga(Continuous('Rastrigin'), **kw)
                par.append([kind, v, s, f, t])
    pd.DataFrame(par, columns=['parameter', 'value', 'seed', 'cost', 'seconds']).to_csv(OUT / 'parameters.csv', index=False)
    wr = []
    wh = {}
    for s in range(5):
        xy = np.random.default_rng(8000 + s).uniform(0, 100, (30, 2))
        for m in ['Direct', 'LEACH-like', 'Greedy'] + METHODS:
            z = simulate(xy, m, s)
            wr.append([s, m] + [z[k] for k in ['FND', 'HND', 'LND', 'delivered', 'seconds']])
            wh.setdefault(m, []).append(z)
            if s == 0 and m == 'AGA-R':
                ch, heads = z['first']
                fig, ax = plt.subplots(figsize=(5, 3.8))
                ax.scatter(*xy.T, label='Sensors')
                ax.scatter(*xy[ch].T, marker='s', label='CH')
                ax.scatter(50, 50, marker='*', s=120, label='BS')
                for i, j in enumerate(heads):
                    if i != j:
                        ax.plot(*xy[[i, j]].T, alpha=0.35)
                for j in ch:
                    ax.plot([xy[j, 0], 50], [xy[j, 1], 50], '--')
                ax.legend()
                ax.set(xlabel='x (m)', ylabel='y (m)', title='WSN, first round, AGA-R')
                fig.tight_layout()
                fig.savefig(OUT / 'wsn_topology.png', dpi=150)
                plt.close(fig)
        print('WSN', s, flush=True)
    pd.DataFrame(wr, columns=['seed', 'method', 'FND', 'HND', 'LND', 'delivered', 'seconds']).to_csv(OUT / 'wsn.csv', index=False)
    for k, label in [('alive', 'Alive nodes'), ('energy', 'Residual energy (J)')]:
        fig, ax = plt.subplots(figsize=(6.2, 3.3))
        for m, z in wh.items():
            ax.plot(np.mean([np.pad(a[k], (0, 151 - len(a[k])), mode='edge') for a in z], 0), label=m)
        ax.set(xlabel='Round', ylabel=label)
        ax.legend(fontsize=8, ncol=2)
        ax.grid(alpha=0.2)
        fig.tight_layout()
        fig.savefig(OUT / f'wsn_{k}.png', dpi=150)
        plt.close(fig)
if __name__ == '__main__':
    run()
