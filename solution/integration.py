"""Compose the validated rules, contract citations and review recommendations."""
import json
from pathlib import Path
from jsonschema import validate
from pipeline import build_store, arbitrate, DATA
from crosscheck import inspect, graph
ROOT=Path(__file__).parent/'artifacts'/'rag_artifacts'
CLAUSES={c['id']:c for c in json.loads((ROOT/'clauses.json').read_text())}
SCHEMA=json.loads((ROOT/'evidence-store.schema.json').read_text())

def run(claim, base=DATA, semantic=False):
    import time
    start=time.perf_counter()
    store=build_store(claim,base)
    checks=inspect(store)
    # Canonical clauses are materialized before arbitration. Retrieval is advisory.
    for cid,c in CLAUSES.items():
        store['evidences'].append(dict(evidence_id='ev-contract-'+cid.lower(),source_type='contract',source_ref='auto-policy-synthetic.md#'+cid,claim=c['text'],confidence=1.0,attributes={'clause_id':cid,'applicability':'unverified'}))
    validate(store,SCHEMA)
    result=arbitrate(store)
    result['citations']=['ev-contract-'+c.lower() if c in CLAUSES else c for c in result['citations']]
    if not set(result['citations']) <= {e['evidence_id'] for e in store['evidences']}: raise ValueError('citation_invalid')
    retrieval={'status':'not_requested','clauses':[]}
    if semantic:
        try:
            from artifacts.rag_artifacts.rag import retrieve
            query = str(claim.get('incident',{}).get('description',''))
            # Separate queries preserve multiple intents; canonical citations remain authoritative.
            queries = [query]
            if any(c['kind'] in ('amount_conflict','date_conflict','zone_conflict') for c in checks):
                queries.append('Material contradictions between incident date, repair estimate and declared damage require fraud review.')
            if any(c['kind'].startswith('missing') for c in checks):
                queries.append('Missing evidence and documents require human review.')
            hits = [retrieve(q) for q in queries]
            retrieval = dict(hits[0], queries=queries)
            merged = {}
            for hit in hits:
                for c in hit.get('clauses', []):
                    if c['id'] not in CLAUSES or c['text'] != CLAUSES[c['id']]['text']:
                        raise ValueError('citation_invalid')
                    if c['id'] not in merged or c['score'] > merged[c['id']]['score']:
                        merged[c['id']] = c
            retrieval['clauses'] = sorted(merged.values(), key=lambda c: -c['score'])
            if merged: retrieval['status'] = 'retrieved' 
        except Exception as exc: retrieval={'status':'unavailable','clauses':[],'reason':type(exc).__name__}
    result['latency_ms']=round((time.perf_counter()-start)*1000,2)
    return {'evidence_store':store,'decision':result,'crosscheck':checks,'recommendations':list(dict.fromkeys(c['action'] for c in checks)) if result['route']!='automatic' else [],'graph':graph(store,result,checks),'retrieval':retrieval,'ml_fraud':{'status':'abstained','reason':'Variables historiques non disponibles dans les dossiers AXA.'}}
