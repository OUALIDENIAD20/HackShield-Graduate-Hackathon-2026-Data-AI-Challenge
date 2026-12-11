# \# VeriClaim AI — ENIADIST

# 

# \## HackShield Graduate Hackathon 2026 — Data \& AI Challenge

# 

# \*\*Équipe :\*\* ENIADIST  

# \*\*Membres :\*\* Oualid BOUTAYEB, Mohammed TAHRI  

# \*\*Branche :\*\* `BRANCH\_SQUAD\_ENIADIST`  

# \*\*Version :\*\* V4

# 

# \## 1. Présentation du projet

# 

# VeriClaim AI est un prototype intelligent d'aide à la décision pour le traitement des sinistres automobiles. Il combine l'analyse multimodale, la recherche contractuelle, la détection des signaux de fraude et un moteur de décision explicable et traçable.

# 

# Notre approche repose sur trois modules IA :

# 

# \- \*\*Computer Vision :\*\* YOLOv8n entraîné sur VehiDE pour détecter sept catégories de dommages automobiles.

# \- \*\*Fraud Detection :\*\* CatBoost avec calibration des scores et explicabilité SHAP, évalué sur des données historiques.

# \- \*\*Contract Retrieval :\*\* Sentence Transformers et recherche sémantique multilingue pour retrouver les clauses contractuelles pertinentes.

# 

# Notre contribution repose également sur trois composants complémentaires :

# 

# \- \*\*CrossCheck :\*\* détection des contradictions entre les différentes sources d'information.

# \- \*\*Evidence Graph :\*\* représentation graphique des relations entre preuves, contradictions et décisions.

# \- \*\*Smart Human Review :\*\* recommandations ciblées pour accompagner l'expert dans la vérification des dossiers.

# 

# \## 2. Checklist de rendu

# 

# \- \[x] Dépôt lisible avec instructions d'installation.

# \- \[x] Prototype exécutable sur des dossiers complets.

# \- \[x] Schéma et contrat de l'EvidenceStore.

# \- \[x] Décisions accompagnées de citations vérifiables.

# \- \[x] Score de risque et explication des signaux de fraude.

# \- \[x] Gestion des erreurs, contradictions et revues humaines.

# \- \[x] Évaluation avec protocole expérimental et résultats chiffrés.

# \- \[x] Documentation des limites, coûts, latence et risques.

# \- \[x] Rapport scientifique PDF.

# \- \[ ] Présentation enregistrée de 5 à 8 minutes.

# \- \[ ] Vérification finale de l'absence de données personnelles et de secrets dans le dépôt.

# 

# \## 3. Installation et exécution

# 

# Depuis la racine du dépôt :

# 

# ```bash

# pip install -r solution/requirements.txt

# ```

# 

# Lancement de l'application :

# 

# ```bash

# python -m streamlit run solution/app.py

# ```

# 

# L'application est accessible sur http://localhost:8501.

# 

# Exécution des tests :

# 

# ```bash

# python -m unittest discover -s solution/tests -v

# ```

# 

# Évaluation des dossiers synthétiques :

# 

# ```bash

# python solution/evaluate.py

# ```

# 

# \## 4. Résultats expérimentaux

# 

# \### Moteur de décision

# 

# | Indicateur | Résultat |

# |---|---:|

# | Tests logiciels réussis | 8/8 |

# | Dossiers synthétiques conformes | 4/4 |

# | Exactitude sur les quatre cas fournis | 100 % |

# | Taux de revue humaine | 50 % |

# | Latence moyenne du moteur métier | 2,23 ms |

# | Coût API mesuré | 0 EUR |

# 

# Ces résultats concernent les quatre dossiers synthétiques officiels. Ils ne constituent pas une validation en conditions réelles.

# 

# La latence indiquée ne représente pas le temps complet d'inférence des trois modules IA.

# 

# \### Computer Vision — YOLOv8n

# 

# | Indicateur | Résultat sur test |

# |---|---:|

# | Images évaluées | 2 322 |

# | Précision | 26,50 % |

# | Rappel | 18,14 % |

# | mAP@50 | 15,16 % |

# | mAP@50-95 | 8,04 % |

# | Temps d'inférence GPU par image | 3,4 ms |

# 

# Le modèle visuel reste expérimental. Ses prédictions constituent des indices complémentaires et ne doivent pas déterminer seules une décision d'indemnisation.

# 

# \### Détection de fraude — CatBoost

# 

# Résultats de la version initiale sur 3 130 observations de test :

# 

# | Indicateur | Résultat |

# |---|---:|

# | ROC-AUC | 68,86 % |

# | Average Precision | 12,56 % |

# | Précision | 9,01 % |

# | Rappel | 75,38 % |

# | F1-score | 16,10 % |

# 

# Une deuxième version optimisée de CatBoost est également fournie, avec ses propres résultats et son analyse des seuils.

# 

# Le modèle historique présente un nombre important de faux positifs. Il est donc réservé à un usage expérimental de priorisation et ne constitue pas une preuve de fraude.

# 

# \### Recherche contractuelle — Sentence Transformers

# 

# | Indicateur | Résultat |

# |---|---:|

# | Requêtes synthétiques de test | 12 |

# | Hit@1 | 83,33 % |

# | Recall@2 | 91,67 % |

# | MRR | 91,67 % |

# 

# Les méthodes TF-IDF, sémantique et hybride ont été comparées. La recherche sémantique a été retenue à partir des résultats de développement.

# 

# \## 5. Format de démonstration

# 

# La démonstration présente :

# 

# 1\. Le tableau de bord VeriClaim AI V4.

# 2\. Les dossiers synthétiques fournis par les organisateurs.

# 3\. La création d'un nouveau sinistre et l'import de documents.

# 4\. L'analyse des dommages automobiles.

# 5\. La recherche des clauses contractuelles.

# 6\. Les preuves structurées dans l'EvidenceStore.

# 7\. La détection des contradictions avec CrossCheck.

# 8\. Le graphe explicable Evidence Graph.

# 9\. Les décisions proposées et les recommandations de revue humaine.

# 10\. Les performances et limites des modules IA.

# 

# \*\*Vidéo :\*\* `solution/demo/VeriClaim\_ENIADIST\_Demo.mp4`

# 

# \## 6. Questions de soutenance

# 

# \### Quelle partie est déterministe et quelle partie est probabiliste ?

# 

# La validation des dossiers, les contrôles de dates et de montants, les règles contractuelles et le moteur de décision sont déterministes.

# 

# La détection visuelle, le score CatBoost et la recherche sémantique utilisent des modèles statistiques ou neuronaux.

# 

# \### Comment empêcher l'arbitre d'utiliser une pièce brute ?

# 

# Les informations extraites des documents sont structurées dans l'EvidenceStore. Le principe architectural consiste à séparer l'extraction des preuves du moteur de décision, afin que celui-ci exploite uniquement les preuves structurées.

# 

# \### Comment détecter une citation inventée ?

# 

# Les identifiants de preuves utilisés dans les décisions sont vérifiés par rapport aux identifiants existants dans l'EvidenceStore. Des tests de validation vérifient notamment la présence des références citées.

# 

# \### Quels cas doivent être transmis à un humain ?

# 

# \- Documents ou preuves indispensables manquants.

# \- Contradictions significatives entre les documents.

# \- Dates incohérentes.

# \- Montants déclarés incompatibles avec le devis.

# \- Informations contractuelles insuffisantes.

# \- Signaux de fraude nécessitant une investigation.

# 

# Un signal de fraude ne constitue jamais, à lui seul, une justification de refus.

# 

# \### Qu'avons-nous mesuré et quelles erreurs restent non mesurées ?

# 

# Nous avons mesuré les performances de détection visuelle, de classification de fraude, de recherche contractuelle et de décision sur les dossiers synthétiques.

# 

# La généralisation à des dossiers réels, les nouveaux types de fraude, les biais potentiels et les performances en production restent à évaluer.

# 

# \## 7. Limites et améliorations futures

# 

# \- Amélioration de YOLO par entraînement prolongé et optimisation des données.

# \- Réduction des faux positifs du modèle de fraude.

# \- Validation sur des données d'assurance représentatives et autorisées.

# \- Extension de la recherche contractuelle à des contrats complexes.

# \- Prise en charge des PDF scannés par OCR.

# \- Évaluation de bout en bout sur un ensemble de dossiers plus important.

# \- Intégration d'un système sécurisé de validation par un expert humain.

# 

# \## 8. Livrables

# 

# | Livrable | Emplacement |

# |---|---|

# | Application V4 | \[solution/app.py](solution/app.py) |

# | Documentation | \[README.md](README.md) |

# | Documentation technique | \[solution/README.md](solution/README.md) |

# | Notebooks | \[solution/notebooks/](solution/notebooks/) |

# | Modèles et résultats IA | \[solution/artifacts/](solution/artifacts/) |

# | Tests logiciels | \[solution/tests/](solution/tests/) |

# | Résultats expérimentaux | \[solution/results/](solution/results/) |

# | Contrat EvidenceStore | \[contracts/](contracts/) |

# | Rapport scientifique | \[Rapport PDF](solution/VeriClaim\_Rapport\_ENIADIST.pdf) |

# | Démonstration vidéo | `solution/demo/VeriClaim\_ENIADIST\_Demo.mp4` |

# 

# \## 9. Confidentialité et responsabilité

# 

# Le prototype est destiné exclusivement à l'expérimentation et à la démonstration. Aucun paiement ni refus réel d'indemnisation n'est automatisé.

# 

# Les données utilisées pour la démonstration doivent être synthétiques ou autorisées et anonymisées. Les secrets et les clés API ne doivent jamais être publiés.

# 

# \---

# 

# \*\*VeriClaim AI — ENIADIST\*\*  

# HackShield Graduate Hackathon 2026  

# Explainable AI for Insurance Claims

