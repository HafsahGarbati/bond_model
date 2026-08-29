"""
core/vasicek.py

The Vasicek model for simulating interest rates with MEAN REVERSION:

    dr_t = kappa * (theta - r_t) * dt + sigma * dW_t

kappa (speed)  : how strongly the rate is pulled back toward theta
theta (target) : the long-run average rate
sigma (vol)    : how noisy/random the day-to-day moves are
dW_t           : a small random shock each step (Brownian motion increment)

We simulate this by taking small time steps (dt) and, at each step,
adding BOTH the mean-reversion pull AND a random shock -- this
step-by-step simulation approach is called the "Euler-Maruyama method",
and it's the standard way to simulate any model written with dr_t/dt.
"""

import random


def simulate_vasicek_path(r0: float, kappa: float, theta: float, sigma: float,
                           n_years: float, steps_per_year: int = 252,
                           seed: int = None) -> list:
    """
    Simulate ONE path of the short rate under the Vasicek model.

    r0    : starting rate (e.g. 0.06 for 6%)
    kappa : mean-reversion speed
    theta : long-run average rate
    sigma : volatility of random shocks
    n_years, steps_per_year : together define how many small time steps
                               we take (more steps = smoother, more accurate)

    Returns: list of rates, one per time step, length = n_years*steps_per_year + 1
    """
    if seed is not None:
        random.seed(seed)

    dt = 1 / steps_per_year  # size of each time step, in years
    n_steps = int(n_years * steps_per_year)

    r = r0
    path = [r]

    for _ in range(n_steps):
        mean_reversion_pull = kappa * (theta - r) * dt
        random_shock = sigma * random.gauss(0, 1) * (dt ** 0.5)
        r = r + mean_reversion_pull + random_shock
        path.append(r)

    return path


if __name__ == "__main__":
    # Same starting conditions as the random walk demo, for direct comparison
    start = 0.06
    theta = 0.06     # long-run average = 6%
    kappa = 0.15     # mean-reversion speed (higher = snaps back faster)
    sigma = 0.02     # similar volatility scale to before

    print("Simulating 5 independent 10-year VASICEK paths (mean-reverting):\n")
    print(f"{'Path':>6} | {'Start rate':>10} | {'End rate (10yr later)':>22} | {'Min':>8} | {'Max':>8}")

    for path_num in range(1, 6):
        path = simulate_vasicek_path(
            r0=start, kappa=kappa, theta=theta, sigma=sigma,
            n_years=10, seed=path_num
        )
        print(f"{path_num:>6} | {start:>9.2%} | {path[-1]:>21.2%} | "
              f"{min(path):>7.2%} | {max(path):>7.2%}")

    print()
    print("Compare to the random walk demo: paths now stay clustered near")
    print("theta (6%) instead of drifting to absurd extremes -- this is")
    print("the mean-reversion 'rubber band' at work.")
