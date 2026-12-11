"""VeriClaim: intake -> EvidenceStore -> rule-based arbiter (stdlib only)."""
import json, re, sys, time, math
from datetime import date
from pathlib import Path
from vision import analyse

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "synthetic-dataset"
CLAUSES = set(re.findall(r"## Clause (C-\d+)", (DATA / "contracts/auto-policy-synthetic.md").read_text(encoding="utf-8")))
POLICIES = {p["policy_id"]: p for p in json.loads((DATA / "policies.json").read_text(encoding="utf-8"))}
ZONES = {"left": ("gauche", "left", "lateral"), "front": ("avant du", "front", "pare-chocs avant"), "rear": ("arriere", "rear")}

def zones(text, name=""):
    t = (name + " " + text).lower()
    return {z for z, words in ZONES.items() if any(w in t for w in words)}

def build_store(claim, base=DATA, history=None):
    """Specialists: only this stage reads raw files."""
    ev, missing = [], []
    def add(eid, src, ref, text, conf=1.0, **attrs):
        ev.append(dict(evidence_id=eid, source_type=src, source_ref=ref, claim=text, confidence=conf, attributes=attrs))
    inc = claim.get("incident") or {}
    for key in ("date", "type", "description"):
        if inc.get(key):
            add(f"ev-form-{key}", "form", "claim.json", str(inc[key]), value=inc[key])
        else:
            missing.append(f"incident.{key}")
    amount = claim.get("estimated_amount_eur")
    if isinstance(amount, (int, float)) and not isinstance(amount, bool) and math.isfinite(amount) and amount > 0:
        add("ev-form-amount", "form", "claim.json", f"Declared {amount} EUR", value=amount)
    else:
        missing.append("estimated_amount_eur")
    for i, rel in enumerate(claim.get("attachments", [])):
        path = (base / rel).resolve()
        if not path.is_file():
            missing.append(f"file:{path.name}")
            continue
        ext = path.suffix.lower()
        try:
            if ext in (".jpg", ".jpeg", ".png"):
                v = analyse(path)
                found = ", ".join(d["label"] for d in v["detections"]) or ("no damage detected" if v["analysed"] else "not analysed (no model)")
                conf = max((d["confidence"] for d in v["detections"]), default=0)
                add(f"ev-image-{i}", "image", path.name, found, conf, zones=[], **v)
                continue
            if ext == ".pdf":
                from pypdf import PdfReader
                text = "\n".join(pg.extract_text() or "" for pg in PdfReader(path).pages)
            else:
                text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            missing.append(f"unreadable:{path.name}")
            continue
        if ext == ".svg":  # synthetic images: read embedded description, NOT computer vision
            desc = " ".join(re.findall(r"<(?:title|desc)[^>]*>(.*?)</", text, re.S))
            add(f"ev-image-{i}", "image", path.name, desc, 0.6, zones=sorted(zones(desc, path.stem)))
        elif ext in (".pdf", ".txt"):
            total = re.search(r"Montant total TTC:\s*([\d.]+)", text)
            day = re.search(r"Date du devis:\s*([\d-]+)", text)
            zone = re.search(r"Zone:(.*)", text)
            if not total or not day:
                missing.append(f"unreadable:{path.name}")
                continue
            try:
                date.fromisoformat(day[1])
                if not math.isfinite(float(total[1])) or float(total[1]) <= 0: raise ValueError()
            except ValueError:
                missing.append(f"unreadable:{path.name}")
                continue
            add(f"ev-pdf-{i}", "pdf", path.name, text[:300], 0.9, amount=float(total[1]),
                date=day[1] if day else None, zones=sorted(zones(zone[1] if zone else "")))
    policy = POLICIES.get(claim.get("policy_id"))
    if policy:
        add("ev-contract-policy", "contract", "policies.json", policy["product"], value=policy)
    else:
        missing.append("policy")

    # Consistency and explainable fraud signals
    signals, issues, score = [], [], 0.0
    docs = [e for e in ev if e["source_type"] == "pdf"]
    images = [e for e in ev if e["source_type"] == "image"]
    for d in docs:
        a = d["attributes"]
        if amount and "estimated_amount_eur" not in missing:
            gap = abs(amount - a["amount"]) / a["amount"] if a["amount"] else 1
            if gap > 0.2:
                score += 0.5
                signals.append(f"Declared {amount} vs estimate {a['amount']:.0f} EUR ({d['evidence_id']})")
        if a["date"] and inc.get("date") and a["date"] < inc["date"]:
            score += 0.3
            signals.append(f"Estimate dated {a['date']} before incident {inc['date']} ({d['evidence_id']})")
        for im in images:
            za, zb = set(a["zones"]), set(im["attributes"]["zones"])
            if za and zb and not za & zb:
                score += 0.2
                signals.append(f"Damage zone differs between {d['evidence_id']} and {im['evidence_id']}")
    for im in images:
        a = im["attributes"]
        if a.get("analysed") and not a["detections"]:
            missing.append(f"vision_uncertain:{im['evidence_id']}")
        other = (history or {}).get(a.get("dhash"))
        if other and other != claim.get("claim_id"):
            score += 0.6
            signals.append(f"Photo already used in claim {other} ({im['evidence_id']})")
    issues = signals + [f"Missing: {m}" for m in missing]
    status = "inconsistent" if signals else "ambiguous" if missing or not docs else "consistent"
    return dict(claim_id=str(claim.get("claim_id", "UNKNOWN")), domain="auto", evidences=ev,
                fraud=dict(score=round(min(score, 1), 2), signals=signals),
                consistency=dict(status=status, issues=issues))

def arbitrate(store):
    """Reads the EvidenceStore only."""
    e = {x["evidence_id"]: x for x in store["evidences"]}
    types = {x["source_type"] for x in e.values()}
    score = store["fraud"]["score"]
    risk = "high" if score >= 0.6 else "medium" if score >= 0.3 else "low"
    out = dict(claim_id=store["claim_id"], coverage_decision="undetermined", route="human_review",
               fraud_risk=risk, fraud_score=score, citations=[], payable_eur=None)
    def done(reason, cites, **kw):
        if not cites or not set(cites) <= (set(e) | CLAUSES):
            raise ValueError("citation_invalid")
        out.update(kw, reason=reason, citations=cites)
        return out
    if not {"ev-form-date", "ev-form-type", "ev-form-description", "ev-contract-policy"} <= e.keys():
        return done("Incomplete or invalid claim file.", ["C-03"], fraud_risk="unknown")
    pol, kind, day = e["ev-contract-policy"]["attributes"]["value"], e["ev-form-type"]["claim"], e["ev-form-date"]["claim"]
    base = ["ev-form-type", "ev-contract-policy"]
    try:
        date.fromisoformat(day)
    except ValueError:
        return done("Invalid incident date.", ["C-03"], fraud_risk="unknown")
    if kind == "mechanical_failure":  # excluded: nothing payable, estimate gaps stay listed in consistency
        return done("Mechanical failure without collision is excluded.", base + ["C-02"],
                    coverage_decision="not_covered", route="automatic", fraud_risk="low", fraud_score=0.0)
    if risk == "high":
        return done("Material contradictions: " + "; ".join(store["fraud"]["signals"]), base + ["C-01", "C-04"], route="fraud_review")
    if "pdf" not in types or "image" not in types or "ev-form-amount" not in e:
        return done("Evidence missing (estimate, photo or amount). Not proof of fraud.", base + ["C-03"], fraud_risk="unknown")
    if any(x["attributes"].get("analysed") is False for x in e.values()):
        return done("Photo could not be analysed by the vision model.", base + ["C-03"])
    if store["fraud"]["signals"]:
        return done("Contradictions need review.", base + ["C-04"])
    if store["consistency"]["status"] != "consistent" or any(x["source_type"] == "image" and x["attributes"].get("analysed") for x in e.values()):
        return done("Evidence incomplete or visual assessment requires verification.", base + ["C-03"])
    if kind != "collision" or "collision_damage" not in pol["coverage"] or not pol["effective_from"] <= day <= pol["effective_to"]:
        return done("Case outside automated rules.", base + ["C-01"])
    pay = max(0, min(x["attributes"]["amount"] for x in e.values() if x["source_type"] == "pdf") - pol["deductible_eur"])
    return done("Collision covered, evidence consistent.", base + ["ev-form-date", "C-01", "C-05"] + [i for i in e if i.startswith(("ev-pdf", "ev-image"))],
                coverage_decision="covered", route="automatic", payable_eur=pay)

def process(claim, base=DATA, history=None):
    t = time.perf_counter()
    store = build_store(claim, base, history)
    result = arbitrate(store)
    result["letter"] = (f"Dossier {result['claim_id']} : couverture={result['coverage_decision']}, "
                        f"traitement={result['route']}. Motif : {result['reason']} (projet a valider)")
    result["latency_ms"] = round((time.perf_counter() - t) * 1000, 2)
    return store, result

if __name__ == "__main__":
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else DATA / "claims.json"
    claims = json.loads(src.read_text(encoding="utf-8"))
    out = Path(__file__).parent / "outputs"
    out.mkdir(exist_ok=True)
    for c in claims if isinstance(claims, list) else [claims]:
        store, res = process(c, src.parent)
        (out / f"{res['claim_id']}.json").write_text(json.dumps({"evidence_store": store, "decision": res}, indent=2), encoding="utf-8")
        print(res["claim_id"], res["coverage_decision"], res["route"], res["fraud_risk"], res["citations"])
