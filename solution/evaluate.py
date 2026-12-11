import json
from pipeline import DATA, process
claims = json.loads((DATA / "claims.json").read_text(encoding="utf-8"))
expected = {x["claim_id"]: x for x in json.loads((DATA / "expected-results.json").read_text(encoding="utf-8"))}
rows = []
for c in claims:
    r = process(c)[1]; x = expected[c["claim_id"]]
    ok = all(r[k] == x[k] for k in ("coverage_decision", "route", "fraud_risk")) and set(x["required_citations"]) <= set(r["citations"])
    rows.append(dict(claim_id=c["claim_id"], decision=r["coverage_decision"], route=r["route"], risk=r["fraud_risk"], ok=ok, latency_ms=r["latency_ms"]))
summary = dict(cases=len(rows), correct=sum(r["ok"] for r in rows),
               human_review_rate=sum(r["route"] != "automatic" for r in rows) / len(rows),
               mean_latency_ms=round(sum(r["latency_ms"] for r in rows) / len(rows), 2), api_cost_eur=0)
print(json.dumps(dict(rows=rows, summary=summary), indent=2))
