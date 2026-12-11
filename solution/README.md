# VeriClaim AI V4 — ENIADIST
Copy this solution directory into the root of the official fork (keep its original data/ and contracts/ directories). Python 3.11 recommended.

```bash
pip install -r solution/requirements.txt
python -m unittest discover -s solution/tests -v
streamlit run solution/app.py
```
The semantic retrieval checkbox downloads the pretrained multilingual encoder on first use. The official SVG demos are metadata-based, not YOLO inference. Upload only synthetic or authorized anonymized images. YOLO is experimental; real-image cases require human verification. The historical fraud model is a separate lab tab, not an AXA risk estimate. No claim data are fabricated to feed it. The CrossCheck score is heuristic. Contract retrieval is advisory; the rules cite canonical clauses materialized in EvidenceStore. Graph and recommendations are generated from structured evidence. No production decision or automatic payment.

Artifacts contain the actual Colab metrics and weights supplied by ENIADIST. V2 fraud test is exploratory because the test was previously consulted. See results/integration_tests.txt for local tests (official claim JSON values and SVG metadata reproduced locally; full official repository must be used for final verification). Neural inference and Streamlit runtime were not exercised in the packaging environment. No external dataset images included. Verify dataset and model redistribution licenses before publishing. Do not publish private data or credentials.

V3: interface par onglets, import synthétique, affichage des rectangles YOLO, graphe filtré, requêtes contractuelles enrichies et export du résumé. PDF texte uniquement.

V4 : navigation latérale, vue d’ensemble, synthèse métier, photos côte à côte, alertes et actions, graphiques de performances. Les modules métier et poids sont inchangés depuis V3. Copier également .streamlit/config.toml à la racine pour le thème clair. Les huit tests métier ont été relancés sur les fixtures locales ; le rendu Streamlit et les inférences ne sont pas testés ici.
