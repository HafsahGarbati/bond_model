import unittest
from core.bond import Bond


class TestBond(unittest.TestCase):
    def setUp(self):
        """
        Set up a sample bond for testing
        Bond Details: 
        - face_value: 1000
        - coupon_rate: 0.05 (5%)
        - maturity_years: 10
        """
        self.face_value = 1000
        self.coupon_rate = 0.05
        self.years_to_maturity = 10
        self.bond = Bond(
            face_value=self.face_value,
            coupon_rate=self.coupon_rate,
            years_to_maturity=self.years_to_maturity
        )

    def test_initialization(self):
        """Test that the bond is initialized correctly"""
        self.assertEqual(self.bond.face_value, self.face_value)
        self.assertEqual(self.bond.coupon_rate, self.coupon_rate)
        self.assertEqual(self.bond.years_to_maturity, self.years_to_maturity)
        self.assertEqual(self.bond.coupon_frequency, 2)  # Default value
        self.assertEqual(self.bond.compounding_frequency, 2)  # Default value

    def test_coupon_payment(self):
        """Test that the coupon payment is calculated correctly"""
        # Coupon payment = (Face Value * Coupon Rate) / Coupon Frequency
        expected_payment = (self.face_value * self.coupon_rate) / 2
        self.assertAlmostEqual(self.bond.coupon_payment, expected_payment)

    def test_present_value_at_maturity(self):
        """Test that the present value at maturity is just the face value"""
        # At maturity, PV should be equal to face value
        self.assertAlmostEqual(self.bond.present_value(0, 0.05), self.face_value)

    def test_present_value_single_period(self):
        """Test present value calculation for a single period"""
        # Bond matures in 1 period (e.g., 6 months if semi-annual)
        # PV = Coupon Payment / (1 + r)
        coupon = self.bond.coupon_payment
        discount_rate = 0.10  # 10%
        expected_pv = coupon / (1 + discount_rate)
        self.assertAlmostEqual(self.bond.present_value(1, discount_rate), expected_pv)

    def test_present_value_flat_yield(self):
        """Test present value calculation with flat yield curve"""
        # For a flat yield curve, PV = sum of all discounted cash flows
        discount_rate = 0.04  # 4%
        num_payments = self.years_to_maturity * self.bond.coupon_frequency
        
        pv_sum = 0
        for t in range(1, num_payments + 1):
            pv_sum += self.bond.coupon_payment / ((1 + discount_rate) ** t)
        
        pv_sum += self.face_value / ((1 + discount_rate) ** num_payments)
        
        self.assertAlmostEqual(
            self.bond.present_value(1, discount_rate), 
            pv_sum, 
            places=6
        )

    def test_present_value_spot_yield_curve(self):
        """Test present value calculation with spot yield curve"""
        # Spot rates for each period
        spot_rates = [0.03, 0.035, 0.04, 0.045, 0.05, 
                      0.055, 0.06, 0.065, 0.07, 0.075]
        
        # Since our bond is annual for simplicity, we'll use the first 10 spot rates
        # Note: In a real implementation, we'd map periods to spot rates
        pv_sum = 0
        for t, rate in enumerate(spot_rates, 1):
            pv_sum += self.bond.coupon_payment / ((1 + rate) ** t)
        
        pv_sum += self.face_value / ((1 + spot_rates[-1]) ** len(spot_rates))
        
        self.assertAlmostEqual(
            self.bond.present_value_spot(spot_rates), 
            pv_sum, 
            places=6
        )

    def test_present_value_flat_yield_coupon_frequency(self):
        """Test PV with different coupon frequency"""
        semi_annual_bond = Bond(
            face_value=1000, 
            coupon_rate=0.05, 
            years_to_maturity=5, 
            coupon_frequency=2
        )
        
        discount_rate = 0.04  # 4%
        num_payments = 5 * 2  # 10 payments
        
        pv_sum = 0
        for t in range(1, num_payments + 1):
            pv_sum += semi_annual_bond.coupon_payment / ((1 + discount_rate) ** t)
        
        pv_sum += 1000 / ((1 + discount_rate) ** num_payments)
        
        self.assertAlmostEqual(
            semi_annual_bond.present_value(1, discount_rate), 
            pv_sum, 
            places=6
        )

    def test_yield_to_maturity_zero_coupon(self):
        """Test YTM for zero coupon bond"""
        zero_coupon_bond = Bond(
            face_value=1000, 
            coupon_rate=0.0, 
            years_to_maturity=5
        )
        
        price = 800  # Bought for 800, matures at 1000
        
        # Use numerical solver to find YTM
        ytm = zero_coupon_bond.yield_to_maturity(price)
        
        # Verify the price at this YTM matches the purchase price
        self.assertAlmostEqual(
            zero_coupon_bond.present_value(1, ytm), 
            price, 
            places=2
        )

    def test_yield_to_maturity_coupon_bond(self):
        """Test YTM for coupon bond"""
        bond = Bond(
            face_value=1000, 
            coupon_rate=0.05, 
            years_to_maturity=10
        )
        
        price = 950  # Bought at a discount
        ytm = bond.yield_to_maturity(price)
        
        # YTM should be greater than coupon rate for discount bond
        self.assertGreater(ytm, bond.coupon_rate)
        
        # Verify the price at this YTM matches the purchase price
        self.assertAlmostEqual(
            bond.present_value(1, ytm), 
            price, 
            places=2
        )

    def test_present_value_input_validation(self):
        """Test input validation for present_value method"""
        with self.assertRaises(ValueError):
            self.bond.present_value(0, -0.05)  # Negative discount rate
        
        with self.assertRaises(ValueError):
            self.bond.present_value(-5, 0.05)  # Negative periods

    def test_yield_to_maturity_input_validation(self):
        """Test input validation for yield_to_maturity method"""
        with self.assertRaises(ValueError):
            self.bond.yield_to_maturity(-100)  # Negative price
        
        with self.assertRaises(ValueError):
            self.bond.yield_to_maturity(2000)  # Price > Face Value (for positive coupon)

    def test_edge_case_zero_maturity(self):
        """Test bond with zero maturity"""
        zero_maturity_bond = Bond(
            face_value=1000, 
            coupon_rate=0.05, 
            years_to_maturity=0
        )
        
        # Should have 0 periods, present value is