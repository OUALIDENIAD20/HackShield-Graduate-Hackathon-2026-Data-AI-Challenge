# VeriClaim AI V4 — ENIADIST

## HackShield Graduate Hackathon 2026 — Data & AI Challenge

**Équipe :** ENIADIST  
**Branche :** BRANCH_SQUAD_ENIADIST  
**Version finale :** V4

## 1. Présentation du projet

VeriClaim AI est un prototype intelligent d'aide à la décision pour le traitement des sinistres automobiles, combinant l'analyse multimodale, la détection des dommages, la recherche contractuelle et l'identification des signaux de fraude.

La solution repose sur trois modules IA :

- **Computer Vision :** YOLOv8n entraîné sur VehiDE pour détecter sept catégories de dommages automobiles.
- **Fraud Detection :** CatBoost avec calibration des scores et explicabilité SHAP.
- **Contract Retrieval :** Sentence Transformers et recherche sémantique multilingue des clauses contractuelles.

Nos contributions complémentaires sont :

- **CrossCheck :** détection des contradictions entre les preuves.
- **Evidence Graph :** visualisation des relations entre preuves, contradictions et décisions.
- **Smart Human Review :** recommandations ciblées pour accompagner les experts.
- **EvidenceStore :** centralisation des preuves structurées et traçabilité des décisions.

## 2. Checklist de rendu

- [x] Dépôt lisible avec instructions d'installation.
- [x] Prototype exécutable sur des dossiers complets.
- [x] Schéma et contrat de l'EvidenceStore.
- [x] Décisions avec citations vérifiables.
- [x] Score de risque et explication des signaux de fraude.
- [x] Gestion des erreurs et des cas de revue humaine.
- [x] Évaluation avec protocole et résultats mesurables.
- [x] Documentation des limites, coûts, latence et risques.
- [x] Rapport scientifique PDF.
- [x] Vidéo de démonstration fournie.
- [ ] Contrôle final de la confidentialité du dépôt et de l'accessibilité de la vidéo.

## 3. Installation et exécution

Depuis la racine du dépôt :

```bash
python -m pip install -r solution/requirements.txt
```

Lancer l'application :

```bash
python -m streamlit run solution/app.py
```

Adresse locale : http://localhost:8501

Exécuter les tests :

```bash
python -m unittest discover -s solution/tests -v
```

Évaluer les dossiers synthétiques :

```bash
python solution/evaluate.py
```

## 4. Architecture fonctionnelle

Le système reçoit les informations du sinistre, extrait et structure les preuves, recherche les clauses contractuelles pertinentes, détecte les contradictions et produit une proposition de décision justifiée.

Le moteur métier exploite les preuves structurées et les règles contractuelles. Les modules IA apportent des informations complémentaires sans remplacer la validation humaine.

## 5. Résultats expérimentaux

### Moteur de décision

| Indicateur | Résultat |
|---|---:|
| Tests logiciels réussis | 8/8 |
| Dossiers synthétiques conformes | 4/4 |
| Exactitude sur les cas fournis | 100 % |
| Taux de revue humaine | 50 % |
| Latence moyenne du moteur métier | 2,23 ms |
| Coût API mesuré | 0 EUR |

Ces résultats concernent uniquement les quatre dossiers synthétiques officiels. Ils ne représentent pas une mesure de performance en production.

La latence mesurée concerne le moteur métier et non l'ensemble des modules IA. Le coût API nul n'inclut pas les ressources matérielles et les coûts d'exploitation.

### Computer Vision — YOLOv8n

| Indicateur | Résultat sur test |
|---|---:|
| Images évaluées | 2 322 |
| Précision | 26,50 % |
| Rappel | 18,14 % |
| mAP@50 | 15,16 % |
| mAP@50-95 | 8,04 % |
| Temps d'inférence GPU par image | 3,4 ms |

Le modèle visuel reste expérimental et ses performances nécessitent des améliorations. Ses prédictions ne déterminent pas seules une décision.

### Fraud Detection — CatBoost

Résultats de la version initiale sur 3 130 observations de test :

| Indicateur | Résultat |
|---|---:|
| ROC-AUC | 68,86 % |
| Average Precision | 12,56 % |
| Précision | 9,01 % |
| Rappel | 75,38 % |
| F1-score | 16,10 % |
| Vrais positifs | 147 |
| Faux positifs | 1 484 |
| Faux négatifs | 48 |

Une deuxième version optimisée de CatBoost est également fournie dans les artefacts du projet.

Le module historique reste indépendant des dossiers synthétiques lorsque les variables nécessaires ne sont pas disponibles. Le score heuristique de CrossCheck ne constitue pas une probabilité de fraude.

### Contract Retrieval — Sentence Transformers

| Indicateur | Résultat |
|---|---:|
| Requêtes synthétiques de test | 12 |
| Hit@1 | 83,33 % |
| Recall@2 | 91,67 % |
| MRR | 91,67 % |

Trois approches ont été comparées : TF-IDF, recherche sémantique et recherche hybride. La méthode sémantique a été retenue sur l'ensemble de développement.

La recherche est extractive : les clauses sont citées directement, sans génération de clauses inventées. Les résultats concernent un corpus contractuel synthétique limité.

## 6. Démonstration finale

**Vidéo officielle de démonstration :**

[Regarder la démonstration VeriClaim AI V4](https://drive.google.com/file/d/1En_lrqgSncQX3fct6vn7-QN6HfnZa_le/view?usp=sharing)

Le parcours de démonstration comprend :

1. Présentation du tableau de bord.
2. Analyse d'un dossier de sinistre.
3. Création d'un nouveau dossier et import de documents.
4. Extraction et structuration des preuves.
5. Analyse visuelle des dommages automobiles.
6. Recherche des clauses contractuelles.
7. Détection des contradictions avec CrossCheck.
8. Visualisation de l'Evidence Graph.
9. Proposition de décision et recommandations de revue humaine.
10. Présentation des performances et des limites.

## 7. Questions de soutenance

### Quelle partie est déterministe et quelle partie est probabiliste ?

La validation des dossiers, les règles contractuelles, les contrôles de cohérence et le moteur de décision sont déterministes.

La vision, la classification historique de fraude et la recherche sémantique utilisent des modèles statistiques ou neuronaux.

### Comment empêcher l'arbitre d'utiliser une pièce brute ?

L'architecture sépare l'extraction des informations du moteur de décision. Les informations pertinentes sont structurées dans l'EvidenceStore avant leur exploitation par le moteur métier.

### Comment détecter une citation inventée ?

Les identifiants cités sont vérifiés par rapport aux preuves disponibles dans l'EvidenceStore. Les références inexistantes doivent être rejetées explicitement.

### Quels cas doivent être transmis à un humain ?

- Documents indispensables manquants.
- Contradictions importantes entre les preuves.
- Incohérences temporelles ou financières.
- Informations contractuelles insuffisantes.
- Signaux de fraude nécessitant une investigation.

Un signal de fraude ne constitue jamais à lui seul une preuve de fraude.

### Qu'avons-nous mesuré et quelles erreurs restent non mesurées ?

Nous avons évalué les performances des trois modules IA, la conformité des décisions sur les dossiers synthétiques, les erreurs de classification et la latence du moteur métier.

La généralisation sur des dossiers réels, les biais potentiels et les performances complètes en production restent à mesurer.

## 8. Limites et améliorations futures

- Amélioration des performances de détection visuelle.
- Réduction des faux positifs du modèle historique de fraude.
- Extension du corpus contractuel.
- Intégration de l'OCR pour les PDF scannés.
- Évaluation sur davantage de dossiers autorisés et représentatifs.
- Renforcement de la sécurité et de la validation humaine.
- Mesure de la latence complète du pipeline multimodal.

## 9. Livrables

| Livrable | Emplacement |
|---|---|
| Application V4 | [Application](solution/app.py) |
| Documentation principale | [README.md](README.md) |
| Documentation technique | [README technique](solution/README.md) |
| Notebooks | [Notebooks](solution/notebooks/) |
| Modèles IA | [Artefacts](solution/artifacts/) |
| Tests | [Tests logiciels](solution/tests/) |
| Résultats | [Résultats expérimentaux](solution/results/) |
| Schéma EvidenceStore | [Contrats](contracts/) |
| Rapport scientifique | [Rapport PDF](solution/VeriClaim_Rapport_ENIADIST.pdf) |
| Démonstration | [Vidéo Google Drive](https://drive.google.com/file/d/1En_lrqgSncQX3fct6vn7-QN6HfnZa_le/view?usp=sharing) |

## 10. Confidentialité et responsabilité

Le prototype est destiné exclusivement à l'expérimentation et à la démonstration.

Les dossiers de démonstration sont synthétiques. Les données externes utilisées pour les expériences doivent respecter leurs conditions d'utilisation.

Aucune clé API, aucun mot de passe et aucune donnée personnelle de client ne doivent être publiés.

Le rapport nominatif contenant les coordonnées des participants est destiné aux organisateurs. La version publique du rapport doit être anonymisée.

Aucun paiement ni refus réel d'indemnisation n'est automatisé. Les résultats des modèles constituent des éléments d'aide à la décision et non des preuves définitives.

---

**VeriClaim AI — ENIADIST**  
**HackShield Graduate Hackathon 2026**  
Explainable AI for Insurance Claims