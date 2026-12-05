from __future__ import annotations
import argparse, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from aegis.engine import run_simulation
from aegis.reporting import write_reports
from aegis.server import serve

def main():
    parser = argparse.ArgumentParser(description="AEGIS autonomous portfolio simulator")
    parser.add_argument("--no-server", action="store_true")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    result = run_simulation(seed=42, client_count=50, months=24)
    output = ROOT / "artifacts"
    write_reports(result, output)
    s = result["summary"]
    print("\\n=== AEGIS SIMULATION COMPLETE ===")
    print(f"Accounts managed       : {s['accounts']}")
    print(f"Simulation horizon     : {s['months']} months")
    print(f"Executed rebalances    : {s['executed_rebalances']}")
    print(f"Rejected plans         : {s['rejected_plans']}")
    print(f"Compliance breaches    : {s['compliance_breaches']}")
    print(f"Unsuitable trades      : {s['unsuitable_trades']}")
    print(f"Average account return : {s['average_account_return']:.2%}")
    print(f"Portfolio Sharpe ratio : {s['portfolio_sharpe']:.3f}")
    print(f"Reports written to     : {output}")
    if s["compliance_breaches"] or s["unsuitable_trades"]:
        raise SystemExit("Safety invariant failed; inspect audit log.")
    if not args.no_server:
        print(f"Dashboard: http://127.0.0.1:{args.port} (Ctrl+C to stop)")
        serve(output, args.port)

if __name__ == "__main__":
    main()
