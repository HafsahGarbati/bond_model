"""
core/ytm.py

Solving for Yield to Maturity (YTM): given a bond and its MARKET PRICE,
find the discount rate that would produce that price.

We can't solve this algebraically (see explanation in chat), so we use
the bisection method: repeatedly halve a search range until we've
narrowed in on the answer.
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
    verbose      : if True, print each iteration so you can watch it converge.
    """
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
    # Reality check: take the bond from Phase 1, price it at r=8%,
    # then feed that PRICE back in and confirm we recover r=8%.
    b = Bond(face_value=1000, coupon_rate=0.05, years_to_maturity=3, coupon_frequency=1)

    true_rate = 0.08
    market_price = b.price(true_rate)
    print(f"Bond priced at {true_rate:.2%} discount rate -> market price = {market_price:.2f}")
    print(f"Now solving backwards for YTM from that price only...\n")

    recovered_ytm = solve_ytm(b, market_price, verbose=True)
    print(f"\nRecovered YTM: {recovered_ytm:.4%}  (should match {true_rate:.2%})")
