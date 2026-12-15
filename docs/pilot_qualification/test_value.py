"""Guard the accounting basis and sign of adverse scenarios."""

import unittest

from value import estimate


class ValueTest(unittest.TestCase):
    def test_fraction_and_cost(self):
        r = estimate(3600, 1, 0.1, 4, 10, 2, 1, 10, 2, 5)["scenarios"]
        self.assertAlmostEqual(r[0]["whole_workflow_ratio"], 100 / 99.1)
        self.assertAlmostEqual(r[-1]["whole_workflow_ratio"], 1 / 0.19)
        for x in r:
            self.assertAlmostEqual(x["annual_allocated_core_hours_saved"], 36)
            self.assertAlmostEqual(x["first_year_net"], 55)
            self.assertAlmostEqual(x["payback_months"], 120 / 65)
            self.assertAlmostEqual(x["first_year_total_vendor_ceiling"], 60)

    def test_adverse(self):
        for speed in [1, 2]:
            r = estimate(3600, 1, speed, 4, 10, 2, 1, 10, 2, 5)["scenarios"]
            self.assertIsNone(r[0]["payback_months"])
            self.assertLessEqual(r[0]["whole_workflow_ratio"], 1)

    def test_invalid(self):
        for x in [0, -1, float("nan")]:
            with self.assertRaises(ValueError):
                estimate(3600, x, 0.1, 4, 10, 2, 1, 10, 2, 5)


if __name__ == "__main__":
    unittest.main()
