"""VeriClaim contract retrieval. No coverage decision is made here."""
from pathlib import Path
import json
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sentence_transformers import SentenceTransformer

ROOT=Path(__file__).resolve().parent
config=json.loads((ROOT/'config.json').read_text())
clauses=json.loads((ROOT/'clauses.json').read_text())
ids=[c['id'] for c in clauses]
texts=[c['title']+'. '+c['text'] for c in clauses]
CONTRACT_PATH=config['source']
winner=config['method']
cutoff=config['semantic_threshold']
encoder=SentenceTransformer(config['model_id'],device='cpu')
emb=encoder.encode(texts,normalize_embeddings=True,convert_to_numpy=True)
vectorizer=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True)
lex=vectorizer.fit_transform(texts)
def rank(query, method="semantic"):
    if not isinstance(query,str) or not query.strip():
        raise ValueError("Question vide")
    s = emb @ encoder.encode(query, normalize_embeddings=True, convert_to_numpy=True)
    l = (lex @ vectorizer.transform([query]).T).toarray().ravel()
    if method == 'semantic': scores = s
    elif method == 'lexical': scores = l
    elif method == 'hybrid':
        scores = np.zeros(len(ids))
        for values in [s,l]:
            # Ne pas donner de rang arbitraire aux résultats lexicaux sans correspondance.
            if values is l and not np.any(l > 0): continue
            for r, j in enumerate(np.argsort(-values, kind='stable'), 1):
                if values is l and l[j] <= 0: continue
                scores[j] += 1/(10+r)
    else: raise ValueError(method)
    return [{**clauses[j], 'score':float(scores[j])} for j in np.argsort(-scores, kind='stable')]
def relevance(q):
    return float(np.max(emb @ encoder.encode(q,normalize_embeddings=True,convert_to_numpy=True)))
def retrieve(q):
    if not isinstance(q,str) or not q.strip(): return {'status':'needs_human_review','clauses':[],'reason':'Empty query'}
    score=relevance(q)
    if score<cutoff: return {'status':'needs_human_review','clauses':[],'reason':'Low semantic relevance','similarity':score}
    return {'status':'retrieved','clauses':rank(q,winner)[:2],'similarity':score}
def contract_evidences(result):
    evidences=[]
    for c in result['clauses']:
        original=next((x for x in clauses if x['id']==c['id']),None)
        if original is None or original['text']!=c['text']:
            raise ValueError('citation_invalid')
        evidences.append({'evidence_id':'ev-contract-'+c['id'].lower(),'source_type':'contract','source_ref':CONTRACT_PATH+'#'+c['id'],'claim':c['text'],'confidence':1.0,'attributes':{'clause_id':c['id'],'retrieval_score':c['score'],'applicability':'unverified'}})
    return evidences

def validate_citations(citations,evidences):
    allowed={e['evidence_id'] for e in evidences}
    if not citations or not set(citations)<=allowed: raise ValueError('citation_invalid')
    return True

