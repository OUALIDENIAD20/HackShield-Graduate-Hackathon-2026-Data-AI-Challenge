import sys,json,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from integration import run,DATA
from fraud import predict
class Integration(unittest.TestCase):
    def test_four(self):
        claims=json.loads((DATA/'claims.json').read_text()); expected=json.loads((DATA/'expected-results.json').read_text())
        for c,x in zip(claims,expected):
            with self.subTest(c=c['claim_id']):
                r=run(c);d=r['decision'];self.assertEqual(d['route'],x['route']);self.assertEqual(d['coverage_decision'],x['coverage_decision']);self.assertEqual(d['fraud_risk'],x['fraud_risk']);self.assertTrue({'ev-contract-'+i.lower() for i in x['required_citations']}<=set(d['citations']));self.assertTrue(set(d['citations'])<={e['evidence_id'] for e in r['evidence_store']['evidences']})
    def test_graph(self):
        r=run(json.loads((DATA/'claims.json').read_text())[2]);self.assertTrue(r['crosscheck']);ids={n['id'] for n in r['graph']['nodes']};self.assertTrue(all(e['from'] in ids and e['to'] in ids for e in r['graph']['edges']))
    def test_abstain(self): self.assertEqual(predict({})['status'],'abstained')
