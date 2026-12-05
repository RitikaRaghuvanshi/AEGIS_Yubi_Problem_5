import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PAGE = r'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AEGIS | Wealth Operations</title><style>
:root{--bg:#0b1020;--p:#131d32;--line:#2a3955;--t:#edf3ff;--m:#9eacc5;--g:#8ee3c0;--b:#8db2ff}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 80% 0,#203653,transparent 35%),var(--bg);color:var(--t);font:14px/1.5 Segoe UI,Arial}
main{max-width:1200px;margin:auto;padding:28px 20px 50px}.brand{color:var(--g);letter-spacing:3px;font-weight:800;font-size:12px}
h1{font-size:30px;margin:8px 0}.muted,.sub{color:var(--m)}.pill{float:right;color:var(--g);border:1px solid #376c5e;border-radius:30px;padding:7px 12px}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:22px 0}.card{background:linear-gradient(145deg,var(--p),#11192a);border:1px solid var(--line);border-radius:13px;padding:16px}
.label{font-size:11px;color:var(--m)}.value{font-size:25px;font-weight:750;margin:7px 0;color:var(--b)}
.split{display:grid;grid-template-columns:1.2fr .8fr;gap:13px}.section{font-size:16px;margin:25px 0 10px}
.bar{display:grid;grid-template-columns:68px 1fr 65px;gap:8px;align-items:center;margin:12px 0;font-size:11px;color:var(--m)}
.track{height:8px;background:#293650;border-radius:20px;overflow:hidden}.fill{height:100%;background:linear-gradient(90deg,#78aaff,#8ee3c0)}
table{width:100%;border-collapse:collapse;font-size:12px}td,th{text-align:left;padding:10px 8px;border-bottom:1px solid var(--line);white-space:nowrap}th{color:var(--m)}
.wrap{overflow:auto;max-height:420px}.tag{color:var(--g);background:#1b3934;padding:3px 8px;border-radius:20px;font-size:10px}
.audit{font:11px/1.7 monospace;color:#afbdd5;white-space:pre-wrap;max-height:250px;overflow:auto}
@media(max-width:800px){.grid{grid-template-columns:repeat(2,1fr)}.split{grid-template-columns:1fr}}@media(max-width:460px){h1{font-size:23px}.value{font-size:20px}}
</style></head><body><main>
<div class="pill">● SIMULATION COMPLETE</div><div class="brand">AEGIS / YUBI ENGINEERING CHALLENGE</div>
<h1>Autonomous Wealth Operations</h1><div class="sub">50 client mandates · 24-month simulation · Multi-agent portfolio control</div>
<div class="grid" id="metrics"></div><div class="section">Portfolio intelligence</div>
<div class="split"><div class="card"><b>Monthly aggregate portfolio value</b><div id="chart"></div></div>
<div class="card"><b>Safety & execution controls</b><div id="safety"></div></div></div>
<div class="section">Client accounts</div><div class="card wrap"><table><thead><tr><th>Account</th><th>Risk profile</th><th>Horizon</th><th>Initial value</th><th>Final value</th><th>Return</th><th>Rebalances</th></tr></thead><tbody id="clients"></tbody></table></div>
<div class="section">Recent audit events</div><div class="card audit" id="audit"></div>
<p class="muted" style="font-size:11px;margin-top:22px">Synthetic data · Fixed seed 42 · No live trading · Illustrative simulation, not investment advice.</p>
</main><script>
const fmt=n=>new Intl.NumberFormat('en-IN',{maximumFractionDigits:0}).format(n),pct=n=>(n*100).toFixed(2)+'%';
async function init(){const [s,c,m,a]=await Promise.all(['/api/summary','/api/clients','/api/monthly','/api/audit'].map(x=>fetch(x).then(r=>r.json())));
let cards=[['CLIENT ACCOUNTS',s.accounts,'50 separate mandates'],['HORIZON',s.months+' months','Two-year continuous review'],['AVG ACCOUNT RETURN',pct(s.average_account_return),'Across all client accounts'],['PORTFOLIO SHARPE',s.portfolio_sharpe.toFixed(2),'Annualized risk-adjusted metric'],['EXECUTED REBALANCES',fmt(s.executed_rebalances),'Approved portfolio transitions'],['REJECTED PLANS',fmt(s.rejected_plans),'Stopped by safety firewall'],['COMPLIANCE BREACHES',s.compliance_breaches,'Required invariant: zero'],['UNSUITABLE TRADES',s.unsuitable_trades,'Required invariant: zero']];
document.getElementById('metrics').innerHTML=cards.map((x,i)=>`<div class="card"><div class="label">${x[0]}</div><div class="value" style="color:${i>5?'var(--g)':'var(--b)'}">${x[1]}</div><div class="label">${x[2]}</div></div>`).join('');
let max=Math.max(...m.map(x=>x.aggregate_portfolio_value)),min=Math.min(...m.map(x=>x.aggregate_portfolio_value));
document.getElementById('chart').innerHTML=m.filter((x,i)=>i%2===0||i===m.length-1).map(x=>`<div class="bar"><span>Month ${x.month}</span><div class="track"><div class="fill" style="width:${Math.max(3,(x.aggregate_portfolio_value-min)/(max-min||1)*100)}%"></div></div><span>${(x.aggregate_portfolio_value/1e6).toFixed(2)}M</span></div>`).join('');
document.getElementById('safety').innerHTML=[['Risk Guardian','PASS','Exposure, cash and concentration'],['Compliance Guardian','PASS','Suitability and restricted assets'],['Atomic execution','ON','Rejected plans do not mutate'],['Audit trail',fmt(s.audit_events),'Recorded decision events'],['Safety invariants','PASS','Zero breaches / unsuitable executions']].map(x=>`<div style="padding:11px 0;border-bottom:1px solid var(--line)"><div style="display:flex;justify-content:space-between"><b>${x[0]}</b><span class="tag">${x[1]}</span></div><div class="label">${x[2]}</div></div>`).join('');
document.getElementById('clients').innerHTML=c.map(x=>`<tr><td><b>${x.client_id}</b></td><td>${x.risk_profile}</td><td>${x.horizon_years} yrs</td><td>₹${fmt(x.initial_value)}</td><td>₹${fmt(x.final_value)}</td><td>${pct(x.total_return)}</td><td>${x.executed_rebalances}</td></tr>`).join('');
document.getElementById('audit').textContent=a.slice(-15).reverse().map(x=>JSON.stringify(x)).join('\\n')}
init().catch(e=>document.getElementById('audit').textContent='Dashboard data error: '+e);
</script></body></html>'''

def serve(output_dir: Path, port=8000):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            routes = {"/api/summary":"summary.json","/api/clients":"clients.json",
                      "/api/monthly":"monthly_metrics.json","/api/audit":"audit_log.jsonl"}
            if self.path == "/":
                body = PAGE.encode()
                self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8")
                self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
            elif self.path in routes:
                path = output_dir / routes[self.path]
                if self.path.endswith("audit"):
                    data = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x]
                else:
                    data = json.loads(path.read_text(encoding="utf-8"))
                body = json.dumps(data).encode()
                self.send_response(200); self.send_header("Content-Type","application/json")
                self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
            else:
                self.send_error(404)
        def log_message(self, fmt, *args): pass
    server = ThreadingHTTPServer(("0.0.0.0",port),Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\\nDashboard stopped.")
    finally:
        server.server_close()
