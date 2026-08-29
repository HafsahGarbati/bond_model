"""
core/bond.py

The foundation of the whole project: represent a bond's cash flows,
and price it by discounting those cash flows back to today.

Everything else we build (YTM, duration, convexity, simulation) will
call into this module.
"""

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
        Build the full list of (time_in_years, cash_amount) the bondholder
        receives. Every period pays a coupon; the FINAL period also repays
        the face value.

        Returns: list of tuples [(t1, cf1), (t2, cf2), ...]
        """
        n_periods = int(round(self.years_to_maturity * self.coupon_frequency))
        coupon_per_period = (self.coupon_rate * self.face_value) / self.coupon_frequency

        flows = []
        for i in range(1, n_periods + 1):
            t = i / self.coupon_frequency  # time in years for this payment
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
