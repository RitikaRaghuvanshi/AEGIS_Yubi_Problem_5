from .models import ASSETS

class RiskGuardian:
    def validate(self, mandate, weights):
        errors = []
        if set(weights) != set(ASSETS):
            return ["allocation must contain exactly the supported asset classes"]
        if any(v < -1e-9 for v in weights.values()):
            errors.append("negative allocation / leverage is prohibited")
        total = sum(weights.values())
        if abs(total - 1) > 1e-6:
            errors.append(f"allocation weights must sum to 1.0 (got {total:.8f})")
        if weights.get("cash", 0) + 1e-9 < mandate.liquidity_floor:
            errors.append("client liquidity floor violated")
        if weights.get("equity", 0) > mandate.max_equity + 1e-9:
            errors.append("equity exposure exceeds client risk ceiling")
        for asset, weight in weights.items():
            if asset != "cash" and weight > mandate.max_single_asset + 1e-9:
                errors.append(f"{asset} concentration exceeds client limit")
        return errors

class ComplianceGuardian:
    def validate(self, mandate, weights):
        errors = []
        for asset in mandate.restricted_assets:
            if weights.get(asset, 0) > 1e-9:
                errors.append(f"restricted asset held: {asset}")
        ceilings = {"conservative": .35, "balanced": .60, "growth": .80}
        if weights.get("equity", 0) > ceilings[mandate.risk_profile] + 1e-9:
            errors.append(f"allocation unsuitable for {mandate.risk_profile} risk profile")
        return errors

class PreTradeSafetyFirewall:
    def __init__(self):
        self.risk = RiskGuardian()
        self.compliance = ComplianceGuardian()

    def authorize(self, mandate, weights):
        risk = self.risk.validate(mandate, weights)
        compliance = self.compliance.validate(mandate, weights)
        return {"approved": not (risk or compliance),
                "risk_errors": risk, "compliance_errors": compliance}
