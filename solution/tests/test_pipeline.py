import json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import CLAUSES, DATA, process
BASE = json.loads((DATA / "claims.json").read_text(encoding="utf-8"))[0]

class Degraded(unittest.TestCase):
    def check(self, **change):
        return process({**BASE, **change})
    def test_missing_file(self):
        self.assertEqual(self.check(attachments=["nope.pdf"])[1]["route"], "human_review")
    def test_unknown_policy(self):
        self.assertEqual(self.check(policy_id="X")[1]["route"], "human_review")
    def test_invalid_date(self):
        inc = {**BASE["incident"], "date": "hier"}
        self.assertNotEqual(self.check(incident=inc)[1]["route"], "automatic")
    def test_inflated_amount(self):
        self.assertNotEqual(self.check(estimated_amount_eur=9000)[1]["route"], "automatic")
    def test_citations_exist(self):
        store, res = self.check()
        known = CLAUSES | {e["evidence_id"] for e in store["evidences"]}
        self.assertTrue(set(res["citations"]) <= known)

if __name__ == "__main__":
    unittest.main()
