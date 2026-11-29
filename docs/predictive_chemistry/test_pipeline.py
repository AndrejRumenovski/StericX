"""Independent witnesses for normalizations, spatial summaries and leakage controls."""
import unittest
import numpy as np
from normalization import apparent_energy_ratio,apparent_energy_ee,R_KCAL
from features import region_summary
from modeling import evaluate,splits,paired


class ResearchPipelineTests(unittest.TestCase):
    def test_selectivity_endpoints(self):
        self.assertAlmostEqual(apparent_energy_ee(80,300)['value'],R_KCAL*300*np.log(9))
        self.assertEqual(apparent_energy_ee(0,300)['value'],0)
        self.assertIsNone(apparent_energy_ee(100,300)['value'])
        self.assertIsNone(apparent_energy_ratio(0,0,300)['value'])
        self.assertIsNone(apparent_energy_ee(None,300)['value'])
        with self.assertRaises(ValueError):apparent_energy_ratio(1,2,None)
        with self.assertRaises(ValueError):apparent_energy_ee(101,300)
        self.assertAlmostEqual(apparent_energy_ee(-80,300)['value'],-apparent_energy_ee(80,300)['value'])

    def test_rounding_boundary_is_censoring(self):
        r=apparent_energy_ee(99.5,350,.5)
        self.assertIsNone(r['rounding_energy_bounds'][1])
        self.assertLess(r['rounding_energy_bounds'][0],r['value'])

    def test_regions_uniform_and_permutation(self):
        q=np.full((3,4),4.);o=np.full((3,8),2.)
        self.assertEqual(region_summary(q,o),[4.,4.,0.,2.,2.,0.])
        q=np.array([[1.,2,3,4]]*3);o=np.array([[1.,2,3,4,5,6,7,8]]*3)
        # Cyclic changes of quadrant origin and reflections preserve these summaries.
        self.assertEqual(region_summary(q,o),region_summary(np.roll(q,1,axis=1),o[:,::-1]))
        self.assertEqual(region_summary(q,o),region_summary(q[:,::-1],o[:,::-1]))

    def test_group_scaling_and_heldout_label_independence(self):
        x=np.arange(16,dtype=float).reshape(8,2);x[-2:]+=1000
        y=np.array([0.,1,3,2,4,6,5,7]);groups=np.array(['a','a','b','b','c','c','d','d']);ids=np.array(list('ABCDEFGH'))
        a=evaluate(x,y,groups,ids,'ridge');altered=y.copy();altered[-2:]=[-1000,1000]
        b=evaluate(x,altered,groups,ids,'ridge')
        fa=next(f for f in a['folds'] if f['held_out_family']=='d')
        fb=next(f for f in b['folds'] if f['held_out_family']=='d')
        self.assertEqual(fa['alpha'],fb['alpha']);np.testing.assert_allclose(fa['training_scaler_mean'],x[:6].mean(axis=0))
        self.assertEqual([r['predicted'] for r in a['predictions'][-2:]],[r['predicted'] for r in b['predictions'][-2:]])
        for train,test,g in splits(groups):self.assertFalse(set(groups[train])&set(groups[test]))

    def test_paired_identity_and_sign(self):
        y=np.arange(6,dtype=float);groups=np.array(['a','a','b','b','c','c'])
        r=paired(y,y+1,y+1,groups);self.assertEqual(r['delta_rmse'],0);self.assertEqual(r['cluster_bootstrap_95'],[0,0])
        r=paired(y,y+1,y,groups);self.assertEqual(r['cluster_bootstrap_95'],[-1,-1]);self.assertEqual(r['exact_one_sided_family_sign_flip_p'],.125)


if __name__=='__main__':unittest.main(verbosity=2)
