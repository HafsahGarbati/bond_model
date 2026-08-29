"""
core/naive_random_walk.py

TEACHING FILE — not used by the rest of the project.

Demonstrates why a pure random walk is a BAD model for interest rates,
by just running it and looking at what happens.
"""

import random


def simulate_random_walk(start_rate: float, n_years: int, n_steps_per_year: int,
                          daily_vol: float, seed: int = None):
    """
    rate_today = rate_yesterday + random_noise

    No pull back toward any "normal" level -- just pure accumulation
    of random shocks over time.
    """
    if seed is not None:
        random.seed(seed)

    rate = start_rate
    path = [rate]
    n_steps = n_years * n_steps_per_year

    for _ in range(n_steps):
        shock = random.gauss(0, daily_vol)
        rate = rate + shock
        path.append(rate)

    return path


if __name__ == "__main__":
    # Start at a realistic 6% short-term rate
    start = 0.06

    print("Simulating 5 independent 10-year paths of a PURE random walk:\n")
    print(f"{'Path':>6} | {'Start rate':>10} | {'End rate (10yr later)':>22} | {'Min':>8} | {'Max':>8}")

    for path_num in range(1, 6):
        path = simulate_random_walk(
            start_rate=start, n_years=10, n_steps_per_year=252,
            daily_vol=0.005, seed=path_num
        )
        print(f"{path_num:>6} | {start:>9.2%} | {path[-1]:>21.2%} | "
              f"{min(path):>7.2%} | {max(path):>7.2%}")

    print()
    print("Notice: some paths drift to absurd levels (negative rates far below")
    print("zero, or rates above 20-30%) with NOTHING pulling them back toward")
    print("a realistic range. Real-world rates don't behave like this --")
    print("central banks actively manage rates to hover around a target.")
