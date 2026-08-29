# Financial Yield & Quantitative Bond Simulation Model

A learning-focused build of a bond pricing and risk analysis engine in Python.

## What's built

### Phase 1 — `core/bond.py`
Bond cash flow generation and present-value pricing engine.
- `Bond.cash_flows()` — builds the coupon + principal payment schedule
- `Bond.price(discount_rate)` — discounts all cash flows back to today

### Phase 2 — `core/ytm.py`
Solves for Yield to Maturity given a market price, using the bisection
(root-finding) method, since YTM has no closed-form algebraic solution.
- `solve_ytm(bond, market_price, verbose=True)` — set verbose=True to watch
  the algorithm converge iteration by iteration

### Phase 3 — `core/risk_metrics.py`
Interest rate sensitivity metrics.
- `macaulay_duration(bond, r)` — weighted-average time to receive cash flows
- `modified_duration(bond, r)` — % price change per 1% yield change
- `convexity(bond, r)` — 2nd-order correction to duration's linear estimate
- `estimate_price_change(bond, r, rate_change)` — compares duration-only vs
  duration+convexity vs the exact repriced value, side by side

### Phase 4 — `core/naive_random_walk.py`, `core/vasicek.py`, `core/monte_carlo.py`
Stochastic interest rate simulation.
- `naive_random_walk.py` — TEACHING FILE showing why a pure random walk is
  a bad model for rates (unbounded drift, no anchor to reality)
- `vasicek.py` — the real model: mean-reverting short-rate simulation
  (`dr = kappa*(theta-r)*dt + sigma*dW`)
- `monte_carlo.py` — runs thousands of Vasicek paths, reprices the bond
  under each, and summarizes the resulting price distribution (mean,
  median, 5th/95th percentile "Value at Risk"-style bounds)

KNOWN LIMITATION (intentionally left as-is for now): monte_carlo.py reprices
the bond's ORIGINAL cash flow schedule at the new simulated rate, without
shrinking remaining maturity by the elapsed horizon. A more realistic
version would reprice a bond with (original_years - horizon) years left.
Good next extension.

### Phase 5 — `bond_simulator.html`
A self-contained, no-install interactive interface for non-technical users.
Just open it in any browser. Every formula is a direct JS port of the
Python core above (see the <script> block). This is a reference/parallel
implementation, not literally calling the Python -- the Python package
remains the source of truth for further quantitative work.

## How to run the Python core

```bash
python3 -m core.bond           # Phase 1 demo
python3 -m core.ytm            # Phase 2 demo
python3 -m core.risk_metrics   # Phase 3 demo
python3 -m core.naive_random_walk  # Phase 4a demo (the "wrong" model)
python3 -m core.vasicek        # Phase 4b demo (the "right" model)
python3 -m core.monte_carlo    # Phase 4c demo (full simulation)
```

## Still to build (ideas for next time)

- Fix the maturity-shrinking limitation noted above
- CIR model (like Vasicek, but prevents negative rates structurally)
- Calibrate Vasicek parameters to real FGN (Nigerian government bond) yield history
- A real Streamlit or Flask interface, once you're ready to build it yourself
- Export simulation results to CSV for further analysis in Excel

## Concepts covered (for your own revision)

- Time value of money / discounting
- Par, premium, and discount bond pricing
- Root-finding via bisection method
- Macaulay & Modified Duration
- Convexity as a 2nd-order (curvature) correction
- Random walks vs. mean-reverting stochastic processes
- Monte Carlo simulation and percentile-based risk measures (VaR-style)
