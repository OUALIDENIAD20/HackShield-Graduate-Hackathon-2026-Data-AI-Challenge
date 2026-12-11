"""Evidence-only cross-check and graph; no raw files reach the arbiter."""
import re
from datetime import date

def inspect(store):
    ev={e['evidence_id']:e for e in store['evidences']}
    checks=[]
    def add(kind, refs, message, action):
        checks.append(dict(kind=kind, evidence_ids=refs, message=message, action=action))
    for k,e in ev.items():
        if e['source_type']!='pdf': continue
        a=e['attributes']; amount=ev.get('ev-form-amount'); day=ev.get('ev-form-date')
        if amount and a.get('amount',0)>0 and abs(amount['attributes']['value']-a['amount'])/a['amount']>.2:
            add('amount_conflict',['ev-form-amount',k],'Écart déclaré/devis supérieur à 20 %','Demander un devis détaillé et une justification du montant.')
        if day and a.get('date'):
            try:
                if date.fromisoformat(a['date'])<date.fromisoformat(day['claim']):
                    add('date_conflict',['ev-form-date',k],'Devis antérieur au sinistre','Vérifier les dates et demander un devis actualisé.')
            except ValueError: add('invalid_date',[k],'Date du devis invalide','Demander un devis daté correctement.')
        for j,im in ev.items():
            if im['source_type']=='image' and a.get('zones') and im['attributes'].get('zones') and not set(a['zones']) & set(im['attributes']['zones']):
                add('zone_conflict',[k,j],'Zones déclarées incompatibles','Demander des photos de la zone mentionnée dans le devis.')
    if not any(e['source_type']=='pdf' for e in ev.values()): add('missing_estimate',[],'Devis absent','Fournir un devis de réparation.')
    if not any(e['source_type']=='image' for e in ev.values()): add('missing_photo',[],'Photo absente','Fournir des photos datées des dommages.')
    for issue in store['consistency']['issues']:
        if issue.startswith('Missing:'): add('missing_or_unreadable',[],issue,'Compléter ou remplacer la pièce signalée.')
    for k,e in ev.items():
        if e['source_type']=='image' and e['attributes'].get('analysed'):
            add('vision_uncertainty',[k],'Vision expérimentale : preuve non concluante','Faire confirmer les dommages par un expert.')
    return checks

def graph(store, decision, checks):
    nodes=[{'id':e['evidence_id'],'label':e['source_type']+' : '+e['evidence_id']} for e in store['evidences']]
    edges=[]
    for c in checks:
        k='check-'+str(len(nodes));nodes.append({'id':k,'label':c['kind']})
        edges.extend({'from':i,'to':k,'label':'supports'} for i in c['evidence_ids'])
        edges.append({'from':k,'to':'decision','label':'review signal'})
    nodes.append({'id':'decision','label':decision['route']})
    for i in decision['citations']:
        if i not in {n['id'] for n in nodes}: nodes.append({'id':i,'label':i})
        edges.append({'from':i,'to':'decision','label':'cited'})
    return {'nodes':nodes,'edges':edges}
