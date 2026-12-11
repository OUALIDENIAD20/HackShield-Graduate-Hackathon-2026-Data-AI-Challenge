# VeriClaim AI V4 — ENIADIST

**HackShield Graduate Hackathon 2026 | Data \& AI Challenge**

An experimental, evidence-driven assistant for motor insurance claim triage. VeriClaim combines document and form extraction, vehicle damage detection, contract retrieval and explainable consistency checks to recommend coverage or human review. It does not make real insurance decisions or authorize payments.

## Quick start

Python 3.11 is recommended. From a terminal:

```bash
git clone -b BRANCH\_SQUAD\_ENIADIST https://github.com/OUALIDENIAD20/HackShield-Graduate-Hackathon-2026-Data-AI-Challenge.git
cd HackShield-Graduate-Hackathon-2026-Data-AI-Challenge
python -m venv .venv
```

Activate the environment on Windows CMD with `.venv\\Scripts\\activate.bat`, or on Linux/macOS with `source .venv/bin/activate`. Then run:

```bash
python -m pip install -r solution/requirements.txt
python -m unittest discover -s solution/tests -v
python solution/evaluate.py
python -m streamlit run solution/app.py
```

Open http://localhost:8501. Semantic retrieval downloads the pretrained multilingual encoder on first use. No paid API key is required for the local prototype. Keep the official `data/` and `contracts/` directories intact.

## Architecture

```mermaid
flowchart LR
 A\[Claim form and supporting files] --> B\[Validation and evidence extraction]
 B --> C\[EvidenceStore]
 D\[Contract retrieval MiniLM] --> C
 E\[YOLO vehicle damage evidence] --> C
 C --> F\[CrossCheck and decision rules]
 F --> G\[Coverage recommendation and routing]
 F --> H\[Evidence Graph and human review actions]
 I\[Historical fraud features] --> J\[CatBoost and calibration]
 J --> K\[Separate experimental fraud lab]
```

The decision engine uses structured evidence and canonical clause citations. Semantic retrieval is advisory, not a coverage classifier. CrossCheck identifies inconsistencies in dates, amounts and available evidence; its heuristic score is not a calibrated fraud probability. The Evidence Graph connects evidence identifiers, contradictions and routing decisions. Smart Human Review proposes follow-up actions. Missing evidence does not establish fraud.

## Data and models

|Component|Data|Method|
|-|-|-|
|Vehicle damage|[VehiDE instructions](data/vehide/README.md); 13,945 initial images|YOLOv8n transfer learning, seven damage classes|
|Historical fraud|[Vehicle Claim Fraud Detection](https://www.kaggle.com/datasets/shivamb/vehicle-claim-fraud-detection); 15,420 records in recorded splits|Logistic regression, Random Forest, CatBoost, XGBoost experiments; Platt calibration; SHAP for raw-score explanations|
|Contract retrieval|[Official synthetic cases](data/synthetic-dataset/README.md), five policy clauses and authored evaluation questions|TF-IDF baseline, multilingual MiniLM embeddings, reciprocal rank fusion comparison|
|Decision pipeline|Four official synthetic motor claims|Deterministic coverage rules, evidence validation and contradiction checks|

No raw external dataset is required for the supplied demo. Consult the dataset and model terms before redistribution. Use only synthetic or authorized anonymized inputs.

## Experimental results

### Decision pipeline

The committed [evaluation output](solution/results/evaluation_final.json) reports 4/4 correct cases, including expected coverage, routing, risk category and required citations. Human review rate: 50%; mean latency: 1.64 ms; external API cost: EUR 0. The earlier console run measured 2.23 ms. These timings concern the rules evaluation, not full neural inference or user-interface latency. They do not include hardware or energy costs.

|Case|Coverage|Routing|
|-|-|-|
|CLM-SYN-001|covered|automatic (simulation only)|
|CLM-SYN-002|undetermined|human\_review|
|CLM-SYN-003|undetermined|fraud\_review|
|CLM-SYN-004|not\_covered|automatic (simulation only)|

Eight automated tests passed locally. Four synthetic cases are not evidence of real-world generalization.

### Vehicle damage detection

On 2,322 valid test images (two corrupted images excluded): precision 26.50%, recall 18.14%, mAP@50 15.16%, mAP@50:95 8.04%. See [vision metrics](solution/artifacts/vision_artifacts/test_metrics.json). Detection performance is weak; absence of a detection must not establish absence of damage. The official SVG scenarios use synthetic metadata rather than YOLO inference.

### Historical fraud detection

|Test metric|CatBoost V1|CatBoost V2|
|-|-:|-:|
|ROC-AUC|0.6886|0.6886|
|Average precision|0.1256|0.1194|
|Precision|0.0901|0.1114|
|Recall|0.7538|0.4462|
|False positives|1484|694|
|False negatives|48|108|
|Review rate|52.11%|24.95%|

Sources: [V1 metrics](solution/artifacts/fraud_artifacts/test_metrics.json), [V2 metrics](solution/artifacts/fraud_v2/test_metrics.json), [metadata](solution/artifacts/fraud_artifacts/metadata.json). The test set contains 3,130 records, of which 195 are positive. V2 trades recall for fewer alerts; its evaluation is exploratory because the test set was previously consulted. Historical features are not available in the official synthetic AXA claims, so the model is isolated in a laboratory tab and no missing features are fabricated. SHAP contributions explain the raw model score, not the calibrated probability.

### Contract retrieval

Semantic retrieval was selected on development data. On 12 test questions: Hit@1 83.33%, Recall@2 91.67%, MRR 0.9167; mean latency 116.30 ms and p95 335.41 ms. See [retrieval metrics](solution/artifacts/rag_artifacts/test_metrics.json). The small authored benchmark does not establish performance on real insurance contracts. Multi-clause queries may miss relevant clauses; the rule engine independently cites canonical evidence.

## Demonstration (5–8 minutes)

1. Open the dashboard and introduce the four synthetic claims and three AI components.
2. In claim analysis, run CLM-SYN-001: show covered status, EUR 1,550 proposed eligible amount and supporting clauses C-01 and C-05.
3. Run CLM-SYN-003: show the EUR 9,800 declaration versus EUR 1,850 estimate and the estimate predating the incident. Show CrossCheck, clause C-04, the graph and review actions. The heuristic score 0.8 is not an 80% probability of fraud.
4. Run CLM-SYN-002 and CLM-SYN-004 to demonstrate missing evidence and contractual exclusion.
5. Enable multilingual retrieval; inspect returned clauses and export the structured result. Demonstrate a new synthetic claim with an authorized anonymized JPG/PNG and text PDF/TXT estimate, if available. Inspect actual YOLO outputs without overstating accuracy.
6. Open the fraud laboratory and AI performance dashboard; explain the V1/V2 trade-off and limits.## Demonstration finale
7. 
8. \[Regarder la demonstration VeriClaim AI V4](https://drive.google.com/file/d/1En\_lrqgSncQX3fct6vn7-QN6HfnZa\_le/view?usp=sharing)

## Repository layout

* `solution/app.py`: Streamlit V4 dashboard
* `solution/pipeline.py`, `crosscheck.py`, `integration.py`: evidence and decision logic
* `solution/vision.py`, `fraud.py`: model adapters
* `solution/artifacts/`: weights, configuration, metrics and plots
* `solution/notebooks/`: experimental notebooks
* `solution/tests/`, `evaluate.py`, `results/`: validation and recorded outputs
* `.streamlit/config.toml`: interface theme
* `data/`, `contracts/`: original hackathon resources

## Limitations and next steps

The prototype is experimental. PDF extraction supports text documents, not scanned PDFs requiring OCR. Model performance and calibration require independent, representative evaluation; image grouping and potential leakage should be audited. Historical fraud data may not represent current Moroccan insurance claims. Improve damage detection, validate fraud thresholds against review capacity and fairness, expand contract benchmarks, and measure end-to-end latency. All real decisions require appropriate human oversight. Never commit secrets, personal data or unauthorized datasets.

## Official documentation

[Brief](BRIEF.md) · [Architecture](ARCHITECTURE.md) · [Datasets](DATASETS.md) · [Evaluation](EVALUATION.md) · [Evaluator guide](EVALUATOR_GUIDE.md) · [Expected results](RESULTS_EXPECTATIONS.md) · [Collaboration](COLLABORATION.md) · [Submission](SUBMISSION.md)

