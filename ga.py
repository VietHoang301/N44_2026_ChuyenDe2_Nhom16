"""GA engine: minimization, batch fitness, one elite, reproducible random seeds."""
import numpy as np
from time import perf_counter

def ga(p, P=32, G=80, method='GA', seed=0, pc=0.9, pm=0.15, stall=12, callback=None):
    r = np.random.default_rng(seed)
    t = perf_counter()
    pop = p.init(P, r)
    f = p.cost(pop)
    best = pop[f.argmin()].copy()
    val = float(f.min())
    h = [val]
    stale = 0
    if callback is not None:
        callback(0, pop.copy(), best.copy(), val)
    for _ in range(G):
        rate = pm if method == 'GA' else 0.05 + 0.4 * (1 - p.diversity(pop))
        ix = r.integers(P, size=(2, P - 1, 3))
        a, b = pop[np.take_along_axis(ix, f[ix].argmin(-1)[..., None], -1)[..., 0]]
        c = p.cross(a, b, r)
        c = np.where((r.random(P - 1) < pc)[:, None], c, a)
        c = p.mutate(c, rate, r)
        if method == 'AGA-R' and stale >= stall:
            n = max(1, (P - 1) // 5)
            c[-n:] = p.init(n, r)
            stale = 0
        pop = np.vstack([best, c])
        f = np.r_[val, p.cost(c)]
        j = f.argmin()
        stale = 0 if f[j] < val - 1e-12 else stale + 1
        best = pop[j].copy()
        val = float(f[j])
        h.append(val)
        if callback is not None:
            callback(len(h)-1, pop.copy(), best.copy(), val)
    return (best, val, np.array(h), perf_counter() - t)

class Continuous:

    def __init__(self, name='Rastrigin', n=10):
        self.name, self.n = (name, n)
        self.lo, self.hi = {'Sphere': (-5.12, 5.12), 'Rastrigin': (-5.12, 5.12), 'Ackley': (-32.768, 32.768), 'Rosenbrock': (-5, 10)}[name]

    def init(self, m, r):
        return r.uniform(self.lo, self.hi, (m, self.n))

    def cost(self, x):
        if self.name == 'Sphere':
            return (x * x).sum(1)
        if self.name == 'Rastrigin':
            return 10 * self.n + (x * x - 10 * np.cos(2 * np.pi * x)).sum(1)
        if self.name == 'Ackley':
            return -20 * np.exp(-0.2 * np.sqrt((x * x).mean(1))) - np.exp(np.cos(2 * np.pi * x).mean(1)) + 20 + np.e
        return (100 * (x[:, 1:] - x[:, :-1] ** 2) ** 2 + (1 - x[:, :-1]) ** 2).sum(1)

    def diversity(self, p):
        return float(np.clip(2 * p.std(0).mean() / (self.hi - self.lo), 0, 1))

    def cross(self, a, b, r):
        w = r.uniform(-0.25, 1.25, a.shape)
        return np.clip(w * a + (1 - w) * b, self.lo, self.hi)

    def mutate(self, p, pm, r):
        p = p.copy()
        i = np.flatnonzero(r.random(len(p)) < pm)
        j = r.integers(self.n, size=len(i))
        p[i, j] += r.normal(0, 0.04 * (self.hi - self.lo), len(i))
        return np.clip(p, self.lo, self.hi)

class TSP:

    def __init__(self, xy):
        self.xy = np.asarray(xy)
        self.n = len(xy)
        self.dist = np.linalg.norm(self.xy[:, None] - self.xy[None, :], axis=-1)

    def init(self, m, r):
        return np.array([r.permutation(self.n) for _ in range(m)])

    def cost(self, p):
        return self.dist[p, np.roll(p, -1, axis=1)].sum(1)

    def diversity(self, p):
        e = np.sort(np.stack([p, np.roll(p, -1, axis=1)], -1), -1)
        c = e[..., 0] * self.n + e[..., 1]
        return float(1 - (c[:, :, None] == np.roll(c, 1, axis=0)[:, None, :]).any(2).mean())

    def cross(self, a, b, r):
        out = np.empty_like(a)
        for i, (x, y) in enumerate(zip(a, b)):
            l, h = sorted(r.choice(self.n + 1, 2, replace=False))
            seg = x[l:h]
            rest = np.roll(y, -h)
            rest = rest[~np.isin(rest, seg)]
            out[i, l:h] = seg
            out[i, np.r_[np.arange(h, self.n), np.arange(l)]] = rest
        return out

    def mutate(self, p, pm, r):
        p = p.copy()
        for i in np.flatnonzero(r.random(len(p)) < pm):
            l, h = sorted(r.choice(self.n, 2, replace=False))
            p[i, l:h + 1] = p[i, l:h + 1][::-1]
        return p

    def nearest(self):
        path = [0]
        unused = set(range(1, self.n))
        while unused:
            j = min(unused, key=lambda j: self.dist[path[-1], j])
            path.append(j)
            unused.remove(j)
        return np.array(path)

    def two_opt(self, p):
        p = p.copy()
        change = True
        while change:
            change = False
            for i in range(self.n - 1):
                for j in range(i + 2, self.n):
                    if i == 0 and j == self.n - 1:
                        continue
                    a, b, c, d = (p[i], p[i + 1], p[j], p[(j + 1) % self.n])
                    if self.dist[a, c] + self.dist[b, d] + 1e-12 < self.dist[a, b] + self.dist[c, d]:
                        p[i + 1:j + 1] = p[i + 1:j + 1][::-1]
                        change = True
        return p

class WSN:

    def __init__(self, xy, energy, k, bs=(50, 50)):
        self.xy = np.asarray(xy)
        self.energy = np.asarray(energy)
        self.n = len(xy)
        self.k = k
        self.d = np.linalg.norm(xy[:, None] - xy[None, :], axis=-1)
        self.tx = self.radio(self.d)
        self.txbs = self.radio(np.linalg.norm(xy - np.asarray(bs), axis=1))
        self.rx = 4000 * 5e-08
        self.da = 4000 * 5e-09

    @staticmethod
    def radio(d):
        return 4000 * (5e-08 + np.where(d < np.sqrt(1e-11 / 1.3e-15), 1e-11 * d * d, 1.3e-15 * d ** 4))

    def init(self, m, r):
        return np.sort(r.random((m, self.n)).argsort(1)[:, :self.k], 1)

    def allocation(self, p):
        rows = np.arange(len(p))[:, None]
        near = self.d[np.arange(self.n)[None, :, None], p[:, None, :]].argmin(2)
        near[rows, p] = np.arange(self.k)
        heads = p[rows, near]
        counts = (near[:, :, None] == np.arange(self.k)).sum(1)
        cost = self.tx[np.arange(self.n)[None, :], heads].copy()
        cost[rows, p] = (counts - 1) * self.rx + counts * self.da + self.txbs[p]
        return (cost, heads)

    def cost(self, p):
        c, _ = self.allocation(p)
        v = c / np.maximum(self.energy, 1e-12)
        return 0.5 * v.mean(1) + 0.5 * v.max(1)

    def diversity(self, p):
        overlap = (p[:, :, None] == np.roll(p, 1, axis=0)[:, None, :]).any(2).sum(1)
        return float(np.clip((self.k - overlap).mean() / max(1, min(self.k, self.n - self.k)), 0, 1))

    def cross(self, a, b, r):
        scores = r.random((len(a), self.n))
        mask = np.zeros_like(scores, dtype=bool)
        i = np.arange(len(a))[:, None]
        mask[i, a] = True
        mask[i, b] = True
        scores[~mask] = 2
        return np.sort(scores.argsort(1)[:, :self.k], 1)

    def mutate(self, p, pm, r):
        p = p.copy()
        i = np.flatnonzero(r.random(len(p)) < pm)
        if self.k == self.n or not len(i):
            return p
        scores = r.random((len(i), self.n))
        scores[np.arange(len(i))[:, None], p[i]] = 2
        p[i, r.integers(self.k, size=len(i))] = scores.argmin(1)
        return np.sort(p, 1)

def simulate(xy, method, seed=0, rounds=150, initial=0.035, P=12, G=6, bs=(50, 50)):
    r = np.random.default_rng(seed)
    e = np.full(len(xy), initial)
    h = [len(e)]
    en = [e.sum()]
    delivered = 0
    recent = set()
    first = None
    t = perf_counter()
    for _ in range(rounds):
        alive = np.flatnonzero(e > 1e-12)
        if not len(alive):
            break
        k = max(1, round(0.1 * len(alive)))
        p = WSN(xy[alive], e[alive], k, bs)
        if method == 'Direct':
            c = p.txbs
            heads = np.arange(len(alive))
            ch = heads
        else:
            if method == 'LEACH-like':
                pool = np.array([j for j, a in enumerate(alive) if a not in recent], dtype=int)
                if len(pool) < k:
                    recent.clear()
                    pool = np.arange(len(alive))
                ch = np.sort(r.choice(pool, k, replace=False))
                recent.update(alive[ch].tolist())
            elif method == 'Greedy':
                ch = np.sort(np.argsort(p.txbs / p.energy)[:k])
            else:
                ch, *_ = ga(p, P, G, method, int(r.integers(2 ** 32)), stall=3)
            c, heads = p.allocation(ch[None])
            c, heads = (c[0], heads[0])
        if first is None:
            first = (alive[ch], alive[heads])
        ok = e[alive] >= c
        delivered += int((ok & ok[heads]).sum())
        e[alive] = np.maximum(0, e[alive] - c)
        e[e < 1e-12] = 0
        h.append(int((e > 0).sum()))
        en.append(float(e.sum()))
    h = np.array(h)

    def death(n):
        a = np.flatnonzero(h <= n)
        return int(a[0]) if len(a) else np.nan
    return dict(alive=h, energy=np.array(en), FND=death(len(xy) - 1), HND=death(len(xy) // 2), LND=death(0), delivered=delivered, seconds=perf_counter() - t, first=first)
