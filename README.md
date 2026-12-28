# Financial Yield & Quantitative Bond Simulation Model

A  build of a bond pricing and risk analysis engine in Python.

## What i built

### Phase 1 — `core/bond.py`
Bond cash flow generation and present-value pricing engine.
- `Bond.cash_flows()` — builds the coupon + principal payment schedule
- `Bond.price(discount_rate)` — discounts all cash flows back to today
- `Bond.price_at(elapsed_years, discount_rate)` — prices the bond at a future
  date, counting only the cash flows still to come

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

### Phase 4 — `core/vasicek.py`, `core/monte_carlo.py`
Stochastic interest rate simulation.
- `vasicek.py` — mean-reverting short-rate simulation
  (`dr = kappa*(theta-r)*dt + sigma*dW`)
- `monte_carlo.py` — runs thousands of Vasicek paths, reprices the bond
  under each, and summarizes the resulting price distribution (mean,
  median, 5th/95th percentile "Value at Risk"-style bounds)

The bond ages with the simulation: at the horizon, only the cash flows still
to come are priced, so a 15-year bond has 10 years left after a 5-year horizon.
The horizon must be shorter than the bond's maturity. Results are prices at the
horizon, not total returns: coupons received along the way are not added in.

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
python3 -m core.vasicek        # Phase 4a demo (rate simulation)
python3 -m core.monte_carlo    # Phase 4b demo (full simulation)
```

Run the tests with `python3 -m unittest discover tests`.

## Still to build (ideas for next time)

- CIR model (like Vasicek, but prevents negative rates structurally)
- Calibrate Vasicek parameters to real FGN (Nigerian government bond) yield history
- A real Streamlit or Flask interface, once you're ready to build it yourself
- Export simulation results to CSV for further analysis in Excel

## Concepts covered

- Time value of money / discounting
- Par, premium, and discount bond pricing
- Root-finding via bisection method
- Macaulay & Modified Duration
- Convexity as a 2nd-order (curvature) correction
- Random walks vs. mean-reverting stochastic processes
- Monte Carlo simulation and percentile-based risk measures (VaR-style)
