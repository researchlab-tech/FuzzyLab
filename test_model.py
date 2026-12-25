"""Verificare reproductibilă: python -m unittest -v test_model."""
import unittest
import numpy as np
from fuzzy_model import *


class FuzzyModelTests(unittest.TestCase):
    def test_requirements(self):
        for name, _, _, passed in nominal_checks():
            with self.subTest(name=name):
                self.assertTrue(passed)

    def test_nine_points(self):
        wanted = np.array([[1,.75,.5,.25,0,0,0,0,0],
                           [0,.25,.5,.75,1,.75,.5,.25,0],
                           [0,0,0,0,0,.25,.5,.75,1]])
        np.testing.assert_allclose(ideal(TABLE_GRID), wanted)
        v,i=Parameters().evaluate(TABLE_GRID)
        np.testing.assert_allclose(v,wanted)
        np.testing.assert_allclose(i,100*wanted)

    def test_perturbations(self):
        v,i=Parameters(ramp_gain_pct=(.2,-.2),
                       output_offset_mv=(1,0,-1),
                       resistance_pct=(.1,0,-.1),
                       reference_mv=1).evaluate(GRID)
        self.assertTrue(np.all((v>=0)&(v<=1)))
        self.assertTrue(np.all(i>=0))
        self.assertGreater(errors(GRID,v,i)[0],0)
        np.testing.assert_allclose(i,100*v/(1+np.array([.001,0,-.001])[:,None]))

    def test_reference_monte_carlo(self):
        reported=np.array([[2.69533767,4.26371534,5.56414134],
                           [2.02094908,3.49714444,4.81206833],
                           [.21256849,.38175689,.55464592]])
        np.testing.assert_allclose(summarize(experiment()),reported,atol=5e-8,rtol=0)

    def test_zero_tolerances(self):
        out=experiment(20,42,Tolerances(0,0,0,0))
        np.testing.assert_allclose(out,0,atol=1e-10,rtol=0)

    def test_reproducibility(self):
        np.testing.assert_array_equal(experiment(12,99),experiment(12,99))
        self.assertFalse(np.array_equal(experiment(12,99),experiment(12,98)))

    def test_invalid_inputs(self):
        for arg in ([-.01],[2.01],[float('nan')]):
            with self.assertRaises(ValueError):ideal(arg)
        with self.assertRaises(ValueError):experiment(0)


if __name__=="__main__":
    unittest.main()
