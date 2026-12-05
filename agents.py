import random
from .models import ASSETS, ClientMandate

class ClientProfilingAgent:
    def create_mandates(self, count, seed):
        rng = random.Random(seed)
        mandates = []
        for i in range(count):
            risk = ("conservative", "balanced", "growth")[i % 3]
            if risk == "conservative":
                equity, cash, concentration = .35, .12, .55
            elif risk == "balanced":
                equity, cash, concentration = .60, .08, .65
            else:
                equity, cash, concentration = .80, .05, .75
            restricted = ("international",) if i % 11 == 0 else ()
            mandates.append(ClientMandate(
                f"YB-{i+1:03d}", risk, rng.randint(2, 20),
                cash, equity, concentration, restricted
            ))
        return mandates

class MarketIntelligenceAgent:
    def __init__(self, seed=42):
        self.rng = random.Random(seed)

    def observe(self, month):
        regimes = ("expansion", "neutral", "stress", "recovery")
        regime = regimes[(month // 4) % 4]
        means = {
            "expansion": (.012, .003, .002, .010, .002),
            "neutral": (.006, .003, .003, .005, .002),
            "stress": (-.025, .006, .012, -.020, .002),
            "recovery": (.018, .002, -.003, .015, .002),
        }[regime]
        vols = (.035, .009, .018, .032, .0005)
        returns = {a: max(-.35, min(.35, means[i] + self.rng.gauss(0, vols[i])))
                   for i, a in enumerate(ASSETS)}
        return returns, regime

class PortfolioStrategyAgent:
    def target_allocation(self, mandate, regime):
        if mandate.risk_profile == "conservative":
            w = dict(equity=.22, bonds=.43, gold=.12, international=.08, cash=.15)
        elif mandate.risk_profile == "balanced":
            w = dict(equity=.42, bonds=.30, gold=.10, international=.10, cash=.08)
        else:
            w = dict(equity=.58, bonds=.18, gold=.08, international=.11, cash=.05)
        if regime == "stress":
            shift = min(.06, w["equity"] * .12)
            w["equity"] -= shift
            w["bonds"] += shift * .65
            w["gold"] += shift * .35
        elif regime == "recovery":
            shift = min(.025, max(0, mandate.max_equity - w["equity"]))
            w["equity"] += shift
            w["bonds"] -= shift
        if "international" in mandate.restricted_assets:
            w["international"] = 0
            w["bonds"] += .06
            w["cash"] += .04
        w["cash"] = max(w["cash"], mandate.liquidity_floor)
        w["equity"] = min(w["equity"], mandate.max_equity)
        for asset in ASSETS:
            if asset != "cash" and w[asset] > mandate.max_single_asset:
                excess = w[asset] - mandate.max_single_asset
                w[asset] = mandate.max_single_asset
                w["bonds"] += excess
        total = sum(w.values())
        return {a: w[a] / total for a in ASSETS}

class TradingAgent:
    def proposed_holdings(self, total_value, target):
        return {a: total_value * target[a] for a in ASSETS}

    def execute(self, portfolio, proposed):
        orders = []
        for asset in ASSETS:
            delta = proposed[asset] - portfolio.holdings.get(asset, 0)
            if abs(delta) > 1e-8:
                orders.append({"client_id": portfolio.client_id, "asset": asset,
                               "side": "BUY" if delta > 0 else "SELL",
                               "notional": round(abs(delta), 2)})
        # Atomic commit: no holding changes occur until the complete plan is approved.
        portfolio.holdings = dict(proposed)
        portfolio.executed_rebalances += 1
        return orders

class PerformanceAnalystAgent:
    def summarize(self, portfolios, audit, monthly):
        returns = [p.value / p.initial_value - 1 for p in portfolios]
        series = [x["average_monthly_return"] for x in monthly]
        if len(series) > 1:
            mean = sum(series) / len(series)
            variance = sum((x-mean)**2 for x in series) / (len(series)-1)
            vol = variance ** .5 * (12 ** .5)
            sharpe = mean * 12 / vol if vol > 1e-12 else 0
        else:
            vol, sharpe = 0, 0
        return {
            "accounts": len(portfolios), "months": len(monthly),
            "executed_rebalances": sum(p.executed_rebalances for p in portfolios),
            "rejected_plans": sum(p.rejected_plans for p in portfolios),
            "compliance_breaches": sum(e["event"] == "SAFETY_BREACH" for e in audit),
            "unsuitable_trades": sum(e["event"] == "UNSUITABLE_EXECUTION" for e in audit),
            "average_account_return": sum(returns)/len(returns) if returns else 0,
            "median_account_return": sorted(returns)[len(returns)//2] if returns else 0,
            "best_account_return": max(returns, default=0),
            "worst_account_return": min(returns, default=0),
            "annualized_volatility": vol, "portfolio_sharpe": sharpe,
            "audit_events": len(audit)
        }
