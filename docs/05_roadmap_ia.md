# 05 – Roadmap IA

> Projet : Prévision de la qualité des eaux de baignade – M2 BDAI 2026-2027 – Sup de Vinci
> **Longueur cible : 2-3 pages**

| Version | Date | Rédacteur(s) | Statut |
|---|---|---|---|
| 0.1 | [JJ/MM/AAAA] | [Nom] | Brouillon |

---

## 1. Cas d'usage IA identifiés

| ID | Cas d'usage | Type d'IA | Valeur métier (1-5) | Faisabilité (1-5) | Priorité |
|---|---|---|---|---|---|
| IA1 | Score de risque de non-conformité d'un prélèvement | ML – classification | 5 | 4 | **P1 – MVP** |
| IA2 | Assistant réglementaire et documentaire | RAG | 4 | 4 | **P1 – MVP** |
| IA3 | Explication des prédictions (facteurs principaux) | ML – interprétabilité (SHAP) | 4 | 4 | P2 |
| IA4 | Prédiction de la concentration en *E. coli* | ML – régression | 3 | 3 | P2 |
| IA5 | Segmentation des sites par profil de vulnérabilité | ML – clustering | 3 | 4 | P3 |
| IA6 | Prévision à J+1 / J+2 à partir des prévisions météo | ML + API de prévision | 4 | 2 | Perspective |
| IA7 | Détection de prélèvements anormaux (erreurs de saisie) | Détection d'anomalies | 2 | 3 | Perspective |

<!-- Option : matrice valeur × faisabilité (graphique). -->

## 2. Maturité des données

| Cas d'usage | Données nécessaires | Disponibilité | Qualité attendue | Maturité |
|---|---|---|---|---|
| IA1 | Prélèvements + météo + hydrométrie | [✅ / ⚠️] | [ ] | [Élevée / moyenne / faible] |
| IA2 | Corpus PDF réglementaire | ✅ | Bonne (textes officiels) | Élevée |
| IA5 | Historique et caractéristiques des sites | [ ] | [ ] | [ ] |

## 3. Démarche et étapes de réalisation

| Étape | IA1 – Modèle ML | IA2 – RAG | Livrable |
|---|---|---|---|
| 1 | Définition de la cible et analyse exploratoire | Collecte et extraction du corpus | Notebook EDA, corpus |
| 2 | Règle de référence (pluie > seuil) | Découpage en segments (taille et chevauchement à tester) | Mesures de référence |
| 3 | Régression logistique, Random Forest, LightGBM | Embeddings et indexation vectorielle | Comparatif |
| 4 | Traitement du déséquilibre, réglage, calibration | Recherche hybride et reclassement (*reranking*) | Modèle et index v1 |
| 5 | Validation temporelle et interprétation (SHAP) | Construction du prompt et citations | Rapports d'évaluation |
| 6 | Sauvegarde (MLflow) et service de prédiction | Évaluation RAGAS et itérations | Version finale |

## 4. Technologies

| Cas d'usage | Technologies | Justification |
|---|---|---|
| IA1 | scikit-learn, LightGBM, imbalanced-learn, SHAP, MLflow | [ ] |
| IA2 | [LlamaIndex], [`bge-m3`], [pgvector], [Mistral] | [ ] |

## 5. Dépendances

```mermaid
flowchart LR
    DE[Pipelines Data Engineering] --> IA1[IA1 Modèle ML]
    DE --> BI[Tableau de bord]
    CORPUS[Corpus PDF] --> IA2[IA2 RAG]
    IA1 --> IA3[IA3 Explicabilité]
    IA1 --> BI
    IA1 --> APP[Interface intégrée]
    IA2 --> APP
    BI --> APP
```

## 6. Critères d'évaluation

| Cas d'usage | Métrique | Seuil de succès |
|---|---|---|
| IA1 | Rappel (classe non conforme) | ≥ [0,70] |
| IA1 | F2-score / AUC-PR | > règle de référence + [X] points |
| IA1 | Taux de fausses alertes | ≤ [ ] % |
| IA2 | Fidélité RAGAS (*faithfulness*) | ≥ [0,80] |
| IA2 | Pertinence de la réponse / précision du contexte | ≥ [0,75] |
| IA2 | Part des réponses avec source correcte | ≥ [90] % |

## 7. Risques liés à l'IA

- **Biais :** les sites ayant peu de prélèvements sont mal représentés.
- **Dérive :** le climat et les travaux d'assainissement changent dans le temps → réentraînement chaque saison.
- **IA générative :** hallucinations, obsolescence des textes, confidentialité des requêtes envoyées à une API externe.
- **Usage :** risque d'excès de confiance → affichage systématique de l'avertissement RM5.

## 8. Perspectives d'évolution

- Prévision J+1 à partir des prévisions météo (IA6).
- Intégration des données des stations d'épuration et des débordements de réseaux.
- Alertes automatiques par e-mail ou SMS aux gestionnaires.
- Extension aux sites de pêche à pied ou de conchyliculture.
