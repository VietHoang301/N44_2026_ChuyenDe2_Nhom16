import numpy as np
from ga import Continuous, TSP, WSN, ga, simulate
from experiment import exact_tsp
r = np.random.default_rng(1)
for name in ('Sphere', 'Rastrigin', 'Ackley', 'Rosenbrock'):
    p = Continuous(name, 10)
    x = np.ones((1, 10)) if name == 'Rosenbrock' else np.zeros((1, 10))
    assert abs(p.cost(x)[0]) < 1e-10
p = TSP(r.uniform(0, 100, (12, 2)))
for _ in range(20):
    a, b = (p.init(20, r), p.init(20, r))
    c = p.mutate(p.cross(a, b, r), 1, r)
    assert np.all(np.sort(c, axis=1) == np.arange(p.n))
for m in ('GA', 'AGA', 'AGA-R'):
    x, v, h, t = ga(p, 20, 20, m)
    assert np.all(np.diff(h) <= 1e-12)
    assert v >= exact_tsp(p) - 1e-09
q = WSN(r.uniform(0, 100, (30, 2)), np.full(30, 0.035), 3)
a, b = (q.init(30, r), q.init(30, r))
c = q.mutate(q.cross(a, b, r), 1, r)
assert np.all(np.diff(c, axis=1) > 0)
assert np.all(q.allocation(c)[0] >= 0)
z = simulate(q.xy, 'AGA', rounds=20)
assert np.all(np.diff(z['alive']) <= 0)
assert np.all(np.diff(z['energy']) <= 1e-12)
print('PASS: benchmark minima, TSP permutation/optimal bound, elitism, WSN feasibility and monotone energy.')
