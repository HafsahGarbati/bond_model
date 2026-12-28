import unittest

from core.bond import Bond
from core.monte_carlo import run_monte_carlo


class TestBondAging(unittest.TestCase):
    def setUp(self):
        self.bond = Bond(face_value=1000, coupon_rate=0.06, years_to_maturity=15)

    def test_zero_elapsed_matches_price(self):
        self.assertAlmostEqual(self.bond.price_at(0, 0.08), self.bond.price(0.08))

    def test_matches_shorter_bond_on_coupon_date(self):
        for freq in (1, 2, 4, 12):
            old = Bond(1000, 0.06, 15, freq)
            short = Bond(1000, 0.06, 10, freq)
            self.assertAlmostEqual(old.price_at(5, 0.08), short.price(0.08))

    def test_between_coupon_dates(self):
        # 2yr annual bond after 6 months: payments are 0.5 and 1.5 years away
        bond = Bond(1000, 0.06, 2)
        expected = 60 / 1.08 ** 0.5 + 1060 / 1.08 ** 1.5
        self.assertAlmostEqual(bond.price_at(0.5, 0.08), expected)

    def test_matured_or_negative_elapsed_rejected(self):
        for elapsed in (15, 20, -1):
            with self.assertRaises(ValueError):
                self.bond.price_at(elapsed, 0.06)


class TestMonteCarloHorizon(unittest.TestCase):
    def run_sim(self, bond, horizon, sigma=0.02, n=20):
        return run_monte_carlo(bond, r0=0.08, kappa=0.0, theta=0.08, sigma=sigma,
                               horizon_years=horizon, n_simulations=n)

    def test_constant_rate_prices_remaining_maturity(self):
        # No volatility and no drift: the rate stays at 8%, so the result must
        # be exactly the price of a bond with 10 years left.
        result = self.run_sim(Bond(1000, 0.06, 15), 5, sigma=0.0, n=3)
        self.assertAlmostEqual(result["mean_price"], Bond(1000, 0.06, 10).price(0.08))

    def test_horizon_at_or_past_maturity_rejected(self):
        for horizon in (3, 5):
            with self.assertRaises(ValueError):
                self.run_sim(Bond(1000, 0.06, 3), horizon)


if __name__ == "__main__":
    unittest.main()
