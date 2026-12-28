"""
core/monte_carlo.py

The full simulation engine: run THOUSANDS of Vasicek rate paths, and for
each one, reprice the bond using the FINAL simulated rate. This gives us
a full distribution of possible future bond prices/values, instead of a
single point estimate.

This lets us answer risk questions like:
  - What's the average expected price?
  - What's the worst-case (5th percentile) price? (a simple form of
    Value at Risk, a standard risk metric)
  - How wide is the range of outcomes?
"""

from statistics import median

from core.bond import Bond
from core.vasicek import simulate_vasicek_path


def run_monte_carlo(bond: Bond, r0: float, kappa: float, theta: float, sigma: float,
                     horizon_years: float, n_simulations: int = 1000,
                     seed_start: int = 0) -> dict:
    """
    Run n_simulations independent Vasicek paths out to horizon_years,
    reprice the bond using each path's FINAL rate, and summarize the
    resulting distribution of prices.

    The bond AGES along with the simulation: at the horizon, only the cash
    flows still to come are priced (a 15yr bond has 10 years left after a
    5yr horizon). horizon_years must therefore be shorter than the bond's
    maturity, otherwise a ValueError is raised.

    NOTE: these are bond PRICES at the horizon, not total returns. Coupons
    received along the way are not added in.
    """
    if n_simulations < 1:
        raise ValueError(f"n_simulations must be at least 1, got {n_simulations}")
    if not bond.remaining_cash_flows(horizon_years):
        raise ValueError(
            f"horizon_years ({horizon_years}) must be shorter than the bond's "
            f"maturity ({bond.years_to_maturity} years)"
        )

    final_prices = []

    for i in range(n_simulations):
        path = simulate_vasicek_path(
            r0=r0, kappa=kappa, theta=theta, sigma=sigma,
            n_years=horizon_years, seed=seed_start + i
        )
        final_rate = path[-1]

        # Guard against unrealistic negative rates breaking the pricing formula
        final_rate = max(final_rate, -0.0099)

        price = bond.price_at(horizon_years, final_rate)
        final_prices.append(price)

    final_prices.sort()
    n = len(final_prices)

    mean_price = sum(final_prices) / n
    median_price = median(final_prices)
    tail = int(n * 0.05)                       # outcomes to skip at each end
    worst_5pct = final_prices[tail]            # 5th percentile = simple VaR
    best_5pct = final_prices[n - 1 - tail]     # 95th percentile

    return {
        "n_simulations": n_simulations,
        "mean_price": mean_price,
        "median_price": median_price,
        "worst_5pct_price": worst_5pct,
        "best_5pct_price": best_5pct,
        "min_price": final_prices[0],
        "max_price": final_prices[-1],
        "all_prices": final_prices,  # kept for plotting later
    }


if __name__ == "__main__":
    b = Bond(face_value=1000, coupon_rate=0.06, years_to_maturity=15, coupon_frequency=1)

    result = run_monte_carlo(
        bond=b, r0=0.06, kappa=0.15, theta=0.06, sigma=0.02,
        horizon_years=5, n_simulations=5000
    )

    print("15yr, 6% coupon bond, currently priced at par (r=6%)")
    print("Simulating 5,000 possible rate paths, 5 years into the future")
    print("(so the bond has 10 years left when it is repriced):\n")
    print(f"Current price today:        {b.price(0.06):.2f}")
    print(f"Mean simulated price:       {result['mean_price']:.2f}")
    print(f"Median simulated price:     {result['median_price']:.2f}")
    print(f"Worst-case (5th pctile):    {result['worst_5pct_price']:.2f}")
    print(f"Best-case (95th pctile):    {result['best_5pct_price']:.2f}")
    print(f"Absolute min / max seen:    {result['min_price']:.2f} / {result['max_price']:.2f}")
