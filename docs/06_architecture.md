# 06 – Architecture de la solution

> Projet : Prévision de la qualité des eaux de baignade – M2 BDAI 2026-2027 – Sup de Vinci
> **Longueur cible : 3-4 pages**

| Version | Date | Rédacteur(s) | Statut |
|---|---|---|---|
| 0.1 | [JJ/MM/AAAA] | [Nom] | Brouillon |

---

## 1. Vue d'ensemble

<!-- Schéma proposé à ajuster selon les choix définitifs. -->

```mermaid
flowchart TB
    subgraph Sources
        S1[(Prélèvements<br/>CSV data.gouv)]
        S2[(Météo-France<br/>CSV / API)]
        S3[(Hub'Eau<br/>API JSON)]
        S4[(baignades.sante.gouv.fr<br/>scraping)]
        S5[(Corpus PDF<br/>réglementation)]
    end

    subgraph Orchestration["Orchestration – Prefect"]
        ING[Ingestion] --> BRZ[(Bronze)]
        BRZ --> CLN[Nettoyage et contrôle qualité] --> SLV[(Silver)]
        SLV --> FE[Agrégation et variables] --> GLD[(Gold)]
    end

    S1 & S2 & S3 & S4 --> ING

    subgraph ML["Machine Learning"]
        TRAIN[Entraînement] --> REG[(MLflow<br/>registre de modèles)]
        REG --> PRED[Prédictions quotidiennes]
    end

    subgraph RAG["RAG"]
        EXT[Extraction et découpage] --> EMB[Embeddings] --> VDB[(pgvector)]
        VDB --> RET[Recherche] --> LLM[LLM et citations]
    end

    S5 --> EXT
    GLD --> TRAIN
    PRED --> GLD
    GLD --> BI[Tableau de bord BI]
    PRED --> APP[Interface Streamlit]
    LLM --> APP
    BI --> APP
```

## 2. Composants

| Composant | Rôle | Technologie | Entrées | Sorties |
|---|---|---|---|---|
| Ingestion | Extraction des sources | Python (requests, httpx, BeautifulSoup) | API, CSV, HTML | Bronze |
| Transformation | Nettoyage, harmonisation, qualité | pandas / SQL, [pandera] | Bronze | Silver, Gold |
| Orchestrateur | Planification, nouvelles tentatives, journaux | [Prefect] | – | Exécutions planifiées |
| Base de données | Stockage analytique et vectoriel | [PostgreSQL + pgvector] | – | – |
| Modèle ML | Entraînement et prédiction | scikit-learn, LightGBM, MLflow | Gold | Prédictions |
| RAG | Indexation et génération | [LlamaIndex], [`bge-m3`], [Mistral] | PDF | Réponses sourcées |
| BI | Tableau de bord | [Power BI] | Gold | Rapports |
| Interface | Démonstration intégrée | Streamlit | API internes | – |

## 3. Flux de données

| Flux | Source → Destination | Fréquence | Mode | Volume |
|---|---|---|---|---|
| F1 | Prélèvements → Bronze | Annuel (+ initialisation historique) | Batch | [ ] |
| F2 | Météo → Bronze | Quotidien | Batch incrémental | [ ] |
| F3 | Hub'Eau → Bronze | Quotidien | Batch incrémental (API paginée) | [ ] |
| F4 | Scraping → Bronze | Hebdomadaire en saison | Batch | [ ] |
| F5 | PDF → index vectoriel | À chaque ajout de document | Batch | [ ] |
| F6 | Gold → modèle → `fait_prediction` | Quotidien | Batch | [ ] |

## 4. Pipelines et orchestration

| Pipeline (flow) | Étapes | Planification | Dépend de |
|---|---|---|---|
| `ingest_daily` | météo, hydrométrie | Tous les jours [06:00] | – |
| `ingest_seasonal` | prélèvements, scraping | [Hebdomadaire] | – |
| `transform` | Bronze → Silver → Gold | Après les ingestions | ingest_* |
| `predict` | Score de risque par site | Après `transform` | transform, modèle en production |
| `train` | Réentraînement et évaluation | Fin de saison / manuel | Gold |
| `index_docs` | Extraction, découpage, embeddings | Manuel / à l'ajout | – |

## 5. Interactions entre ML, RAG et BI

<!-- Point clé de l'évaluation : montrer que les blocs s'enchaînent. -->
1. Le **ML** écrit ses prédictions dans `gold.fait_prediction`, que la **BI** exploite (alertes, performance du modèle).
2. Quand un site est en risque élevé, l'**interface** pré-remplit une question au **RAG** (*« Procédure en cas de risque de contamination pour [site] ? »*), avec le profil du site comme contexte.
3. La **BI** compare prédictions et prélèvements réels → suivi de la dérive → décision de réentraînement.

## 6. Sécurité

| Sujet | Mesure |
|---|---|
| Secrets (clés API, mots de passe) | Fichier `.env` non versionné, `.env.example` fourni, [secrets GitHub] |
| Accès à la base | Utilisateurs distincts (lecture seule pour la BI), réseau Docker interne |
| IA générative | Prompt système restrictif, aucune donnée sensible envoyée au LLM, journalisation des requêtes |
| Scraping | Rythme de requêtes limité, respect du `robots.txt` |
| Dépendances | Versions figées (`requirements.txt` / `uv.lock`), [Dependabot] |

## 7. Déploiement

```mermaid
flowchart LR
    subgraph Docker Compose
        DB[(postgres + pgvector)]
        PF[prefect-server]
        WK[prefect-worker]
        MLF[mlflow]
        ST[streamlit]
        OL[ollama - option]
    end
    WK --> DB
    WK --> MLF
    ST --> DB
    ST --> OL
```

- **Environnement cible :** [poste local / VM école / cloud gratuit]
- **Lancement :** `docker compose up -d`
- **CI :** [GitHub Actions : lint + tests à chaque pull request]

## 8. Choix d'architecture et alternatives

| Décision | Choix | Alternative écartée | Raison |
|---|---|---|---|
| Base unique analytique + vecteurs | PostgreSQL + pgvector | Qdrant séparé | [Simplicité, une seule brique à maintenir] |
| Traitement par lots plutôt que flux continu | Batch | Kafka | [Données quotidiennes, pas de temps réel nécessaire] |
| [ ] | [ ] | [ ] | [ ] |
