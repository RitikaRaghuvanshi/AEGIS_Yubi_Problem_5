import csv, json
from pathlib import Path

def write_reports(result, output):
    output.mkdir(parents=True, exist_ok=True)
    (output/"summary.json").write_text(json.dumps(result["summary"], indent=2), encoding="utf-8")
    (output/"clients.json").write_text(json.dumps(result["clients"]), encoding="utf-8")
    (output/"monthly_metrics.json").write_text(json.dumps(result["monthly_metrics"]), encoding="utf-8")
    with (output/"clients.csv").open("w", newline="", encoding="utf-8") as f:
        fields = ["client_id","risk_profile","horizon_years","initial_value","final_value",
                  "total_return","executed_rebalances","rejected_plans","final_weights"]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in result["clients"]:
            r = dict(row); r["final_weights"] = json.dumps(r["final_weights"], sort_keys=True)
            writer.writerow(r)
    with (output/"monthly_metrics.csv").open("w", newline="", encoding="utf-8") as f:
        fields = list(result["monthly_metrics"][0])
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader(); writer.writerows(result["monthly_metrics"])
    with (output/"audit_log.jsonl").open("w", encoding="utf-8") as f:
        for event in result["audit_log"]:
            f.write(json.dumps(event, sort_keys=True) + "\n")
    s = result["summary"]
    report = f'''# AEGIS Simulation Report

- Accounts: {s["accounts"]}
- Horizon: {s["months"]} months
- Executed rebalances: {s["executed_rebalances"]}
- Rejected plans: {s["rejected_plans"]}
- Compliance breaches: {s["compliance_breaches"]}
- Unsuitable trades: {s["unsuitable_trades"]}
- Average account return: {s["average_account_return"]:.2%}
- Median account return: {s["median_account_return"]:.2%}
- Best account return: {s["best_account_return"]:.2%}
- Worst account return: {s["worst_account_return"]:.2%}
- Annualized volatility: {s["annualized_volatility"]:.2%}
- Portfolio Sharpe ratio: {s["portfolio_sharpe"]:.3f}

Synthetic-data simulation only; not live-market performance.
'''
    (output/"report.md").write_text(report, encoding="utf-8")
