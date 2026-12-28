"""
core/ytm.py

Solving for Yield to Maturity (YTM): given a bond and its MARKET PRICE,
find the discount rate that would produce that price.

YTM has no closed-form solution, so this uses the bisection method:
repeatedly halve a search range until it narrows in on the answer.
"""

from core.bond import Bond


def solve_ytm(bond: Bond, market_price: float,
              low: float = 0.0001, high: float = 1.0,
              tolerance: float = 0.0001, max_iterations: int = 100,
              verbose: bool = False) -> float:
    """
    Find the YTM (as a decimal rate) that makes bond.price(YTM) == market_price.

    low, high    : the search range for the rate. 0.01% to 100% comfortably
                   covers any realistic bond.
    tolerance    : how close (in currency, e.g. Naira) the computed price
                   must get to market_price before we stop.
    max_iterations: safety cap so we never loop forever.
    verbose      : if True, print each iteration.

    Raises ValueError if the price is not positive, the bond has no cash flows
    left, or no rate between low and high produces market_price.
    """
    if not market_price > 0:  # written this way so NaN is rejected too
        raise ValueError(f"market_price must be positive, got {market_price}")
    if not bond.cash_flows():
        raise ValueError("Bond has no remaining cash flows, so it has no YTM")

    # Bisection only works if the answer lies between low and high. Price falls
    # as the rate rises, so low gives the highest price and high the lowest.
    # Without this check we'd silently return low or high as if it were the YTM.
    highest_price = bond.price(low)
    lowest_price = bond.price(high)
    if not lowest_price <= market_price <= highest_price:
        raise ValueError(
            f"No YTM between {low:.2%} and {high:.2%} gives a price of "
            f"{market_price:.2f} (that range covers prices from "
            f"{lowest_price:.2f} to {highest_price:.2f}). "
            f"Check the price, or widen low/high."
        )

    for iteration in range(max_iterations):
        mid = (low + high) / 2
        price_at_mid = bond.price(mid)
        diff = price_at_mid - market_price

        if verbose:
            print(f"Iter {iteration:>2}: rate={mid:.4%}  "
                  f"price={price_at_mid:.2f}  target={market_price:.2f}  "
                  f"diff={diff:+.4f}")

        # Close enough? Stop here.
        if abs(diff) < tolerance:
            return mid

        # Price came out too HIGH -> we discounted too gently -> raise the rate
        if price_at_mid > market_price:
            low = mid
        # Price came out too LOW -> we discounted too harshly -> lower the rate
        else:
            high = mid

    # If we exit the loop without hitting tolerance, return best estimate anyway
    return (low + high) / 2


if __name__ == "__main__":
    # Round trip: price a bond at 8%, then recover 8% from that price.
    b = Bond(face_value=1000, coupon_rate=0.05, years_to_maturity=3, coupon_frequency=1)

    true_rate = 0.08
    market_price = b.price(true_rate)
    print(f"Bond priced at {true_rate:.2%} discount rate -> market price = {market_price:.2f}")
    print(f"Now solving backwards for YTM from that price only...\n")

    recovered_ytm = solve_ytm(b, market_price, verbose=True)
    print(f"\nRecovered YTM: {recovered_ytm:.4%}  (should match {true_rate:.2%})")
