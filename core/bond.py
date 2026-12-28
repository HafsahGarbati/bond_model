"""
core/bond.py

The foundation of the whole project: represent a bond's cash flows,
and price it by discounting those cash flows back to today.

Everything else (YTM, duration, convexity, simulation) will
call into this module.
"""

import math
from dataclasses import dataclass


@dataclass
class Bond:
    """
    A plain-vanilla fixed-coupon bond.

    face_value      : amount repaid at maturity (e.g. 1000)
    coupon_rate     : ANNUAL coupon rate as a decimal (e.g. 0.05 for 5%)
    years_to_maturity: how many years until the bond matures
    coupon_frequency : coupon payments per year (1 = annual, 2 = semi-annual)
    """
    face_value: float
    coupon_rate: float
    years_to_maturity: float
    coupon_frequency: int = 1

    def cash_flows(self):
        """
        Builds the full list of (time_in_years, cash_amount) the bondholder
        receives. Every period pays a coupon; the FINAL period also repays
        the face value.

        If the maturity is not a whole number of periods (e.g. 2.5 years with
        annual coupons), payments are counted BACK from maturity, so the first
        one arrives early (0.5, 1.5, 2.5). As with any bond bought between
        coupon dates, that first coupon is still paid in full.

        Returns: list of tuples [(t1, cf1), (t2, cf2), ...]
        """
        periods = self.years_to_maturity * self.coupon_frequency
        # The tiny tolerance stops floating-point noise from adding a payment
        n_periods = math.ceil(periods - 1e-9)
        is_whole = abs(periods - n_periods) < 1e-9
        coupon_per_period = (self.coupon_rate * self.face_value) / self.coupon_frequency

        flows = []
        for i in range(1, n_periods + 1):
            # time in years for this payment
            if is_whole:
                t = i / self.coupon_frequency
            else:
                t = self.years_to_maturity - (n_periods - i) / self.coupon_frequency
            cash = coupon_per_period
            if i == n_periods:
                cash += self.face_value  # final payment includes principal
            flows.append((t, cash))
        return flows

    def price(self, discount_rate: float) -> float:
        """
        Price the bond by discounting every cash flow back to today
        using a single flat discount rate (annualized).

        This is the core PV formula:
            PV = sum( CF_t / (1 + r)^t )
        """
        total = 0.0
        for t, cash in self.cash_flows():
            total += cash / (1 + discount_rate) ** t
        return total

    def remaining_cash_flows(self, elapsed_years: float):
        """
        The cash flows still to come once elapsed_years have passed, with
        times re-measured from that future date.

        Payments due on or before that date have already been paid out, so
        they are dropped. A payment originally due at t is now only
        (t - elapsed_years) away.
        """
        if elapsed_years < 0:
            raise ValueError("elapsed_years cannot be negative")

        # The tiny tolerance stops floating-point noise from keeping a payment
        # that falls exactly on the valuation date.
        return [(t - elapsed_years, cash) for t, cash in self.cash_flows()
                if t > elapsed_years + 1e-9]

    def price_at(self, elapsed_years: float, discount_rate: float) -> float:
        """
        Price the bond as of elapsed_years from now, discounting only the
        cash flows that remain. price_at(0, r) is the same as price(r).

        Coupons already received are NOT included. Between coupon dates this
        is the "dirty" price (it includes accrued interest).
        """
        flows = self.remaining_cash_flows(elapsed_years)
        if not flows:
            raise ValueError(
                f"Bond has already matured after {elapsed_years} years "
                f"(years_to_maturity={self.years_to_maturity})"
            )
        return sum(cash / (1 + discount_rate) ** t for t, cash in flows)


if __name__ == "__main__":
    # Quick sanity check using the example we just worked through by hand:
    # face 1000, 5% annual coupon, 3 years, discount rate 5% -> price ~ 1000
    b = Bond(face_value=1000, coupon_rate=0.05, years_to_maturity=3, coupon_frequency=1)

    print("Cash flows:", b.cash_flows())
    print()
    print(f"{'Discount rate':>15} | {'Price':>10} | Relative to face value")
    for r in [0.03, 0.05, 0.08]:
        p = b.price(r)
        relation = "PREMIUM (r < coupon)" if r < b.coupon_rate else \
                   "DISCOUNT (r > coupon)" if r > b.coupon_rate else \
                   "PAR (r = coupon)"
        print(f"{r:>14.2%} | {p:>10.2f} | {relation}")
