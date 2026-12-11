"""VeriClaim V3 — local demonstration with traceable, advisory decisions."""
import json, tempfile, time
from pathlib import Path
from io import BytesIO
import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw
from integration import run, CLAUSES
from pipeline import DATA, POLICIES
from fraud import predict, CONFIG

st.set_page_config(page_title='VeriClaim AI | ENIADIST', page_icon='🚘', layout='wide', initial_sidebar_state='expanded')
ROOT = Path(__file__).parent
st.markdown("""<style>
.stApp{background:#f3f6fb;color:#142743} .block-container{max-width:1440px;padding:2rem 2.8rem 4rem}
[data-testid="stHeader"]{background:#f3f6fb} [data-testid="stSidebar"]{background:#10233f}
[data-testid="stSidebar"] *{color:#e8f0ff!important} [data-testid="stSidebar"] [data-testid="stAlert"]{background:#213b5c}
[data-testid="stMetric"]{background:white;border:1px solid #dce5ef;padding:18px;border-radius:14px;box-shadow:0 3px 12px #10233f0a}
[data-testid="stMetricValue"]{font-size:1.6rem;color:#163b66} [data-testid="stMetricLabel"]{color:#53667e}
[data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"]{background:white;border-radius:14px;border-color:#dce5ef}
.stButton button[kind="primary"], [data-testid="stFormSubmitButton"] button{background:#174e91;color:white;border:0;border-radius:9px;font-weight:600}
.stTabs [data-baseweb="tab-list"]{gap:20px;background:white;padding:5px 14px;border-radius:12px}
.stTabs [data-baseweb="tab"]{color:#254567;font-weight:600} .stTabs [aria-selected="true"]{color:#174e91}
.vc-hero{background:linear-gradient(110deg,#10233f,#174e91);padding:28px 32px;border-radius:18px;color:white;margin-bottom:20px}
.vc-hero h1{color:white;font-size:2.25rem;margin:8px 0;padding:0}.vc-hero p{color:#dceaff;margin:4px 0}.vc-eyebrow{font-size:11px;letter-spacing:2px;font-weight:700;color:#a5d2ff}
.vc-section{font-size:12px;letter-spacing:1.5px;color:#537295;font-weight:700;margin-top:12px}
</style>""",unsafe_allow_html=True)
with st.sidebar:
    st.markdown('### VeriClaim AI')
    st.caption('ENIADIST / HACKSHIELD 2026')
    page=st.radio('ESPACE EXPERT',['Vue d’ensemble','Analyse des sinistres','Laboratoire fraude','Performances IA'],label_visibility='collapsed')
    st.divider()
    st.markdown('**Moteur de décision**  \nCrossCheck · Evidence Graph  \nSmart Human Review')
    st.divider()
    st.info('Prototype expérimental. Dossiers fictifs et photos autorisées anonymisées uniquement.')
    st.caption('Aucun paiement ni refus réel automatisé.')
hero = {'Vue d’ensemble':('Centre de pilotage','Explorez les dossiers et les modules IA du prototype.'),'Analyse des sinistres':('Analyse des sinistres','De la déclaration aux preuves, puis à une recommandation traçable.'),'Laboratoire fraude':('Laboratoire fraude','Score historique et contributions SHAP, hors décision AXA.'),'Performances IA':('Performances IA','Résultats expérimentaux mesurés sur les jeux de test.')}
title,subtitle=hero[page]
st.markdown(f'<div class="vc-hero"><div class="vc-eyebrow">VERICLAIM / ENIADIST · V4</div><h1>{title}</h1><p>{subtitle}</p></div>',unsafe_allow_html=True)

@st.cache_resource(show_spinner=False)
def warm_rag():
    from artifacts.rag_artifacts import rag
    return rag

@st.cache_resource(show_spinner=False)
def warm_vision():
    import vision
    return vision

def flat_table(rows):
    return pd.DataFrame([{k: json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in row.items()} for row in rows])

def snapshot(claim, base):
    # Retain image bytes before temporary directory disappears. Never render arbitrary uploaded SVG.
    out=[]
    for i,rel in enumerate(claim.get('attachments',[])):
        p=(base/rel).resolve()
        if p.is_file() and p.suffix.lower() in ('.jpg','.jpeg','.png','.svg'):
            out.append((i,p.name,p.read_bytes(),p.suffix.lower()))
    return out

def analyse(claim,base,semantic):
    with st.spinner('Extraction des preuves et analyse du dossier…'):
        start=time.perf_counter()
        if semantic:
            try: warm_rag()
            except Exception: pass # integration reports unavailable explicitly
        warm_vision()
        r=run(claim,base,semantic)
        return r,snapshot(claim,base),round((time.perf_counter()-start)*1000,1),claim

def graph_dot(g,d):
    q=lambda v:json.dumps(str(v),ensure_ascii=False)
    used={e[k] for e in g['edges'] for k in ('from','to')} | {'decision'}
    dot='digraph G { graph [rankdir=LR,bgcolor="transparent",nodesep=.25,ranksep=.65]; node [shape=box,style="rounded,filled",fontname="Arial",fontsize=11,color="#94a3b8",fontcolor="#172554"]; edge [color="#64748b",fontsize=9];'
    for n in g['nodes']:
        if n['id'] not in used: continue
        col='#fed7aa' if n['id'].startswith('check-') else '#bfdbfe'
        if n['id']=='decision': col='#bbf7d0' if d['route']=='automatic' and d['coverage_decision']=='covered' else '#fde68a'
        dot+=q(n['id'])+' [label='+q(n['label'])+',fillcolor='+q(col)+'];'
    for e in g['edges']: dot+=q(e['from'])+' -> '+q(e['to'])+' [label='+q(e['label'])+'];'
    return dot+'}'

def show_result(payload):
    r,images,elapsed,claim=payload; d=r['decision']; ev=r['evidence_store']['evidences']; checks=r['crosscheck']
    st.divider();st.markdown('### Synthèse du dossier · '+d['claim_id'])
    labels={'covered':'Couvert','not_covered':'Non couvert','undetermined':'Indéterminé','automatic':'Automatique (simulation)','human_review':'Revue humaine','fraud_review':'Revue spécialisée'}
    a,b,c,e=st.columns(4); a.metric('Couverture',labels.get(d['coverage_decision'],d['coverage_decision']));b.metric('Orientation',labels.get(d['route'],d['route']));c.metric('Risque heuristique',f"{d['fraud_score']:.2f} / 1");e.metric('Montant proposé','—' if d['payable_eur'] is None else f"{d['payable_eur']:,.0f} €")
    st.caption(f'Analyse totale : {elapsed:,.0f} ms (chargement inclus). Score heuristique, pas une probabilité de fraude.')
    (st.success if d['coverage_decision']=='covered' else st.warning if d['coverage_decision']=='undetermined' else st.error)(d['reason'])
    t1,t2,t3,t4=st.tabs(['Cohérence & actions','Photos & documents','Clauses & preuves','Graphe de décision'])
    with t1:
        if checks:
            for check in checks:
                with st.container(border=True):
                    st.warning(check['message']);st.caption('Preuves : '+', '.join(check['evidence_ids']) if check['evidence_ids'] else 'Pièce manquante');st.write('Action : '+check['action'])
        else: st.success('Aucune incohérence détectée par les règles disponibles.')
        st.subheader('Smart Human Review')
        for action in r['recommendations']: st.write('• '+action)
        if not r['recommendations']: st.caption('Aucune action complémentaire proposée par les règles.')
    with t2:
        st.write('Déclaration : '+str(claim.get('incident',{}).get('description','')))
        for i,name,data,ext in images:
            st.markdown('**'+name+'**')
            entry=next((x for x in ev if x['evidence_id']==f'ev-image-{i}'),None)
            if ext=='.svg':
                st.image(data.decode('utf-8'),width=500);st.caption('Illustration officielle : métadonnées, pas de prédiction YOLO.')
            else:
                try:
                    im=Image.open(BytesIO(data)).convert('RGB');draw=ImageDraw.Draw(im)
                    detections=(entry or {}).get('attributes',{}).get('detections',[])
                    for box in detections:
                        draw.rectangle(box['bbox'],outline='#22c55e',width=4);draw.text(tuple(box['bbox'][:2]),f"{box['label']} {box['confidence']:.2f}",fill='#22c55e',stroke_width=2,stroke_fill='black')
                    left,right=st.columns(2);left.image(Image.open(BytesIO(data)).convert('RGB'),caption='Photo originale',use_container_width=True);right.image(im,caption='Prédictions YOLO',use_container_width=True);st.caption('YOLO expérimental : '+str(len(detections))+' détection(s). Une absence de détection ne prouve pas une absence de dommage.')
                except Exception: st.warning('Image illisible.')
            if entry is None: st.warning('Preuve non extraite.')
            elif ext!='.svg' and not entry.get('attributes',{}).get('analysed'): st.warning('Inférence YOLO non confirmée pour cette pièce.')
        for item in ev:
            if item['source_type']=='pdf':
                st.markdown('**Devis extrait · '+item['source_ref']+'**');st.write(item['claim']);st.table(flat_table([item['attributes']]))
    with t3:
        st.markdown('**Clauses citées par le moteur métier**')
        for cid,c in CLAUSES.items():
            if 'ev-contract-'+cid.lower() in d['citations']: st.write(f"{cid} — {c['title']}: {c['text']}")
        st.markdown('**Recherche sémantique (consultative)**')
        retrieval=r['retrieval'];st.caption('Statut : '+retrieval['status'])
        for c in retrieval.get('clauses',[]): st.write(f"{c['id']} — {c['title']} · similarité {c['score']:.3f}");st.caption(c['text'])
        with st.expander('EvidenceStore complet'): st.dataframe(flat_table(ev),hide_index=True)
        st.caption(r['ml_fraud']['reason'])
    with t4:
        st.markdown('**Légende :** bleu = preuves · orange = contrôles · vert/jaune = orientation')
        st.graphviz_chart(graph_dot(r['graph'],d),use_container_width=True);st.caption('Seuls les nœuds reliés à la décision ou aux contrôles sont affichés.')
    st.download_button('Exporter le dossier JSON',json.dumps(r,ensure_ascii=False,indent=2),d['claim_id']+'.json',mime='application/json')
    summary=f"Dossier {d['claim_id']}\nCouverture : {d['coverage_decision']}\nOrientation : {d['route']}\nMotif : {d['reason']}\nMontant proposé : {d['payable_eur']}\nActions : "+'\n'.join(r['recommendations'])
    st.download_button('Exporter le résumé',summary,d['claim_id']+'.txt')

if page=='Vue d’ensemble':
    a,b,c=st.columns(3);a.metric('Dossiers officiels',len(json.loads((DATA/'claims.json').read_text())));b.metric('Modules IA','3');c.metric('Mode','Simulation')
    st.markdown('### Parcours d’analyse')
    cols=st.columns(3)
    for col,(name,body) in zip(cols,[('01 / Collecter','Déclaration, photos, devis et police synthétique.'),('02 / Vérifier','Extraction des preuves, recherche contractuelle et CrossCheck.'),('03 / Orienter','Couverture proposée, contradictions et actions humaines.')]):
        with col:
            with st.container(border=True): st.subheader(name);st.write(body)
    st.markdown('### Scénarios disponibles')
    st.dataframe(pd.DataFrame([{'Dossier':c['claim_id'],'Incident':c['incident']['description'],'Montant EUR':c['estimated_amount_eur']} for c in json.loads((DATA/'claims.json').read_text())]),hide_index=True,use_container_width=True)
    st.info('Choisissez Analyse des sinistres dans le menu latéral pour lancer un dossier ou importer des pièces.')
    st.caption('Vision et fraude : performances limitées. Recherche contractuelle évaluée sur cinq clauses synthétiques.')
if page=='Analyse des sinistres':
    cases={x['claim_id']:x for x in json.loads((DATA/'claims.json').read_text())}
    choice=st.selectbox('Dossier à analyser',list(cases)+['Nouveau dossier synthétique'])
    semantic=st.checkbox('Recherche sémantique multilingue',value=True,help='Premier chargement : téléchargement du modèle si absent.')
    if choice in cases:
        claim=cases[choice]; st.write(claim['incident']['description']);st.caption(f"Police : {claim['policy_id']} · Montant déclaré : {claim['estimated_amount_eur']} EUR")
        if st.button('Analyser le dossier',type='primary'):
            st.session_state.analysis=(choice,semantic,analyse(claim,DATA,semantic))
    else:
        with st.form('new'):
            policy=st.selectbox('Police synthétique',list(POLICIES)); day=st.date_input('Date du sinistre'); kind=st.selectbox('Type',['collision','mechanical_failure']);desc=st.text_area('Description');amount=st.number_input('Montant déclaré EUR',min_value=0.0);uploads=st.file_uploader('Photos JPG/PNG et devis PDF texte ou TXT',type=['jpg','jpeg','png','pdf','txt'],accept_multiple_files=True);submit=st.form_submit_button('Analyser',type='primary')
        st.caption('Devis attendu : Montant total TTC: 1850 EUR ; Date du devis: 2026-11-18 ; Zone: gauche. PDF scanné sans texte non pris en charge.')
        if submit:
            if len(uploads)>10 or any(f.size>15*1024*1024 for f in uploads): st.error('Maximum 10 pièces de 15 Mo chacune.')
            else:
                with tempfile.TemporaryDirectory() as tmp:
                    base=Path(tmp);names=[]
                    for i,f in enumerate(uploads):
                        name=f'{i}{Path(f.name).suffix.lower()}';(base/name).write_bytes(f.getvalue());names.append(name)
                    claim=dict(claim_id='DEMO-NEW',policy_id=policy,incident=dict(date=str(day),type=kind,description=desc),estimated_amount_eur=amount,attachments=names)
                    st.session_state.analysis=(choice,semantic,analyse(claim,base,semantic))
    stored=st.session_state.get('analysis')
    if stored and stored[:2]==(choice,semantic): show_result(stored[2])
if page=='Laboratoire fraude':
    st.warning('CatBoost historique séparé : aucune décision AXA. Ne pas inventer de variables manquantes.')
    with st.form('fraud'):
        cols=st.columns(3);record={k:cols[i%3].text_input(k) for i,k in enumerate(CONFIG['features'])};go=st.form_submit_button('Calculer le score expérimental')
    if go:
        try:
            result=predict(record)
            if result.get('status')=='experimental':
                a,b=st.columns(2);a.metric('Score historique',f"{result['score']:.2%}");b.metric('Seuil expérimental',f"{result['threshold']:.2%}");st.caption(result['warning'])
            else: st.warning('Score indisponible : variables manquantes.')
            with st.expander('Détails techniques'): st.json(result)
            if result.get('raw_shap'): st.bar_chart(pd.Series(result['raw_shap']).sort_values())
        except Exception as exc: st.error('Modèle indisponible : '+str(exc))
if page=='Performances IA':
    art=ROOT/'artifacts'
    v=json.loads((art/'vision_artifacts/test_metrics.json').read_text()); f=json.loads((art/'fraud_v2/test_metrics.json').read_text()); r=json.loads((art/'rag_artifacts/test_metrics.json').read_text())
    a,b,c=st.columns(3);a.metric('Vision · mAP50',f"{v['mAP50']:.2%}");b.metric('Fraude V2 · ROC-AUC',f"{f['ROC_AUC']:.3f}");c.metric('RAG · Recall@2',f"{r['recall2']:.2%}")
    st.warning('Ces métriques mesurent des tâches différentes et ne sont pas directement comparables. Fraude V2 : test exploratoire déjà consulté. RAG : 12 requêtes de test.')
    st.markdown('### Apprentissage de la vision')
    hist=pd.read_csv(art/'vision_artifacts/results.csv');hist.columns=hist.columns.str.strip()
    st.line_chart(hist.set_index('epoch')[['metrics/mAP50(B)','metrics/mAP50-95(B)']])
    st.markdown('### Fraude : compromis V1 / V2')
    f1=json.loads((art/'fraud_artifacts/test_metrics.json').read_text())
    st.bar_chart(pd.DataFrame({'V1':{k:f1[k] for k in ['precision','recall','review_rate']},'V2':{k:f[k] for k in ['precision','recall','review_rate']}}))
    for title,n in [('Vision YOLO','vision_artifacts'),('Fraude V1','fraud_artifacts'),('Fraude V2 (exploratoire)','fraud_v2'),('Recherche contractuelle','rag_artifacts')]:
        st.subheader(title);m=json.loads((ROOT/'artifacts'/n/'test_metrics.json').read_text());st.dataframe(flat_table([m]),hide_index=True)
        for filename in ('confusion_matrix.png','retrieval_comparison.png','shap_importance.png'):
            p=ROOT/'artifacts'/n/filename
            if p.exists(): st.image(str(p),width=450)
