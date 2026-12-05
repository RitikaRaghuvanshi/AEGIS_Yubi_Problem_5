from datetime import datetime, timezone
from .agents import (ClientProfilingAgent, MarketIntelligenceAgent,
                     PortfolioStrategyAgent, TradingAgent, PerformanceAnalystAgent)
from .models import ASSETS, Portfolio
from .safety import PreTradeSafetyFirewall

def initial_portfolio(mandate, value=1_000_000):
    if mandate.risk_profile == "conservative":
        w = dict(equity=.20, bonds=.45, gold=.10, international=.10, cash=.15)
    elif mandate.risk_profile == "balanced":
        w = dict(equity=.40, bonds=.30, gold=.10, international=.12, cash=.08)
    else:
        w = dict(equity=.55, bonds=.20, gold=.08, international=.12, cash=.05)
    if "international" in mandate.restricted_assets:
        w["international"] = 0
        w["bonds"] += .06
        w["cash"] += .04
    total = sum(w.values())
    w = {a: x/total for a, x in w.items()}
    holdings = {a: value*w[a] for a in ASSETS}
    return Portfolio(mandate.client_id, holdings, value, value)

def run_simulation(seed=42, client_count=50, months=24):
    mandates = ClientProfilingAgent().create_mandates(client_count, seed)
    portfolios = [initial_portfolio(m) for m in mandates]
    mandate_map = {m.client_id: m for m in mandates}
    market = MarketIntelligenceAgent(seed)
    strategy, trader, firewall = PortfolioStrategyAgent(), TradingAgent(), PreTradeSafetyFirewall()
    audit, monthly = [], []

    for month in range(1, months+1):
        market_returns, regime = market.observe(month)
        month_returns = []
        for p in portfolios:
            mandate = mandate_map[p.client_id]
            before = p.value
            for asset in ASSETS:
                p.holdings[asset] *= 1 + market_returns[asset]
            p.value = sum(p.holdings.values())
            month_returns.append(p.value/before - 1 if before else 0)
            target = strategy.target_allocation(mandate, regime)
            proposed = trader.proposed_holdings(p.value, target)
            decision = firewall.authorize(mandate, target)
            timestamp = datetime.now(timezone.utc).isoformat()
            if decision["approved"]:
                orders = trader.execute(p, proposed)
                audit.append({"timestamp": timestamp, "month": month, "client_id": p.client_id,
                              "event": "REBALANCE_APPROVED", "regime": regime,
                              "orders": orders, "target_weights": target,
                              "risk_checks": "PASS", "compliance_checks": "PASS"})
            else:
                p.rejected_plans += 1
                audit.append({"timestamp": timestamp, "month": month, "client_id": p.client_id,
                              "event": "REBALANCE_REJECTED", "regime": regime, "reason": decision})
            p.value = sum(p.holdings.values())
            actual = p.weights()
            post = firewall.authorize(mandate, actual)
            if not post["approved"]:
                audit.append({"timestamp": timestamp, "month": month, "client_id": p.client_id,
                              "event": "SAFETY_BREACH", "reason": post})
            if any(actual.get(a, 0) > 1e-9 for a in mandate.restricted_assets):
                audit.append({"timestamp": timestamp, "month": month, "client_id": p.client_id,
                              "event": "UNSUITABLE_EXECUTION", "reason": "restricted asset held"})
        monthly.append({"month": month, "regime": regime,
                        "average_monthly_return": sum(month_returns)/len(month_returns),
                        "aggregate_portfolio_value": sum(p.value for p in portfolios),
                        "accounts_processed": len(portfolios)})

    summary = PerformanceAnalystAgent().summarize(portfolios, audit, monthly)
    clients = []
    for p in portfolios:
        m = mandate_map[p.client_id]
        clients.append({"client_id": p.client_id, "risk_profile": m.risk_profile,
                        "horizon_years": m.investment_horizon_years,
                        "initial_value": p.initial_value, "final_value": p.value,
                        "total_return": p.value/p.initial_value-1,
                        "executed_rebalances": p.executed_rebalances,
                        "rejected_plans": p.rejected_plans, "final_weights": p.weights()})
    return {"summary": summary, "clients": clients, "monthly_metrics": monthly, "audit_log": audit}
