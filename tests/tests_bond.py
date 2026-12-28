import unittest

from core.bond import Bond
from core.ytm import solve_ytm


class TestBond(unittest.TestCase):
    def setUp(self):
        self.bond = Bond(face_value=1000, coupon_rate=0.05, years_to_maturity=3)

    def test_cash_flows(self):
        self.assertEqual(self.bond.cash_flows(), [(1, 50), (2, 50), (3, 1050)])

    def test_price_at_par(self):
        self.assertAlmostEqual(self.bond.price(0.05), 1000, places=2)

    def test_price_below_par(self):
        self.assertAlmostEqual(self.bond.price(0.08), 922.69, places=2)

    def test_ytm_recovers_rate(self):
        price = self.bond.price(0.08)
        self.assertAlmostEqual(solve_ytm(self.bond, price), 0.08, places=4)

    def test_ytm_rejects_impossible_prices(self):
        for price in (-100, 0, 5000):
            with self.assertRaises(ValueError):
                solve_ytm(self.bond, price)

    def test_semi_annual_cash_flows(self):
        bond = Bond(1000, 0.05, 1, coupon_frequency=2)
        self.assertEqual(bond.cash_flows(), [(0.5, 25), (1, 1025)])

    def test_fractional_maturity_cash_flows(self):
        self.assertEqual(Bond(1000, 0.05, 2.5).cash_flows(),
                         [(0.5, 50), (1.5, 50), (2.5, 1050)])
        self.assertEqual(Bond(1000, 0.05, 0.4).cash_flows(), [(0.4, 1050)])


if __name__ == "__main__":
    unittest.main()