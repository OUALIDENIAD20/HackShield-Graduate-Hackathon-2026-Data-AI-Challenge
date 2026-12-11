"""Optional historical-domain scoring. Never fill missing inputs or decide coverage."""
import json
from pathlib import Path
from functools import lru_cache
ROOT=Path(__file__).parent/'artifacts/fraud_v2'
CONFIG=json.loads((ROOT/'config.json').read_text())
@lru_cache(maxsize=1)
def load():
    from catboost import CatBoostClassifier
    import joblib
    m=CatBoostClassifier();m.load_model(str(ROOT/'catboost_v2.cbm'))
    return m,joblib.load(ROOT/'calibrator_v2.joblib')
def predict(record):
    missing=[k for k in CONFIG['features'] if k not in record or record[k] is None or not str(record[k]).strip()]
    if missing: return {'status':'abstained','missing':missing}
    import pandas as pd
    import numpy as np
    from catboost import Pool
    m,cal=load();x=pd.DataFrame([{k:str(record[k]) for k in CONFIG['features']}])
    p=np.clip(m.predict_proba(x)[:,1],1e-6,1-1e-6)
    score=float(cal.predict_proba(np.log(p/(1-p)).reshape(-1,1))[0,1])
    vals=m.get_feature_importance(Pool(x,cat_features=CONFIG['features']),type='ShapValues')[0][:-1]
    return {'status':'experimental','score':score,'threshold':CONFIG['threshold'],'flag':score>=CONFIG['threshold'],'raw_shap':dict(zip(CONFIG['features'],map(float,vals))),'warning':'Historical dataset only; not validated for AXA.'}
