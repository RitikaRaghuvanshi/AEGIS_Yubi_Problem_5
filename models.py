from dataclasses import dataclass, field

ASSETS = ("equity", "bonds", "gold", "international", "cash")

@dataclass(frozen=True)
class ClientMandate:
    client_id: str
    risk_profile: str
    investment_horizon_years: int
    liquidity_floor: float
    max_equity: float
    max_single_asset: float
    restricted_assets: tuple[str, ...] = ()

@dataclass
class Portfolio:
    client_id: str
    holdings: dict[str, float]
    initial_value: float
    value: float
    monthly_returns: list[float] = field(default_factory=list)
    executed_rebalances: int = 0
    rejected_plans: int = 0

    def weights(self):
        if self.value <= 0:
            return {asset: 0.0 for asset in ASSETS}
        return {asset: self.holdings.get(asset, 0.0) / self.value for asset in ASSETS}
