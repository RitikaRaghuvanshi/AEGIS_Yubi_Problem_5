# Problem 5 — Autonomous Portfolio Management System

**Candidate Name:** Ritika Raghuvanshi  
**Institution & Roll Identifier:** VIT Bhopal | [23BAI11019]  
**GitHub Repository Link:** [https://github.com/RitikaRaghuvanshi/AEGIS_Yubi_Problem_5]  
**Target Commit Hash:** [5642747]

## 1. Problem Definition
Build a multi-agent system that continuously manages 50 distinct client accounts over a simulated two-year horizon, with zero compliance breaches and zero unsuitable trades. Every account has an individualized investment mandate.

## 2. Solution Approach with Use Case
AEGIS profiles each client, observes monthly market conditions, creates a personalized allocation, and proposes a rebalance. Independent Risk and Compliance Guardians validate the complete resulting portfolio. The Trading Agent executes only approved plans, and the Performance Analyst records outcomes and an audit trail.

The key trade-off is to validate the complete portfolio transition rather than approve orders independently. This prevents partial execution from leaving an account in an invalid state.

## 3. User Interface Design
A local dashboard displays aggregate performance, account-level outcomes, monthly metrics, and audit events. CSV, JSON, JSONL, and Markdown reports support offline evaluation.

## 4. System Architecture & Technical Approach
Seven modular agent roles coordinate a deterministic monthly simulation. Portfolios hold equity, bonds, gold, international assets, and cash. The strategy agent maps client risk profile and market regime to target weights. A pre-trade firewall checks allocation sum, leverage, liquidity, concentration, suitability, and restricted assets. The Trading Agent commits the complete approved state.

The implementation uses Python's standard library to minimize installation complexity and dependency drift. A fixed seed makes runs reproducible.

## 5. Invariants, Concurrency & Edge Conditions
Invariants include normalized non-negative weights, no leverage, client cash floors, equity ceilings, concentration limits, restricted-asset exclusions, and atomic rejection. Tests cover invalid weights, restricted assets, liquidity breaches, unsuitable equity exposure, reproducibility, and the full 50-account / 24-month run.

The prototype processes accounts sequentially for deterministic reproducibility. At scale, accounts can be partitioned by account ID while preserving per-account transactional execution and idempotency.

## 6. Empirical Benchmarks & Performance Metrics
The benchmark runs 50 synthetic accounts for 24 monthly periods with a fixed seed. Actual values are written to `artifacts/summary.json`, `clients.csv`, and `monthly_metrics.csv`. Metrics include total account return, volatility, Sharpe ratio, executed rebalances, rejected plans, and safety violations. All inputs are synthetic and do not represent live-market performance.

## 7. Trade-Off Analysis & Scalability Limits
The standard-library implementation prioritizes portability and reproducibility over distributed throughput. At 10× account volume, account simulations can be partitioned across workers, market observations computed once and shared read-only, and audit events aggregated centrally. Production would require transactional storage, queue-based orchestration, idempotent execution, and monitoring.

## 8. AI Assistance Audit Log
AI assistance was used to help scaffold and review the implementation. The candidate must update this section with the actual tools used and defects personally diagnosed. A key failure mode addressed in the design is validating orders individually without checking the final aggregate portfolio. AEGIS validates the complete proposed portfolio before committing any order.

