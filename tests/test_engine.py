import unittest
from app.main import dashboard,metrics,routes,simulate,Scenario,optimize,Budget,save,saved,delete
class Engine(unittest.TestCase):
 def test_data(self):
  self.assertEqual(sum(len(routes(m)) for m in range(1,13)),144)
 def test_capacity(self):
  r=routes(12)[0];self.assertEqual(metrics(r,0)['passengers'],0);self.assertLessEqual(metrics(r)['lf'],1)
 def test_baseline(self):
  r=routes(12)[0];x=simulate(Scenario(month=12,code=r['code'],flights=r['flights'],seats=r['seats'],cost=r['cost'],demand_change=0,fare_change=0));self.assertTrue(all(v==0 for v in x['delta'].values()))
 def test_budget(self):
  x=optimize(Budget(month=12,flights=8,hours=30));self.assertLessEqual(x['flights'],8);self.assertLessEqual(x['hours'],30);self.assertGreaterEqual(x['gain'],0)
 def test_zero(self):
  self.assertEqual(optimize(Budget(month=12,flights=0,hours=0))['gain'],0)
 def test_persistence(self):
  r=routes(12)[0];s=Scenario(name='test',month=12,code=r['code'],flights=7,seats=160,cost=10000,demand_change=0,fare_change=0);i=save(s)['id'];self.assertTrue(any(x['id']==i for x in saved()));delete(i);self.assertFalse(any(x['id']==i for x in saved()))
if __name__=='__main__':unittest.main()
