import unittest
import numpy as np
from ga import Continuous,ga
from models import berlin52,local_search,OPTIMUM
from demo_api import calculate
class UpgradeTests(unittest.TestCase):
    def test_trace(self):
        p=Continuous('Sphere',2);frames=[];a=ga(p,12,10,'AGA-R',7);b=ga(p,12,10,'AGA-R',7,callback=lambda *v:frames.append(v));np.testing.assert_array_equal(a[0],b[0]);np.testing.assert_array_equal(a[2],b[2]);self.assertEqual(len(frames),11)
    def test_2opt(self):
        p=berlin52();self.assertEqual(p.n,52);self.assertEqual(p.dist[0,1],666);x,v,*_=ga(p,12,8,'AGA-R',0);y,k=local_search(p,x);np.testing.assert_array_equal(np.sort(y),np.arange(52));self.assertGreater(k,0);self.assertLessEqual(p.cost(y[None])[0],v);self.assertGreaterEqual(p.cost(y[None])[0],OPTIMUM)
    def test_api(self):
        for problem,method in [('Benchmark','GA'),('TSP','AGA-R+2opt'),('WSN','AGA')]:
            z=calculate(dict(problem=problem,method=method,P=8,G=3,n=8,rounds=4));self.assertTrue(len(z['history'])>=2);self.assertTrue(np.isfinite(z['value']))
        with self.assertRaises(ValueError):calculate({'method':'bad'})
if __name__=='__main__':unittest.main()
