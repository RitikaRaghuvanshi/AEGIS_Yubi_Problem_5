# AEGIS — Autonomous Portfolio Management System
**Yubi Engineering Campus Challenge · Problem Statement 5**

> Engineer multi-agent systems to execute continuous asset management across 50 distinct client accounts over a simulated two-year horizon with zero compliance breaches or unsuitable trades.

AEGIS simulates 50 personalized client mandates over 24 monthly market cycles. Seven cooperating agent roles profile clients, interpret market regimes, construct portfolios, check risk and compliance, execute approved rebalances, and measure performance.

## One-command execution

Requirements: Python 3.11+. No third-party packages or internet connection required.

```bash
python run.py
```

This runs the complete 50-account / 24-month simulation, writes reports to `artifacts/`, and starts the dashboard at **http://127.0.0.1:8000**.

For automated evaluation without the web dashboard:

```bash
python run.py --no-server
```

Tests:

```bash
python -m unittest discover -s tests -v
```

Docker:

```bash
docker build -t aegis-yubi . && docker run --rm -p 8000:8000 aegis-yubi
```

## Differentiator: pre-trade safety firewall

Every rebalance is evaluated as a complete proposed portfolio transition. Two independent guardians validate it before the Trading Agent can commit it:
- **Risk Guardian:** allocation sum, non-negative weights, equity ceiling, liquidity floor, and concentration.
- **Compliance Guardian:** suitability against client risk profile and restricted-asset rules.

A rejected plan cannot partially mutate the account. This makes the zero-breach requirement a system invariant, not merely a target metric.

## Agent architecture

| Agent | Responsibility |
|---|---|
| Client Profiling | Creates and validates individual mandates |
| Market Intelligence | Generates monthly market observations and regime |
| Portfolio Strategy | Produces personalized target allocations |
| Trading | Builds and executes approved rebalance plans |
| Risk Guardian | Enforces portfolio risk constraints |
| Compliance Guardian | Enforces suitability and restrictions |
| Performance Analyst | Computes return, volatility, Sharpe and safety metrics |

```text
50 Client Mandates + Synthetic Market
                 |
     Client Profiling Agent
                 |
   Market Intelligence Agent
                 |
    Portfolio Strategy Agent
                 |
          Rebalance Plan
                 |
      +----------+----------+
      |                     |
 Risk Guardian       Compliance Guardian
      |                     |
      +---- Safety Firewall-+
                 |
       Trading / Execution
                 |
       Portfolio State + Audit
                 |
       Performance Analyst
                 |
       JSON / CSV / JSONL
                 |
          Web Dashboard
```

## Invariants tested

1. Allocation weights sum to 1 within tolerance.
2. No negative holdings, leverage, or short positions.
3. Cash remains above the client's liquidity floor.
4. Equity and single-asset concentration remain within mandate limits.
5. Restricted assets are never held or purchased.
6. A rejected rebalance is atomic.
7. Only plans passing both guardians are executed.
8. Zero executed compliance breaches and zero unsuitable trades.

## Generated artifacts

`artifacts/summary.json`, `clients.csv`, `clients.json`, `monthly_metrics.csv`, `monthly_metrics.json`, `audit_log.jsonl`, and `report.md`.

All market data and clients are synthetic. Results are simulation outputs, not live-market performance claims or investment recommendations.

## Structure

```text
AEGIS_Yubi_Problem_5/
├── README.md
├── SUBMISSION.md
├── PROJECT_NOTES.md
├── Dockerfile
├── requirements.txt
├── run.py
├── src/aegis/
│   ├── __init__.py
│   ├── models.py
│   ├── agents.py
│   ├── safety.py
│   ├── engine.py
│   ├── reporting.py
│   └── server.py
└── tests/test_invariants.py
```

For production, replace synthetic feeds with validated market-data adapters, persist mandates and state transactionally, use idempotent order execution, and introduce authentication, model governance, and human approval for mandate changes. Live trading is intentionally out of scope.
