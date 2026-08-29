"""
core/risk_metrics.py

Duration & Convexity: measuring how sensitive a bond's price is to
changes in interest rates.

Duration  = 1st-order sensitivity (linear approximation)
Convexity = 2nd-order correction (captures the CURVE, not just the slope)
"""

from core.bond import Bond


def macaulay_duration(bond: Bond, discount_rate: float) -> float:
    """
    Weighted-average time to receive cash flows, where weights are each
    cash flow's share of total present value.

        D_mac = sum( t * PV(CF_t) ) / Price
    """
    price = bond.price(discount_rate)
    weighted_sum = 0.0
    for t, cash in bond.cash_flows():
        pv_of_cf = cash / (1 + discount_rate) ** t
        weighted_sum += t * pv_of_cf
    return weighted_sum / price


def modified_duration(bond: Bond, discount_rate: float) -> float:
    """
    Converts Macaulay Duration into a direct, usable number:
    approx. % price change for a 1% (100bp) change in yield.

        D_mod = D_mac / (1 + r)
    """
    d_mac = macaulay_duration(bond, discount_rate)
    return d_mac / (1 + discount_rate)


def convexity(bond: Bond, discount_rate: float) -> float:
    """
    Convexity captures the CURVATURE of the price-yield relationship.

    Duration alone assumes price moves in a straight line as rates change,
    but the real relationship is a curve (we saw this in Phase 1 -- price
    doesn't fall linearly as rate rises, it falls at a DECREASING rate).
    Convexity corrects for that curve, and matters more for large rate moves.

        Convexity = sum( t * (t+1) * CF_t / (1+r)^(t+2) ) / Price
    """
    price = bond.price(discount_rate)
    total = 0.0
    for t, cash in bond.cash_flows():
        total += (t * (t + 1) * cash) / (1 + discount_rate) ** (t + 2)
    return total / price


def estimate_price_change(bond: Bond, discount_rate: float, rate_change: float) -> dict:
    """
    Compare THREE ways of estimating a bond's new price after a rate shift:
      1. Duration-only approximation (straight-line, 1st order)
      2. Duration + Convexity approximation (curved, 2nd order)
      3. The EXACT price, by just re-running the full pricing formula

    This lets you SEE how much accuracy convexity adds, especially for
    bigger rate_change values.
    """
    price_now = bond.price(discount_rate)
    d_mod = modified_duration(bond, discount_rate)
    conv = convexity(bond, discount_rate)

    # 1st-order (duration only): % change ~= -D_mod * rate_change
    duration_only_pct = -d_mod * rate_change
    duration_only_price = price_now * (1 + duration_only_pct)

    # 2nd-order (duration + convexity correction)
    duration_convexity_pct = (-d_mod * rate_change) + (0.5 * conv * rate_change ** 2)
    duration_convexity_price = price_now * (1 + duration_convexity_pct)

    # Exact, by just recomputing price at the new rate
    exact_price = bond.price(discount_rate + rate_change)

    return {
        "price_now": price_now,
        "duration_only_estimate": duration_only_price,
        "duration_convexity_estimate": duration_convexity_price,
        "exact_price": exact_price,
    }


if __name__ == "__main__":
    # Use a longer bond so duration/convexity effects are visible
    b = Bond(face_value=1000, coupon_rate=0.06, years_to_maturity=15, coupon_frequency=1)
    r = 0.06

    d_mac = macaulay_duration(b, r)
    d_mod = modified_duration(b, r)
    conv = convexity(b, r)

    print(f"Bond: 15yr, 6% coupon, priced at r={r:.0%}")
    print(f"Price:               {b.price(r):.2f}")
    print(f"Macaulay Duration:   {d_mac:.3f} years")
    print(f"Modified Duration:   {d_mod:.3f}")
    print(f"Convexity:           {conv:.3f}")
    print()

    print("Testing a SMALL rate move (+0.5%) vs a LARGE one (+3%):")
    print(f"{'Rate change':>12} | {'Duration-only':>14} | {'Dur+Convexity':>14} | {'Exact price':>12}")
    for shock in [0.005, 0.03]:
        result = estimate_price_change(b, r, shock)
        print(f"{shock:>+11.1%} | {result['duration_only_estimate']:>14.2f} | "
              f"{result['duration_convexity_estimate']:>14.2f} | {result['exact_price']:>12.2f}")
